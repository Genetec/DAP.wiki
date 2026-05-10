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

## Subsystem guides

Platform SDK guides also cover specific Security Center subsystems:

| Guide | Description |
|-------|-------------|
| [About video](platform-sdk-video) | Cameras, video units, recording, archives, and archiver roles. |
| [About access control](platform-sdk-access-control) | Cardholders, credentials, doors, areas, access rules, and access control units. |
| [About alarms](platform-sdk-alarms) | Triggering, acknowledging, and configuring alarm schedules. |
| [About threat levels](platform-sdk-threat-levels) | System-wide overrides that fire actions across access control, video, and alarms during incidents. |
| [About custom fields](platform-sdk-custom-fields) | Defining custom fields on entities and reading custom field values. |
| [Maps](platform-sdk-maps) | Placing cameras, doors, and other objects on operator maps. |

## Setup requirements

| Requirement | Details |
|-------------|---------|
| SDK installation | Security Center SDK must be installed on the machine running your application |
| Certificate | `.cert` file in a `Certificates` folder next to your executable |
| License | Security Center license must include your certificate's part number |
| Assembly resolution | Configure runtime assembly loading (see [Referencing assemblies](platform-sdk-referencing-assemblies)). |
| Compatibility | Runtime SDK version must be within three major versions of the server (see [Compatibility](platform-sdk-compatibility)). |

## See also

- [Compatibility](platform-sdk-compatibility): backward-compatibility rules between client and server SDK versions.
- [Connecting to Security Center](platform-sdk-getting-started): engine setup, authentication, and signing in to Security Center.
- [Referencing assemblies](platform-sdk-referencing-assemblies): referencing SDK assemblies and runtime resolution.
- [SDK certificates](platform-sdk-certificates): SDK certificate fundamentals shared across all SDK families.
