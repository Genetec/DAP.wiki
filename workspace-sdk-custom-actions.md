# About custom actions

Custom actions add module-defined actions to Security Center's event-to-action system. They appear alongside built-in actions in event-to-action rules, hot actions, scheduled tasks, and other automation contexts. Creating a custom action requires two classes:

* `CustomActionBuilder` - registered as a component, acts as a factory that creates the action's configuration view
* `CustomActionView` - provides the user interface for configuring the action

Use custom actions when you need to trigger operations that Security Center does not natively support as part of its automation rules. Examples include:

* Sending a command to a third-party lighting or HVAC system when an event occurs
* Triggering an external notification service (SMS, paging system) through event-to-action rules
* Executing a custom workflow in an enterprise system when a threat level changes

## How custom actions work

1. The module registers a `CustomActionBuilder` with the workspace during `Load`
2. When an operator configures an automation rule, the system calls `IsSupported()` with a `CustomActionContext` containing the action type and usage context
3. If supported, the system calls `CreateView()` to obtain a `CustomActionView`
4. The system calls `Initialize()` on the view, providing the workspace
5. The view receives context through its `Usage`, `SourceEntityType`, and `TriggerEvent` properties
6. If restoring a previously saved action, the system calls `Deserialize()` with the stored configuration string
7. The operator configures the action through the view's interface
8. When the configuration changes, the view calls `OnModified()` to notify the system
9. When the operator saves, the system calls `Serialize()` to persist the action's configuration
10. When the configuration dialog closes, the system calls `Dispose()` on the view

## CustomActionBuilder

Inherit from `CustomActionBuilder` and implement the abstract members:

```csharp
public class MyActionBuilder : CustomActionBuilder
{
    public override Guid CustomActionType =>
        new Guid("A1B2C3D4-E5F6-7890-ABCD-EF1234567890");

    public override CustomActionView CreateView()
    {
        return new MyActionView();
    }
}
```

### CustomActionBuilder members

| Member | Kind | Description |
|--------|------|-------------|
| `CustomActionType` | Property (abstract) | Unique identifier for this custom action type. Also used as the component's `UniqueId`. |
| `Priority` | Property (virtual) | Display order when multiple custom actions are available. Lower values appear first. Defaults to `int.MaxValue`. |
| `IsSupported(CustomActionContext)` | Method (virtual) | Return `true` when the action is available in the given context. Defaults to `true`. |
| `CreateView()` | Method (abstract) | Create and return a new `CustomActionView` instance for configuring the action. |

### CustomActionContext

The context passed to `IsSupported` provides:

| Property | Type | Description |
|----------|------|-------------|
| `ActionType` | Guid | The custom action's type identifier. |
| `Usage` | ActionUsage | Where the action is being configured. |

### ActionUsage

The `ActionUsage` flags enum indicates where the action is used:

| Value | Description |
|-------|-------------|
| `Event2Action` | Event-to-action rules. |
| `HotAction` | Hot actions triggered by operators. |
| `ScheduledTasks` | Scheduled task automation. |
| `ThreatLevel` | Threat level responses. |
| `All` | All contexts. |

## CustomActionView

Inherit from `CustomActionView` to create the configuration interface:

```csharp
public class MyActionView : CustomActionView
{
    public MyActionView()
    {
        ActionName = "My Custom Action";
        ActionDescription =
            "Performs a custom operation.";
    }

    public override void Initialize(Workspace workspace)
    {
        base.Initialize(workspace);
        // Set up the configuration controls
    }

    protected internal override string Serialize()
    {
        // Return the action's configuration as a string
        return m_targetId.ToString();
    }

    protected internal override void Deserialize(
        string payload)
    {
        // Restore the configuration from the string
        if (Guid.TryParse(payload, out var id))
        {
            m_targetId = id;
        }
    }
}
```

### CustomActionView members

| Member | Kind | Description |
|--------|------|-------------|
| `ActionName` | Property | Display name for the action in the user interface. |
| `ActionDescription` | Property | Description text for the action in the user interface. |
| `IsStateValid` | Property (virtual) | Whether the action's configuration is valid. Defaults to `true`. |
| `Recipients` | Property | The list of action recipients as an `ObservableCollection<Guid>`. |
| `SourceEntityType` | Property | The source entity type that triggers the action. |
| `TriggerEvent` | Property | The event type that triggers the action. |
| `Usage` | Property | The context in which the action is configured. |
| `Workspace` | Property | The workspace instance. Available after `Initialize` is called. |
| `Initialize(Workspace)` | Method (virtual) | Initialize the view with the workspace. Call `base.Initialize` first. |
| `Serialize()` | Method (protected virtual) | Return a string representing the action's configuration. |
| `Deserialize(string)` | Method (protected virtual) | Restore the action's configuration from a previously serialized string. |
| `OnModified()` | Method (protected) | Call this when the action's configuration changes to notify the system to save. |
| `Dispose()` | Method (virtual) | Release resources used by the view. |

## Registering a custom action builder

> [!NOTE]
> This component does not require an [SDK certificate](workspace-sdk-certificates).

Register the builder in your module's `Load` method:

```csharp
public override void Load()
{
    m_actionBuilder = new MyActionBuilder();
    m_actionBuilder.Initialize(Workspace);
    Workspace.Components.Register(m_actionBuilder);
}

public override void Unload()
{
    if (m_actionBuilder != null)
    {
        Workspace.Components.Unregister(m_actionBuilder);
    }
}
```
