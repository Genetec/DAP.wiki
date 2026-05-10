# About cardholders and credentials

A *cardholder* is a person known to the access control system. A *credential* is the authentication token (a card, a PIN, a license plate, a mobile credential) that the cardholder presents to a reader. A *cardholder group* is a logical grouping of cardholders for access policy and partition assignment. The Platform SDK exposes all three as entities.

Common use cases:

- Onboard a new cardholder with credentials and access rules from an HR or identity-management workflow.
- Migrate credential formats when an installation moves from one card technology to another.
- Manage a cardholder's lifecycle (activate, deactivate, expire on first use, expire when unused).
- Mark a credential as lost or stolen.
- Track group membership and apply group-wide access policy.

## The Cardholder entity

A `Cardholder` carries identification, contact information, an embedded picture, a status object, and references to credentials and access rules.

```csharp
Cardholder cardholder = engine.GetEntity<Cardholder>(cardholderGuid);

Console.WriteLine(
    $"{cardholder.FirstName} {cardholder.LastName} ({cardholder.EmailAddress})");
Console.WriteLine($"Status: {cardholder.Status.State}");
Console.WriteLine(
    $"Last access point: {cardholder.LastAccessPoint?.AccessPoint}");
```

Identity properties (read+write): `FirstName`, `LastName`, `EmailAddress`, `MobilePhoneNumber`, `Picture` (a `System.Drawing.Image`). `Thumbnail`, `PictureFileName`, and `ThumbnailFileName` are read-only.

Access policy properties:

- `AccessPermissionLevel` (read-only int): the cardholder's access permission level. Use `Cardholder.SetAccessPermissionLevel(int level)` to change it.
- `InheritAccessPermissionLevel` (read-only bool): whether the cardholder inherits its access permission level from its parent group. Use `Cardholder.SetInheritAccessPermissionLevel(bool inherits)` to toggle.
- `AccessRules` (read-only collection): every access rule that currently grants this cardholder access. Read-only; manage rule membership through `AccessRule.AddCardholders` / `RemoveCardholders` (or by adding the cardholder to a group that the rule covers).

Behavioral properties:

- `CanEscort` (read+write bool): whether the cardholder may escort visitors.
- `AntipassbackExemption` (read+write bool): whether antipassback enforcement applies to this cardholder.
- `UseExtendedGrantTime` (read+write bool): whether doors apply the extended grant time when this cardholder presents a credential.
- `OfflineToggleFunction`, `OfflineRevalidationPeriod`: offline-operation behavior.
- `TriggerCode` (nullable int): the value used by some hardware to trigger a duress code.

Active Directory integration:

- `IsActiveDirectoryEntity` (read-only): `true` when the cardholder is sourced from Active Directory.
- `ActiveDirectoryDomainName` (read-only): the domain.
- `ActiveDirectoryOverride` (read+write): whether local edits override the AD-supplied data.

Read-only references:

- `Credentials`: a `CredentialCollection` of the credentials assigned to this cardholder.
- `LastAccessPoint`: a `CardholderAccessPointInfo` describing where the cardholder was last seen.
- `Parents`: the cardholder groups this cardholder belongs to.

Use `cardholder.IsMemberOf(CardholderGroup group)` to check group membership directly. Use `cardholder.CanSetPicture()` to check whether the picture can be assigned (it depends on entity restrictions and the storage configuration).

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

- `Activate()` — activate immediately, no expiration set.
- `Activate(DateTime activationDate)` — schedule activation for a specific date.
- `Activate(DateTime activationDate, DateTime expirationDate)` — bound the activation window.
- `Deactivate()` — deactivate immediately.
- `Deactivate(DateTime expirationDate)` — deactivate at a future date.
- `ExpireOnFirstUseInDays(int days)` — expire `days` days after first use.
- `ExpireWhenNotUsedInDays(int days)` — expire after `days` days without use.
- `SetExpirationToNever()` — remove any expiration.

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

- `InsertIntoPartition(Guid partition)` and `RemoveFromPartition(Guid partition)` apply only to the group itself.
- `InsertCardholderGroupIntoPartition(Guid partition, bool applyToChildren)` and `RemoveCardholderGroupFromPartition(Guid partition, bool applyToChildren)` apply to the group, optionally cascading to nested children.

## The Credential entity

A `Credential` is the token a cardholder presents to a reader. Each credential is assigned to one cardholder, has a `CredentialFormat` describing its on-the-wire shape, and carries its own status object for activation and expiration.

```csharp
Credential credential = engine.GetEntity<Credential>(credentialGuid);

Console.WriteLine($"Credential: {credential.Name}");
Console.WriteLine($"Cardholder: {credential.CardholderGuid}");
Console.WriteLine($"Format: {credential.Format?.Name}");
Console.WriteLine($"Status: {credential.Status.State}");
```

Properties:

- `Cardholder` (read+write `Cardholder`) and `CardholderGuid` (read+write `Guid`): the cardholder this credential is assigned to.
- `Format` (read+write `CredentialFormat`): the credential's binary format (see below).
- `Type` (read-only `CredentialType`): a coarse classification — `None`, `Keypad`, `UndecodedWiegand`, `LicensePlate`, or `CardRequest`. Most regular card credentials carry `None` here; the `Format` describes the actual card.
- `Status` (read-only `CredentialAccessStatus`): the lifecycle handle (described below).
- `BadgeTemplate` (read+write `Guid`): the badge template used when printing the credential.
- `IsActiveDirectoryEntity` (read-only): whether the credential is sourced from Active Directory.
- `ActiveDirectoryOverride` (read+write): whether local edits override AD-supplied data.

