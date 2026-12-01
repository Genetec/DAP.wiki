# Connecting to Security Center

This guide shows how to connect a Platform SDK application to Security Center using the `Engine` class. The Engine manages the connection lifecycle and provides access to all SDK services.

## Prerequisites

Before connecting to Security Center, verify that:

- The Security Center SDK is installed on the machine.
- The SDK certificate is configured. See [Certificate placement](#certificate-placement).
- The Security Center license includes your certificate's part number.
- The user account has the **Log on using the SDK** privilege.
- The machine has network access to the Security Center Directory server.

### Certificate placement

The SDK certificate file must be in a folder named `Certificates` at the same directory level as your application executable. The certificate file name must match your executable name with `.cert` appended.

Example folder structure:

```text
MyApplication/
├── MyApp.exe
└── Certificates/
    └── MyApp.exe.cert
```

The SDK automatically searches for the certificate in this location when connecting to Security Center. If the certificate is missing, the connection fails with `CertificateRegistrationError`.

Alternatively, set the `ClientCertificate` property before connecting:

```csharp
engine.ClientCertificate = "KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv";
```

For certificate details and licensing requirements, see [SDK Certificates](platform-sdk-certificates).

### Network ports

An SDK application connects outbound to the Directory on TCP 5500 (TLS 1.2). If
that port is blocked, the connection cannot be established. Applications that
use the Media SDK video components also exchange media with the Media Router,
the Archiver roles, and the redirectors.

| Purpose | Direction | Port |
|---------|-----------|------|
| Directory connection | Outbound | TCP 5500 |
| Image map downloads from the Map Manager role | Outbound | TCP 8012 |
| Live and playback stream requests | Outbound | TCP 554, 555, 558, 560, 605 |
| Unicast media reception | Inbound | UDP 6000-6500 |
| Media transmission over TCP | Outbound | TCP 960 |
| Live multicast video and audio | Inbound | UDP 47806, 47807 |

Ports are configurable per system. For the complete per-role list, find
[Default ports used by Security Center](https://techdocs.genetec.com/search/all?query=Default+ports+used+by+Security+Center&content-lang=en-US)
for your version on the Genetec TechDoc Hub.

## Creating an Engine instance

The `Engine` class is the main entry point for all SDK operations. Create an instance using the `using` statement to ensure proper disposal:

```csharp
using Genetec.Sdk;

using var engine = new Engine();
```

The Engine implements `IDisposable`. When disposed, it releases all resources and automatically logs off from Security Center if connected.

### Automatic logoff on disposal

The `Dispose` method automatically calls `LogOff` when the Engine is disposed. This ensures:

- Active connections are properly terminated
- Server resources are released
- Certificates are unregistered from the connection

You do not need to explicitly call `LogOff` before disposing the Engine. The `using` statement handles both operations:

```csharp
using var engine = new Engine();
await engine.LogOnAsync(server, username, password);
// Work with engine...
// Dispose automatically logs off and cleans up
```

To manually log off while keeping the Engine instance alive, call `LogOff` explicitly:

```csharp
var engine = new Engine();
try
{
    await engine.LogOnAsync(server, username, password);
    // Work with engine...
    engine.LogOff(); // Explicit logoff
}
finally
{
    engine.Dispose(); // Final cleanup
}
```

## Understanding Engine and LoginManager

The `Engine` class exposes logon methods directly for convenience. You can also use the `LoginManager` property. Both approaches are functionally equivalent:

```csharp
// These are equivalent:
await engine.LogOnAsync(server, username, password);
await engine.LoginManager.LogOnAsync(server, username, password);
```

### When to use Engine methods

Use `engine.LogOnAsync()` directly for cleaner code. This is the standard pattern for SDK applications.

### When to use LoginManager methods

Access `engine.LoginManager` when you need to:

- Subscribe to connection events (`LogonStatusChanged`, `LoggedOn`, `LogonFailed`)
- Access connection properties (`IsConnected`, `ActualDirectoryEndPoint`)
- Configure connection behavior (`ConnectionRetry`, `PreventDirectoryRedirection`)

The Engine class exposes commonly used LoginManager properties, such as `IsConnected`, directly, but all properties and events are available through `engine.LoginManager`.

## Choosing a connection method

The SDK provides multiple logon methods organized into three categories, all accessible from both `Engine` and `LoginManager`:

### Modern async methods (recommended)

`LogOnAsync` overloads return `Task<ConnectionStateCode>` for use with async/await:

```csharp
ConnectionStateCode result = await engine.LogOnAsync(server, username, password);
```

These methods:
- Return the connection result directly as a `ConnectionStateCode`
- Support `CancellationToken` for cooperative cancellation
- Follow modern .NET async patterns
- Are non-blocking and efficient

Use these methods for all new SDK applications.

### Legacy `IAsyncResult` methods

`BeginLogOn` starts an asynchronous logon operation and returns `IAsyncResult`. Despite the `Begin` and `End` naming, the SDK reports completion through connection events, and `EndLogOn` cancels an in-progress logon operation:

```csharp
IAsyncResult asyncResult = engine.BeginLogOn(server, username, password);

// Cancel the in-progress logon if needed
engine.EndLogOn(asyncResult);
```

These methods:
- Return `IAsyncResult`, specifically `LogOnAsyncResult`, for tracking operation status
- Use SDK connection events instead of async/await to report completion
- Require subscribing to events to determine success or failure
- Do not return `ConnectionStateCode` values
- Exist for backward compatibility only

The `IAsyncResult` returned by `BeginLogOn` provides:

- `IsCompleted` property indicating whether the logon operation finished
- `AsyncWaitHandle` property (`ManualResetEvent`) for blocking until completion

The SDK sets `IsCompleted` to `true` when:
- The logon succeeds and the `LoggedOn` event is raised
- The logon is canceled and the `LoggedOff` event is raised

The SDK **does not** set `IsCompleted` to `true` when logon fails (`LogonFailed` event is raised).

> [!IMPORTANT]
> The `EndLogOn` method does not wait for the operation to complete. Instead, it **cancels** the logon operation.
>
> **Do not use `AsyncWaitHandle.WaitOne()` to wait for completion.** The wait handle never signals on logon failures, causing indefinite blocking. Always subscribe to the `LoggedOn`, `LoggedOff`, and `LogonFailed` events to handle all outcomes:
>
> ```csharp
> engine.LoginManager.LoggedOn += (s, e) => { /* Success */ };
> engine.LoginManager.LoggedOff += (s, e) => { /* Cancelled */ };
> engine.LoginManager.LogonFailed += (s, e) => { /* Failed */ };
> 
> IAsyncResult result = engine.BeginLogOn(server, username, password);
> // Do NOT use result.AsyncWaitHandle.WaitOne() - it doesn't signal on failure
> ```

**Do not use these methods in new code.** Their event-driven completion model is harder to maintain than async/await.

### Legacy synchronous methods

**`LogOn` and `LogOnUsingWindowsCredential` methods** block the calling thread until connection completes:

```csharp
engine.LogOn(server, username, password);
// Thread blocks here until connection succeeds or fails
```

These methods:
- Block the calling thread for the entire connection duration, potentially multiple seconds
- Do not return `ConnectionStateCode` values
- Require subscribing to events to determine success or failure
- Provide explicit `port` parameter overloads

Use synchronous methods only when maintaining legacy code that cannot be refactored to async/await.

### Method compatibility table

All three method families support the same authentication modes, but differ in how they accept custom ports and certificate parameters:

| Feature | LogOnAsync | BeginLogOn | LogOn |
|---------|------------|------------|-------|
| Username and password | Yes | Yes | Yes |
| Windows credential | Yes | Yes | Yes |
| Security token | Yes | Yes | Yes |
| Supervisor credentials | Yes | Yes | Yes |
| Custom port | Yes, through the server string | Yes, through the port parameter | Yes, through the port parameter |
| Certificate parameter | No | No | Yes |

#### Custom port syntax

All methods support custom ports. Specify the port in the server string for all methods:

```csharp
await engine.LogOnAsync("server:5501", username, password);
```

The `BeginLogOn` and `LogOn` methods also provide explicit `port` parameter overloads:

```csharp
engine.LogOn("server", username, password, port: 5501);
```

#### Avoid legacy patterns

**Do not write polling loops.** This is a common antipattern with APM methods:

```csharp
// Incorrect pattern - do not do this
engine.BeginLogOn(server, username, password);
while (!engine.IsConnected)
{
    Thread.Sleep(100); // Busy waiting wastes resources
}
```

This pattern is inefficient, blocks threads unnecessarily, and ignores connection failures.

#### Use async/await with LogOnAsync

```csharp
// Correct pattern
ConnectionStateCode result = await engine.LogOnAsync(server, username, password);

if (result == ConnectionStateCode.Success)
{
    // Connected successfully
}
else
{
    // Handle specific failure
    Console.WriteLine($"Connection failed: {result}");
}
```

The async/await pattern is non-blocking, returns the result directly, and integrates with modern C# cancellation and error handling.

## Connecting to Security Center

Use `LogOnAsync` to connect to the Directory:

```csharp
ConnectionStateCode result = await engine.LogOnAsync(
    "directory-server",
    "username",
    "password");

if (result == ConnectionStateCode.Success)
{
    // Connection succeeded
}
```

### Connecting when already connected

Calling `LogOn` while already connected throws `InvalidOperationException`.  
Calling `LogOnAsync` while already connected throws `SdkException` (`SdkError.CouldNotLogon`) with an inner `InvalidOperationException`. The SDK checks the connection state and prevents duplicate login attempts.

To reconnect with different credentials or to a different server, call `LogOff` first:

```csharp
if (engine.IsConnected)
{
    engine.LogOff();
}
await engine.LogOnAsync(server, username, password);
```

An `Engine` can be reused for another logon after `LogOff`. If you supply the certificate through the `ClientCertificate` property rather than as a certificate file, set the property again before each logon: logging off clears it, and the next logon fails as though no certificate were supplied. Applications that deploy the certificate file do not need to do this.

### Connection parameters

Use these parameters to build the server address and credential values passed to logon calls.

#### Server address

The first parameter specifies the Directory server. Pass:

- A hostname: `"sc-server"`
- An IP address: `"192.168.1.100"`
- An empty string to connect to `localhost`

#### Credentials

Standard authentication uses a Security Center username and password. The user must have the **Log on using the SDK** privilege.

### Domain user authentication

To authenticate as a domain user from an Active Directory integration, specify the domain in the username parameter using either:

- User Principal Name format: `johnDoe@domain.com`
- Down-Level Logon Name format: `domain\johnDoe`

```csharp
// Active Directory user authentication
ConnectionStateCode result = await engine.LogOnAsync(
    "directory-server",
    "johnDoe@domain.com",
    "password");
```

#### Domain credentials with LogOn

When you pass `domain\username` or `user@domain` to `LogOn` or `LogOnAsync`, the SDK uses password-based domain credentials, not Windows integrated authentication.
For Windows integrated authentication, use `LogOnUsingWindowsCredential*`.

Security Center requires an Active Directory role configured for domain authentication.

### Windows authentication

For Windows authentication, use `LogOnUsingWindowsCredentialAsync` to authenticate with the current Windows identity:

```csharp
ConnectionStateCode result = await engine.LogOnUsingWindowsCredentialAsync(
    "directory-server");
```

This method:
- Uses the Windows identity of the process running the SDK
- Does not require passing credentials as parameters
- Enhances security by avoiding credential handling in code

Security Center requires an Active Directory role configured for Windows authentication.

For an interactive example that lets users choose between Windows authentication and entering a password, see the [Platform SDK logon dialog sample on GitHub](https://github.com/Genetec/DAP/tree/main/Samples/Platform%20SDK/LoginDialogSample).

### Protecting Security Center logon credentials

To meet Genetec integration certification requirements, never store a Security Center password in plain text. Do not hard-code passwords or write them to logs.

To avoid storing a Security Center password, use [Windows authentication](#windows-authentication) or prompt the user for a password each time they log on.

If your application needs to save a password, use one of the following options:

- **Windows Credential Manager:** Save the password as a generic credential under the Windows account that runs the application. If the application needs the credential in later logon sessions on the same computer, use `CRED_PERSIST_LOCAL_MACHINE`. For a C# example that saves and retrieves a password, see the [DAP credential store helper on GitHub](https://github.com/Genetec/DAP/blob/main/Samples/Workspace%20SDK/LogonProviderSample/CredentialStore.cs). For persistence options, see [Credential persistence on Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/api/wincred/ns-wincred-credentialw).
- **Windows Data Protection API (DPAPI):** Encrypt the password under the Windows account that runs the application. Use user scope and store only the encrypted value. With machine scope, any account on the computer that can read the encrypted password can also decrypt it. See [DPAPI protection scopes on Microsoft Learn](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata).
- **Enterprise secrets vault:** Store the password in the vault. If the vault supports authentication with the application's identity, grant that identity permission to retrieve the secret. Store only the secret's name or identifier in the application configuration, not a Security Center or vault password.

## Handling connection results

The `LogOnAsync` method returns a `ConnectionStateCode` enum value. Check the result before proceeding:

```csharp
ConnectionStateCode result = await engine.LogOnAsync(server, username, password);

switch (result)
{
    case ConnectionStateCode.Success:
        // Proceed with SDK operations
        break;
        
    case ConnectionStateCode.InvalidCredential:
        Console.WriteLine("Invalid username or password");
        break;
        
    case ConnectionStateCode.InsufficientPrivileges:
        Console.WriteLine("User lacks 'Log on using the SDK' privilege");
        break;
        
    case ConnectionStateCode.CertificateRegistrationError:
        Console.WriteLine("SDK certificate registration failed. Check the certificate file, license inclusion, certificate count, and application ID.");
        break;
        
    case ConnectionStateCode.LicenseError:
        Console.WriteLine("License does not include the SDK certificate part number");
        break;
        
    default:
        Console.WriteLine($"Connection failed: {result}");
        break;
}
```

Common failure codes:

| Code | Meaning |
|------|---------|
| `InvalidCredential` | Username or password is incorrect |
| `InsufficientPrivileges` | User account lacks **Log on using the SDK** privilege |
| `UnableToRetrievePrivileges` | SDK could not load its privilege definition file, `Privileges.xml` |
| `CertificateRegistrationError` | SDK certificate registration failed (missing or invalid file, certificate not included in the license, certificate count exceeded, or invalid application ID) |
| `LicenseError` | License does not include the certificate's part number or connection limit exceeded |
| `InvalidVersion` | SDK version is incompatible with the Security Center server |
| `Timeout` | Connection attempt timed out |

### Certificate registration failure messages

When certificate registration fails, the `SdkException` available through
`LogonFailedEventArgs.SdkException` identifies the precise cause. Check its
`ErrorCode` (an `SdkError` value) and its message:

| `ErrorCode` | Message | Cause |
|-------------|---------|-------|
| `MissingClientCertificate` | The client certificate could not be located on disk. | No certificate was supplied to the logon call and none was found on disk |
| `InvalidClientCertificate` | The client certificate located on disk is invalid. | A certificate was found but its content is invalid |
| `MissingCertificate` | The specified client certificate is not part of your Security Center license | The certificate is not included in the system's license |
| `CertificateCountExceeded` | The specified client certificate registration exceeded the limit allowed by your Security Center license | Every licensed connection for the certificate is already in use |
| `InvalidCertificateApplicationId` | The client certificate's application id is invalid or corrupted | The certificate's application ID does not match a valid application |

### Privilege file failures

A logon that fails with `ConnectionStateCode.UnableToRetrievePrivileges`
means the SDK could not load its privilege definition file,
`Privileges.xml`, which is installed with the SDK and with Security Center.
The failure occurs when the application runs SDK assemblies copied into its
output folder instead of loading them from an installed SDK. To resolve it,
remove the copied SDK files from the deployment and load the SDK assemblies
with the assembly resolver, as described in
[Referencing SDK assemblies](platform-sdk-referencing-assemblies). Do not
copy `Privileges.xml` beside your application: the copy overrides the
installed file and breaks privilege checks after Security Center is
upgraded.

## Subscribing to connection events

Subscribe to connection events to track progress and handle failures:

```csharp
engine.LoginManager.LogonStatusChanged += (sender, e) => 
{
    Console.WriteLine($"Connection status: {e.Status}");
};

engine.LoginManager.LoggedOn += (sender, e) => 
{
    Console.WriteLine($"Logged on to '{e.ServerName}' as '{e.UserName}'");
};

engine.LoginManager.LogonFailed += (sender, e) => 
{
    Console.WriteLine($"Logon failed: {e.FormattedErrorMessage}");
    Console.WriteLine($"Error code: {e.FailureCode}");
};
```

Register event handlers before calling `LogOnAsync` to capture all status changes.

### Connection event arguments

Each connection event delivers an event-args object with these properties:

- `LoggedOnEventArgs`: `UserName`, `ServerName`.
- `LoggedOffEventArgs`: `AutoReconnect`.
- `LogonFailedEventArgs`: `FailureCode` (the `ConnectionStateCode`), `ServerName`, `FormattedErrorMessage`, and `SdkException` (the underlying `SdkException` for cases where the failure code alone is not enough).
- `LogonStatusChangedEventArgs`: `Status` (the `ConnectionStateCode`) and `ServerName`.
- `LoggingOffEventArgs`: inherits `Cancel` from `CancelEventArgs`. Set `e.Cancel = true` in a `LoggingOff` handler to abort an in-progress logoff.

### Validating the Directory certificate

Security Center uses TLS/SSL to encrypt communication between the SDK and the Directory. When connecting for the first time, or when the Directory's certificate has not been accepted yet, the `RequestDirectoryCertificateValidation` event is raised:

This example rejects revoked or expired certificates, certificates with an untrusted root, and certificates whose DNS name does not match the Directory.

```csharp
engine.LoginManager.RequestDirectoryCertificateValidation += (sender, e) =>
{
    Console.WriteLine($"Directory: {e.DirectoryHostName}");
    Console.WriteLine($"Endpoint: {e.DirectoryEndPoint}");
    Console.WriteLine($"Certificate Subject: {e.DirectoryCertificate.Subject}");
    Console.WriteLine($"Certificate Issuer: {e.DirectoryCertificate.Issuer}");
    Console.WriteLine($"Valid From: {e.DirectoryCertificate.NotBefore}");
    Console.WriteLine($"Valid Until: {e.DirectoryCertificate.NotAfter}");
    Console.WriteLine($"Thumbprint: {e.DirectoryCertificate.Thumbprint}");

    if (e.CertificateRevoked)
        Console.WriteLine("Warning: Certificate is revoked");
    if (e.CertificateExpired)
        Console.WriteLine("Warning: Certificate is expired");
    if (e.CertificateIsUntrustedRoot)
        Console.WriteLine("Warning: Certificate has an untrusted root");
    if (e.CertificateDnsMismatch)
        Console.WriteLine("Warning: DNS name mismatch");

    // Reject certificates with any of the reported validation errors.
    e.AcceptDirectory =
        !e.CertificateRevoked &&
        !e.CertificateExpired &&
        !e.CertificateIsUntrustedRoot &&
        !e.CertificateDnsMismatch;
};
```

The event is raised once per Windows user per computer per certificate. After accepting a certificate, the system stores the acceptance decision and does not prompt again.

> [!NOTE]
> This event validates the Secure Communication Certificate used for TLS/SSL encryption. This is separate from the SDK certificate that controls which applications can connect.

Register this event handler before calling `LogOnAsync`.

### Handling password change at logon

If the user account is flagged "must change password at next logon" or its password has expired, the Directory does not complete the logon with the supplied credentials and asks the SDK application for a new password. Subscribe to the `RequestUserChangePassword` event to handle this in-process:

```csharp
engine.LoginManager.RequestUserChangePassword += (sender, e) =>
{
    if (e.LastException != null)
        Console.WriteLine(e.LastException.Message);

    e.NewPassword = PromptForNewPassword();
};
```

Set `e.NewPassword` to a string or `e.SecureNewPassword` to a `SecureString`. The SDK forwards the value to the Directory and continues the logon. If the Directory rejects the new password, the event is raised again with `e.LastException` set to the previous rejection, and the handler can supply another password.

If the application does not subscribe to `RequestUserChangePassword`, or if the handler returns without setting a new password, `LogOnAsync` returns `ConnectionStateCode.MissingRequestUserChangePassordEvent`.

Register this event handler before calling `LogOnAsync`.

### Connection progress tracking

The `LogonStatusChanged` event is raised multiple times during connection. Use it to display progress:

```csharp
engine.LoginManager.LogonStatusChanged += (sender, e) => 
{
    switch (e.Status)
    {
        case ConnectionStateCode.Connecting:
            Console.WriteLine("Connecting to Directory...");
            break;
            
        case ConnectionStateCode.ConnectionEstablished:
            Console.WriteLine("Connection established, authenticating...");
            break;
            
        case ConnectionStateCode.Success:
            Console.WriteLine("Authentication successful");
            break;
    }
};
```

## Cancelling connection attempts

Pass a `CancellationToken` to allow cancellation:

```csharp
using var cancellationTokenSource = new CancellationTokenSource();

// Cancel after 30 seconds
cancellationTokenSource.CancelAfter(TimeSpan.FromSeconds(30));

ConnectionStateCode result = await engine.LogOnAsync(
    server, 
    username, 
    password, 
    cancellationTokenSource.Token);

if (result == ConnectionStateCode.LogonAborted)
{
    Console.WriteLine("Connection attempt was cancelled");
}
```

## Checking connection state

Use `IsConnected` to check if the Engine is currently connected:

```csharp
if (engine.IsConnected)
{
    // Safe to perform SDK operations
}
```

### Server endpoint information

Security Center load balancing may redirect connections across Directory servers. Two properties track endpoint information:

**`OriginalDirectoryEndpoint`** - The server address you provided to the logon method:

```csharp
Console.WriteLine($"Requested server: {engine.OriginalDirectoryEndpoint}");
```

**`ActualDirectoryEndPoint`** - The server where you are actually connected:

```csharp
Console.WriteLine($"Connected to: {engine.ActualDirectoryEndPoint}");
```

These values differ when load balancing redirects the connection to a different Directory server.

### Accessing the logged user

After a successful connection, the `LoggedUser` property provides access to the authenticated user entity:

```csharp
User currentUser = engine.LoggedUser;
Console.WriteLine($"User: {currentUser.Name}");
Console.WriteLine($"First name: {currentUser.FirstName}");
Console.WriteLine($"Last name: {currentUser.LastName}");
Console.WriteLine($"User GUID: {currentUser.Guid}");

// Check user privileges
foreach (PrivilegeInformation privilege in currentUser.Privileges)
{
    Console.WriteLine($"Privilege: {privilege.PrivilegeGuid}, State: {privilege.State}");
}
```

This property returns `null` when not connected.

### Application entity

When a client logs on to the Directory, Security Center creates an `Application` entity (`EntityType.Application`) that represents the connection. Every client that connects to the Directory has its own Application entity. This includes operator workstations running Security Desk or Config Tool, server roles such as Access Manager, Federation, and Mobile Server, and external integrations built with the Platform SDK.

The `ApplicationType` property identifies the type of client:

| Value | Description |
|-------|-------------|
| `Sdk` | An application built with the Platform SDK. |
| `SecurityDesk` | A Security Desk operator workstation. |
| `ConfigTool` | A Config Tool administration application. |
| `AccessManager` | An Access Manager server role. |
| `Federation` | A Security Center Federation role. |
| `MobileServer` | A Security Center Mobile Server role. |
| `WebClient` | A Web Client application. |
| `IntegrationService` | An Integration Service role. |

The enumeration includes additional values for other client types such as `MobileClient`, `RoamingFederation`, `SaasOperation`, and others.

The Application entity exposes:

| Property | Type | Description |
|----------|------|-------------|
| `ApplicationType` | `ApplicationType` | The type of client. |
| `LoggedUser` | `User` | The user entity logged on to this application. |
| `LoggedUserGuid` | `Guid` | The GUID of the logged-on user. |
| `Monitors` | `ReadOnlyCollection<Guid>` | The GUIDs of Monitor entities registered by this application. Security Desk registers one monitor per display. |
| `ApplicationVersion` | `string` | The version of the client application. |
| `Name` | `string` | The workstation and application name, for example, "WS01 - SecurityDesk". Inherited from `Entity`. |

The entity `Name` follows the format "WORKSTATION - APPLICATION", where WORKSTATION is the machine name and APPLICATION is the client type, for example, "SecurityDesk".

The Engine provides two properties to access your own Application entity:

```csharp
Application myApp = engine.Client;
Guid myAppGuid = engine.ClientGuid;
```

`Application` here is `Genetec.Sdk.Entities.Application`, not `System.Windows.Application`. In a WPF app, qualify or alias the type to avoid the collision.

To discover other applications connected to the system, query for them using `EntityConfigurationQuery`. The `GetEntities` method returns cached entities only. For details on how the entity cache works, see [About the Engine entity cache](platform-sdk-entity-cache).

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Application);
query.DownloadAllRelatedData = true;
await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

var applications = engine.GetEntities(EntityType.Application).OfType<Application>();

foreach (Application app in applications)
{
    Console.WriteLine($"{app.Name} ({app.ApplicationType}) - Online: {app.IsOnline}");
}
```

When a client disconnects, its Application entity is not deleted. The entity's `RunningState` transitions to `State.NotRunning` and its `IsOnline` property returns `false`. These properties are inherited from the `Entity` base class and are available on all entity types.

| Property | Type | Description |
|----------|------|-------------|
| `IsOnline` | `bool` | `true` when `RunningState` is `Running` or `Warning`, `false` when `NotRunning`. |
| `RunningState` | `State` | The running state of the entity: `Running`, `NotRunning`, or `Warning`. |

## Disconnecting from Security Center

Call `LogOff` to disconnect from the Directory:

```csharp
engine.LogOff();
```

For async operations, use `BeginLogOff`:

```csharp
engine.LoginManager.BeginLogOff();
```

The `LoggingOff` event is raised when disconnection starts. The `LoggedOff` event is raised when disconnection is complete:

```csharp
engine.LoginManager.LoggingOff += (sender, e) => 
{
    Console.WriteLine("Disconnecting...");
};

engine.LoginManager.LoggedOff += (sender, e) => 
{
    Console.WriteLine("Disconnected from Security Center");
    Console.WriteLine($"Auto-reconnect: {e.AutoReconnect}");
};
```

### Calling LogOff when disconnected

Calling `LogOff` when already disconnected is safe. The method:

- Checks the current connection state
- Only waits for the `LoggedOff` event if previously connected
- Completes immediately if no connection exists
- Does not throw exceptions for redundant calls

This allows calling `LogOff` defensively without checking `IsConnected` first:

```csharp
// Safe to call even when not connected
engine.LogOff();
```

### Automatic logoff on disposal

Disposing the Engine automatically calls `LogOff` if still connected. The `using` statement handles both operations:

```csharp
using var engine = new Engine();
await engine.LogOnAsync(server, username, password);
// Dispose automatically logs off and cleans up
```

## Complete example

```csharp
using Genetec.Sdk;

using var engine = new Engine();

// Subscribe to connection events
engine.LoginManager.LogonStatusChanged += (sender, e) => 
    Console.WriteLine($"Status: {e.Status}");

engine.LoginManager.LoggedOn += (sender, e) => 
    Console.WriteLine($"Connected to '{e.ServerName}' as '{e.UserName}'");

engine.LoginManager.LogonFailed += (sender, e) => 
    Console.WriteLine($"Connection failed: {e.FormattedErrorMessage}");

// Connect to Security Center
ConnectionStateCode result = await engine.LogOnAsync(
    "directory-server",
    "admin",
    "password");

if (result == ConnectionStateCode.Success)
{
    // Connection succeeded - perform SDK operations
    Console.WriteLine($"Connection state: {engine.IsConnected}");
    Console.WriteLine($"Server: {engine.ActualDirectoryEndPoint}");
    
    // Example: Access an entity
    var camera = engine.GetEntity(cameraGuid);
    
    // Disconnect when finished
    engine.LoginManager.BeginLogOff();
}
else
{
    Console.WriteLine($"Connection failed with result: {result}");
}
```

## Supervised logon

Security Center supports supervised logon, where a supervisor authorizes another user to log on. Pass supervisor credentials to `LogOnAsync`:

```csharp
ConnectionStateCode result = await engine.LogOnAsync(
    "directory-server",
    "operator-username",
    "operator-password",
    "supervisor-username",
    "supervisor-password");
```

Both users must exist in Security Center. The supervisor must be configured to supervise the operator's logon.

## Federated authentication with external identity providers

When Security Center is configured to trust external identity providers such as SAML 2.0 or OpenID Connect, applications can authenticate users using security tokens issued by those providers. This enables Single Sign-On (SSO) scenarios where users authenticate once with their corporate credentials.

### Prerequisites

Before using token-based authentication:

1. Configure an Authentication Service role in Security Center (SAML 2.0 or OpenID Connect type)
2. Configure the role with your identity provider's settings
3. Obtain a security token from your identity provider after the user authenticates

The SDK does not provide methods to obtain tokens from identity providers. Token acquisition is handled by your identity provider's SDK or library.

### Connecting with a security token

Pass the security token obtained from your identity provider to `LogOnUsingSecurityTokenAsync`:

```csharp
// After obtaining a SecurityToken from your identity provider
ConnectionStateCode result = await engine.LogOnUsingSecurityTokenAsync(
    "directory-server",
    securityToken);
```

Or use the serialized token string directly:

```csharp
// Using the serialized token string
ConnectionStateCode result = await engine.LogOnUsingSecurityTokenAsync(
    "directory-server",
    serializedTokenString);
```

> [!NOTE]
> Serialized tokens must be Bearer tokens that do not require proof of possession.

Security Center validates the token against the configured Authentication Service role. When validation succeeds, the SDK connects with the user's identity and privileges from Security Center.

### When to use token-based authentication

Use `LogOnUsingSecurityTokenAsync` for:

- Single Sign-On (SSO) scenarios where users authenticate with corporate credentials
- Federated authentication where Security Center trusts an external identity provider
- Web applications that authenticate users via OAuth/OpenID Connect and connect to Security Center on behalf of the authenticated user

For standard username and password authentication, use `LogOnAsync` instead.

## Connection reliability

The SDK includes built-in mechanisms to handle connection failures and network interruptions. Understanding these features prevents writing unnecessary reconnection logic.

### Initial connection retry

When connecting, the SDK automatically retries failed attempts. By default, it makes up to 10 connection attempts per Directory endpoint. Configure this before calling `LogOnAsync`:

```csharp
// Retry retryable connection failures indefinitely
engine.ConnectionRetry = -1;

// Try only once (no retries)
engine.ConnectionRetry = 1;

// Try 5 times before giving up
engine.ConnectionRetry = 5;
```

During these attempts, the SDK handles each connection attempt. For retryable errors, `LogOnAsync` returns after all configured attempts are exhausted. Non-retryable errors can end the operation earlier. The `LogonStatusChanged` event reports connection progress. The `LogonFailed` event is raised when the SDK stops attempting to connect without establishing a connection.

The retry mechanism applies only to the initial connection. After a successful connection, the SDK handles network interruptions differently.

### Automatic reconnection on connection loss

When a connection to Security Center is lost after being established, the SDK automatically attempts to reconnect. Check the `AutoReconnect` property in the `LoggedOff` event to determine whether reconnection occurs:

```csharp
engine.LoginManager.LoggedOff += (sender, e) => 
{
    if (e.AutoReconnect)
    {
        Console.WriteLine("Connection lost. SDK will automatically reconnect.");
    }
    else
    {
        Console.WriteLine("Disconnected. No automatic reconnection.");
    }
};
```

When `AutoReconnect` is `true`, the SDK reconnects in the background. The `LoggedOn` event is raised again when reconnection succeeds. The `LogonFailed` event is raised if reconnection fails.

When `LoggedOffEventArgs.AutoReconnect` is `true`, the SDK manages reconnection automatically. Handle the `LoggedOn` event to resume operations after reconnection.

### Understanding retryable and non-retryable results

The SDK classifies connection results according to whether it should retry automatically. This classification determines whether the SDK continues the logon operation or returns the result to the application.

#### Results that allow automatic retry

These results allow the SDK to retry or continue the connection process automatically:

- `ConnectionLost` - Network connection interrupted
- `Timeout` - Connection attempt timed out
- `Failed` - General connection failure
- `NoAuthenticationAgent` - Active Directory role temporarily unavailable
- `AuthenticationAgentResponseTimeout` - Active Directory did not respond in time
- `AuthenticationAgentImportFailure` - Failed to import user from Active Directory
- `DeniedByFirewall` - Firewall blocked the connection
- `DirectoryRedirect` - Load balancer redirected to another Directory
- `NewBackupConnection` - Connection status notifications

#### Results that stop automatic retry

These results stop automatic retry. Some require corrective action, while others describe the current application or connection state:

- `InvalidCredential` - Username or password is incorrect
- `InsufficientPrivileges` - User lacks **Log on using the SDK** privilege
- `UnableToRetrievePrivileges` - The SDK could not load its privilege definition file, `Privileges.xml`
- `InsufficientSecurityLevel` - User security level is too low
- `CertificateRegistrationError` - SDK certificate is missing or invalid
- `LicenseError` - The license does not include the certificate, or the connection limit was exceeded
- `InvalidVersion` - The SDK version is incompatible with Security Center
- `UserAccountDisabledOrLocked` - User account is disabled or locked
- `PasswordExpired` or `ExternalPasswordExpired` - The user password requires a reset. See [Handling password change at logon](#handling-password-change-at-logon).
- `DisallowedBySchedule` - The user attempted to log on outside the allowed schedule
- `ExceededNumberOfWorkstations` - The user exceeded the workstation limit
- `SpecifyDomain` - Multiple Active Directory domains require an explicit domain
- `DirectoryCertificateNotTrusted` - Directory SSL certificate not accepted
- `InvalidSupervisor` - Supervisor credentials are invalid
- `InteractiveLogonRequired` - User must log on interactively
- `LogonAborted` - Logon was canceled
- `AlreadyConnected` - Application is already connected
- `BruteForceThrottling` - Account temporarily locked due to failed attempts

> [!NOTE]
> The `LicenseError` behavior varies by application type. Config Tool and Security Desk do not auto-reconnect on license errors, but other applications may retry since licenses can change dynamically.

When building applications, check the `ConnectionStateCode` from `LogOnAsync` to determine if the error requires user action:

```csharp
ConnectionStateCode result = await engine.LogOnAsync(server, username, password);

if (result == ConnectionStateCode.InvalidCredential ||
    result == ConnectionStateCode.InsufficientPrivileges ||
    result == ConnectionStateCode.UserAccountDisabledOrLocked)
{
    Console.WriteLine("Authentication failed. Check the credentials or contact the Security Center administrator.");
}
else if (result == ConnectionStateCode.Timeout ||
         result == ConnectionStateCode.ConnectionLost ||
         result == ConnectionStateCode.Failed)
{
    Console.WriteLine("Connection failed because of a temporary condition.");
}
else if (result != ConnectionStateCode.Success)
{
    Console.WriteLine($"Connection failed: {result}");
}
```

Handle known results with specific guidance. For unhandled results, report the result code without assuming that retrying helps.

### Understanding directory failover and load balancing

Security Center supports directory redundancy through failover directories and load balancing. The SDK handles these mechanisms automatically, requiring no manual intervention from client applications.

#### Directory load balancing

When multiple Directory servers are configured in a Security Center system, the Directory Manager distributes connection requests across all available directories in a round-robin fashion. When a client connects, the Directory Manager may redirect the connection to a different Directory server.

During connection, the SDK handles redirection automatically:

1. Client calls `LogOnAsync` with a Directory address
2. Directory Manager evaluates available directories and may redirect to another server
3. SDK receives `DirectoryRedirect` response and automatically connects to the redirected server
4. `LogonStatusChanged` event is raised with `DirectoryRedirect` status
5. SDK completes connection to the redirected Directory
6. `LoggedOn` event is raised with the actual server name

The redirection is transparent. Applications do not need to handle `DirectoryRedirect` differently from other connection progress events.

#### Directory failover

Security Center systems can include failover Directory servers configured in the Directory Manager role. When the connection to the primary Directory is lost, the SDK automatically attempts to connect to a failover directory.

#### Failover list availability

A successful connection provides the configured failover Directory list. The SDK saves this list and can reuse it during later application runs under the same Windows user account.

Plan for two connection scenarios.

##### First connection succeeds

- The SDK connects to the primary Directory.
- The Directory Manager sends the list of configured failover directories.
- The SDK stores the failover list in memory.
- If the connection is lost later, the SDK automatically tries failover directories from the stored list.

##### First connection fails (primary Directory unavailable)

- The SDK has no failover directory list in memory. If an earlier connection on this Windows user account cached a list on disk, the SDK tries those failover directories; otherwise, no automatic failover occurs.
- If all attempted Directory connections fail, `LogOnAsync` returns a connection failure, such as `Timeout` or `Failed`.
- The application must handle the initial connection failure.
- The SDK retries the same primary directory address up to `ConnectionRetry` times.

#### Where the failover list is stored

The failover directory list is stored in two locations:

- **In memory:** The SDK caches the list in the `Engine` instance for immediate use during automatic reconnection
- **On disk:** The list is persisted to a configuration file in the local user's application data folder

When an SDK application connects successfully to Security Center, the Directory Manager provides the failover directory list. The SDK stores this list in a configuration file for future use. On subsequent application launches, if the primary Directory is unavailable, the SDK can attempt connection to failover directories using the previously cached list.

The configuration persists:
- Between application restarts
- Per Windows user account
- In the local application data folder (typically `%LOCALAPPDATA%\Genetec Security Center 5.X\`)

Each Engine instance reads the cached failover list on startup. If the primary Directory is unavailable during initial connection, the SDK tries cached failover directories if available. After a successful connection to any Directory, the SDK updates the cached failover list with current configuration from the Directory Manager.

#### The failover process (after initial connection)

1. Connection to primary Directory is lost (`LoggedOff` event is raised with `AutoReconnect=true`)
2. SDK automatically attempts to connect to each configured failover directory from the stored list
3. `LogonStatusChanged` events are raised during failover attempts
4. When the connection to a failover directory succeeds, the `LoggedOn` event is raised
5. Application resumes normal operation on the failover Directory

#### Initial connection reliability

If no saved failover list is available, the SDK attempts the initial connection using the supplied Directory address.

##### Use the ConnectionRetry property

```csharp
engine.ConnectionRetry = -1; // Retry retryable connection failures indefinitely
```

##### Handle initial connection failure

```csharp
ConnectionStateCode result = await engine.LogOnAsync(server, username, password);

if (result != ConnectionStateCode.Success)
{
    // Logon failed after the configured connection attempts
    // Application must handle this (retry later, alert user, etc.)
    Console.WriteLine($"Cannot connect to Directory: {result}");
}
```

##### Check retryable results

After the configured connection attempts are exhausted, inspect the `ConnectionStateCode` to determine whether a later logon operation might be appropriate:

```csharp
ConnectionStateCode result = await engine.LogOnAsync(server, username, password);

if (result == ConnectionStateCode.Timeout || 
    result == ConnectionStateCode.Failed)
{
    // A later logon operation might succeed
    Console.WriteLine("Unable to reach server. Check network connectivity.");
}
else if (result == ConnectionStateCode.InvalidCredential)
{
    // Correct the credentials before trying again
    Console.WriteLine("Invalid username or password.");
}
```

See [Antipatterns to avoid](#antipatterns-to-avoid) for common mistakes when handling connection failures.

#### No manual failover required

Applications should not implement custom failover logic. After obtaining the failover Directory list, the SDK manages failover automatically. Handle the `LoggedOn` event to resume operations after automatic failover completes.

#### Detecting which Directory you are connected to

Use `ActualDirectoryEndPoint` to determine the current Directory server:

```csharp
engine.LoginManager.LoggedOn += (sender, e) => 
{
    Console.WriteLine($"Connected to Directory: {e.ServerName}");
    Console.WriteLine($"Actual endpoint: {engine.ActualDirectoryEndPoint}");
    Console.WriteLine($"Original endpoint: {engine.OriginalDirectoryEndpoint}");
};
```

When load balancing redirects the connection or failover switches to a backup directory, `ActualDirectoryEndPoint` differs from `OriginalDirectoryEndpoint`.

#### Connection state during failover

During failover, `IsConnected` returns `false` until connection to a failover directory succeeds. The `LogonStatusChanged` event reports progress during failover attempts.

#### Preventing load balancing and failover

In rare cases where an application must connect to a specific Directory server, disable redirection and failover before logging on:

```csharp
engine.PreventDirectoryRedirection = true;

ConnectionStateCode result = await engine.LogOnAsync(server, username, password);
```

This bypasses load balancing and prevents automatic failover. The SDK connects only to the specified Directory server. Use this setting only when specifically required, such as administrative tools that must interact with a particular Directory instance.

> [!NOTE]
> Load balancing and failover are Security Center infrastructure features. Directory failover servers are configured in Config Tool under the Directory Manager role settings. The SDK automatically uses the failover configuration without requiring any setup in client applications. Automatic failover requires an available failover Directory list, which can come from the current connection or an earlier application run.

## Antipatterns to avoid

These examples highlight common connection patterns that interfere with the SDK's built-in connection management.

### Avoid nested logon retry loops

`ConnectionRetry` controls the connection attempts made by each logon operation. Do not wrap `LogOnAsync` in another immediate retry loop, because every call starts its own configured attempt cycle.

#### Incorrect pattern - Wrapping LogOnAsync in a retry loop

```csharp
// DO NOT DO THIS
int maxAttempts = 10;
for (int attempt = 0; attempt < maxAttempts; attempt++)
{
    ConnectionStateCode result = await engine.LogOnAsync(server, username, password);
    
    if (result == ConnectionStateCode.Success)
        break;
        
    await Task.Delay(1000); // Wait before retrying
}
```

This creates a nested retry cycle. If `ConnectionRetry` is `10` and the outer loop starts up to 10 logon operations, the application can make up to 100 connection attempts per Directory endpoint when all failures are retryable. A successful connection or non-retryable result can end an operation earlier.

#### Correct pattern - Use the built-in ConnectionRetry property

```csharp
// Set the retry count once
engine.ConnectionRetry = 10;

// LogOnAsync handles all retries configured by ConnectionRetry
ConnectionStateCode result = await engine.LogOnAsync(server, username, password);
```

The SDK manages retry timing and connection state for the retry cycle. Custom retry logic duplicates the configured attempts and can produce more connection attempts than intended.

### Do not poll IsConnected in a loop

Use these examples to avoid blocking connection-state polling.

#### Incorrect pattern - Polling connection state after BeginLogOn

```csharp
// DO NOT DO THIS
engine.LoginManager.BeginLogOn(server, username, password);

while (!engine.IsConnected)
{
    Thread.Sleep(100);
}
```

This blocking pattern wastes CPU cycles and prevents the application from responding to user input. It also ignores connection failures, causing the loop to run indefinitely if logon fails.

#### Correct pattern - Use LogOnAsync with await

```csharp
ConnectionStateCode result = await engine.LogOnAsync(server, username, password);

if (result == ConnectionStateCode.Success)
{
    // Connection established
}
```

Or subscribe to events if using the synchronous `LogOn` method:

```csharp
engine.LoginManager.LoggedOn += (sender, e) => 
{
    // Connection established
};

engine.LoginManager.LogonFailed += (sender, e) => 
{
    // Connection failed
};

engine.LogOn(server, username, password);
```

### Do not reconnect during automatic reconnection

When `LoggedOffEventArgs.AutoReconnect` is `true`, the SDK has already started the reconnection process. Do not call `LogOnAsync` from the `LoggedOff` handler in this state.

#### Incorrect pattern - Manually calling LogOnAsync after connection loss

```csharp
// DO NOT DO THIS
engine.LoginManager.LoggedOff += async (sender, e) =>
{
    // Try to reconnect manually
    await engine.LogOnAsync(server, username, password);
};
```

The SDK automatically reconnects when `e.AutoReconnect` is true. Manual reconnection attempts interfere with the SDK's automatic connection management and may cause multiple simultaneous connection attempts.

#### Correct pattern - Let the SDK handle reconnection

```csharp
engine.LoginManager.LoggedOff += (sender, e) =>
{
    if (e.AutoReconnect)
    {
        Console.WriteLine("SDK is reconnecting automatically");
    }
};

engine.LoginManager.LoggedOn += (sender, e) =>
{
    Console.WriteLine("Reconnection successful");
    // Resume normal operations
};
```

The SDK reconnects automatically and raises `LoggedOn` when reconnection succeeds.

## Next steps

After connecting successfully:

- Access entities through the entity cache: [Entities](platform-sdk-entities)
- Subscribe to Security Center events: [Security Center events](platform-sdk-events)
- Execute queries: [Report Manager](platform-sdk-report-manager)
- Perform system actions: [Actions](platform-sdk-actions)
