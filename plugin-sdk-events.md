# About plugin event handling

Plugins receive operational Security Center events through `Engine.EventReceived` and actions through `Engine.ActionReceived`. This page covers the plugin-specific subscription and handling patterns for those notifications.

For the general operational event model, see [Working with Security Center events](platform-sdk-events). To detect entity configuration, relationship, or lifecycle changes, see [Detecting entity changes](platform-sdk-detecting-entity-changes). For actions, see [Receiving actions](platform-sdk-actions).

## Event subscription methods

Plugins have two ways to declare which events they want to receive:

### SupportedEventSubscription property

Override `SupportedEventSubscription` to declaratively specify event types at the class level:

```csharp
public class MyPlugin : Plugin
{
    public override List<EventType> SupportedEventSubscription => new List<EventType>
    {
        EventType.AccessGranted,
        EventType.AccessRefused,
        EventType.DoorOpenedForTooLong,
        EventType.DoorOpenWhileLockSecure
    };

    protected override void OnPluginLoaded()
    {
        Engine.EventReceived += OnEventReceived;
    }

    private void OnEventReceived(object sender, EventReceivedEventArgs e)
    {
        // Handle events
        Logger.TraceDebug($"Event received: {e.EventType} from {e.SourceGuid}");
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            Engine.EventReceived -= OnEventReceived;
        }
    }
}
```

#### When to use
- Event types are known at compile time
- Event subscription does not change during plugin lifetime
- Cleaner separation between declaration and handling

### Engine.SetEventFilter method

Use `Engine.SetEventFilter()` for dynamic event subscription in `OnPluginLoaded()`:

```csharp
protected override void OnPluginLoaded()
{
    // Set event filter dynamically
    Engine.SetEventFilter(new List<EventType>
    {
        EventType.AccessGranted,
        EventType.AccessRefused,
        EventType.DoorOpenedForTooLong
    });

    Engine.EventReceived += OnEventReceived;
}
```

#### When to use
- Event types depend on configuration
- Event subscription changes at runtime
- Need to add or remove event types dynamically

### Event filter methods

The Engine provides several methods for managing event filters:

| Method | Description |
|--------|-------------|
| `SetEventFilter(IEnumerable<EventType>)` | Sets the event filter, replacing previous filters |
| `AddToEventFilter(EventType)` | Adds a single event type to the current filter |
| `RemoveFromEventFilter(EventType)` | Removes a single event type from the current filter |
| `GetEventFilter()` | Returns the current list of filtered event types |
| `ClearEventFilter()` | Clears the filter to receive all events |

Clearing the filter, passing an empty collection to `SetEventFilter`, or removing the last event type with `RemoveFromEventFilter` causes the plugin to receive events of every type. In contrast, an empty `SupportedEventSubscription` means the plugin receives no events at initialization. To stop your event handler from processing events, unsubscribe it from `Engine.EventReceived`.

```csharp
// Add event type based on configuration
if (config.MonitorDoorEvents)
{
    Engine.AddToEventFilter(EventType.DoorOpenedForTooLong);
    Engine.AddToEventFilter(EventType.DoorOpenWhileLockSecure);
}

// Remove event type when no longer needed
Engine.RemoveFromEventFilter(EventType.DoorOpenedForTooLong);

// Get current filter
List<EventType> currentFilter = Engine.GetEventFilter();
```

### SupportedEventSubscription versus SetEventFilter

Understanding when to use each approach:

#### SupportedEventSubscription (property override)
- Read by the plugin host at initialization time
- Sets the initial event filter before `OnPluginLoaded()` runs
- Cannot be changed at runtime
- Returns an empty list by default, so no events are received at initialization
- Best for static, known event types

#### SetEventFilter (Engine method)
- Called at runtime, typically in `OnPluginLoaded()`
- Replaces any events set by `SupportedEventSubscription`
- Can be modified throughout plugin lifetime
- Best for dynamic, configuration-driven subscriptions

#### How they interact

