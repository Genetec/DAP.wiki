# About the Workspace SDK

The Workspace SDK is a development framework for extending Security Center client applications with custom user interface components. It enables developers to add tasks, pages, widgets, and other UI elements to Security Desk and Config Tool that integrate seamlessly with the native experience.

## Workspace SDK and Plugin SDK

Security Center supports two distinct extension models that serve different purposes:

| Aspect | Workspace SDK | Plugin SDK |
|--------|---------------|------------|
| Execution location | Client applications (Security Desk, Config Tool) | Server (as custom roles) |
| Purpose | Custom UI components | Server-side services |
| Capabilities | Tasks, pages, widgets, options panels | Database access, failover support, managed lifecycle |
| Engine instance | Shared with host application | Dedicated instance per role |
| Access | Logged-in user's privileges and partitions | Full privileges and access to all partitions |

**Access model:** The Workspace SDK operates under the privileges and partition access rights of the currently logged-in user. Operations the user lacks privileges for will fail, and entities outside their partition access will not be visible. The Plugin SDK runs on the server with full privileges and access to all partitions, independent of any user session.

Choose the Workspace SDK when you need custom UI components, dashboards, or configuration interfaces. Choose the Plugin SDK when you need server-side services, custom database storage, or operations requiring full system access. Many integrations use both: a plugin for server-side logic and a workspace module for the user interface.

## Architecture

The Workspace SDK follows a modular architecture where workspace modules register extensions with the host application:

```
Security Desk / Config Tool
└── Workspace
    ├── Modules (your extension entry points)
    ├── Tasks (menu items and actions)
    ├── Pages (UI content)
    ├── Components (widgets, builders, providers)
    ├── Services (built-in functionality)
    ├── Options (settings panels)
    ├── Monitors (multi-screen support)
    └── Commands (executable operations)
```

The `Workspace` class is the central access point. Your module receives a `Workspace` instance during initialization and uses it to register extensions and access services.

## Shared process architecture

All workspace modules loaded by Security Desk or Config Tool run within the same Windows process and share the same .NET AppDomain. This has several implications:

**Shared Engine instance:** All modules share the same Platform SDK `Engine` instance, accessible through `Workspace.Sdk`. This means:
- All modules use the same connection to the Directory server
- All modules share the same entity cache
- All modules operate under the same user credentials
- Entity changes made by one module are visible to all other modules

Do not create your own `Engine` instance. The host application manages the Engine lifecycle, including connection and authentication. Your module receives the shared Engine through `Workspace.Sdk` and should never call `LoginManager.LogOn()` or `LoginManager.LogOff()`. To react to connection state changes, subscribe to `LoginManager.LoggedOn` and `LoginManager.LoggingOff` events, or check `LoginManager.IsConnected`.

**Assembly loading:** Once an assembly is loaded, it cannot be unloaded until the process shuts down. If multiple modules use different versions of the same third-party library, only the first version loaded will be used.

**Exception handling:** An unhandled exception in one module can crash the entire host application.

## Application types

Workspace modules can target Security Desk, Config Tool, or both. Check `Workspace.ApplicationType` to determine which application is hosting your module:

```csharp
public override void Load()
{
    if (Workspace.ApplicationType == ApplicationType.SecurityDesk)
    {
        // Register Security Desk components
    }
    else if (Workspace.ApplicationType == ApplicationType.ConfigTool)
    {
        // Register Config Tool components
    }
}
```

The `ApplicationType` enumeration includes:
- `SecurityDesk` - The Security Desk monitoring application
- `ConfigTool` - The Config Tool administration application

## Workspace class

The `Workspace` class provides access to all SDK features:

| Property | Type | Description |
|----------|------|-------------|
| `Sdk` | IEngine | Platform SDK Engine instance |
| `ApplicationType` | ApplicationType | Host application type |
| `Modules` | ModuleCollection | Loaded modules |
| `Tasks` | Task | Root task for home menu |
| `Components` | ComponentCollection | Registered components |
| `Services` | ServiceCollection | Available services |
| `Options` | OptionsCollection | Registered options extensions |
| `Monitors` | MonitorCollection | Available monitors |
| `Commands` | CommandManager | Command execution |
| `SharedComponents` | SharedComponentCollection | Cross-monitor components |
| `ActiveMonitor` | Monitor | Currently active monitor |
| `DefaultMonitor` | Monitor | Primary monitor |
| `IsInitialized` | bool | Initialization status |
| `IsLoaded` | bool | Full load status |
| `IsMultipleMonitor` | bool | Multi-monitor mode |
| `Culture` | CultureInfo | Current culture |

The `Workspace` class also exposes events:
- `Initialized` - Fires when workspace initialization completes
- `ActiveMonitorChanged` - Fires when the active monitor changes
- `IsMultipleMonitorChanged` - Fires when multi-monitor mode changes
- `PagesLoaded` - Fires when all pages finish loading

## Required reading

Before working with the Workspace SDK, read these Platform SDK guides:

- [Platform SDK Overview](platform-sdk-overview) - Engine initialization and connection
- [Entity Guide](platform-sdk-entities) - Entity model and operations
- [Platform SDK Events](platform-sdk-events) - Event subscription
- [Platform SDK Actions](platform-sdk-actions) - Action handling
