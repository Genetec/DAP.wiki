# About SDK events and actions

The Security Center SDK provides event and action mechanisms that allow applications to:
- **Subscribe to events** from entities in the system
- **Execute actions** on entities
- **Filter events** based on source, type, and other criteria

These features are available to all SDK applications (standalone applications, plugins, workspace modules, etc.).

## Events

### Event Subscription

Applications can subscribe to events using `Engine.EventReceived`:

```csharp
public class MyApplication
{
    private void Initialize()
    {
        Engine.EventReceived += OnEventReceived;
    }

    private void OnEventReceived(object sender, EventReceivedEventArgs e)
    {
        Console.WriteLine($"Event received: {e.EventType} from {e.SourceGuid}");

        // Check for specific event args types
        if (e is CustomEventReceivedEventArgs customEvent)
        {
            Console.WriteLine($"Custom event ID: {customEvent.CustomEventId}, Message: {customEvent.Message}");
        }
        else if (e is AlarmTriggeredRoutableEventArgs alarmEvent)
        {
            Console.WriteLine($"Alarm triggered: {alarmEvent.AlarmTriggeredEvent.Alarm}");
        }
    }
}
```

### Event Args Types

The `EventReceivedEventArgs` can be cast to specialized types for specific events:

- **CustomEventReceivedEventArgs** - Custom plugin-defined events (includes `CustomEventId` and `Message`)
- **AlarmTriggeredRoutableEventArgs** - Alarm trigger events (includes `AlarmTriggeredEvent`)
- **AccessRequestedEventArgs** - Access request events (includes `AccessPointGuid`, `CredentialGuid`)
- **CardholderAccessRequestedEventArgs** - Cardholder access events (includes `Cardholder`, `AccessPointGuid`)
- **LicensePlateReadEventArgs** - LPR read events
- **LicensePlateHitEventArgs** - LPR hit events
- **VideoAnalyticsEventArgs** - Video analytics events
- **HealthMonitoringEventEventArgs** - Health monitoring events
- And many others

The `EventReceivedEventArgs.Event` property provides access to the underlying `Event` object which contains additional data like `SourceEntity`, `Timestamp`, `Coordinates`, and `RelatedEntities`.

### Event Filtering

Applications only receive events for entities that are:
1. **Loaded in the Engine's entity cache** - The entity must be loaded via queries or explicit loading
2. **Subscribed to** - The application must have registered the `EventReceived` handler

```csharp
// Load entities to receive their events
var query = Engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Camera);
QueryCompletedEventArgs results = query.Query();

// Now events from these cameras will be received
Engine.EventReceived += OnEventReceived;
```

### EventReceivedEventArgs Properties

All event args expose common properties:

| Property | Type | Description |
|----------|------|-------------|
| `EventType` | `EventType` | The type identifier for the event |
| `SourceGuid` | `Guid` | The entity GUID that generated the event |
| `Timestamp` | `DateTime` | When the event occurred (UTC) |
| `GroupId` | `Guid` | Context identifier for grouping related events |
| `Event` | `Event` | The underlying Event object (may be null for some event types) |

### Event Object Properties

When `EventReceivedEventArgs.Event` is not null, it provides additional properties:

| Property | Type | Description |
|----------|------|-------------|
| `Type` | `EventType` | The event type |
| `SourceEntity` | `Guid` | The source entity GUID |
| `Timestamp` | `DateTime` | Event timestamp |
| `Coordinates` | `GeoCoordinate` | Geographic coordinates (if applicable) |
| `RelatedEntities` | `IEnumerable<Guid>` | Related entity GUIDs |
| `OfflinePeriod` | `OfflinePeriodType` | Indicates if event occurred during offline period |

## Actions

### Receiving Actions

Applications can receive actions directed at entities in their cache using `Engine.ActionReceived`:

```csharp
public class MyApplication
{
    private void Initialize()
    {
        Engine.ActionReceived += OnActionReceived;
    }

    private void OnActionReceived(object sender, ActionReceivedEventArgs e)
    {
        Console.WriteLine($"Action received: {e.ActionType} at {e.Timestamp}");
        Console.WriteLine($"Recipient: {e.Action.Recipient}");

        // Handle specific action types
        switch (e.ActionType)
        {
            case ActionType.TriggerOutput:
                var triggerAction = e.Action as TriggerOutputAction;
                Console.WriteLine($"Output state: {triggerAction?.State}");
                break;
            case ActionType.ArmZone:
                var armAction = e.Action as ArmZoneAction;
                Console.WriteLine($"Arming zone: {armAction?.Recipient}");
                break;
        }
    }
}
```

### Action Routing

Actions are only received by applications when:
1. **The target entity is loaded in the Engine's entity cache**
2. **The application has subscribed to `ActionReceived`**

The `ActionReceived` event notifies you when actions are directed at entities you have loaded. This is typically used for monitoring what actions are being executed in the system.

### ActionReceivedEventArgs Properties

| Property | Type | Description |
|----------|------|-------------|
| `ActionType` | `ActionType` | The type of action received |
| `Action` | `Action` | The action object with details |
| `Timestamp` | `DateTime` | When the action was triggered (UTC) |

### Action Object Properties

The `Action` base class provides:

| Property | Type | Description |
|----------|------|-------------|
| `Type` | `ActionType` | The action type |
| `Recipient` | `Guid` | Target entity GUID |
| `AllRecipients` | `IEnumerable<Guid>` | All target entity GUIDs (for multi-recipient actions) |
| `Schedule` | `Guid` | Associated schedule GUID |
| `SourceEvent` | `Event` | The event that triggered this action (if applicable) |

### Available Action Types

Some commonly used action classes:
- **TriggerOutputAction** - Trigger output relay
- **ArmZoneAction** / **DisarmZoneAction** - Zone arming control
- **ArmIntrusionAreaAction** / **DisarmIntrusionAreaAction** - Intrusion area control
- **ExecuteMacroAction** - Execute a macro
- **SetThreatLevelAction** - Set threat level
- **BypassInputAction** / **UnbypassInputAction** - Input bypass control

## Subscribing and unsubscribing

Register event handlers during initialization before loading entities, and remove them during disposal:

```csharp
protected override void Initialize()
{
    Engine.EventReceived += OnEventReceived;
    Engine.ActionReceived += OnActionReceived;

    // Now load entities
    LoadEntities();
}

protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        Engine.EventReceived -= OnEventReceived;
        Engine.ActionReceived -= OnActionReceived;
    }
    base.Dispose(disposing);
}
```

## Loading entities to receive events

Only entities loaded in the Engine's cache generate events for your application:

```csharp
// Load specific entities by GUID
var query = (EntityConfigurationQuery)Engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
foreach (var entityGuid in myEntitiesToMonitor)
{
    query.EntityGuids.Add(entityGuid);
}
query.Query();

// Or load all entities of a type
var query2 = (EntityConfigurationQuery)Engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query2.EntityTypeFilter.Add(EntityType.Door);
query2.Query();
```
