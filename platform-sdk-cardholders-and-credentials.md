# About cardholders and credentials

A *cardholder* is a person known to the access control system. A *credential* is the authentication token (a card, a PIN, a license plate, a mobile credential) that the cardholder presents to a reader. A *cardholder group* is a logical grouping of cardholders for access policy and partition assignment. The Platform SDK exposes all three as entities.

## The Cardholder entity

A `Cardholder` carries identification, contact information, an embedded picture, a status object, and references to credentials and access rules.

```csharp
Cardholder cardholder = engine.GetEntity<Cardholder>(cardholderGuid);

Console.WriteLine(
    $"{cardholder.FirstName} {cardholder.LastName} ({cardholder.EmailAddress})");
Console.WriteLine($"Status: {cardholder.Status.State}");
Console.WriteLine(
    $"Last access point: {cardholder.LastAccessPoint?.AccessPointGuid}");
```

A few non-obvious behaviors:

- `AccessPermissionLevel` is read-only; mutate through `SetAccessPermissionLevel(int)`. Toggle inheritance from the parent group through `SetInheritAccessPermissionLevel(bool)`.
- `Cardholder.AccessRules` is the inverse of `AccessRule.Cardholders` and is read-only. Manage rule membership through the rule (or by adding the cardholder to a group the rule covers), not through this collection.
- `LastAccessPoint` returns a `CardholderAccessPointInfo` with the access-point Guid (`AccessPointGuid`), the timestamp (`AccessPointDate`), and a granted/denied flag (`AccessGranted`).
- `cardholder.IsMemberOf(CardholderGroup)` checks group membership (including transitively through nested groups).
- `cardholder.CanSetPicture()` reports whether the picture can be assigned; it depends on entity restrictions.

## Cardholder lifecycle: the Status object

`Cardholder.Status` returns a `CardholderAccessStatus`. The status is itself a small API for managing the cardholder's activation and expiration:

```csharp
// Activate now and set an expiration date.
cardholder.Status.Activate(
    activationDate: DateTime.UtcNow,
    expirationDate: DateTime.UtcNow.AddYears(1));

// Or, expire the credential the first time it is used or after N days of inactivity.
cardholder.Status.ExpireWhenNotUsedInDays(30);
```

The supported lifecycle methods on the status object:

- `Activate()`: activate immediately, no expiration set.
- `Activate(DateTime activationDate)`: schedule activation for a specific date.
- `Activate(DateTime activationDate, DateTime expirationDate)`: bound the activation window.
- `Deactivate()`: deactivate immediately.
- `Deactivate(DateTime expirationDate)`: deactivate at a future date.
- `ExpireOnFirstUseInDays(int days)`: expire `days` days after first use.
- `ExpireWhenNotUsedInDays(int days)`: expire after `days` days without use.
- `SetExpirationToNever()`: remove any expiration.

Read-only status properties: `ActivationDate`, `ActivationType`, `ExpirationDate`, `ExpirationType`, `ExpirationDuration`, `State` (a `CardholderState` value such as `Active`, `Inactive`, or `Expired`).

## Cardholder groups

A `CardholderGroup` collects cardholders for access policy and partition assignment. Groups can nest: each group has `Parents` and `Children` collections, and access permission levels can be inherited from a parent group.

```csharp
CardholderGroup group = engine.GetEntity<CardholderGroup>(groupGuid);

group.AddCardholderIntoGroup(cardholderGuid);
// ...
group.RemoveCardholderFromGroup(cardholderGuid);
```

Properties:

- `AccessPermissionLevel` (read-only) and `InheritAccessPermissionLevel` (read-only). Mutate through `SetAccessPermissionLevel(int level)` and `SetInheritAccessPermissionLevel(bool inherits)`.
- `EmailAddress` (read+write): an address used for group notifications.
- `IsVisitorGroup` (read+write): when `true`, the group is treated as a visitor group; visitor records are created as children of this group.
- `AccessRules` (read-only): every rule that currently grants access to members of this group.
- `Parents`, `Children` (read-only): nested-group navigation.

For partition assignment:

- `InsertIntoPartition(Guid partition)` and `RemoveFromPartition(Guid partition)` can also move the group's members into or out of the partition, not only the group itself, depending on the system's automatic cardholder-move setting.
- `InsertCardholderGroupIntoPartition(Guid partition, bool applyToChildren)` and `RemoveCardholderGroupFromPartition(Guid partition, bool applyToChildren)` apply to the group, optionally cascading to nested children.

## The Credential entity

A `Credential` is the token a cardholder presents to a reader. A credential is assigned to at most one cardholder at a time, or it can be unassigned (`CardholderGuid` is `Guid.Empty`). It has a `CredentialFormat` describing how its data is encoded, and carries its own status object for activation and expiration.

```csharp
Credential credential = engine.GetEntity<Credential>(credentialGuid);

Console.WriteLine($"Credential: {credential.Name}");
Console.WriteLine($"Cardholder: {credential.CardholderGuid}");
Console.WriteLine($"Format: {credential.Format?.Name}");
Console.WriteLine($"Status: {credential.Status.State}");
```

A `CredentialType` is a coarse classification: `None`, `Keypad`, `UndecodedWiegand`, `LicensePlate`, `CardRequest`, or `RandomKeypadRequest`. `None` is the initial state before a format is assigned; most regular card credentials carry `UndecodedWiegand` once formatted, and the `Format` describes the actual card.

