# Interacting with Security Desk

The Security Center SDK provides methods to interact with Security Desk, including displaying content in the *Monitoring* task, reading tile content, opening tasks, and sending messages or sounds to operators.

All methods described in this article require the target Security Desk to be connected. If the target is offline, actions are not queued and are silently lost. The calling user must have the required privileges for each action.

## Application entity

Every client that connects to the Directory creates an `Application` entity. Security Desk creates an Application entity with `ApplicationType.SecurityDesk` and registers one Monitor entity for each physical display attached to the workstation. The `Monitors` property on the Application entity contains the GUIDs of its registered Monitor entities.

## Monitor entity

A `Monitor` entity of type `EntityType.Monitor` represents a physical display managed by a Security Desk application. When Security Desk starts, it detects the attached screens and creates one Monitor entity per screen.

The Monitor entity has two numeric identifiers:

| Property | Type | Description |
|----------|------|-------------|
| `LogicalId` | `int?` | A unique numeric identifier assigned in Security Center. Inherited from `Entity`. |
| `MonitorId` | `int` | The screen index on the local workstation. Identifies which physical display this monitor corresponds to. |

`LogicalId` is used by `ActionManager` to target a monitor entity in Security Center. Retrieve it from the target monitor; there is no fixed numeric relationship between `LogicalId` and `MonitorId`.

`MonitorId` identifies a screen within the owning Security Desk application. At startup, Security Desk assigns `0` to the primary display and `1`, `2`, and so on to the other displays. These local identifiers can repeat across Security Desk applications.

> [!IMPORTANT]
> All `ActionManager` methods that accept a `monitorId` parameter expect the `LogicalId` value, not `MonitorId`.

The Monitor entity name follows the pattern `APPLICATION-NAME - LETTER`, where `APPLICATION-NAME` is the parent Application entity's `Name`. The letter corresponds to the screen index: A for the first screen, B for the second, and so on. Examples include `WS01 - SecurityDesk - A` and `WS01 - SecurityDesk - B`.

Monitor entities do not appear in the standard entity tree. Retrieve the `LogicalId` programmatically through the SDK using the `Monitor.LogicalId` property.

Monitor entities persist in the directory across Security Desk restarts. When Security Desk reconnects, it reuses the same Monitor entities and their logical IDs.

## Finding a user's monitors

To display content on a specific user's Security Desk, locate their Application entity and retrieve its monitors.

Application entities must be loaded into the entity cache before they can be accessed. Query for them using `EntityConfigurationQuery`:

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Application);
query.DownloadAllRelatedData = true;
await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
```

The following example finds all Security Desk sessions for a specific user and reads the content of their first tile on each monitor:

In this example, `Application` and `Monitor` are `Genetec.Sdk.Entities.Application` and `Genetec.Sdk.Entities.Monitor`, not `System.Windows.Application` or `System.Threading.Monitor`. Qualify or alias them if your app imports those namespaces.

```csharp
var securityDeskApps = engine.GetEntities(EntityType.Application)
    .OfType<Application>()
    .Where(app => app.ApplicationType == ApplicationType.SecurityDesk && app.IsOnline && app.LoggedUserGuid == userBGuid);

foreach (Application app in securityDeskApps)
{
    foreach (Guid monitorGuid in app.Monitors)
    {
        Monitor monitor = engine.GetEntity(monitorGuid) as Monitor;
        if (monitor?.LogicalId == null)
            continue;

        int logicalId = monitor.LogicalId.Value;

        // Read what is currently displayed in tile 1
        string tileContent = engine.ActionManager.GetTile(logicalId, 1);

        // Display a camera in tile 1
        string xml = $"<TileContentGroup><Contents><VideoContent VideoMode=\"Live\" Camera=\"{cameraGuid}\"/></Contents></TileContentGroup>";
        engine.ActionManager.DisplayInTile(logicalId, 1, xml);
    }
}
```

A user with multiple screens has multiple Monitor entities under a single Application. A user logged on to multiple workstations has multiple Application entities, each with its own set of monitors.

## Displaying entities by user or group

`DisplayEntityInSecurityDesk` displays one or more entities on the Security Desk of a specific user or user group. This method targets recipients by GUID, so you do not need to know their monitor logical IDs.

ActionManager method signatures:

```csharp
void DisplayEntityInSecurityDesk(Guid recipient, Guid entity, bool forceDisplay);
void DisplayEntityInSecurityDesk(Guid recipient, Guid entity, bool forceDisplay, bool enableAudio);
```

Batch overloads accept `IEnumerable<Guid>` for both recipients and entities:

ActionManager method signatures:

```csharp
void DisplayEntityInSecurityDesk(IEnumerable<Guid> recipients, IEnumerable<Guid> entities, bool forceDisplay);
void DisplayEntityInSecurityDesk(IEnumerable<Guid> recipients, IEnumerable<Guid> entities, bool forceDisplay, bool enableAudio);
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `recipient` / `recipients` | `Guid` / `IEnumerable<Guid>` | The GUID of a user or user group to receive the content. |
| `entity` / `entities` | `Guid` / `IEnumerable<Guid>` | The GUID of the entity to display, such as a camera, door, or area. |
| `forceDisplay` | `bool` | Controls what happens when the active page has no available tiles. See the following section. |
| `enableAudio` | `bool` | When `true`, audio is enabled automatically for cameras that support it, provided the recipient has the privilege to use audio. |

