# Creating timeline providers

Timeline providers supply event data for Security Desk's timeline visualizations. Custom providers can display access control events, analytics data, or any time-series information alongside video playback.

## TimelineProviderBuilder

Create a timeline provider by inheriting from `TimelineProviderBuilder`:

```csharp
public sealed class AccessControlTimelineProviderBuilder : TimelineProviderBuilder
{
    public override string Name => "Access Control Provider";
    public override string Title => "Access Control Events";
    public override Guid UniqueId => new Guid("...");

    public override TimelineProvider CreateProvider()
    {
        var provider = new AccessControlTimelineProvider();
        provider.Initialize(Workspace);
        return provider;
    }
}
```

### TimelineProviderBuilder API

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string | Component name |
| `Title` | string | Display title in UI |
| `UniqueId` | Guid | Unique identifier |
| `CreateProvider()` | TimelineProvider | Factory method for provider instances |

## TimelineProvider

The `TimelineProvider` class supplies timeline events. Implement event querying and real-time updates.

### Creating a provider

```csharp
public sealed class AccessControlTimelineProvider : TimelineProvider
{
    public override void Initialize(Workspace workspace)
    {
        base.Initialize(workspace);
        SubscribeToEvents();
    }

    private void SubscribeToEvents()
    {
        Workspace.Sdk.EventReceived += OnEventReceived;
    }

    private void OnEventReceived(object sender, EventReceivedEventArgs e)
    {
        if (IsAccessControlEvent(e.EventType))
        {
            var timelineEvent = CreateTimelineEvent(e);
            RaiseEventAdded(timelineEvent);
        }
    }
}
```

## Timeline events

Create custom event types for display on the timeline:

```csharp
public class AccessTimelineEvent : TimelineEvent
{
    public Guid CardholderGuid { get; set; }
    public string CardholderName { get; set; }
    public AccessResult Result { get; set; }
}
```

### Event properties

Timeline events include:

| Property | Description |
|----------|-------------|
| `Timestamp` | When the event occurred |
| `EntityGuid` | Related entity |
| `Duration` | Event duration (optional) |

## Registering providers

Register the builder in your module:

```csharp
public override void Load()
{
    _builder = new AccessControlTimelineProviderBuilder();
    _builder.Initialize(Workspace);
    Workspace.Components.Register(_builder);
}

public override void Unload()
{
    if (_builder != null)
    {
        Workspace.Components.Unregister(_builder);
        _builder = null;
    }
}
```

## Querying historical events

Use the Platform SDK to query historical events for the timeline:

```csharp
private async Task<IList<TimelineEvent>> QueryEventsAsync(DateTime start, DateTime end)
{
    var query = Workspace.Sdk.ReportManager.CreateReportQuery(
        ReportType.AccessControlEvent);
    query.TimeRange.SetTimeRange(start, end);

    var results = await query.QueryAsync();
    return ConvertToTimelineEvents(results);
}
```

See [Events and Actions](platform-sdk-events-and-actions) for Platform SDK event handling.

## Real-time updates

Subscribe to Platform SDK events for real-time timeline updates:

```csharp
public override void Initialize(Workspace workspace)
{
    base.Initialize(workspace);
    Workspace.Sdk.EventReceived += OnEventReceived;
}

private void OnEventReceived(object sender, EventReceivedEventArgs e)
{
    if (ShouldDisplayEvent(e.EventType))
    {
        var timelineEvent = CreateEvent(e);
        RaiseEventAdded(timelineEvent);
    }
}

protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        Workspace.Sdk.EventReceived -= OnEventReceived;
    }
    base.Dispose(disposing);
}
```

## Custom event views

Create custom WPF views for timeline events to control their appearance:

```csharp
public class AccessTimelineEventView : UserControl
{
    public AccessTimelineEventView(AccessTimelineEvent evt)
    {
        // Build custom visualization
    }
}
```

## Multiple providers

Register multiple providers for different event types:

```csharp
public override void Load()
{
    // Access control events
    _accessBuilder = new AccessControlTimelineProviderBuilder();
    _accessBuilder.Initialize(Workspace);
    Workspace.Components.Register(_accessBuilder);

    // Analytics events
    _analyticsBuilder = new AnalyticsTimelineProviderBuilder();
    _analyticsBuilder.Initialize(Workspace);
    Workspace.Components.Register(_analyticsBuilder);
}
```

> For a complete example, see TimelineProvider in the SDK samples.