`Credential.HasAccess(Door.DoorSide, DateTime)` and `Credential.HasAccess(Floor, DateTime)` return an `AccessResult` evaluating whether the credential currently grants access at a door side or elevator floor at a given moment. They run the same evaluation the access control runtime performs at the reader, so SDK applications can validate rule setup without involving the hardware.

Use `ChangeCredentialFormat(Guid formatGuid)` to decode an existing undecoded Wiegand credential into a matching configured format; it returns `false` if the credential's data isn't undecoded Wiegand or no matching format is found. Use `SetCredentialFormat(string formatName, byte[] rawData)` only on a credential that doesn't already have a format; it returns `false` if the credential is already formatted.

## Credential lifecycle: the Status object

`Credential.Status` returns a `CredentialAccessStatus` that mirrors the cardholder status object, with two additional methods specific to the credential lifecycle:

- `Lost()` marks the credential as lost.
- `Stolen()` marks the credential as stolen.

The other methods match the cardholder status: `Activate()`, `Activate(DateTime)`, `Activate(DateTime, DateTime)`, `Deactivate()`, `Deactivate(DateTime)`, `ExpireOnFirstUseInDays(int)`, `ExpireWhenNotUsedInDays(int)`, `SetExpirationToNever()`.

```csharp
// Mark the credential as lost.
credential.Status.Lost();

// Or activate it with a one-year window.
credential.Status.Activate(
    activationDate: DateTime.UtcNow,
    expirationDate: DateTime.UtcNow.AddYears(1));
```

Read-only status properties: `ActivationDate`, `ActivationType`, `ExpirationDate`, `ExpirationType`, `ExpirationDuration`, `State` (a `CredentialState` value).

## Credential formats and badge requests

`CredentialFormat` describes the credential's binary shape: name, bit length, format ID, whether it is a custom format, and the raw bytes. `format.ExtractCredentialFormatModel()` returns a structured `ICredentialFormatModel` representation.

A `CredentialBadgeRequest` captures the operator's request for a credential to be issued (typically printed on a badge) before the physical credential exists. It carries a `Reason`, a `BadgeTemplate` Guid, an `ActivationPeriod` (`Never`, `AfterEnrollment`, or `SpecificDate`) with optional `ActivationDate`, and `SendEmailWhenReady`/`EmailUserGuid` for notification. `Credential.GetCredentialRequest()` returns the request attached to a credential, if any. `Credential.CancelCredentialRequest()` cancels a pending request.

## Building a credential

`ICredentialBuilder` is the fluent builder for new credentials. Obtain one through `Engine.EntityManager.GetCredentialBuilder()`, then chain:

- `SetCardholder(Cardholder cardholder)`: attach the credential to a cardholder.
- `SetFormat(CredentialFormat credentialFormat)`: assign a format directly.
- `SetFormatFromModel(ICredentialFormatModel credentialFormatModel)`: assign a format derived from a structured model (useful when constructing custom formats).
- `SetCredentialRequest(CredentialBadgeRequest credentialBadgeRequest)`: attach a badge request.

For mobile credentials specifically, the issuance workflow uses dedicated SDK members; see [Mobile credentials](platform-sdk-mobile-credentials).

## Creating a cardholder with credentials

The end-to-end workflow to enroll a new person into the access control system: create the cardholder record, build a credential, and attach the credential to the cardholder. The result is a cardholder visible in Security Center with an active credential.

### Prerequisites

- You must be logged on with privileges to create cardholders and credentials.
- For card-based credentials, the credential format must already exist in the system, or you must construct one.
- For credential requests (a badge to be printed later), have the badge template guid available.

### Procedure

1. Create the cardholder entity and set the identification fields.

   ```csharp
   var cardholder = (Cardholder)engine.CreateEntity("Jane Doe", EntityType.Cardholder);
   cardholder.FirstName = "Jane";
   cardholder.LastName = "Doe";
   cardholder.EmailAddress = "jane.doe@example.com";
   ```

2. Get the credential builder from `Engine.EntityManager` and configure the credential format.

   ```csharp
   ICredentialBuilder builder = engine.EntityManager.GetCredentialBuilder();
   var format = new KeypadCredentialFormat("1234");

   builder
       .SetName("Jane Doe PIN")
       .SetFormat(format)
       .SetCardholder(cardholder);
   ```

3. Build the credential. The builder validates that a name is set and that the credential has either a format or a request, then persists the credential.

   ```csharp
   Credential credential = builder.Build();
   ```

4. Verify the credential is attached to the cardholder.

   ```csharp
   Console.WriteLine($"Cardholder credentials: {cardholder.Credentials.Count}");
   Console.WriteLine($"  Type: {credential.Type}, status: {credential.Status.State}");
   ```

5. Attach the cardholder (or the cardholder group it belongs to) to one or more access rules to grant access. See [Creating an access rule](platform-sdk-access-rules-and-schedules#creating-an-access-rule) for the rule-side workflow.

To create a credential in request mode (a badge to be printed later), call `SetCredentialRequest(CredentialBadgeRequest)` instead of `SetFormat`. Request mode requires a cardholder, the cardholder cannot already have a credential in request mode, and the request must specify a `Reason`.

## See also

- [About access control](platform-sdk-access-control): The access control hub.
- [Mobile credentials](platform-sdk-mobile-credentials): Mobile credential issuance and lifecycle.
- [Door templates](platform-sdk-door-templates): Reusable door configuration projected across many doors.
- [Visitors](platform-sdk-visitors): Active and archived visitor lifecycle.
