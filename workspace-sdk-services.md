# About workspace services

Services provide access to built-in functionality in Security Desk and Config Tool. The Workspace SDK includes services for dialogs, maps, alarms, badges, configuration, and more.

Use a workspace service when your extension needs to call client functionality that Security Center already exposes, or when multiple extensions in the same module need to share the same logic through a common interface.

## How workspace services work

1. Your module or component retrieves a built-in service from `Workspace.Services` by interface type, GUID, or unique identifier.
2. The service exposes client functionality such as dialogs, maps, task execution, configuration display, or report creation.
3. If you create a custom service, your module instantiates it, calls `Initialize(Workspace)`, and registers it with `Workspace.Services.Register(service)` or `Workspace.Services.Register(service, uniqueId)`.
4. Other extensions retrieve that same custom service through the shared service collection instead of creating duplicate logic.
5. When the module unloads, it unregisters custom services it registered by type by calling `Workspace.Services.Unregister(service)`. A service registered with a unique identifier stays registered for the lifetime of the workspace.

## IService

All services implement `IService`:

```csharp
public interface IService
{
    void Initialize(Workspace workspace);
}
```

## ServiceCollection

Access services through `Workspace.Services`:

| Method | Description |
|--------|-------------|
| `Get<T>()` | Get a service registered by type through `Register(IService)` |
| `Get<T>(Guid)` | Get service by interface GUID |
| `Get<T>(string)` | Get a service registered through `Register(IService, string)` |
| `Register(IService)` | Register a custom service for type-based retrieval |
| `Register(IService, string)` | Register with a case-sensitive unique identifier |
| `Unregister(IService)` | Unregister a service |

### Retrieving services

Retrieve built-in services from `Workspace.Services`. A retrieval call returns `null` if the service is not registered or is unavailable in the current application.

```csharp
var dialogService = workspace.Services.Get<IDialogService>();
var mapService = workspace.Services.Get<IMapService>();
```

## IDialogService

Displays dialogs for entity selection and position picking. If the operator cancels, `ShowEntityBrowserDialog` returns an empty list, and `ShowGeoPositionDialog` returns a `GeoCoordinate` whose `IsUnknown` property is `true`.

| Method | Description |
|--------|-------------|
| `ShowEntityBrowserDialog(EntityTypeCollection, IEnumerable<Guid>, bool, SelectionMode)` | Show entity browser |
| `ShowEntityBrowserDialog(..., Window)` | Show with owner window |
| `ShowGeoPositionDialog(GeoCoordinate)` | Show position picker |

### Entity browser dialog

Retrieve the dialog service and show the entity browser:

```csharp
var dialog = workspace.Services.Get<IDialogService>();
var types = new EntityTypeCollection { EntityType.Camera };
IList<Guid> selectedCameraIds = dialog.ShowEntityBrowserDialog(
    types, null, false, SelectionMode.Single);
```

## ITaskService

Executes tasks programmatically.

| Method | Description |
|--------|-------------|
| `Execute(Guid)` | Executes a task by ID. For a page task, returns `true` when a page is created. For a direct action task, the Boolean reflects whether the task hides the home page after execution, not whether the action succeeded. |
| `Execute(Guid, out Page)` | Executes a task and returns the created `Page` when one is available. The Boolean follows the same task-type rules as `Execute(Guid)`. |
| `ExecuteAsync(Guid, CancellationToken)` | Executes a task asynchronously and returns the created `Page` for a page task. Returns `null` when the task does not create a page. |

Execute a task directly through the service:

```csharp
var taskService = workspace.Services.Get<ITaskService>();
taskService.Execute(taskId);
```

## IMapService

Interacts with Security Center maps.

| Member | Description |
|--------|-------------|
| `DefaultSystemMap` | System default map GUID |
| `GetDefaultMap()` | Get user's default map |
| `GetSnapshotAsync(Guid, GeoView, Size, IList<Guid>, TimeSpan)` | Get a snapshot of a geo-referenced map. The `layers` parameter selects layers by GUID. An empty list hides all layers; `null` leaves layer visibility unchanged. |
| `RegisterLayer(LayerDescriptor)` | Register custom layer |
| `UnregisterLayer(LayerDescriptor)` | Unregister layer |
| `LocateEntityOnMap(Guid, Guid, bool, bool)` | Center map on entity |
| `LocateEntityOnMapIntoSpecificTile(Guid, Guid, int, int)` | Center in specific tile |

### Locating entities