```csharp
public class MyPlugin : Plugin
{
    // 1. Plugin host reads this at initialization
    //    Sets initial filter to AccessGranted, AccessRefused
    public override List<EventType> SupportedEventSubscription => new List<EventType>
    {
        EventType.AccessGranted,
        EventType.AccessRefused
    };

    protected override void OnPluginLoaded()
    {
        // 2. This REPLACES the initial filter (not adds to it)
        //    Now only receiving DoorOpenedForTooLong events
        Engine.SetEventFilter(new List<EventType>
        {
            EventType.DoorOpenedForTooLong
        });

        // 3. Use AddToEventFilter to ADD to current filter
        Engine.AddToEventFilter(EventType.DoorOpenWhileLockSecure);
        // Now receiving: DoorOpenedForTooLong, DoorOpenWhileLockSecure

        Engine.EventReceived += OnEventReceived;
    }
}
```

#### Recommendations
- Use `SupportedEventSubscription` when event types are fixed and known at compile time
- Use `SetEventFilter()` when event types depend on configuration or change at runtime
- Do not use both unless you intend for `SetEventFilter()` to override `SupportedEventSubscription`
- Use `AddToEventFilter()` to extend the current filter without replacing it

## Receiving events

After the plugin registers its subscriptions, handle incoming events through the engine callback and dispatch them based on the event type.

### EventReceived handler

Subscribe to `Engine.EventReceived` to receive events:

```csharp
protected override void OnPluginLoaded()
{
    Engine.SetEventFilter(new List<EventType>
    {
        EventType.AccessGranted,
        EventType.AccessRefused
    });

    Engine.EventReceived += OnEventReceived;
}

private void OnEventReceived(object sender, EventReceivedEventArgs e)
{
    switch (e.EventType)
    {
        case EventType.AccessGranted:
            HandleAccessGranted(e);
            break;

        case EventType.AccessRefused:
            HandleAccessRefused(e);
            break;
    }
}

protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        Engine.EventReceived -= OnEventReceived;
    }
}
```

### EventReceivedEventArgs properties

| Property | Type | Description |
|----------|------|-------------|
| `EventType` | `EventType` | The type of event received |
| `SourceGuid` | `Guid` | The entity GUID that generated the event |
| `Timestamp` | `DateTime` | When the event occurred (UTC) |
| `GroupId` | `Guid` | Context identifier for grouping related events |
| `Event` | `Event` | The underlying Event object with additional data |

### Specialized event args

Cast `EventReceivedEventArgs` to specialized types for specific event data:

```csharp
private void OnEventReceived(object sender, EventReceivedEventArgs e)
{
    if (e is LicensePlateReadEventArgs lprEvent)
    {
        Logger.TraceDebug($"License plate read: {lprEvent.Context} at {lprEvent.SourceGuid}");
    }
    else if (e is CustomEventReceivedEventArgs customEvent)
    {
        Logger.TraceDebug($"Custom event: {customEvent.CustomEventId}, Message: {customEvent.Message}");
    }
    else if (e is AlarmTriggeredRoutableEventArgs alarmEvent)
    {
        Logger.TraceDebug($"Alarm triggered: {alarmEvent.AlarmEvent.AlarmGuid}");
    }
}
```

## Receiving actions

Plugins can also receive actions sent to them or their owned entities.

### ActionReceived handler

```csharp
protected override void OnPluginLoaded()
{
    Engine.ActionReceived += OnActionReceived;
}

private void OnActionReceived(object sender, ActionReceivedEventArgs e)
{
    Logger.TraceDebug($"Action received: {e.ActionType}");

    switch (e.ActionType)
    {
        case ActionType.TriggerAlarm:
            HandleTriggerAlarm(e);
            break;

        case ActionType.CustomAction:
            if (e.Action is CustomAction customAction)
            {
                HandleCustomAction(customAction);
            }
            break;
    }
}

protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        Engine.ActionReceived -= OnActionReceived;
    }
}
```

## Threading considerations

Event handlers are called on the engine thread, making it safe to perform Engine operations directly:

