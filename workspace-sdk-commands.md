# About workspace commands

Commands simulate end-user actions in Security Desk and Config Tool. When a user clicks a button, presses a keyboard shortcut, or selects a contextual menu item, the application executes a command. Calling `Execute` or `ExecuteAsync` programmatically triggers the exact same code path as user-initiated actions.

The command system enables modules to:
- Intercept and customize user-initiated operations
- Monitor user actions for logging and auditing
- Programmatically trigger UI operations like displaying entities in tiles

> [!IMPORTANT]
> For entity operations like unlocking doors, acknowledging alarms, or controlling PTZ cameras, use the Platform SDK or Media SDK instead of commands. Commands are designed for UI-level operations, not direct entity manipulation.

## How workspace commands work

Commands go through distinct phases when evaluated or executed:

Evaluation flow:
1. `Evaluating` event is raised (can cancel evaluation)
2. Command evaluates whether it can execute
3. `Evaluated` event is raised with `CanExecute` result

Execution flow:
1. `Executing` event is raised (can cancel execution)
2. If not cancelled, command executes
3. `Executed` event is raised

The `Invalidated` event is raised when a command's state changes due to context changes, such as a different entity being selected or privileges being modified.

## Command

The `Command` class represents an executable operation:

| Member | Type | Description |
|--------|------|-------------|
| `Id` | Guid | Command identifier |
| `Name` | string | Command name |
| `Icon` | ImageSource | Command icon (may be null) |

## CommandManager

Access the command manager through `Workspace.Commands`:

| Method | Description |
|--------|-------------|
| `this[Guid]` | Get command by ID |
| `Evaluate(Guid, object)` | Trigger command evaluation; read the result from the `Evaluated` event through `EvaluatedEventArgs.CanExecute` |
| `Execute(Guid, object)` | Start command execution. The call returns without waiting for the command to finish; use `ExecuteAsync` when you need to await completion. |
| `ExecuteAsync(Guid, object, CancellationToken)` | Execute command asynchronously |

## Command events

The command manager exposes events for monitoring command activity:

| Event | Event args | Description |
|-------|------------|-------------|
| `Evaluating` | `CommandCancelExecutionEventArgs` | Raised before command evaluation |
| `Evaluated` | `EvaluatedEventArgs` | Raised after command evaluation |
| `Executing` | `CommandCancelExecutionEventArgs` | Raised before command execution |
| `Executed` | `ExecutedEventArgs` | Raised after command execution |
| `Invalidated` | `CommandEventArgs` | Raised when command state changes |

### Subscribing to events

```csharp
Workspace.Commands.Executing += (sender, args) =>
{
    // Log command execution
    Log($"Executing command: {args.Command.Id}");
};

Workspace.Commands.Executed += (sender, args) =>
{
    // Handle post-execution
};
```

## Command categories

Commands operate on different targets:

| Category | What it operates on | Example |
|----------|---------------------|---------|
| UI commands | Tiles, monitors, layouts | `SelectTile`, `ToggleExpandTile` |
| Display commands | Shows entity content in tiles | `DisplayEntity` |
| Content commands | Content in the selected tile | `PlayPause`, `SetPlaybackSpeed` |
| Entity commands | Entity state (server-side) | `UnlockDoor`, `ToggleRecording` |
| Page context commands | Current page selection | `AckAlarm` |

**Entity commands** perform server-side operations. For programmatic entity operations, use the Platform SDK or Media SDK instead.

## Command parameters

Commands receive parameters in different ways:

**Explicit parameters** - `Guid` (entity) or `int` (tile number, logical ID):
- `DisplayEntity` - entity `Guid` or logical ID (`int`)
- `SelectTile` - tile number (`int`)
- Door and camera commands - entity `Guid`

**UI context** - Many commands operate on the current UI state without explicit parameters:
- `AckAlarm` - selected alarms in the alarm monitoring page
- `PlayPause` - video in the currently selected tile
- PTZ commands - camera in the currently selected tile

When intercepting commands, use the `Entities` property on `CommandExecutionEntitiesEventArgs` to access resolved entity GUIDs.

## Retrieving commands

Access registered commands by ID:

```csharp
var command = Workspace.Commands[commandId];
if (command != null)
{
    var name = command.Name;
    var icon = command.Icon;
}
```

## Intercepting commands

The `Executing` event provides the ability to intercept and cancel commands before they execute. This enables custom workflow control, validation, or replacement of default behavior.

### CommandCancelExecutionEventArgs

The `Executing` event provides `CommandCancelExecutionEventArgs`:

| Member | Type | Description |
|----------|------|-------------|
| `Command` | Command | The command being executed |
| `Parameter` | object | The parameter passed to the command |
| `Cancel` | bool | Set to true to cancel execution |

### Getting entity GUIDs from parameters

When intercepting entity-related commands, use `CommandExecutionEntitiesEventArgs` to access the resolved entity GUIDs:

```csharp
private void OnCommandExecuting(object sender, CommandCancelExecutionEventArgs e)
{
    if (e is CommandExecutionEntitiesEventArgs entityArgs)
    {
        IList<Guid> entities = entityArgs.Entities;
        // Process the entity GUIDs
    }
}
```

The `Entities` property returns an `IList<Guid>` containing the entity GUIDs extracted from the command parameter.

### Intercepting a command

```csharp
public override void Load()
{
    Workspace.Commands.Executing += OnCommandExecuting;
}

public override void Unload()
{
    Workspace.Commands.Executing -= OnCommandExecuting;
}

private void OnCommandExecuting(object sender, CommandCancelExecutionEventArgs e)
{
    if (e.Command.Id == WorkspaceCommands.AckAlarm)
    {
        e.Cancel = true;  // Prevent default acknowledgment
        HandleAlarmAcknowledgment();  // Custom handling
    }
}
```

### WorkspaceCommands

The `Genetec.Sdk.Workspace.Commands.WorkspaceCommands` class contains GUIDs for all built-in commands. Use these constants to identify commands when intercepting:

```csharp
if (e.Command.Id == WorkspaceCommands.AckAlarm)
{
    // User is acknowledging an alarm
}
```

The class includes commands for alarms, video playback, PTZ controls, doors, recording, tiles, intrusion areas, tasks, and tools. Browse the class in your IDE to see all available command identifiers.

### Accessing page context

Some commands require specific page context. Cast the active page to access page-specific data:

```csharp
private void OnCommandExecuting(object sender, CommandCancelExecutionEventArgs e)
{
    if (e.Command.Id != WorkspaceCommands.AckAlarm) return;

    if (Workspace.ActiveMonitor.ActivePage is AlarmMonitoringPage alarmPage)
    {
        var alarms = alarmPage.GetSelectedActiveAlarmsAsync().Result;
        // Process selected alarms
    }
}
```

For a complete example, see the [CommandManagerSample](https://github.com/Genetec/DAP/tree/main/Samples/Workspace%20SDK/CommandManagerSample) on GitHub.

## Commands vs SDK

The command system is designed for UI-level operations. For programmatic operations, use the appropriate SDK:

| Operation | Command system | SDK |
|-----------|----------------|-----|
| Unlock door | UI button/shortcut triggers `UnlockDoor` | Platform SDK: `Engine.ActionManager.UnlockDoor(doorGuid)` |
| Acknowledge alarm | UI button triggers `AckAlarm` on selection | Platform SDK: `Engine.AlarmManager.AcknowledgeAlarm(...)` |
| Start recording | UI button triggers `ToggleRecording` | Platform SDK: `Engine.ActionManager.StartRecording(...)` |
| PTZ control | Keyboard/joystick triggers `PtzPanLeft`, etc. | Media SDK: initialize `PtzCoordinatesManager`, then call `ControlPtz(PtzCommandType, int, int)` |

Use commands for: Intercepting user actions and triggering UI operations (display entity, select tile).

Use Platform SDK or Media SDK for: Programmatic entity operations.

## See also

- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About pages](workspace-sdk-pages): Custom pages displayed in monitor windows.
- [About contextual actions](workspace-sdk-contextual-actions): Right-click contextual actions and action groups.
- [About workspace services](workspace-sdk-services): Built-in workspace services and how to consume them.