Locate an entity on a map:

```csharp
var mapService = workspace.Services.Get<IMapService>();
mapService.LocateEntityOnMap(
    mapGuid, entityGuid, showMapDialogBox: false, showInMonitoringTask: true);
```

`LocateEntityOnMap(...)` is only supported in Security Desk. Set at least one of `showMapDialogBox` or `showInMonitoringTask` to `true`.

## IEventService

Registers event extenders for custom event handling.

| Method | Description |
|--------|-------------|
| `RegisterEventExtender(EventExtender)` | Register extender |
| `UnregisterEventExtender(EventExtender)` | Unregister extender |

See [About event extenders](workspace-sdk-events) for extender registration and usage guidance.

## IConfigurationService

Manages configuration pages in Config Tool.

| Method | Description |
|--------|-------------|
| `DisplayEntity(Guid)` | Display an entity in Config Tool; returns `true` if the entity was displayed successfully, or `false` otherwise |
| `DisplayEntityAsync(Guid, CancellationToken)` | Display an entity asynchronously in Config Tool; returns a `Task<bool>` with the same success result |
| `Register(ConfigPage)` | Register configuration page |
| `Unregister(ConfigPage)` | Unregister configuration page |

## IShellService

Controls application lifecycle.

| Method | Description |
|--------|-------------|
| `IsRunning(ApplicationType)` | Check if application is running |
| `Start(ApplicationType)` | Start application |
| `Start(ApplicationType, string)` | Start with arguments |

Start Config Tool if it is not already running:

```csharp
var shell = workspace.Services.Get<IShellService>();
if (!shell.IsRunning(ApplicationType.ConfigTool))
{
    shell.Start(ApplicationType.ConfigTool);
}
```

## IAlarmService

Manages alarm operations.

| Member | Description |
|--------|-------------|
| `Acknowledge(int, Guid, ActionType)` | Acknowledge alarm |
| `Snooze(int)` | Snooze alarm instance |
| `Snooze(IEnumerable<int>)` | Snooze multiple alarms |
| `RetrieveAlarmMonitoringPage(bool)` | Get alarm page |

Acknowledge an alarm instance:

```csharp
var alarmService = workspace.Services.Get<IAlarmService>();
alarmService.Acknowledge(instanceId, alarmGuid, ActionType.AcknowledgeAlarm);
```

## IBadgeService

Handles badge printing operations.

| Method | Description |
|--------|-------------|
| `BeginPrint(BadgeInformation, PrintQueue, AsyncCallback, object)` | Start async print with a `PrintQueue` |
| `BeginPrint(BadgeInformation, PrintDialog, AsyncCallback, object)` | Start async print with a `PrintDialog` |
| `EndPrint(IAsyncResult)` | Complete print operation |

## IVaultService

Accesses the Security Desk vault for stored files.

| Member | Description |
|--------|-------------|
| `VaultPath` | Vault folder path |
| `VaultFolder` | Vault DirectoryInfo |
| `GetVaultItemsAsync(CancellationToken)` | Get folders, snapshot files with `.png`, `.jpg`, `.bmp`, or `.gif` extensions, and video files with `.g64`, `.gek`, `.asf`, `.g64x`, `.asx`, or `.mp4` extensions from the current Security Desk client's vault folder. |
| `GetVaultVideoItemsAsync(CancellationToken)` | Get video items |
| `GetVaultSnapshopItemsAsync(CancellationToken)` | Get snapshot items |
| `GetVaultFolderItemsAsync(CancellationToken)` | Get folder items |

The service is the entry point. The returned item model types are declared in the `Genetec.Sdk.Workspace.Vault` namespace.

### Vault item model

All vault item queries return either `IVaultItem` values or one of the specialized vault item types below.

### IVaultItem and VaultItem

`IVaultItem` exposes the common metadata for every vault item. The abstract `VaultItem` base class provides the same shared properties for concrete implementations.

| Member | Type | Description |
|--------|------|-------------|
| `Name` | `string` | Display name of the vault item. |
| `DateModified` | `DateTime` | Last modified timestamp. |
| `Filepath` | `string` | Full path on disk. |
| `ItemType` | `VaultItemType` | Item kind: `Folder`, `Snapshot`, `Video`, or `Unknown`. |

### FolderItem

`FolderItem` represents a vault directory.

| Member | Type | Description |
|--------|------|-------------|
| `DirectoryInfo` | `DirectoryInfo` | Directory information for the folder. |
| `GetVaultItemsAsync(CancellationToken)` | Method | Enumerate the contents of that folder. |

