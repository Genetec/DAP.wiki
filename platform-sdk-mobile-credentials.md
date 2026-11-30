# About mobile credentials

A mobile credential is stored on a mobile device instead of a physical card. For HID Origo credentials, the cardholder receives an invitation with a code to redeem in the mobile app. In Security Center, assign the cardholder a `Credential` entity with the matching card number and format.

The Platform SDK provides an HID Origo client that authenticates against your HID Origo configuration, manages mobile users and their devices, issues and revokes mobile IDs, and returns the card number you bind to the Security Center `Credential` entity. All client operations are asynchronous and accept a `CancellationToken`.

## Mobile credential lifecycle

The diagram shows manual issuance. With [auto-assignment](#issuing-with-auto-assignment), you can reserve the card number and create the Security Center credential before the cardholder registers a device. Deleting the mobile user is optional.

```mermaid
flowchart LR
    Created[Mobile user created] -- "CreateInvitation<br/>SendInvitation" --> Invited[Invitation sent]
    Invited -- "Cardholder redeems<br/>invitation code" --> Registered[Device registered]
    Registered -- "IssueMobileId" --> Issued[Card number allocated]
    Issued -- "CredentialBuilder.Build" --> Active[Credential created in Security Center]
    Active -- "RevokeId" --> Revoked[Revocation requested]
    Revoked -- "engine.DeleteEntity" --> Removed[Security Center credential deleted]
```

| Stage | What exists | Driven by |
|-------|-------------|-----------|
| Mobile user created | `MobileCredentialUser` with `ExternalId` set to the cardholder GUID | `CreateUser` |
| Invitation sent | `MobileInvitation` linked to the user; the cardholder receives an email | `CreateInvitation` then `SendInvitation`, or the auto-assignment overload of `CreateUser` |
| Device registered | A `MobileCredentialDevice` appears in `MobileCredentialUser.Devices` | The cardholder installs the app linked in the invitation and redeems the code on the intended device |
| Card number reserved (auto-assignment) | A `MobileCredential` in `MobileCredentialUser.UnregisteredCredentials`, not yet assigned to a device | `CreateUser` with `createInvitationCode: true` and `assignCredential: true` |
| Card number allocated for the selected device | A `MobileCredential` with a populated `CardNumber`. The app might not have downloaded the mobile ID yet. | `IssueMobileId` |
| Credential created in Security Center | A `Credential` entity assigned to the cardholder, using the matching `CredentialFormat` | `EntityManager.GetCredentialBuilder` and `Build` |
| Revocation requested | HID Origo has accepted the revocation request. The Security Center entity still exists. | `RevokeId`; use `GetMobileId` to check the status when you need confirmation |
| Cleanup complete | The Security Center `Credential` entity is deleted; optionally the mobile user is removed at HID Origo | `engine.DeleteEntity` and `DeleteUser` |

## Prerequisites

Before you run the SDK examples, complete these prerequisites:

- Select an existing cardholder with a first name, last name, and email address.
- Obtain HID subscription user licenses and configure a mobile credential profile for each part number you use. Verify the card format and, where applicable, the facility code or company ID.
- Use a Security Center account authorized to create credentials and assign them to the cardholder. To run the cleanup examples, the account must also be authorized to delete credentials.
- Gather the following HID Origo configuration values. `baseUrl`, `idpUrl`, `contentType`, `applicationVersion`, and `resourceType` ship in the `MobileAccessProviders.gconfig` file installed with Security Center. See [Locating HID Origo configuration values](#locating-hid-origo-configuration-values). For `applicationId`, use the application ID that HID Partner Services provides for your integration. `customerId`, `clientId`, and the client secret come from your HID Origo tenant.

You can configure profiles in the *Access control* task if your system has no Mobile Credential Manager role. If your system has the role, configure profiles on its **Configuration** tab instead.

The SDK examples call HID Origo directly and create the credential separately in Security Center.

If you issue credentials through the Mobile Credential Manager role, read the license from `SystemConfiguration.License`. Verify that `SynergisFeaturesEnabled` is `true` and `NumberOfMobileCredentialManagers` is greater than zero.

You can create only one Mobile Credential Manager role per system.

To create the role in Config Tool:

1. Open the *System* task and select the **Roles** view.
2. Click **Add an entity**, then **Mobile Credential Manager**.
3. On the *Specific info* page of the role creation wizard, select the server if your system has an expansion server, then configure the database.

Bring the role online before issuing credentials. The user who issues a credential through the role needs both the `CreateMobileCredential` and `ModifyCredentialAssociationToCardholder` privileges.

## Locating HID Origo configuration values

Five of the values you pass to `HidOrigoMobileCredentialConfiguration` are stored in `MobileAccessProviders.gconfig`, an XML file installed by Security Center. Look for `MobileAccessProviders.gconfig` in the Security Center installation directory. The default directory is `C:\Program Files (x86)\Genetec Security Center <version>`.

Each provider is a `<Provider>` element. Read the element whose `Type` attribute is `HIDV2Origo`. Its attributes map to the constructor parameters as follows:

| `<Provider>` attribute | `HidOrigoMobileCredentialConfiguration` parameter |
|------------------------|---------------------------------------------------|
| `APIUri` | `baseUrl` |
| `TokenUri` | `idpUrl` |
| `LegacyTokenUri` | `idpUrl` when `isLegacyIdp` is `true` |
| `ContentType` | `contentType` |
| `ApplicationVersion` | `applicationVersion` |
| `ResourceType` | `resourceType` |

Check the Token URL in the HID Origo Management Portal to identify which identity provider your system account uses. For the modern identity provider, pass `TokenUri` as `idpUrl`. For the legacy identity provider, pass `LegacyTokenUri` as `idpUrl` and set `isLegacyIdp` to `true`. Pass the base URL from the configuration file, not the full token endpoint from the portal.

When constructing `HidOrigoMobileCredentialConfiguration`, pass your integration's application ID explicitly as `applicationId`. The constructor does not read the provider configuration file.

> [!NOTE]
> In Security Center 5.13.3.0, update `MobileAccessProviders.gconfig` on both the server and the client using the URL values in [KBA-79270](https://techdocs.genetec.com/r/en-US/KBA-79270-Error-on-Mobile-Credential-Manager-role-after-upgrade-to-5.13.3.0) on the Genetec TechDoc Hub. Then restart the Mobile Credential Manager role in Config Tool.

## Mobile credential providers

A `MobileCredentialProvider` represents a mobile credential profile configured in Security Center. The examples assume that `engine` is logged on. For `providerGuid`, use the `ProviderId` of the profile you want to retrieve, not the cardholder GUID.

Call `GetMobileCredentialProviderByProviderId(providerGuid)` before creating a mobile user or invitation. If it returns `null`, check the profile GUID before continuing. If it returns a profile, verify that its `Type` is `HIDV2Origo` and that its `CustomerId` and `PartNumber` match the intended HID customer and part number.

The examples use these namespaces:

```csharp
using System.Collections.Generic;
using System.Linq;
using Genetec.Sdk;
using Genetec.Sdk.Credentials;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Entities.Builders;
using Genetec.Sdk.AccessControl.Credentials.MobileCredential;
using Genetec.Sdk.AccessControl.Credentials.MobileCredential.MobileCredentialTypes;
```

Retrieve providers from `SystemConfiguration`:

```csharp
var systemConfig = engine.GetEntity<SystemConfiguration>(
    SystemConfiguration.SystemConfigurationGuid);

IReadOnlyCollection<MobileCredentialProvider> allProviders = systemConfig.GetMobileCredentialProviders();

IReadOnlyCollection<MobileCredentialProvider> origoProviders = systemConfig.GetMobileCredentialProviderByType(
    MobileCredentialProviderType.HIDV2Origo);

MobileCredentialProvider provider = systemConfig.GetMobileCredentialProviderByProviderId(providerGuid);
```

The provider exposes these properties:

| Property | Type | Purpose |
|----------|------|---------|
| `ProviderId` | `Guid` | The provider's unique ID, used with `GetMobileCredentialProviderByProviderId` |
| `Name` | `string` | The profile's display name as shown in Config Tool |
| `Description` | `string` | The profile's description as shown in Config Tool |
| `Type` | `MobileCredentialProviderType` | The provider technology. For an HID Origo profile, the value is `HIDV2Origo`. |
| `PartNumber` | `string` | The part number name passed to `CreateUser`, `CreateInvitation`, and `IssueMobileId` |
| `PartNumberId` | `string` | The ID passed to `GetMobileIdsByPartNumber`, `GetActiveMobileIds`, `GetRevokedMobileIds`, and `GetPartNumberDetails` |
| `CardFormat` | `Guid` | The Security Center card format identifier used to build the matching `CredentialFormat` |
| `FacilityCode` | `int` | The facility code applied to Wiegand 26-bit, H10304, H10306 formats |
| `CompanyId` | `string` | The company ID applied to Corporate 1000 (35-bit) and Corporate 1000 (48-bit) formats. Must parse as `int` for `GetCredentialFormat` to return a populated format |
| `CustomerId` | `string` | The HID Origo customer ID. Config Tool labels this field **Organization ID** in the mobile credential profile editor |
| `State` | `ProviderState` | The provider's current configuration-transition state. Values are `None` (no pending operation), `Creating`, `Editing`, and `Deleting` |

### Card format mapping

`MobileCredentialProvider.GetCredentialFormat(long)` returns the matching `CredentialFormat` based on the provider's `CardFormat`, `FacilityCode`, and `CompanyId`. Use this table to confirm that a provider is compatible with the issuance flow before you call `IssueMobileId`:

| Provider card format | Returned `CredentialFormat` type | Required provider field |
|----------------------|----------------------------------|-------------------------|
| Wiegand 26-bit | `WiegandStandardCredentialFormat` | `FacilityCode` |
| H10302 | `WiegandH10302CredentialFormat` | None (card number only) |
| H10304 | `WiegandH10304CredentialFormat` | `FacilityCode` |
| H10306 | `WiegandH10306CredentialFormat` | `FacilityCode` |
| Corporate 1000 (35-bit) | `WiegandCorporate1000CredentialFormat` | `CompanyId` (must parse as `int`) |
| Corporate 1000 (48-bit) | `Wiegand48BitCorporate1000CredentialFormat` | `CompanyId` (must parse as `int`) |

Validate the card number, facility code, and company ID against the limits of the selected format before calling `GetCredentialFormat`. For Wiegand 26-bit, the card number must be from 0 to 65535 and the facility code from 0 to 255. If you pass an out-of-range value, `GetCredentialFormat` can throw `ArgumentOutOfRangeException` or return a format with a different card number. `GetCredentialFormat` returns `null` for an unsupported format or a Corporate 1000 company ID that cannot be parsed as an integer. Check for `null` before calling `SetFormat`.

## Creating an HID Origo client

Build a `HidOrigoMobileCredentialConfiguration`, then call `CreateOrigoClient` on `engine.MobileCredentialManager`. Pass the client secret as a `SecureString` and keep it available for as long as the client might need to authenticate. If you used a separate mutable buffer for the plaintext secret, clear that buffer after populating the `SecureString`.

```csharp
var hidConfig = new HidOrigoMobileCredentialConfiguration(
    baseUrl,
    idpUrl,
    contentType,
    applicationVersion,
    applicationId,
    resourceType);

IMobileCredentialClient client = engine.MobileCredentialManager
    .CreateOrigoClient(hidConfig, customerId, clientId, secret);
```

Reuse the same `IMobileCredentialClient` instance for the lifetime of your integration.

A second `HidOrigoMobileCredentialConfiguration` constructor accepts a pre-built `HidOrigoConfiguration` instance. Use the string-based constructor shown above for new integrations.

### Using the legacy identity provider URL

If your HID Origo configuration still uses the legacy identity provider endpoint, set `isLegacyIdp` to `true`. The same `idpUrl` value is then stored as the legacy URL.

```csharp
var hidConfig = new HidOrigoMobileCredentialConfiguration(
    baseUrl,
    idpUrl,
    contentType,
    applicationVersion,
    applicationId,
    resourceType,
    isLegacyIdp: true);
```

## Authenticating the client

Call `AuthenticateClient` once after construction. Every other method on `IMobileCredentialClient` requires an authenticated client.

```csharp
await client.AuthenticateClient(cancellationToken);
```

> [!IMPORTANT]
> Await `AuthenticateClient` before calling another client method. A call made before authentication succeeds can wait until the client is authenticated or the call's cancellation token is canceled. Reuse the authenticated client across operations.

## Issuing a mobile credential to a cardholder

Issuance has two halves. On the HID Origo side, you create a mobile user, send the user an invitation, wait for the cardholder to register the app on a device, and then issue a mobile ID against the device and the provider's part number. On the Security Center side, you build a `Credential` entity using the card format that matches the provider, and assign it to the cardholder.

### Create the mobile user

Pass the cardholder GUID as the external ID so you can correlate the mobile user back to Security Center later through `MobileCredentialUser.ExternalId`:

```csharp
var cardholder = engine.GetEntity<Cardholder>(cardholderGuid);

MobileCredentialUser mobileUser = await client.CreateUser(
    givenName: cardholder.FirstName,
    familyName: cardholder.LastName,
    userExternalID: cardholderGuid,
    email: cardholder.EmailAddress,
    cancellationToken);
```

### Create and send the invitation

The `CreateInvitation` overload only creates the invitation record. Call `SendInvitation` with the invitation ID to deliver the email:

```csharp
MobileInvitation invitation = await client.CreateInvitation(mobileUser.Id, cancellationToken);
await client.SendInvitation(invitation.Id, cancellationToken);
```

### Wait for device registration

Wait for the cardholder to register their device with the invitation code. Supply the confirmed ID of the device that should receive the mobile ID as `targetDeviceId`. Refresh the user record and verify that the selected device has status `ACTIVE` before issuing the mobile ID:

```csharp
mobileUser = await client.GetUser(mobileUser.Id, cancellationToken);
string deviceId = mobileUser.Devices?.FirstOrDefault(device => device.Id == targetDeviceId && device.Status == "ACTIVE")?.Id;
if (deviceId == null)
{
    return;
}
```

### Issue the mobile ID

Issue the mobile ID against the device and the provider's part number. The returned `MobileCredential.CardNumber` is the card number you bind to the Security Center credential:

```csharp
MobileCredential mobileCredential = await client.IssueMobileId(
    deviceId,
    assignCredential: true,
    partNumberName: provider.PartNumber,
    cancellationToken);
```

### Build the Security Center credential

Use the card number returned by `IssueMobileId` to build the matching `CredentialFormat`, then assign the new `Credential` entity to the cardholder. See [Card format mapping](#card-format-mapping) for supported formats and conversion errors.

```csharp
CredentialFormat format = provider.GetCredentialFormat(mobileCredential.CardNumber);
if (format == null)
{
    return;
}

ICredentialBuilder builder = engine.EntityManager.GetCredentialBuilder();
builder.SetName($"Mobile - {cardholder.LastName}")
       .SetFormat(format)
       .SetCardholder(cardholder);

Credential credential = builder.Build();
```

## Issuing with auto-assignment

To request an invitation, email delivery, and a reserved card number in one SDK call, use the extended `CreateUser` overload. Read the reserved card number from `MobileCredentialUser.UnregisteredCredentials`:

```csharp
MobileCredentialUser mobileUser = await client.CreateUser(
    givenName: cardholder.FirstName,
    familyName: cardholder.LastName,
    userExternalID: cardholderGuid,
    email: cardholder.EmailAddress,
    createInvitationCode: true,
    assignCredential: true,
    sendInvitationEmail: true,
    partNumberName: provider.PartNumber,
    cancellationToken);

MobileCredential unregistered = mobileUser.UnregisteredCredentials?.FirstOrDefault();
if (unregistered == null)
{
    return;
}

CredentialFormat format = provider.GetCredentialFormat(unregistered.CardNumber);
if (format == null)
{
    return;
}

ICredentialBuilder builder = engine.EntityManager.GetCredentialBuilder();
builder.SetName($"Mobile - {cardholder.LastName}")
       .SetFormat(format)
       .SetCardholder(cardholder);

Credential reservedCredential = builder.Build();
// Save reservedCredential.Guid with unregistered.Id.
```

The card number is reserved before device registration. After the cardholder redeems the invitation, the app must download the mobile ID. HID Origo reports `ISSUED` when delivery succeeds.

When the mobile user already exists and you only need to issue a new invitation with a reserved card number, use the extended `CreateInvitation` overload. It returns both the `MobileInvitation` and the `MobileCredential`:

```csharp
(MobileInvitation invitation, MobileCredential credential) = await client.CreateInvitation(
    mobileUserId,
    partNumberName: provider.PartNumber,
    sendInvitationEmail: true,
    assignCredential: true,
    cancellationToken);
```

## Re-issuing on a replacement device

When a cardholder replaces their phone, their existing mobile ID stays bound to the old device ID. The existing Security Center `Credential` entity stays bound to the old card number. To move the cardholder to a new phone, issue a new mobile ID against the new device, build a new `Credential` entity with the new card number, and retire the old mobile ID and entity.

### Identify the new device

If the replacement phone is not registered, [create and send an invitation](#create-and-send-the-invitation) for the existing mobile user. Have the cardholder redeem it on the new phone. Refresh the user record, confirm which entry identifies the replacement phone, and use its `Id` as `targetDeviceId`. Use the saved `oldDeviceId` to exclude the old phone:

```csharp
MobileCredentialUser mobileUser = await client.GetUser(mobileUserId, cancellationToken);
MobileCredentialDevice newDevice = mobileUser.Devices?.FirstOrDefault(device => device.Id == targetDeviceId && device.Id != oldDeviceId && device.Status == "ACTIVE");
if (newDevice == null)
{
    return;
}
```

### Issue the new mobile ID

Issue a new mobile ID against the new device and the same part number:

```csharp
MobileCredential newMobileCredential = await client.IssueMobileId(
    newDevice.Id,
    assignCredential: true,
    partNumberName: provider.PartNumber,
    cancellationToken);
```

### Build the new Security Center credential

Build a new `Credential` entity for the cardholder with the new card number:

```csharp
CredentialFormat newFormat = provider.GetCredentialFormat(newMobileCredential.CardNumber);
if (newFormat == null)
{
    return;
}

ICredentialBuilder builder = engine.EntityManager.GetCredentialBuilder();
builder.SetName($"Mobile - {cardholder.LastName}")
       .SetFormat(newFormat)
       .SetCardholder(cardholder);

Credential newCredential = builder.Build();
// Save newCredential.Guid with newMobileCredential.Id.
```

### Retire the old mobile ID and entity

If the cardholder needs uninterrupted access during a planned replacement, use `GetMobileId` to confirm that the new mobile ID has status `ISSUED` before retiring the old one. Revoke the old mobile ID and delete its Security Center credential. Remove the old device record only if you also intend to retire the device.

```csharp
await client.RevokeId(oldMobileCredentialId, cancellationToken);
engine.DeleteEntity(oldCredentialGuid);

// Optional: remove the old device record from HID Origo.
// await client.DeleteDevice(oldDeviceId, cancellationToken);
```

## Revoking a mobile credential

To retire an issued credential managed by your integration, revoke the mobile ID at HID Origo and delete its Security Center credential. If the invitation is still pending and you want to stop registration, cancel the invitation instead. Track the result of each operation so you can recover if only one succeeds.

```csharp
await client.RevokeId(mobileCredential.Id, cancellationToken);
engine.DeleteEntity(credentialGuid);
```

> [!NOTE]
> The Mobile Credential Manager role's **Automatically revoke mobile credential on deletion** option is on by default. For credentials the role manages, deleting the Security Center credential can also request revocation at HID Origo. If the outcome is uncertain, check the mobile ID's status at HID Origo before retrying `RevokeId`.

To remove the cardholder's mobile user from HID Origo, await `DeleteUser`. The task completes successfully when the provider returns a successful response. If your workflow requires confirmation that the user is no longer present, check the user's status at the provider separately.

```csharp
await client.DeleteUser(mobileUser.Id, cancellationToken);
```

Deleting a device starts revocation of its issued mobile IDs. The mobile app must connect to receive the revocation instruction. Deleting a user affects all their devices and mobile IDs. To retire only one issued mobile ID, use `RevokeId` rather than `DeleteDevice` or `DeleteUser`.

## Inspecting users, devices, and mobile IDs

Use the lookup methods below to retrieve users, devices, mobile IDs, invitations, and tenant information. Some methods return IDs; others return the objects listed in [Returned types](#returned-types).

### Look up users

Use `GetUser` to look up one mobile user by ID. Use `GetUsers` or `GetUserIds` to search active users by external ID. Pass the cardholder GUID as the external ID. Each search requests up to 20 matches. See [Error handling](#error-handling) for empty results.

```csharp
MobileCredentialUser user = await client.GetUser(mobileUserId, cancellationToken);
IEnumerable<MobileCredentialUser> usersForCardholder = await client.GetUsers(
    externalId: cardholderGuid.ToString(),
    cancellationToken);

IEnumerable<string> allUserIds = await client.GetAllUserIds(cancellationToken);
IEnumerable<string> idsForCardholder = await client.GetUserIds(
    externalId: cardholderGuid.ToString(),
    cancellationToken);
```

### Look up devices

List devices registered for a user, or fetch a single device's details:

```csharp
IEnumerable<string> deviceIds = await client.GetUserDevices(mobileUserId, cancellationToken);
string deviceId = deviceIds?.FirstOrDefault();
if (deviceId != null)
{
    MobileCredentialDevice device = await client.GetDevice(deviceId, cancellationToken);
}
```

### Look up mobile IDs

List mobile IDs by device or part number, or search by status. For `GetActiveMobileIds` and `GetRevokedMobileIds`, `maxCount` specifies how many results to request from HID Origo:

```csharp
IEnumerable<string> mobileIdsForDevice = await client.GetMobileIdsByDevice(
    deviceId, cancellationToken);

IEnumerable<string> mobileIdsForPartNumber = await client.GetMobileIdsByPartNumber(
    provider.PartNumberId, cancellationToken);

IEnumerable<string> activeIds = await client.GetActiveMobileIds(
    maxCount: 100, provider.PartNumberId, cancellationToken);

IEnumerable<string> revokedIds = await client.GetRevokedMobileIds(
    maxCount: 100, provider.PartNumberId, cancellationToken);

MobileCredential mobileId = await client.GetMobileId(mobileCredentialId, cancellationToken);
```

### Look up an invitation

Retrieve a single invitation by ID, including its current `Status` and `ExpirationDate`:

```csharp
MobileInvitation invitation = await client.GetInvitation(
    invitationId, cancellationToken);
```

### Look up part numbers and tenant information

```csharp
IEnumerable<string> partNumberIds = await client.GetAllPartNumbers(cancellationToken);
string partNumberId = partNumberIds?.FirstOrDefault();
if (partNumberId != null)
{
    MobileCredentialPartNumber partNumber = await client.GetPartNumberDetails(partNumberId, cancellationToken);
}

CustomerInfo info = await client.GetCustomerInfo(cancellationToken);
```

### Returned types

Most properties on the returned objects are read-only. `MobileInvitation.Id` and `MobileCredentialDevice.Credentials` have public setters. Changing either property updates only the local object, not HID Origo.

`MobileCredentialUser`:

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `string` | The mobile user ID assigned by HID Origo |
| `ExternalId` | `string` | The cardholder GUID supplied at creation |
| `GivenName` | `string` | First name |
| `FamilyName` | `string` | Family name |
| `Emails` | `IEnumerable<string>` | Email addresses on the user record |
| `Status` | `string` | The HID Origo user status |
| `UserInvitations` | `IEnumerable<MobileInvitation>` | Invitations issued for this user |
| `Devices` | `IEnumerable<MobileCredentialDevice>` | Registered devices |
| `UnregisteredCredentials` | `IEnumerable<MobileCredential>` | Card numbers reserved by `CreateUser` with `assignCredential: true` but not yet bound to a registered device |

`MobileInvitation`:

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `string` | The invitation ID used by `SendInvitation`, `CancelInvitation`, and `GetInvitation` |
| `InvitationCode` | `string` | The code the cardholder enters in the mobile app linked in the invitation |
| `Status` | `string` | The invitation status |
| `CreatedDate` | `DateTime` | When the invitation was created |
| `ExpirationDate` | `DateTime` | When the invitation expires |

`MobileCredentialDevice`:

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `string` | The device ID used by `IssueMobileId`, `GetDevice`, and `DeleteDevice` |
| `Status` | `string` | The device status reported by HID Origo |
| `ApplicationVersion` | `string` | The mobile app version on the device |
| `Credentials` | `IEnumerable<MobileCredential>` | Mobile credentials associated with the device |

`MobileCredential`:

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `string` | The mobile credential ID used by `RevokeId` and `GetMobileId` |
| `Status` | `string` | The mobile credential status (active, revoked, and so on) |
| `PartNumber` | `string` | The part number the credential was issued against |
| `PartNumberFriendlyName` | `string` | The display name of the part number |
| `CardNumber` | `long` | The card number to bind to the Security Center `Credential` entity |
| `CredentialType` | `string` | The credential type reported by HID Origo |

`MobileCredentialPartNumber`:

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `string` | The part number ID |
| `Name` | `string` | The part number name passed to `CreateUser`, `CreateInvitation`, and `IssueMobileId` |
| `FriendlyName` | `string` | The display name of the part number |
| `AvailableQuantity` | `int` | The number of credentials still available against this part number |
| `FacilityCode` | `string` | The first nonempty value in the part number's programming data: facility code, company ID, or company ID code, in that order. Returns `"0"` if all three are missing or empty. |
| `FormatNumber` | `string` | The format identifier configured for the part number |

`CustomerInfo`:

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `string` | The customer name on the HID Origo tenant |
| `Id` | `string` | The customer ID |
| `SubscriptionType` | `string` | The HID Origo subscription type |
| `ActiveUsers` | `int` | Number of mobile users currently active on the tenant |
| `PendingInvitations` | `int` | Number of invitations sent but not yet accepted |
| `TotalUsers` | `int` | Total mobile users reported by HID Origo |
| `License` | `LicenseInfo` | Details of the first license in the tenant response |

`LicenseInfo`:

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `string` | The license name |
| `PartNumber` | `string` | The part number associated with the license |
| `AvailableQuantity` | `int` | Credentials still available under the license |
| `ConsumedQuantity` | `int` | Credentials already consumed |
| `StartDate` | `DateTime` | License start date |
| `EndDate` | `DateTime` | License end date |
| `State` | `string` | License state |

## Canceling an invitation

Cancel a pending invitation when a cardholder is no longer expected to register. Pass the invitation ID, not the invitation code:

```csharp
await client.CancelInvitation(invitation.Id, cancellationToken);
```

## Receiving status change notifications

Register the URL of an HTTPS endpoint that can receive HID Origo status change notifications. After processing a notification, return HTTP `200` to acknowledge it. In both example URLs, replace `YOUR-SERVER` with the host name of your HTTPS callback endpoint. Keep the ID returned by `RegisterForCallback` to update or unregister the callback.

```csharp
string callbackId = await client.RegisterForCallback(
    "https://YOUR-SERVER/mobile-credential-callbacks",
    cancellationToken);

await client.UpdateCallback(
    callbackId,
    "https://YOUR-SERVER/v2/mobile-credential-callbacks",
    cancellationToken);

string registeredUrl = await client.GetCallbackUrl(callbackId, cancellationToken);
```

When you no longer need notifications, unregister the callback using its saved ID:

```csharp
await client.UnregisterFromCallback(callbackId, cancellationToken);
```

## Error handling

The `IMobileCredentialClient` methods are asynchronous and communicate with HID Origo, so any of them can fail: a network error, an authentication failure, an invalid ID, or HID Origo rejecting the operation. The credential-builder call in the issuance flow can also fail when no credential format or credential request has been set.

When HID Origo returns a successful response with an empty results list, both `GetUsers` and `GetUserIds` return an empty sequence. If HID Origo returns HTTP 404, `GetUsers` returns an empty sequence, but `GetUserIds` propagates the error. `GetCredentialFormat` returns `null` for unsupported card formats and for the Corporate 1000 formats when `CompanyId` cannot be parsed as `int`.

Before retrying, check which step failed. If `IssueMobileId` returned a mobile ID but format conversion or credential creation failed in Security Center, keep the returned mobile ID and card number. Resolve the Security Center error before requesting another mobile ID. If you did not receive a response to the issuance request, check the device's credentials at HID Origo before retrying.

After `Build` succeeds, save the returned credential’s `Guid` with the HID mobile ID. Use the mobile ID with `RevokeId` and the credential GUID with `DeleteEntity`. When replacing a phone, keep the old device ID and credential identifiers until you retire the old credential.

## See also

- [Connecting to Security Center](platform-sdk-getting-started): Engine setup, authentication, and logging on to Security Center.
- [Entities](platform-sdk-entities): Entity model and `IPartitionSupport`.
- [Privileges](platform-sdk-privileges): Privilege types, states, and per-user privilege computation.
