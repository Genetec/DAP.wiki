# About Workspace SDK certificates

Workspace SDK integrations may include multiple components. Some of these components require a certificate, while others do not.

Determine whether a Workspace extension type consumes certificate instances and how to package the required `.cert` files for deployment.

Each component that requires a certificate must have its own `.cert` file. The filename must match the **fully qualified class name** of the component, with a `.cert` extension.
All certificate files must be placed in a `Certificates` folder alongside the Workspace integration binaries.

It is common to reuse the same certificate content across components. The filenames must be distinct, but the ApplicationId inside each file may be identical.

## How workspace components consume certificate instances

A Workspace extension that requires a certificate consumes instances from the certificate's licensed connection count. The Security Center license defines a **maximum number of concurrent instances** allowed for each certificate. This limit applies across all users and all client applications system-wide. Every component and page that uses the same ApplicationId draws from the same count.

Components and pages consume instances differently.

### Components

A component consumes one instance each time your module registers it with `Workspace.Components`. The instance is consumed when the module registers the component after the client application is logged on. A component that the module registers before logon consumes its instance at logon. The instance is released when the client application logs off. Unregistering the component does not release it.

Opening or closing tiles, widgets, or views does not change the count. Each Security Desk or Config Tool session that loads your module consumes one instance for each certificate-requiring component the module registers in that application. A component that cannot obtain an instance because the licensed count is reached is excluded without a message, as described in [Missing or invalid certificates](#missing-or-invalid-certificates).

### Pages

A custom page consumes one instance when it is the first page of its type in a monitor. Opening another page of the same type in that monitor does not consume another instance, and opening the page in a second monitor consumes one more. The instance is released when the last page of that type in the monitor closes. A page that cannot obtain an instance does not open, and the user sees a warning dialog.

### Instance counting example

A certificate allows 10 concurrent instances. Your module registers a `TileViewBuilder` and a `ContentBuilder` with that certificate, and it provides one custom page:

- User A starts Security Desk: 2 instances consumed; 8 remaining.
- User B starts Security Desk: 4 instances consumed; 6 remaining.
- User A opens 20 tiles that display your tile view: no change.
- User B opens your custom page: 5 instances consumed; 5 remaining.
- User B closes the page: 4 instances consumed; 6 remaining.
- User A logs off: 2 instances consumed; 8 remaining.

> [!IMPORTANT]
> Unlike a Platform SDK application, where one `Engine.LogOn()` call consumes one connection, a single Security Desk or Config Tool session can consume several instances: one for each certificate-requiring component your module registers, plus one for each page type it has open in a monitor. Register only the components that each application needs. For example, check `Workspace.ApplicationType` and register a `TileViewBuilder` only in Security Desk.

## Certificate file naming

The certificate file must be named after the **fully qualified class name** of the component, followed by `.cert`:

```text
{Namespace}.{ClassName}.cert
```

### Example

Given the component class:

```csharp
namespace Genetec.Dap.CodeSamples
{
    public class CameraTilePropertiesBuilder : TilePropertiesBuilder
    {
    }
}
```

The certificate file must be named:

```text
Genetec.Dap.CodeSamples.CameraTilePropertiesBuilder.cert
```

## Certificate location

Certificate files must be placed in a `Certificates` folder alongside the Workspace integration DLL:

```text
YourWorkspaceModule.dll
└── Certificates/
    ├── Genetec.Dap.CodeSamples.CameraTilePropertiesBuilder.cert
    ├── Genetec.Dap.CodeSamples.CustomDashboardWidget.cert
    └── Genetec.Dap.CodeSamples.CustomPage.cert
```

> [!NOTE]
> In Workspace integrations, you cannot set the certificate using `Engine.ClientCertificate`.
> Each required component must have its `.cert` file named and placed correctly.
> See [Development vs production certificates](platform-sdk-certificates#development-vs-production-certificates) for the development certificate ApplicationId.

## Missing or invalid certificates

When a workspace component has a missing or invalid certificate, the behavior differs from Platform SDK and Plugin SDK:

- **Component is silently excluded** - The workspace does not crash or throw an exception. Components with certificate issues, or that cannot obtain an instance because the licensed count is reached, are not loaded.
- **Custom pages** - When a user attempts to open a custom page with a missing or invalid certificate, a warning dialog appears indicating the page cannot be loaded.
- **Other components** - Tile builders, dashboard widgets, and other components with certificate issues do not appear in the workspace at all. There is no visible indication to end users.
- **No component-specific log entry** - A component excluded for a certificate problem produces no diagnostic entry of its own. During development, check the certificate filename, its location, and the licensed ApplicationId directly.
- **Graceful degradation** - The rest of the workspace continues to function normally. Only the affected components are unavailable.

This behavior allows partial functionality when some components have valid certificates and others do not.

## Visibility of certificate usage

Workspace SDK certificate usage is **not visible** in the Security Center user interface.

- The **System Status > Applications** task only shows the hosting client application, either Security Desk or Config Tool, not individual Workspace components.
- There is no built-in UI to display which Workspace components are currently consuming certificate instances or how many instances remain available.
- To estimate certificate usage, count the Security Desk and Config Tool sessions that load your module, multiply by the certificate-requiring components that the module registers in each application, and add the custom pages that are open.

## Certificate requirements by component type

Most Workspace SDK component types require certificates. Only specific types are exempt.

Types that require a certificate:

| Type | Notes |
|------|-------|
| `Page` | Excluding `ConfigPage` and `ReportPage` |
| `TilePage` | Subclass of `Page` |
| `TileWidgetBuilder` | No additional notes |
| `TileViewBuilder` | No additional notes |
| `TilePropertiesBuilder` | No additional notes |
| `DashboardWidgetBuilder` | No additional notes |
| `TimelineProviderBuilder` | No additional notes |
| `ContentBuilder` | No additional notes |
| `LogonProvider` | Checked after the client logs on |
| `BadgePrinter` | No additional notes |
| `CardholderFieldsExtractor` | No additional notes |
| `CredentialEncoder` | No additional notes |
| `CredentialReader` | No additional notes |
| `CardholderCredentialReader` | No additional notes |
| `ImageExtractor` | No additional notes |
| `IncidentBuilder` | No additional notes |
| `PinnableContentBuilder` | No additional notes |

Types that do not require a certificate:

- `ConfigPage`
- `ContextualAction`
- `ContextualActionGroup`
- `CustomActionBuilder`
- `EventExtender`
- `IService`
- `MapImporter`
- `MapLayerBuilder`
- `MapObjectProvider`
- `MapObjectViewBuilder`
- `MapPanelBuilder`
- `MapSearcher`
- `Notification`
- `OptionPage`
- `OptionsExtension`
- `ReportPage`
- `Task`
- `TaskGroup`

A `CreatePageTask<T>` is a `Task` that opens a page of type `T`. The page requires a certificate unless it is a `ConfigPage` or a `ReportPage`.

## See also

- [About SDK certificates](platform-sdk-certificates): SDK certificate fundamentals shared across all SDK families.
- [About plugin certificates](plugin-sdk-certificates): SDK certificate file naming and discovery for plugins.
