# Receiving actions

The Security Center SDK allows applications to receive actions directed at entities. Actions are commands that tell an entity to do something, such as triggering an output relay or arming a zone.

> [!NOTE]
> Actions are commands directed at entities. For notifications that something already happened (a door opened, an alarm triggered), see [Working with events](platform-sdk-events). To send commands to entities from your application rather than receive them, use the methods on `Engine.ActionManager`.

## Action subscription

Subscribe to actions using `Engine.ActionReceived`:

```csharp
private void Initialize()
{
    engine.ActionReceived += OnActionReceived;
}

private void OnActionReceived(object sender, ActionReceivedEventArgs e)
{
    Console.WriteLine($"Action received: {e.ActionType} at {e.Timestamp}");
    Console.WriteLine($"Recipient: {e.Action.Recipient}");
}
```

## Action routing

Actions are received when:
- The target entity is loaded in the engine's entity cache.
- Your application has subscribed to `ActionReceived`.

The `ActionReceived` event notifies you when actions are directed at entities you have loaded. This is used for monitoring what actions are being executed in the system.

## Handling specific action types

Cast the `Action` property to specific action classes:

```csharp
private void OnActionReceived(object sender, ActionReceivedEventArgs e)
{
    switch (e.ActionType)
    {
        case ActionType.TriggerOutput:
            var triggerAction = e.Action as TriggerOutputAction;
            Console.WriteLine($"Output behavior: {triggerAction?.OutputBehavior}");
            break;
        case ActionType.ArmZone:
            var armAction = e.Action as ArmZoneAction;
            Console.WriteLine($"Arming zone: {armAction?.Recipient}");
            break;
    }
}
```

## ActionReceivedEventArgs properties

| Property | Type | Description |
|----------|------|-------------|
| `ActionType` | `ActionType` | The type of action received |
| `Action` | `Action` | The action object with details |
| `Timestamp` | `DateTime` | When the action was triggered (UTC) |

## Action object properties

The `Action` base class provides:

| Property | Type | Description |
|----------|------|-------------|
| `Type` | `ActionType` | The action type |
| `Recipient` | `Guid` | Target entity GUID |
| `AllRecipients` | `IEnumerable<Guid>` | All target entity GUIDs (for multi-recipient actions) |
| `Schedule` | `Guid` | Associated schedule GUID |
| `SourceEvent` | `Event` | The event that triggered this action (if applicable) |

## Action types

Commonly used action classes:

| Class | Description |
|-------|-------------|
| `TriggerOutputAction` | Trigger an output relay |
| `ArmZoneAction` | Arm a zone |
| `DisarmZoneAction` | Disarm a zone |
| `ArmIntrusionAreaAction` | Arm an intrusion area |
| `DisarmIntrusionAreaAction` | Disarm an intrusion area |
| `ExecuteMacroAction` | Execute a macro |
| `SetThreatLevelAction` | Set threat level |
| `BypassInputAction` | Bypass an input |
| `UnbypassInputAction` | Remove input bypass |

## Loading entities to receive actions

You only receive actions for entities loaded in the engine's entity cache. See [Subscribing to events](platform-sdk-events) for details on loading entities.

## Unsubscribing from actions

Remove action handlers during disposal:

```csharp
protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        engine.ActionReceived -= OnActionReceived;
    }
    base.Dispose(disposing);
}
```

## See also

- [Working with events](platform-sdk-events): Subscribing to system events from the Platform SDK.
- [About the Platform SDK](platform-sdk-overview): SDK assemblies and the `Engine` class.
