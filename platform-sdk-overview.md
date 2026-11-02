# About the Platform SDK

The Platform SDK (`Genetec.Sdk.dll`) is the core .NET library for building applications that connect to Genetec Security Center. It provides programmatic access to entities, events, reports, and system operations.

## SDK assemblies

The Security Center SDK consists of multiple assemblies. Other Security Center SDK assemblies depend on the Platform SDK.

| Assembly | Purpose |
|----------|---------|
| `Genetec.Sdk.dll` | Provides the core entity model, connection management, events, queries, and transactions. Required by all integrations. |
| `Genetec.Sdk.Plugin.dll` | Hosting infrastructure for custom roles that run on Security Center servers. See [About the Plugin SDK](plugin-sdk-overview). |
| `Genetec.Sdk.Workspace.dll` | Components for extending Security Desk and Config Tool with custom pages, tasks, and tiles. |
| `Genetec.Sdk.Media.dll` | Video and audio playback, frame decoding, media player controls, and audio recording and transmission. |
| `Genetec.Sdk.Controls.dll` | Reusable Windows Presentation Foundation (WPF) controls, including date pickers, IP address inputs, and color pickers. See [Using SDK controls and styles](workspace-sdk-controls-and-styles). |

All assemblies except `Genetec.Sdk.dll` are optional. Include only what your application needs.

## The `Engine` class

Use the `Engine` class to connect to Security Center and access entities, events, reports, and system services.

The following partial usage outline shows the connection sequence, entity lookup, event subscription, and report query creation. Replace `SERVER-NAME`, `USERNAME`, and `PASSWORD` with values for your Security Center system. Application-specific declarations such as `cameraGuid` and `OnEventReceived` are omitted.

```csharp
using var engine = new Engine();

// Connect to Security Center
ConnectionStateCode result = await engine.LogOnAsync(
    "SERVER-NAME",
    "USERNAME",
    "PASSWORD");

if (result == ConnectionStateCode.Success)
{
    // Access entities
    var camera = engine.GetEntity<Camera>(cameraGuid);

    // Subscribe to events
    engine.EventReceived += OnEventReceived;

    // Create a report query
    ReportQuery query = engine.ReportManager.CreateReportQuery(
        ReportType.CameraEvent);
}
```

Before connecting with `Engine`, meet these requirements:

- An SDK certificate. For details, see [About SDK certificates](platform-sdk-certificates).
- Valid user credentials with the **Log on using the SDK** privilege.
- Network access to the Security Center Directory.

## Core concepts

The Platform SDK documentation covers these topics:

| Guide | Description |
|-------|-------------|
| [About entities](platform-sdk-entities) | The object model for cameras, doors, cardholders, and other Security Center entities. |
| [About the Engine entity cache](platform-sdk-entity-cache) | How the Engine stores and refreshes loaded entity data. |
| [Detecting entity changes](platform-sdk-detecting-entity-changes) | Choosing and handling Engine-level and entity-specific change notifications. |
| [About transactions](platform-sdk-transactions) | Committing related entity operations as one batch. |
| [Working with Security Center events](platform-sdk-events) | Receiving operational events such as access, video, and alarm events. |
| [Receiving actions](platform-sdk-actions) | Handling actions directed at entities that your application owns or controls. |
| [Event-to-actions](platform-sdk-event-to-actions) | Creating rules that execute actions when events occur. |
| [Managing macros](platform-sdk-macros) | Creating, configuring, executing, and monitoring macro entities. |
| [About the ReportManager](platform-sdk-report-manager) | Querying historical data and entity lists. |
| [About SDK logging](platform-sdk-logging) | Diagnostic logging configuration. |

## Subsystem guides

Platform SDK guides also cover specific Security Center subsystems:

| Guide | Description |
|-------|-------------|
| [About video](platform-sdk-video) | Cameras, video units, recording, archives, and archiver roles. |
| [About access control](platform-sdk-access-control) | Cardholders, credentials, doors, areas, access rules, and access control units. |
| [About alarms](platform-sdk-alarms) | Triggering, acknowledging, and configuring alarm schedules. |
| [About incidents](platform-sdk-incidents) | Creating, querying, and managing Security Desk incident reports. |
| [About threat levels](platform-sdk-threat-levels) | System-wide overrides that execute access control, video, and alarm actions during incidents. |
| [About custom fields](platform-sdk-custom-fields) | Defining custom fields on entities and reading custom field values. |
| [About maps](platform-sdk-maps) | Placing cameras, doors, and other objects on operator maps. |

## Setup requirements

| Requirement | Details |
|-------------|---------|
| SDK installation | Install the Security Center SDK on the computer that runs your application. |
| Certificate | Place the `.cert` file in a `Certificates` folder beside the executable. |
| License | Ensure the Security Center license includes the certificate's part number. |
| Assembly resolution | Configure runtime assembly loading. For instructions, see [Referencing SDK assemblies](platform-sdk-referencing-assemblies). |
| Compatibility | For an external application, use a runtime SDK version that the Security Center server accepts. By default, the server accepts its current major version and up to three earlier major versions. An administrator can restrict this range. For details, see [About SDK compatibility](platform-sdk-compatibility). |

## See also

- [Connecting to Security Center](platform-sdk-getting-started): Engine setup, authentication, and logging on to Security Center.