When the recipient has multiple monitors, Security Desk searches for a monitor that can display the content, following the priority described in the forceDisplay section below.

## Displaying content in a specific tile

`DisplayInTile` sends serialized content to a specific monitor and optionally a specific tile. It targets a monitor by logical ID and accepts XML describing a tile content group. `DisplayEntityInSecurityDesk` targets recipients by GUID and lets Security Desk build the content from entity GUIDs.

ActionManager method signatures:

```csharp
void DisplayInTile(int monitorId, int tileId, string xmlContent);
void DisplayInTile(int monitorId, int tileId, string xmlContent, bool forceDisplay);
void DisplayInTile(int monitorId, string xmlContent);
void DisplayInTile(int monitorId, string xmlContent, bool forceDisplay);
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `monitorId` | `int` | The logical ID of the target monitor. |
| `tileId` | `int` | The 1-based index of the tile in the tile layout. Tiles are numbered in row-major order, from left to right and top to bottom. When omitted, Security Desk tries a free tile, then replaces the oldest eligible occupied tile if no free tile is available. |
| `xmlContent` | `string` | An XML string describing the content to display. |
| `forceDisplay` | `bool` | When `true` and the requested tile does not exist in the active page, Security Desk finds the first opened *Monitoring* task with enough tiles, or opens a new one. |

If the `tileId` exceeds the number of tiles in the current pattern and `forceDisplay` is `false`, the content is not displayed.

## The forceDisplay parameter

The `forceDisplay` parameter controls how Security Desk places content when the active page cannot accommodate it. The behavior differs between `DisplayEntityInSecurityDesk` and `DisplayInTile`.

### DisplayEntityInSecurityDesk

For user and user-group recipients, Security Desk searches for a *Monitoring* task that has enough eligible tiles. Unless the operator's visual options require a new task, the search starts with the recipient application's active monitor:

1. The active page on the application's active monitor
2. Active pages on other monitors belonging to the same application
3. Inactive pages on other monitors
4. Inactive pages on the application's active monitor

If no suitable *Monitoring* task exists, Security Desk creates a new one with a default tile pattern sized for the requested content.

When `forceDisplay` is `false`, the content is placed in free tiles only. When `forceDisplay` is `true`, the content can replace the oldest eligible occupied tile. Locked tiles and the operator's visual options affect placement. A new *Monitoring* task can be created with either value. An existing inactive task that receives content is not automatically selected by this operation.

### DisplayInTile

When `forceDisplay` is `false`, Security Desk uses the active tile layout on the target monitor. If the requested tile does not exist, the active page has no tile layout, or the active page is a *Maps* task, the content is not displayed.

When `forceDisplay` is `true`, Security Desk searches the pages on the target monitor for a *Monitoring* task with enough tiles, checking the active page first and then the other pages. If none is found, Security Desk creates a new *Monitoring* task, switches to it, and displays the content there.

For `DisplayInTile`, `forceDisplay` controls task selection, not whether an occupied tile can be replaced. An explicit `tileId` addresses that tile. Omitting it tries a free tile and then an eligible occupied tile, even when `forceDisplay` is `false`.

```csharp
Guid userB = ...;
Guid camera = ...;

// Display in a free tile only
engine.ActionManager.DisplayEntityInSecurityDesk(userB, camera, forceDisplay: false);

// Display, replacing existing content if needed
engine.ActionManager.DisplayEntityInSecurityDesk(userB, camera, forceDisplay: true, enableAudio: true);
```

## Tile numbering

Tiles are numbered starting from 1 in row-major order. The numbering follows the tile pattern applied to the *Monitoring* task. For example, in a 2x2 pattern:

```text
[1][2]
[3][4]
```

In a pattern with spanning tiles:

```text
[1][2][3]
[  4 ][5]
```

Tile 4 spans two columns. Use a positive tile index that exists in the target layout; the available positions depend on its pattern.

No `ActionManager` method queries the current tile pattern or tile count on a remote monitor. `GetTile` reads an individual position, but an empty result does not establish whether that position exists: it can also indicate that no response was received or that the active page has no tile content.

## Content XML format

The `xmlContent` parameter requires a content group at the root. To display a camera, map, web page, or tile plugin, place its element inside `TileContentGroup/Contents`.

```xml
<TileContentGroup>
  <Contents>
    <CONTENT-TYPE ATTRIBUTES />
  </Contents>