### FileVaultItem

`FileVaultItem` is the abstract base class for file-backed vault items such as snapshots and videos.

| Member | Type | Description |
|--------|------|-------------|
| `Extension` | `string` | File extension. |
| `FileInfo` | `FileInfo` | File information for the underlying vault file. |
| `Size` | `long` | File size in bytes. |

### SnapshotItem

`SnapshotItem` inherits `FileVaultItem` and represents a snapshot stored in the vault.

### VideoItem

`VideoItem` inherits `FileVaultItem` and adds video-specific metadata.

| Member | Type | Description |
|--------|------|-------------|
| `Length` | `TimeSpan?` | Video duration when available. |
| `IsEncrypted` | `bool` | Whether the video file is encrypted. |
| `Watermark` | `string` | Watermark information. |
| `IsAsf` | `bool` | Whether the file is in ASF format. |
| `IsMp4` | `bool` | Whether the file is in MP4 format. |
| `IsValid` | `bool` | Whether the video metadata is valid. |
| `IsWatermarked` | `bool` | Whether the video includes a watermark. |

### VaultItemType

Use `VaultItemType` to branch on the item returned by the vault service.

| Value | Description |
|-------|-------------|
| `Unknown` | Item type could not be determined. |
| `Folder` | Folder item. |
| `Snapshot` | Snapshot item. |
| `Video` | Video item. |

### Enumerating vault items

```csharp
var vaultService = workspace.Services.Get<IVaultService>();
var items = await vaultService.GetVaultItemsAsync(CancellationToken.None);

foreach (var item in items)
{
    switch (item.ItemType)
    {
        case VaultItemType.Folder:
            var folder = (FolderItem)item;
            break;
        case VaultItemType.Snapshot:
            var snapshot = (SnapshotItem)item;
            break;
        case VaultItemType.Video:
            var video = (VideoItem)item;
            break;
    }
}
```

## IIncidentService

Creates and edits incidents.

| Method | Description |
|--------|-------------|
| `Create(IncidentCreationParamters)` | Display the incident creation dialog and return the created incident, or `null` if the operator cancels. |
| `Edit(Guid)` | Display the incident edit dialog for an incident ID; returns `bool?`: `true` if the edit is saved, `false` if it is canceled, and `null` if the incident is not found or the dialog is closed without a decision |

## IReportService

Generates reports.

| Method | Description |
|--------|-------------|
| `CreateReport(Guid, string, FieldsCollection)` | Create report with type GUID, name, and filter fields |
| `CreateReportAsync(Guid, string, FieldsCollection, CancellationToken)` | Async creation |

Create a report page through the report service:

```csharp
var reportService = workspace.Services.Get<IReportService>();
Guid reportTypeId = new Guid("DDD126C5-A1AF-4FE6-B34B-4D9C91B6A151");
var fields = new FieldsCollection();
var reportPage = reportService.CreateReport(reportTypeId, "Camera Activity", fields);
```

## IWidgetService

Manages dashboard widget categories.

| Method | Description |
|--------|-------------|
| `RegisterCategory(Guid, string, int)` | Register category with ID, name, and priority |

## IGuardTourService

Use the monitor indexer to retrieve an `IGuardTour` for a monitor. Call `Start()` or `Stop()` on that object to start or stop the guard tour.

| Member | Description |
|--------|-------------|
| `this[Monitor]` | Get guard tour for monitor |
| `Initialized` | Event when service initializes |

## IContextualActionsService

Registers contextual actions for right-click menus.

| Method | Description |
|--------|-------------|
| `Register(ContextualAction)` | Register action |
| `Register(ContextualActionGroup)` | Register action group |
| `Unregister(ContextualAction)` | Unregister action |
| `Unregister(ContextualActionGroup)` | Unregister group |

See [About contextual actions](workspace-sdk-contextual-actions) for action and action group registration details.

## IContentBuilderService

Builds content from input objects.

| Method | Description |
|--------|-------------|
| `Build(object)` | Build content group |
| `Build(object, ContentTypes)` | Build with type filter |

## IBackgroundProcessNotificationService

Manages background process notifications.