Runtime evaluation methods:

- `HasAccess(DoorSide doorSide, DateTime timestamp)` returns an `AccessResult` indicating whether the credential currently grants access on the given door side at the given moment.
- `HasAccess(Floor floor, DateTime timestamp)` is the elevator equivalent for floor access.

These methods perform the same evaluation the access control runtime performs when a card is presented; they are useful for what-if checks without involving the hardware.

To change the format on an existing credential:

- `ChangeCredentialFormat(Guid formatGuid)` — assign a previously defined format by its Guid.
- `SetCredentialFormat(string formatName, byte[] rawData)` — assign raw credential bytes against a named format.

Credential request operations:

- `GetCredentialRequest()` returns the `CredentialBadgeRequest` attached to the credential, if any.
- `CancelCredentialRequest()` cancels a pending request.
- `GetCredentialFormatId()` returns the Guid of the credential's format.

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

## Credential format

`CredentialFormat` describes the credential's binary shape. The format is the primary identifier of *what kind of card* a credential is.

```csharp
CredentialFormat format = credential.Format;

Console.WriteLine(
    $"{format.Name} ({format.BitLength}-bit, custom={format.IsCustomFormat})");
Console.WriteLine($"Format Id: {format.FormatId}");
Console.WriteLine($"Type: {format.Type}");
```

Read-only properties: `Name`, `Type` (`CredentialType`), `BitLength`, `FormatId` (the format's identifier), `IsCustomFormat`, `RawData` (the credential's raw byte representation as a string), `UniqueId`.

Methods:

- `SetValues(long[] values)` — set the format's values from an array of integers.
- `Serialize()` — return a serialized representation of the format.
- `ExtractCredentialFormatModel()` — return the structured `ICredentialFormatModel` describing the format.

For defining new credential formats and working with the custom format access surface, see the future `platform-sdk-credential-formats` topic. For Web SDK custom card formats, see [Web SDK custom card formats](web-sdk-custom-card-formats).

## Credential badge requests

A `CredentialBadgeRequest` captures the operator's request for a credential to be issued (typically printed on a badge) before the physical credential exists.

Properties (all read+write):

- `Reason` (string): operator-supplied justification.
- `BadgeTemplate` (Guid): the template used to print the badge.
- `ActivationPeriod` (`CredentialRequestActivationEnum`): when the credential should be activated. Values: `Never`, `AfterEnrollment`, `SpecificDate`.
- `ActivationDate` (DateTime): the activation date when `ActivationPeriod` is `SpecificDate`.
- `SendEmailWhenReady` (bool) and `EmailUserGuid` (Guid): notify a user when the credential is ready.

```csharp
CredentialBadgeRequest request = credential.GetCredentialRequest();
if (request != null)
{
    Console.WriteLine($"Request reason: {request.Reason}");
    Console.WriteLine($"Activation: {request.ActivationPeriod}");
}
```

## Building a credential

`ICredentialBuilder` is the fluent builder for new credentials. Obtain one through `Engine.EntityManager.GetCredentialBuilder()`, then chain:

- `SetCardholder(Cardholder cardholder)` — attach the credential to a cardholder.
- `SetFormat(CredentialFormat credentialFormat)` — assign a format directly.
- `SetFormatFromModel(ICredentialFormatModel credentialFormatModel)` — assign a format derived from a structured model (useful when constructing custom formats).
- `SetCredentialRequest(CredentialBadgeRequest credentialBadgeRequest)` — attach a badge request.

For mobile credentials specifically, the issuance workflow uses dedicated SDK surface; see [Mobile credentials](platform-sdk-mobile-credentials).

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
   Console.WriteLine($"  Type: {credential.Type}, status: {credential.Status}");
   ```

5. Attach the cardholder (or the cardholder group it belongs to) to one or more access rules to grant access. See [Creating an access rule](platform-sdk-access-rules-and-schedules#creating-an-access-rule) for the rule-side workflow.

To create a credential in request mode (a badge to be printed later), call `SetCredentialRequest(CredentialBadgeRequest)` instead of `SetFormat`. Request mode requires a cardholder, the cardholder cannot already have a credential in request mode, and the request must specify a `Reason`.

## See also

- [About access control](platform-sdk-access-control): the access control hub.
- [Mobile credentials](platform-sdk-mobile-credentials): mobile credential issuance and lifecycle.
- [Door templates](platform-sdk-door-templates): reusable door configuration projected across many doors.
- [Visitors](platform-sdk-visitors): temporary cardholders, archive and recreation.
- [Web SDK access control](web-sdk-access-control): the Web SDK angle on cardholders, doors, and access rules.
- [Web SDK custom card formats](web-sdk-custom-card-formats): credential format design from the Web SDK.
- [Workspace SDK credential encoders](workspace-sdk-credential-encoders), [Workspace SDK credential readers](workspace-sdk-credential-readers), [Workspace SDK badge printers](workspace-sdk-badge-printers): operator-side extension surfaces.