</TileContentGroup>
```

XML element names and attribute names are case-sensitive. See [Monitoring tile content XML reference](platform-sdk-monitoring-tile-content-xml) for attributes, defaults, group nesting, and the content returned by `GetTile`.

`EventContent` and `CustomEventContent` are also content groups. Preserve their returned XML when redisplaying an event tile. An alarm tile returns its serializable child contents as a `TileContentGroup`; redisplaying that XML does not restore the alarm instance or alarm-management behavior.

> [!IMPORTANT]
> Invalid XML or a content element without a group root can clear the addressed tile. A successful return from `DisplayInTile` does not confirm that Security Desk accepted or displayed the content.

For creating content inside a Workspace extension, see [About content builders](workspace-sdk-content-builders).

### Displaying a live camera

```csharp
string xml = $"<TileContentGroup><Contents><VideoContent VideoMode=\"Live\" Camera=\"{cameraGuid}\"/></Contents></TileContentGroup>";

engine.ActionManager.DisplayInTile(monitorId, 1, xml);
```

### Displaying a playback stream starting at a specific time

```csharp
string xml = $"<TileContentGroup><Contents><VideoContent VideoMode=\"Playback\" Camera=\"{cameraGuid}\" CurrentTime=\"{startTime.ToUniversalTime().Ticks}\"/></Contents></TileContentGroup>";

engine.ActionManager.DisplayInTile(monitorId, 1, xml, forceDisplay: true);
```

## Reading tile content

`GetTile` retrieves the current content of a specific tile as an XML string. The root identifies the content group, such as `TileContentGroup`, `EntityContentGroup`, or `EventContent`. Preserve the root and its attributes when redisplaying the result.

```csharp
string xml = engine.ActionManager.GetTile(monitorId, tileId);
```

`GetTile` reads from the active page on the target monitor.

`GetTile` returns `String.Empty` when the tile is empty, the active page does not host a tile layout, the SDK cannot resolve the monitor before sending the request, or no response is received within 30 seconds. An empty result alone does not prove that the tile exists or is empty. If Security Desk reports that the monitor or tile does not exist, or that its tile layout is unavailable, `GetTile` throws `SdkException`.

The asynchronous pair `BeginGetTile(int monitorId, int tileId, AsyncCallback callback, object state)` and `EndGetTile(IAsyncResult asyncResult)` retrieves the same XML. Use it to avoid blocking your application's UI while waiting for a response. Reading and redisplaying a tile preserves only the information represented in its XML, not every property of the original content.

## Clearing tiles

`ClearTile` removes the content from a specific tile in the active layout on a monitor. Use a positive, 1-based tile ID. It does not select or create another *Monitoring* task.

ActionManager method signatures:

```csharp
void ClearTile(int monitorId, int tileId);
```

`ClearTasksOnMonitor` closes all task pages on the specified monitor.

ActionManager method signatures:

```csharp
void ClearTasksOnMonitor(int monitorId);
```

## Sending a saved task

A **user task** stores the configuration of a task page. The saved settings depend on the task type, such as tile layouts and displayed entities for a *Monitoring* task or filters for a report task.

Operators save them as either public or private. Public tasks are stored as `EntityType.UserTask` entities and are visible to users with sufficient access level. Private tasks are stored in the owning user's profile and are not entities; retrieve them with `UserTaskManager.GetPrivateTasks`. `SendUserTaskToMonitor` accepts only the GUID of a public `UserTask` entity.

`SendUserTaskToMonitor` sends a request to open a saved public task without asking the recipient to accept it. The caller requires `SdkPrivilege.SendUserTask`, and the recipient requires `SdkPrivilege.ChangeWorkspace`, `SdkPrivilege.ViewUserTasks`, and the privileges needed to open the task's page type. The recipient's Security Desk must support that page type. A successful method return does not confirm that the task opened.

ActionManager method signatures:

```csharp
void SendUserTaskToMonitor(int monitorId, Guid userTaskId);
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `monitorId` | `int` | The logical ID of the target monitor. |
| `userTaskId` | `Guid` | The GUID of a saved user task entity. |

In full-screen mode, Security Desk opens the task on the requested monitor. In windowed mode, it displays the task in the active Security Desk window. If the same saved task is already open on the receiving monitor, Security Desk reloads the open page from the saved task at its existing tab position; otherwise, it adds a new page. The task becomes the active page.

To make an open task the active page, call `SendUserTaskToMonitor` again with the same monitor ID and task GUID. Security Desk replaces the open page with the saved task configuration, so unsaved changes to filters or tile contents are lost.