| Member | Description |
|--------|-------------|
| `Notifications` | Current notifications |
| `AddProcess(string)` | Add a process and return its token |
| `AddProcess(string, ImageSource)` | Add with icon |
| `AddProcess(string, ImageSource, Action<Guid>)` | Add with detail callback |
| `EndProcess(Guid, BackgroundProcessResult)` | End process with result |
| `EndProcess(Guid, BackgroundProcessResult, string)` | End process with result and message |
| `UpdateProgress(Guid, double)` | Update the progress percentage using a value from 0.0 to 100.0 |
| `UpdateProgress(Guid, string)` | Update progress message |
| `Notify(string)` | Show notification popup |
| `ClearProcess(Guid)` | Remove the notification identified by the token. Returns `true` if it was removed, or `false` if the token was not found. |
| `ClearCompletedProcesses()` | Clear all completed |
| `GetNotification(Guid)` | Get notification by token |
| `CollectionChanged` | Event raised when the notification collection changes |
| `ProcessStatusChanged` | Event raised when a process status changes |

### IBackgroundProcessNotification

The `Notifications` collection and `GetNotification(Guid)` return background notification items that expose the current state of each tracked process.

| Member | Type | Description |
|--------|------|-------------|
| `Id` | `Guid` | Notification token returned by `AddProcess(...)`. |
| `Name` | `string` | Display name of the background process. |
| `Icon` | `ImageSource` | Optional icon shown with the notification. |
| `Progress` | `double?` | Progress percentage when available. |
| `Result` | `BackgroundProcessResult?` | Final result after the process completes. |
| `ShowDetailedProgressCallback` | `Action<Guid>` | Optional callback used to open a detailed-progress view. |

Inspect a tracked background process notification:

```csharp
var service = workspace.Services.Get<IBackgroundProcessNotificationService>();
var notification = service.GetNotification(token);
if (notification?.Progress is double progress)
{
    Debug.WriteLine($"{notification.Name}: {progress}%");
}
```

### Background process example

Report progress directly through the notification service:

```csharp
var service = workspace.Services.Get<IBackgroundProcessNotificationService>();
var token = service.AddProcess("Processing...");
service.UpdateProgress(token, 50.0);
service.EndProcess(token, BackgroundProcessResult.Success, "Done");
```

## Creating custom services

Custom services provide shared functionality across modules. Define a service interface and implementation, and then register it with the workspace.

### Defining a service interface

Create an interface that extends `IService`:

```csharp
public sealed record AnalysisPoint(DateTime Timestamp, double Value);

public interface IAnalysisService : IService
{
    IList<AnalysisPoint> GetAnalysisData(Guid entityId, DateTime start, DateTime end);
}
```

### Custom service implementation

Implement the interface with the `Initialize` method:

```csharp
public sealed class AnalysisService : IAnalysisService
{
    private Workspace _workspace;

    public void Initialize(Workspace workspace)
    {
        _workspace = workspace;
    }

    public IList<AnalysisPoint> GetAnalysisData(Guid entityId, DateTime start, DateTime end)
    {
        // Implementation using Workspace.Sdk for entity access
        var entity = _workspace.Sdk.GetEntity(entityId);
        return new List<AnalysisPoint>();
    }
}
```

### Registering the service

Register in your module's `Load` method:

```csharp
public class SampleModule : Module
{
    private AnalysisService m_analysisService;

    public override void Load()
    {
        m_analysisService = new AnalysisService();
        m_analysisService.Initialize(Workspace);
        Workspace.Services.Register(m_analysisService);
    }

    public override void Unload()
    {
        if (m_analysisService != null)
        {
            Workspace.Services.Unregister(m_analysisService);
            m_analysisService = null;
        }
    }
}
```

### Consuming the service

Other modules or components retrieve the service by interface type and run the query:

```csharp
var analysisService = workspace.Services.Get<IAnalysisService>();
IList<AnalysisPoint> analysis = analysisService.GetAnalysisData(
    cameraId, startTime, endTime);
```

### Service with unique identifier

When multiple implementations exist, register and resolve the service by a unique identifier:

```csharp
workspace.Services.Register(service, "myModule.analysisService");
IAnalysisService resolvedService = workspace.Services.Get<IAnalysisService>(
    "myModule.analysisService");
```

## See also

- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About configuration pages](workspace-sdk-config-pages): Entity configuration pages in Config Tool.
- [About content builders](workspace-sdk-content-builders): Building tile content.
- [About custom report pages](workspace-sdk-report-pages): Custom report pages and filters.
- [About pages](workspace-sdk-pages): Page lifecycle and descriptors.
- [About tasks](workspace-sdk-tasks): Task registration and execution.
