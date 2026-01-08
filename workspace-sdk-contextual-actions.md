# Creating contextual actions

Contextual actions appear in right-click context menus throughout Security Desk and Config Tool. They provide context-sensitive operations for entities, tiles, maps, and other UI elements.

## ContextualAction base class

Create a contextual action by inheriting from `Genetec.Sdk.Workspace.ContextualAction.ContextualAction`:

```csharp
public class MyAction : ContextualAction
{
    public override Guid Id => new Guid("...");

    public override bool CanExecute(ContextualActionContext context) => true;

    public override bool Execute(ContextualActionContext context)
    {
        // Perform action
        return true; // Return true on success
    }
}
```

### ContextualAction API

| Member | Type | Description |
|--------|------|-------------|
| `Id` | Guid (abstract) | Unique action identifier |
| `Group` | Guid (virtual) | Action group identifier |
| `Priority` | int (virtual) | Sort priority (lower values appear first) |
| `Name` | string (virtual) | Display name |
| `Icon` | ImageSource (virtual) | Menu icon |
| `Workspace` | Workspace | Workspace instance |

### Abstract methods

| Method | Returns | Description |
|--------|---------|-------------|
| `CanExecute(ContextualActionContext)` | bool | Return true if action is available |
| `Execute(ContextualActionContext)` | bool | Perform the action, return true on success |

## Context types

The `ContextualActionContext` parameter indicates where the action was invoked. Check the context type to access relevant data.

### ConfigurationContextualActionContext

Actions in Config Tool configuration panels.

| Property | Description |
|----------|-------------|
| `Entity` | The entity being configured |

### AddEntityContextualActionContext

Actions when adding new entities.

### EntityBrowserContextualActionContext

Actions in entity browser dialogs and lists.

| Property | Description |
|----------|-------------|
| `SelectedEntities` | Currently selected entity GUIDs |

### MapContextualActionContext

Actions on map surfaces.

| Property | Description |
|----------|-------------|
| `MapId` | The map GUID |
| `Location` | Click location on map |
| `SelectedObjects` | Selected map objects |

### TileContextualActionContext

Actions on tiles in Security Desk.

| Property | Description |
|----------|-------------|
| `TileId` | Tile identifier |
| `ContentGuid` | Entity displayed in tile |

### SystemStatusContextualActionContext

Actions in system status displays.

## Registering actions

Register contextual actions using `IContextualActionsService`:

```csharp
public override void Load()
{
    var service = Workspace.Services.Get<IContextualActionsService>();

    var action = new MyAction();
    action.Initialize(Workspace);
    service.Register(action);
}
```

Unregister in `Unload`:

```csharp
public override void Unload()
{
    var service = Workspace.Services.Get<IContextualActionsService>();
    service.Unregister(_myAction);
}
```

## Action groups

Group related actions together using `ContextualActionGroup`:

```csharp
var group = new ContextualActionGroup
{
    Id = new Guid("..."),
    Name = "My Actions",
    Priority = 100
};

var service = Workspace.Services.Get<IContextualActionsService>();
service.Register(group);
```

Set your action's `Group` property to the group's ID:

```csharp
public override Guid Group => MyActionGroupId;
```

## Priority ordering

The `Priority` property controls menu ordering. Lower values appear before higher values. The default is `int.MaxValue`, placing actions at the end.

```csharp
public override int Priority => 10; // Appears near top
```

## Conditional availability

Use `CanExecute` to control when the action appears:

```csharp
public override bool CanExecute(ContextualActionContext context)
{
    if (context is TileContextualActionContext tileContext)
    {
        // Only show for camera tiles
        var entity = Workspace.Sdk.GetEntity(tileContext.ContentGuid);
        return entity?.EntityType == EntityType.Camera;
    }
    return false;
}
```

Return `false` to hide the action from the menu entirely.

## Accessing context data

Cast the context to the appropriate type to access specific properties:

```csharp
public override bool Execute(ContextualActionContext context)
{
    switch (context)
    {
        case TileContextualActionContext tile:
            return ProcessTile(tile.ContentGuid);
        case MapContextualActionContext map:
            return ProcessMapLocation(map.MapId, map.Location);
        case EntityBrowserContextualActionContext browser:
            return ProcessEntities(browser.SelectedEntities);
    }
    return false;
}
```

> For a complete example, see ContextualActionSample in the SDK samples.
