# Building modern .NET plugins

Build a server-side role plugin for the Security Center version where it will run. Use the [Security Center 5.14 and later](#security-center-514-and-later) instructions for new integrations on those versions. Use the [Security Center 5.13](#security-center-513) instructions when your integration must also support 5.13.

## Server-side role plugin compatibility

This table applies to server-side role plugins. Workspace modules loaded by Security Desk or Config Tool must target .NET Framework.

| Security Center | Supported server-side plugin frameworks |
|-----------------|-----------------------------------------|
| 5.12 and earlier | .NET Framework |
| 5.13 | .NET Framework, .NET 8 |
| 5.14.0 | .NET Framework, .NET 8 |
| 5.14.1 and later | .NET Framework, .NET 8, .NET 10 |

> [!NOTE]
> Security Center 5.12.2 introduced .NET 8 support for Platform SDK applications, but .NET support for role plugins was added in Security Center 5.13.

## Development environment

Prepare the tools for your project targets:

- Use Visual Studio 2022 version 17.8 or later for projects targeting .NET 8. For projects targeting .NET 10, use Visual Studio 2026 or later.
- Check `<TargetFramework>` or `<TargetFrameworks>` in your ServerModule's project file. For `net8.0-windows`, install the .NET 8 SDK or a later SDK that supports that target. For `net10.0-windows`, install the .NET 10 SDK or a later SDK that supports that target. Run `dotnet --list-sdks` to see which SDKs are installed.
- For projects targeting .NET Framework, install the targeting pack that matches each project's target.
- Install the Security Center SDK. Use `GSC_SDK_CORE` for modern .NET SDK references and `GSC_SDK` for .NET Framework SDK references.

## Runtime requirements

Target a framework supported by the Security Center version where your ServerModule will run. The Security Center installer includes the required .NET runtime.

Workspace modules loaded by Config Tool or Security Desk must target .NET Framework.

## Plugin components

The ServerModule contains the plugin's business logic. A ClientModule adds custom configuration pages, tasks, or tiles to Config Tool or Security Desk. Create a ClientModule only when your integration provides this user interface.

Config Tool retrieves the available plugin list from the server selected in the role creation wizard. Register the server components on that server. Register the ClientModule on each workstation that needs its user interface.

## Security Center 5.14 and later

Use a modern .NET ServerModule for the role and a separate .NET Framework ClientModule when you provide custom user interface components.

### Project setup

Use these projects for the server logic and optional user interface:

| Project | Target | Purpose |
|---------|--------|---------|
| ServerModule | Modern .NET | Plugin logic executed in `GenetecPlugin.exe` |
| ClientModule, optional | .NET Framework | User interface loaded by Config Tool or Security Desk |

To configure the projects:

1. Create a ServerModule class library with a Windows-specific target from the compatibility table, such as `net8.0-windows`.
2. Add your `Plugin` implementation and its `PluginDescriptor` to the ServerModule.
3. Add SDK references from `$(GSC_SDK_CORE)`, using `<Private>False</Private>` for Genetec assemblies. See [SDK references by project type](#sdk-references-by-project-type) for the project XML.
4. If your integration provides custom user interface components, create a separate ClientModule project targeting .NET Framework. Reference the Workspace SDK from `$(GSC_SDK)`.

### Registration and deployment

Deploy the ServerModule and its non-SDK dependencies on the server hosting the role. Register its assembly path as `ServerModule`, with `NetCore=True` and `Enabled=True`.

Deploy the ClientModule and its non-SDK dependencies on the workstations that need the user interface. Register its assembly path as `ClientModule` on those workstations.

For complete registration files, certificate placement, and the custom-privilege deployment exception, see [Deploying plugins on Security Center 5.14 and later](plugin-sdk-deployment#security-center-514-and-later).

## Security Center 5.13

Modern .NET plugins also require a .NET Framework Client assembly for discovery. Deploy and register it on the server alongside the ServerModule. Config Tool requests the plugin list from that server.

The Client assembly and ClientModule serve different purposes:

| Component | Deployment location | Purpose |
|-----------|---------------------|---------|
| Client | Server hosting the role | Describes the plugin for discovery and role creation |
| ClientModule, optional | Workstations using the custom user interface | Adds Workspace SDK components to Config Tool or Security Desk |

### Choosing a project structure

Choose one of the three structures below. If your plugin has no ClientModule, omit the separate ClientModule project in options 2 and 3. Option 1 still uses one project.

The registration examples include server and user interface components for a machine that uses both. For separate server and workstation deployments, put `ServerModule`, `Client`, and `NetCore` in the server registration and `ClientModule` in the workstation registration. Include `Enabled=True` in each registration.

### Option 1: One project (multi-target)

A single project contains both the Workspace SDK `Module` class and the Plugin SDK `Plugin` class. Multi-targeting produces two outputs from the same codebase:
```xml
<TargetFrameworks>net481;net8.0-windows</TargetFrameworks>
```

Outputs:

- `net481\MyPlugin.dll`: register as `Client` and `ClientModule`.
- `net8.0-windows\MyPlugin.dll`: register as `ServerModule`.

Registration:
```xml
<PluginInstallation>
  <Version>2</Version>
  <Configuration>
    <Item Key="Client" Value="C:\Plugins\MyPlugin\net481\MyPlugin.dll" />
    <Item Key="ClientModule" Value="C:\Plugins\MyPlugin\net481\MyPlugin.dll" />
    <Item Key="ServerModule" Value="C:\Plugins\MyPlugin\net8.0-windows\MyPlugin.dll" />
    <Item Key="NetCore" Value="True" />
    <Item Key="Enabled" Value="True" />
  </Configuration>
</PluginInstallation>
```

`Client` and `ClientModule` point to the same DLL.

When to use:

- You want the fewest projects
- Plugin and Module code is mostly framework-agnostic
- You are comfortable using `#if` directives for framework-specific code

Use conditional compilation to exclude framework-specific code from the other target.

### Option 2: Two projects (ServerModule multi-targets)

The ClientModule is in a separate project. The ServerModule multi-targets, and its `net481` output is the Client assembly.

Projects:

- `ClientModule`: Targets `net481` and contains the Workspace SDK `Module` class.
- `ServerModule`: Targets both frameworks and contains the `Plugin` class.
```text
MyPlugin/
├── MyPlugin.ClientModule/           # .NET Framework 4.8.1
│   ├── MyPlugin.ClientModule.csproj
│   └── MyPluginModule.cs            # Module class
└── MyPlugin.ServerModule/           # Multi-target
    ├── MyPlugin.ServerModule.csproj
    └── MyPlugin.cs                  # Plugin class
```

Outputs:

- `ClientModule\net481\MyPlugin.ClientModule.dll`: register as `ClientModule`.
- `ServerModule\net481\MyPlugin.ServerModule.dll`: register as `Client`.
- `ServerModule\net8.0-windows\MyPlugin.ServerModule.dll`: register as `ServerModule`.

Registration:
```xml
<PluginInstallation>
  <Version>2</Version>
  <Configuration>
    <Item Key="Client" Value="C:\Plugins\MyPlugin\ServerModule\net481\MyPlugin.ServerModule.dll" />
    <Item Key="ClientModule" Value="C:\Plugins\MyPlugin\ClientModule\net481\MyPlugin.ClientModule.dll" />
    <Item Key="ServerModule" Value="C:\Plugins\MyPlugin\ServerModule\net8.0-windows\MyPlugin.ServerModule.dll" />
    <Item Key="NetCore" Value="True" />
    <Item Key="Enabled" Value="True" />
  </Configuration>
</PluginInstallation>
```

When to use:

- ClientModule is complex enough to warrant a separate project
- Plugin code can compile for both frameworks

Limitation: Plugin code must compile for both frameworks.

### Option 3: Three projects (no multi-target)

Each component is a separate project. The Client is a stub with empty implementations, and the ServerModule targets modern .NET.

Projects:

- `ClientModule`: Targets `net481` and contains the Workspace SDK `Module` class.
- `Client`: Targets `net481` and contains the stub `Plugin` class.
- `ServerModule`: Targets `net8.0-windows` and contains the plugin logic.
```text
MyPlugin/
├── MyPlugin.ClientModule/           # .NET Framework 4.8.1
│   ├── MyPlugin.ClientModule.csproj
│   └── MyPluginModule.cs            # Module class
├── MyPlugin.Client/                 # .NET Framework 4.8.1
│   ├── MyPlugin.Client.csproj
│   └── ClientStub.cs                # Stub Plugin class
└── MyPlugin.ServerModule/           # .NET only
    ├── MyPlugin.ServerModule.csproj
    └── MyPlugin.cs                  # Full Plugin implementation
```

Registration:
```xml
<PluginInstallation>
  <Version>2</Version>
  <Configuration>
    <Item Key="Client" Value="C:\Plugins\MyPlugin\MyPlugin.Client.dll" />
    <Item Key="ClientModule" Value="C:\Plugins\MyPlugin\MyPlugin.ClientModule.dll" />
    <Item Key="ServerModule" Value="C:\Plugins\MyPlugin\MyPlugin.ServerModule.dll" />
    <Item Key="NetCore" Value="True" />
    <Item Key="Enabled" Value="True" />
  </Configuration>
</PluginInstallation>
```

When to use:

- Plugin needs .NET-only APIs without conditional compilation
- You want to avoid `#if` directives
- ServerModule has significant .NET-specific logic

Client and ServerModule must share the `PluginDescriptor` through linked files or a shared project.

### Comparing project structures

| Option | Structure | Requirement |
|--------|-----------|-------------|
| One project | Multi-target project containing Plugin and Module classes | Shared code must compile for both targets |
| Two projects | ClientModule and multi-target ServerModule | Plugin code must compile for both targets |
| Three projects | ClientModule, Client, and ServerModule | Client and ServerModule share the descriptor |

For multi-targeted projects, use `#if NET` and `#if NETFRAMEWORK` to separate framework-specific code. Shared code and package references must compile for each target.

### The ClientStub pattern

The Client assembly contains a class derived from `Plugin`, with a `[PluginProperty]` attribute that identifies its descriptor. The server reads this assembly to provide the plugin list requested by Config Tool:
```csharp
[PluginProperty(typeof(SamplePluginDescriptor))]
public class ClientStub : Plugin
{
    protected override void Dispose(bool disposing)
    {
        // Client stub - no implementation needed
    }

    protected override void OnQueryReceived(ReportQueryReceivedEventArgs args)
    {
        // Client stub - no implementation needed
    }
}
```

The `Plugin` base class has abstract methods that must be implemented. The stub provides empty implementations because the ServerModule executes the plugin logic.

If your plugin supports database storage, the stub must also implement `IPluginDatabaseSupport`:
```csharp
[PluginProperty(typeof(SamplePluginDescriptor))]
public class ClientStub : Plugin, IPluginDatabaseSupport
{
    public DatabaseManager DatabaseManager => new ClientStubDatabaseManager();

    protected override void Dispose(bool disposing) { }
    protected override void OnQueryReceived(ReportQueryReceivedEventArgs args) { }
}
```

The `IPluginDatabaseSupport` interface requires a `DatabaseManager` property. For the Client stub, provide a minimal `DatabaseManager` implementation:
```csharp
public class ClientStubDatabaseManager : DatabaseManager
{
    public override string GetSpecificCreationScript(string databaseName) => string.Empty;
    public override void SetDatabaseInformation(DatabaseConfiguration databaseConfiguration) { }
    public override void DatabaseCleanup(string name, int retentionPeriod) { }
    public override void OnDatabaseStateChanged(DatabaseNotification notification) { }
}
```

The server detects database support from the Client class and includes that capability in the information returned to Config Tool. Config Tool uses it to display database configuration options. Implement database operations in the ServerModule.

The stub:

- Inherits from `Plugin`
- Has the `[PluginProperty(typeof(YourPluginDescriptor))]` attribute
- Implements abstract methods from `Plugin` with empty bodies
- Implements `IPluginDatabaseSupport` if the server plugin uses database storage
- Contains no business logic

### Sharing the PluginDescriptor

Use the same `PluginDescriptor` source in Client and ServerModule so the plugin identity and capabilities match. Include the descriptor file through a linked file or a shared project.

To link an existing descriptor file in Visual Studio:

1. In the Client project, select **Add** > **Existing Item**.
2. Select the descriptor file from the ServerModule project.
3. Open the menu beside **Add** and select **Add as Link**.

Alternatively, add the descriptor to a Shared Project and reference it from both projects. A shared project compiles its source into each referencing project rather than producing a separate assembly.

### Client assembly references

Reference the .NET Framework SDK assemblies in the Client project:
```xml
<ItemGroup>
  <Reference Include="Genetec.Sdk">
    <HintPath>$(GSC_SDK)\Genetec.Sdk.dll</HintPath>
    <Private>False</Private>
  </Reference>
  <Reference Include="Genetec.Sdk.Plugin">
    <HintPath>$(GSC_SDK)\Genetec.Sdk.Plugin.dll</HintPath>
    <Private>False</Private>
  </Reference>
</ItemGroup>
```

For deployment steps and registration locations, see [Deploying plugins on Security Center 5.13](plugin-sdk-deployment#security-center-513).

## SDK references by project type

Use `GSC_SDK_CORE` for modern .NET targets and `GSC_SDK` for .NET Framework targets, including the ClientModule and the 5.13 Client assembly. In multi-targeted projects, condition the references on the target framework. Keep `<Private>False</Private>` for Genetec SDK assemblies; Security Center supplies them at runtime.

ServerModule (.NET):
```xml
<ItemGroup>
  <Reference Include="Genetec.Sdk.Plugin">
    <HintPath>$(GSC_SDK_CORE)\Genetec.Sdk.Plugin.dll</HintPath>
    <Private>False</Private>
  </Reference>
  <!-- Add other SDK references as needed for your plugin features -->
</ItemGroup>
```

ClientModule (Workspace SDK):
```xml
<ItemGroup>
  <Reference Include="Genetec.Sdk">
    <HintPath>$(GSC_SDK)\Genetec.Sdk.dll</HintPath>
    <Private>False</Private>
  </Reference>
  <Reference Include="Genetec.Sdk.Plugin">
    <HintPath>$(GSC_SDK)\Genetec.Sdk.Plugin.dll</HintPath>
    <Private>False</Private>
  </Reference>
  <Reference Include="Genetec.Sdk.Workspace">
    <HintPath>$(GSC_SDK)\Genetec.Sdk.Workspace.dll</HintPath>
    <Private>False</Private>
  </Reference>
  <Reference Include="Genetec.Sdk.Controls">
    <HintPath>$(GSC_SDK)\Genetec.Sdk.Controls.dll</HintPath>
    <Private>False</Private>
  </Reference>
</ItemGroup>
```

## Migrating from .NET Framework to .NET

Choose the migration procedure for the Security Center versions your plugin supports. Keep Workspace SDK code in a .NET Framework project.

### Migrating for Security Center 5.14 and later

To migrate the role logic while retaining any client user interface:

1. Create or retarget the ServerModule project to a supported modern .NET Windows target.
2. Move server-side plugin logic and its descriptor into that project.
3. Update its SDK references to use `$(GSC_SDK_CORE)` and resolve build errors and dependency conflicts.
4. Keep custom user interface code in a ClientModule project targeting .NET Framework.
5. Update the server registration to point `ServerModule` to the modern .NET output and set `NetCore=True`.
6. Deploy the server and workstation components using the 5.14+ deployment instructions, then verify discovery, role creation, and startup.

When moving an existing 5.13 integration to deployments that require 5.14 or later, remove the `Client` discovery key from the registration. Remove a dedicated Client stub project and its deployed assembly if they serve only discovery. Keep any assembly also registered as `ClientModule` or required by another component. Retain the 5.13 project and packaging requirements while you still support that version.

### Migrating for Security Center 5.13

This procedure uses separate Client and ServerModule projects, as described in option 3.

1. Create a modern .NET ServerModule project and move the plugin logic and descriptor into it.
2. Reference the SDK assemblies from `$(GSC_SDK_CORE)`.
3. Create a .NET Framework Client project with a stub derived from `Plugin` and decorated with `[PluginProperty]`.
4. Share the descriptor source between Client and ServerModule using a linked file or shared project.
5. If the plugin supports database storage, implement `IPluginDatabaseSupport` in the stub as shown above.
6. Keep the ClientModule targeting .NET Framework if the plugin provides custom user interface components.
7. Deploy Client and ServerModule on the server. Register their paths as `Client` and `ServerModule`, and set `NetCore=True`.
8. Deploy and register ClientModule on the workstations that need its user interface.
9. Verify discovery, role creation, and startup.

## Supporting multiple Security Center versions

Build against the SDK for the earliest Security Center version your plugin supports. Test the plugin with each Security Center version you support. Include the Client discovery assembly in packages for Security Center 5.13.

For Security Center versions before 5.13, use a .NET Framework plugin build. You can maintain separate .NET Framework and modern .NET outputs, or retain a .NET Framework build across your supported versions.

## See also

- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture and components.
- [Plugin SDK lifecycle](plugin-sdk-lifecycle): Plugin initialization, startup, and disposal.