Retrieving public or private saved tasks through `UserTaskManager` requires `SdkPrivilege.ViewUserTasks`. Parameterless overloads use the currently logged-on user. Overloads that accept a user GUID or a `User` instance also require access to that user entity.

```csharp
// Public tasks visible to the current user
IEnumerable<IUserTask> publicTasks = engine.UserTaskManager.GetPublicTasks();

// Private tasks for a specific user
IEnumerable<IUserTask> privateTasks = engine.UserTaskManager.GetPrivateTasks(userGuid);
```

| Lookup | Public tasks | Private tasks |
|---|---|---|
| Current user | `GetPublicTasks()` | `GetPrivateTasks()` |
| Specified user GUID | `GetPublicTasks(Guid user)` | `GetPrivateTasks(Guid user)` |
| Specified user entity | `GetPublicTasks(User user)` | `GetPrivateTasks(User user)` |
| Asynchronous listing | `GetPublicTasksAsync(User user)` | `GetPrivateTasksAsync(User user)` |
| Task GUID | `GetPublicTask(Guid task)` | `GetPrivateTask(Guid task)` |

Synchronous list methods return `IEnumerable<IUserTask>`. Asynchronous list methods return `Task<IEnumerable<IUserTask>>`. Single-task lookups return `IUserTask`, or `null` when no matching task is found. `GetPrivateTask(Guid task)` searches the currently logged-on user's private tasks.

| `IUserTask` member | Meaning |
|---|---|
| `Guid` | The saved task's identifier. |
| `Name` | The saved task's name. |
| `UserTaskType` | Whether the task is public or private. |
| `TaskType` | The task-page type GUID. |
| `TaskSubType` | The task-page subtype GUID; it can be `Guid.Empty`. |
| `Content` | Saved tile-content information; the collection can be empty. |
| `Pattern` | Tile-layout information when available; check for `null` before using it. |

Use `GetPublicTasks()` when you need a task to send to a monitor. Private tasks are not valid inputs to `SendUserTaskToMonitor`.

```csharp
IUserTask task = engine.UserTaskManager.GetPublicTasks().FirstOrDefault(t => t.Name == "Lobby Cameras");
if (task != null)
{
    engine.ActionManager.SendUserTaskToMonitor(monitorId, task.Guid);
}
```

Create and delete saved tasks in Security Desk. `Engine.CreateEntity` and `Engine.DeleteEntity` do not support `EntityType.UserTask`.

`UserTaskManager` has no methods to create, save, or delete tasks. Existing public tasks expose writable `Name`, `Context`, `TaskType`, and `TaskSubType` properties through `Genetec.Sdk.Entities.UserTask`, subject to permissions. `PrivateUserTask` exposes read-only properties.

## Sending a message

`SendMessage` displays a dialog on the Security Desk of a specific user or user group. The dialog remains visible until the operator dismisses it or the timeout expires.

ActionManager method signatures:

```csharp
void SendMessage(Guid recipient, string message, int timeout);
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `recipient` | `Guid` | The GUID of a user or user group. |
| `message` | `string` | The message text to display. |
| `timeout` | `int` | The number of seconds the message stays visible. Use `0` for no timeout; the operator must dismiss it manually. |

If a new message is sent while a previous message is still displayed, the previous message is closed and replaced.

```csharp
engine.ActionManager.SendMessage(userBGuid, "Incident reported in lobby. Check camera 12.", 30);
```

## Playing a sound

`PlaySound` plays a system sound on the Security Desk of a specific user or user group.

ActionManager method signatures:

```csharp
void PlaySound(Guid recipientId, Guid soundFileId);
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `recipientId` | `Guid` | The GUID of a user or user group. |
| `soundFileId` | `Guid` | The GUID of a sound file entity. |

## Toggling stream privacy protection

`ShowOriginalStreamsForAllTiles` and `ShowProtectedStreamsForAllTiles` switch all tiles in the active *Monitoring* task between original and privacy-protected video streams.

ActionManager method signatures:

```csharp
void ShowOriginalStreamsForAllTiles(Guid recipient);
void ShowOriginalStreamsForAllTiles(IEnumerable<Guid> recipients);

void ShowProtectedStreamsForAllTiles(Guid recipient);
void ShowProtectedStreamsForAllTiles(IEnumerable<Guid> recipients);
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `recipient` / `recipients` | `Guid` / `IEnumerable<Guid>` | The GUID of a user or user group. |

## See also

- [Connecting to Security Center](platform-sdk-getting-started): Engine setup, Application entities, the `ApplicationType` enumeration, authentication, and logging on to Security Center.
- [About the Engine entity cache](platform-sdk-entity-cache): How the Engine caches entity data locally.
