# About SDK certificates

An **SDK certificate** is a file with the `.cert` extension issued by Genetec. It is required for any SDK-based integration to connect to a Security Center Directory. The certificate ensures that only authorized and properly licensed integrations can establish a connection.

SDK certificates are tied to a unique **part number**, which must also be included in the Security Center license. Without the correct license part number, the Directory will refuse the connection even if valid user credentials are supplied.

## Certificate Format

The SDK certificate is an XML file. Here is an example of its content:

```xml
<ClientCertificate>
    <CompanyName>Genetec</CompanyName>
    <ApplicationName>Demo Certificate for SDK Development only</ApplicationName>
    <ApplicationId>KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv</ApplicationId>
</ClientCertificate>
```

* **CompanyName**: Name of the company to which the certificate was issued
* **ApplicationName**: Name of the integration
* **ApplicationId**: Encrypted string uniquely identifying this integration. It is validated by Security Center against the system license

## Certificate Location and Naming

The SDK certificate file must be placed in a folder named `Certificates` located next to your application’s `.exe` file. The certificate file must have the same name as your `.exe` file, with `.cert` appended.

For example:

* Application file: `MyApp.exe`
* Certificate file: `Certificates/MyApp.exe.cert`

The SDK automatically looks for the certificate file in this location at runtime.

## Supplying the ApplicationId Programmatically

Instead of placing the certificate in the `Certificates` folder, you can set the `ClientCertificate` property of the `Engine` class programmatically using the ApplicationId from the certificate. Here is an example:

```csharp
using var engine = new Engine();

engine.ClientCertificate = "KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv";

ConnectionStateCode state = await engine.LogOnAsync(server, username, password);
```

The ApplicationId is **not sensitive**, because it is encrypted and can only be used when paired with the specific part number in the Security Center license. However, hardcoding it in your code is **not recommended** because it couples configuration data with your code and makes maintenance more difficult. Using the external `.cert` file instead keeps the ApplicationId separate and allows it to be updated without rebuilding the application.

## License Part Number and Concurrent Connections

The **part number** associated with your SDK certificate must be added to the Security Center license. This part number enables your specific integration to connect to the Directory.

The part number also defines the maximum number of **simultaneous concurrent connections** allowed for your integration. If your application attempts to open more connections than the license allows, the connection will be denied.

## Key Properties of SDK Certificates

* Certificates have **no expiration date**
* Certificates do **not need to be renewed**
* Certificates are **independent of Security Center version**
* Certificates are specific to the integration they were issued for and cannot be reused across different applications

## Development vs Production Certificates

Genetec provides a special **development SDK certificate** for development purposes.

* This development certificate can only be used on a development system
* It cannot be used on a demo or production system
* For production or demo environments, a proper certificate must be requested along with the corresponding license part number

## Common Errors

When the SDK client starts, it validates the certificate at runtime. If the certificate is missing, invalid, or not properly licensed, the SDK connection will fail. Below are common error messages and their meanings:

* **CertificateRegistrationError: The client certificate could not be located on disk**
  The `.cert` file is missing or not placed in the `Certificates` folder with the correct name.

* **CertificateRegistrationError: The client certificate located on disk is invalid**
  The `.cert` file is present but corrupted or not in the expected XML format.

* **CertificateRegistrationError: The client certificate's application id is invalid or corrupted**
  The ApplicationId value in the `.cert` file is malformed or has been tampered with.

* **CertificateRegistrationError: The specified client certificate is not part of your Security Center license**
  The system license does not include the part number associated with the ApplicationId in the certificate.

* **CertificateRegistrationError: The specified client certificate registration exceeded the limit allowed by your Security Center license**
  The number of simultaneous SDK connections exceeds the limit configured in the license.

You can capture the connection failure reason programmatically when subscribing to the `LogonFailed` event:

```csharp
engine.LoginManager.LogonFailed += (sender, e) =>
    Console.WriteLine($"Logon Failed | Error Message: {e.FormattedErrorMessage} | Error Code: {e.FailureCode}");
```

## Monitoring SDK Certificate Usage

You can monitor the number of SDK connections allowed by the license and the current active SDK connections using Security Center’s client applications.

### Viewing Licensed Connections

In **Security Desk** or **Config Tool**:

* Navigate to **About > Certificates**
* You will see a list of integrations
* Look for your integration name and check the maximum number of allowed connections

Licensed connections are typically shown as *Unlimited* or a specific number, depending on the license configuration.

### Viewing Active Connections

In **Security Desk**:

* Open the **System Status** task
* Set the **Monitor** to **Applications**
* SDK connections appear in the list of applications as **SDK**
* The list shows the username, source, and version of each active SDK connection

This allows you to verify which SDK integrations are currently connected and consuming one of the licensed connections.

## Using SDK certificates with workspace integrations

### Workspace SDK Components

Workspace SDK integrations may include multiple components. Some of these components require a certificate, while others do not.

Each component that requires a certificate must have its own `.cert` file. The filename must match the **fully qualified class name** of the component, with a `.cert` extension.  
All certificate files must be placed in a `Certificates` folder alongside the Workspace integration binaries.

It is common to reuse the same certificate content across components. The filenames must be distinct, but the ApplicationId inside each file may be identical.

Even though these components do not initiate traditional SDK connections, each activated certificate still counts as **one connection** under the Security Center license.  
The connection is released when the component is closed or no longer in use.

#### Example

```csharp
namespace Genetec.Dap.CodeSamples
{
    public class CameraTilePropertiesBuilder : TilePropertiesBuilder
    {
    }
}
```

Certificate file:

```
Genetec.Dap.CodeSamples.CameraTilePropertiesBuilder.cert
```

Must be located at:

```
/Certificates/Genetec.Dap.CodeSamples.CameraTilePropertiesBuilder.cert
```

> **Note:** In Workspace integrations, you cannot set the certificate using `Engine.ClientCertificate`.
> Each required component must have its `.cert` file named and placed correctly.

### Visibility of certificate usage

SDK certificate usage behaves differently depending on the integration type.

- **Workspace SDK Integrations**  
  When a certificate-bound Workspace component is activated, it consumes a connection.  
  However, this is **not shown** in the **System Status > Applications** task.  
  Only the hosting client application (such as Security Desk or Config Tool) appears in the list.  
  There is no UI that displays which specific Workspace components are actively consuming SDK certificate connections.  
  Workspace usage is tracked **per component**, not per `.exe`. A single user session may activate multiple components, each consuming a separate connection.

### Certificate Requirements by Component Type

| Component Type                                                                 | Requires Certificate |
|--------------------------------------------------------------------------------|----------------------|
| `Genetec.Sdk.Workspace.Components.Component` (and all subclasses)             | Yes                  |
| `Genetec.Sdk.Workspace.Pages.TilePage`                                        | Yes                  |
| `Genetec.Sdk.Workspace.Tasks.CreatePageTask<T>` → certificate applies to `<T>`| Yes                  |
| `Genetec.Sdk.Workspace.Pages.Page` (excluding `ConfigPage`, `ReportPage`)     | Yes                  |
| `Genetec.Sdk.Workspace.Extensions.EventExtender`                              | No                   |
| `Genetec.Sdk.Workspace.Actions.ContextualAction`                              | No                   |
| `Genetec.Sdk.Workspace.Actions.ContextualActionGroup`                         | No                   |
| `Genetec.Sdk.Workspace.Pages.OptionPage`                                      | No                   |
| `Genetec.Sdk.Workspace.Tasks.Task` (excluding `CreatePageTask<T>`)            | No                   |
| `Genetec.Sdk.Workspace.Services.IService`                                     | No                   |
| `Genetec.Sdk.Workspace.Monitors.Notifications.Notification`                   | No                   |

## Obtaining a certificate

To obtain an SDK certificate, you must be enrolled in the **Genetec Development Acceleration Program (DAP)**.
As part of the DAP process, you will specify your company and integration details. Genetec will issue a `.cert` file and indicate which part number must be included in the customer's Security Center license.

More information on the DAP can be found here:
[https://www.genetec.com/partners/sdk-dap](https://www.genetec.com/partners/sdk-dap)

## Related Guides

- **[SDK Entity Guide](SDK-Entity-Guide)** - Working with Security Center entities
- **[Logging with the Genetec SDK](Logging-with-the-Genetec-SDK)** - Diagnosing connection issues
- **[Plugin SDK Certificates](Plugin-SDK-Certificates)** - Certificate requirements for plugin roles