```csharp
private void OnEventReceived(object sender, EventReceivedEventArgs e)
{
    // Safe to access Engine directly - we're on the engine thread
    var entity = Engine.GetEntity(e.SourceGuid);

    Logger.TraceDebug($"Event {e.EventType} from {entity.Name}");
}
```

### Offloading long-running work

Run time-consuming operations, such as network calls and file I/O, on a background thread:

```csharp
private void OnEventReceived(object sender, EventReceivedEventArgs e)
{
    // Capture event data
    var eventData = new EventData
    {
        EventType = e.EventType,
        SourceGuid = e.SourceGuid,
        Timestamp = e.Timestamp
    };

    // Process on background thread
    Task.Run(async () =>
    {
        // Long-running operation (network, database, and so on)
        await SendToExternalSystemAsync(eventData);

        // Queue entity updates back to engine thread
        Engine.QueueUpdate(() =>
        {
            ModifyPluginState(new PluginStateEntry("LastEvent",
                $"Processed {eventData.EventType} at {DateTime.UtcNow}"));
        });
    });
}
```

## Event-processing excerpt

This excerpt illustrates event subscriptions and queued processing. It omits the required `OnQueryReceived` override, and `SendToExternalSystemAsync` simulates a network call. Complete these methods before using the example as a plugin.

```csharp
public class AccessMonitorPlugin : Plugin
{
    private readonly ConcurrentQueue<AccessEvent> m_eventQueue = new();
    private CancellationTokenSource m_cancellation;
    private Task m_processingTask;

    // Declaratively specify supported events
    public override List<EventType> SupportedEventSubscription => new List<EventType>
    {
        EventType.AccessGranted,
        EventType.AccessRefused,
        EventType.DoorOpenedForTooLong,
        EventType.DoorOpenWhileLockSecure
    };

    protected override void OnPluginLoaded()
    {
        Engine.EventReceived += OnEventReceived;
        Engine.ActionReceived += OnActionReceived;

        ModifyPluginState(new PluginStateEntry("Status", "Monitoring access events"));
    }

    protected override void OnPluginStart()
    {
        // Start background processor
        m_cancellation = new CancellationTokenSource();
        m_processingTask = Task.Run(() => ProcessEventsAsync(m_cancellation.Token));
    }

    private void OnEventReceived(object sender, EventReceivedEventArgs e)
    {
        // Quick processing on engine thread
        var accessEvent = new AccessEvent
        {
            EventType = e.EventType,
            SourceGuid = e.SourceGuid,
            Timestamp = e.Timestamp
        };

        // Queue for background processing
        m_eventQueue.Enqueue(accessEvent);
    }

    private void OnActionReceived(object sender, ActionReceivedEventArgs e)
    {
        Logger.TraceDebug($"Action received: {e.ActionType}");
    }

    private async Task ProcessEventsAsync(CancellationToken cancel)
    {
        while (!cancel.IsCancellationRequested)
        {
            if (m_eventQueue.TryDequeue(out var accessEvent))
            {
                try
                {
                    await SendToExternalSystemAsync(accessEvent);
                }
                catch (Exception ex)
                {
                    Logger.TraceError(ex, "Failed to process event");
                }
            }
            else
            {
                await Task.Delay(100, cancel);
            }
        }
    }

    private async Task SendToExternalSystemAsync(AccessEvent accessEvent)
    {
        // Send to external system
        await Task.Delay(10); // Simulated network call
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            Engine.EventReceived -= OnEventReceived;
            Engine.ActionReceived -= OnActionReceived;

            m_cancellation?.Cancel();
        }
    }
}

public class AccessEvent
{
    public EventType EventType { get; set; }
    public Guid SourceGuid { get; set; }
    public DateTime Timestamp { get; set; }
}
```

## See also

- [Receiving actions](platform-sdk-actions): Receiving actions directed at entities.
- [Plugin SDK threading](plugin-sdk-threading): Engine thread, QueueUpdate, and async patterns for plugins.
- [Plugin SDK lifecycle](plugin-sdk-lifecycle): Plugin initialization, startup, and disposal phases.
- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture, lifecycle, and components.
