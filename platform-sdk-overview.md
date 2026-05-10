# About the Platform SDK

The Platform SDK (`Genetec.Sdk.dll`) is the core .NET library for building applications that connect to Genetec Security Center. It provides programmatic access to entities, events, reports, and system operations.

## SDK assemblies

The Security Center SDK consists of multiple assemblies. The Platform SDK is the foundation that other assemblies depend on.

| Assembly | Purpose |
|----------|---------|
| `Genetec.Sdk.dll` | Core SDK. Entity model, connection management, events, queries, transactions. Required by all integrations. |
| `Genetec.Sdk.Plugin.dll` | Hosting infrastructure for custom roles that run on Security Center servers. See [Plugin SDK](plugin-sdk-overview). |
| `Genetec.Sdk.Workspace.dll` | Components for extending Security Desk and Config Tool with custom pages, tasks, and tiles. |
| `Genetec.Sdk.Media.dll` | Video and audio playback, frame decoding, media player controls, audio recording and transmission. |
| `Genetec.Sdk.Controls.dll` | Reusable WPF and Windows Forms controls (date pickers, IP address inputs, color pickers, etc.). |

All assemblies except `Genetec.Sdk.dll` are optional. Include only what your application needs.

## The Engine class

All Platform SDK operations go through the `Engine` class. It manages the connection to Security Center and provides access to entities, events, and system services.

```csharp
using Genetec.Sdk;

using var engine = new Engine();

// Connect to Security Center
ConnectionStateCode result = await engine.LogOnAsync("server", "username", "password");

if (result == ConnectionStateCode.Success)
{
    // Access entities
    var camera = engine.GetEntity<Camera>(cameraGuid);

    // Subscribe to events
    engine.EventReceived += OnEventReceived;

    // Run queries
    var query = engine.ReportManager.CreateReportQuery(ReportType.CameraEvent);
}
```

The Engine requires:
- An SDK certificate (see [SDK certificates](platform-sdk-certificates))
- Valid user credentials with "Log on using the SDK" privilege
- Network access to the Security Center Directory

## Core concepts

The Platform SDK documentation covers these topics:

| Guide | Description |
|-------|-------------|
| [Entities](platform-sdk-entities) | The object model for cameras, doors, cardholders, and 60+ other types. |
| [Entity cache](platform-sdk-entity-cache) | How the Engine caches entity data locally. |
| [Transactions](platform-sdk-transactions) | Batching multiple operations for performance. |
| [Events](platform-sdk-events) | Subscribing to real-time system events. |
| [Actions](platform-sdk-actions) | Sending actions to Security Center. |
| [Report Manager](platform-sdk-report-manager) | Querying historical data and entity lists. |
| [Logging](platform-sdk-logging) | Diagnostic logging configuration. |

## Setup requirements

| Requirement | Details |
|-------------|---------|
| SDK installation | Security Center SDK must be installed on the machine running your application |
| Certificate | `.cert` file in a `Certificates` folder next to your executable |
| License | Security Center license must include your certificate's part number |
| Assembly resolution | Configure runtime assembly loading (see [Referencing assemblies](platform-sdk-referencing-assemblies)). |
| Compatibility | Runtime SDK version must be within three major versions of the server (see [Compatibility](platform-sdk-compatibility)). |

## See also

- [Connecting to Security Center](platform-sdk-getting-started): Engine setup, authentication, and signing in to Security Center.
- [SDK certificates](platform-sdk-certificates): SDK certificate fundamentals shared across all SDK families.
- [Referencing assemblies](platform-sdk-referencing-assemblies): Referencing SDK assemblies and runtime resolution.
- [Compatibility](platform-sdk-compatibility): Backward-compatibility rules between client and server SDK versions.
