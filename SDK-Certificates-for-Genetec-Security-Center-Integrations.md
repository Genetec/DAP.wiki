## Overview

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

## Best Practices

* Place the certificate in the correct `Certificates` folder and follow the exact naming convention
* Do not modify the `.cert` file. Any changes invalidate the certificate
* Avoid hardcoding the ApplicationId in your application code. Use the `.cert` file instead for better maintainability
* Make sure the correct part number is included in the Security Center license before deploying the integration
* Monitor the number of concurrent connections to stay within the licensed limit

## FAQ

**Q: Do SDK certificates expire?**
No. SDK certificates have no expiration date and do not need to be renewed.

**Q: Are SDK certificates tied to a specific Security Center version?**
No. SDK certificates are version-independent and can be used with any supported version of Security Center.

**Q: Can I reuse the same SDK certificate for different applications?**
No. Each certificate is issued for a specific integration and cannot be reused for a different application.

**Q: Is it okay to hardcode the ApplicationId into my application?**
This is not recommended. While the ApplicationId is not sensitive, hardcoding it makes the application harder to maintain if the certificate changes. Use the `.cert` file instead.

**Q: How can I tell how many SDK connections my license allows?**
Go to **About > Certificates** in Security Desk or Config Tool. Look for the SDK-related part number and check the allowed connections.

**Q: How can I see which SDK clients are connected?**
Go to **System Status > Applications** in Security Desk. SDK connections appear in the list as **SDK**.

**Q: What happens if I run multiple instances of my SDK client on the same machine?**
Each running instance of your SDK client consumes one connection from the concurrent connection pool defined by your license part number. If you exceed the number of licensed connections, additional instances will fail to connect and you may see the error:
*CertificateRegistrationError: The specified client certificate registration exceeded the limit allowed by your Security Center license.*

**Q: How do I know what part number corresponds to my certificate?**
The part number associated with your certificate is communicated to you by Genetec when the certificate is issued. This part number must be added to the Security Center license by the administrator. You can verify it in Security Desk or Config Tool under **About > Certificates**, where it will show the SDK-related part number and the number of allowed connections.

**Q: How can I programmatically check how many connections I am using and what the limit is?**
The SDK does not expose APIs to directly query license limits or usage. To monitor active connections, use Security Desk’s **System Status > Applications** task. Licensed connection limits can also be viewed in **About > Certificates**. For automated monitoring, you can develop a Security Center plugin to query this information through the Directory API.

**Q: Can I have more than one certificate in the Certificates folder for different applications?**
Yes. The `Certificates` folder may contain multiple `.cert` files as long as each one matches the name of its corresponding `.exe` file. For example:

* `MyApp.exe` with `Certificates/MyApp.exe.cert`
* `OtherApp.exe` with `Certificates/OtherApp.exe.cert`
  Each application loads the certificate with its own name and uses it to establish its connections.

## Troubleshooting Checklist

* Ensure the `.cert` file is placed in a `Certificates` folder next to your `.exe`
* Verify the `.cert` file has the same name as your `.exe` with `.cert` appended
* Confirm the `.cert` file content is valid XML and has not been modified
* Make sure the correct part number for your ApplicationId is present in the Security Center license
* Check that the number of concurrent SDK connections does not exceed the licensed limit
* Use the System Status and About screens in Security Desk to diagnose active connections and license information
* Review any `CertificateRegistrationError` messages and refer to the Common Errors section above
* Subscribe to the `LogonFailed` event in your code to capture error messages and codes for troubleshooting

---

## Using SDK Certificates with Plugins and Workspace Integrations

### Plugin Roles

SDK certificates are required for **all plugin roles**.  
The certificate file must be named after the **fully qualified class name** of the plugin, followed by `.cert`.  
It must be placed in a folder named `Certificates` alongside the plugin DLL.

#### Example

Given the plugin class:

```csharp
namespace Genetec.Dap.CodeSamples
{
    [PluginProperty(typeof(MyPluginDescriptor))]
    public class MyPlugin : Plugin
    {
    }
}
```

The required certificate file must be named:

```
Genetec.Dap.CodeSamples.MyPlugin.cert
```

And located at:

```
/Certificates/Genetec.Dap.CodeSamples.MyPlugin.cert
```

This naming is required for the Plugin SDK to locate and validate the certificate.

> **Note:** In plugin roles, the SDK handles certificate loading automatically.  
> You cannot override the certificate path or set the ApplicationId programmatically.  
> The certificate filename must follow the naming convention and be placed in the `Certificates` folder.



---

### Workspace SDK Integrations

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

> **Note:** In Workspace integrations, certificate loading is fully managed by the SDK.  
> There is no way to override the certificate using `Engine.ClientCertificate`.  
> Each required component must have its `.cert` file named and placed correctly.

---

### Visibility of Certificate Usage

SDK certificate usage behaves differently depending on the integration type.

- **Workspace SDK Integrations**  
  When a certificate-bound Workspace component is activated, it consumes a connection.  
  However, this is **not shown** in the **System Status > Applications** task.  
  Only the hosting client application (such as Security Desk or Config Tool) appears in the list.  
  There is no UI that displays which specific Workspace components are actively consuming SDK certificate connections.  
  Workspace usage is tracked **per component**, not per `.exe`. A single user session may activate multiple components, each consuming a separate connection.

- **Plugin Roles**  
  Plugin roles also consume one connection per instance, but these are **not listed** under the **Applications** section.  
  Instead, you can view plugin roles under **System Status > Roles** in Config Tool.  
  Each plugin role that is online and initialized represents an active SDK certificate connection.  
  Even if multiple plugin roles use the same ApplicationId, each role instance still counts as one connection from the license.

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

---

## FAQ

**Q: Does a Workspace component or plugin consume a connection even if it is not in use?**  
No. A connection is only counted when the component or plugin is activated. For Workspace components, this occurs when the user opens the task, page, or control. For plugin roles, this happens at activation time. Once deactivated, the connection is released.

**Q: Can multiple plugins or Workspace components use the same certificate?**  
Yes. You may reuse the same certificate content across multiple components or plugins by copying the file and renaming it. However, each class that requires a certificate must have a separate `.cert` file named after its fully qualified class name.

**Q: Can a plugin and a Workspace component share the same ApplicationId?**  
Yes. The ApplicationId can be reused across multiple `.cert` files. However, each active plugin or Workspace component will still count as a separate connection against the Security Center license, even if the ApplicationId is the same.

## Obtaining a Certificate

To obtain an SDK certificate, you must be enrolled in the **Genetec Development Acceleration Program (DAP)**.
As part of the DAP process, you will specify your company and integration details. Genetec will issue a `.cert` file and indicate which part number must be included in the customer’s Security Center license.

More information on the DAP can be found here:
[https://www.genetec.com/partners/sdk-dap](https://www.genetec.com/partners/sdk-dap)