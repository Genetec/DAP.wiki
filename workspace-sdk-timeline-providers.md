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
        return new AccessControlTimelineProvider(Workspace);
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
    private readonly Workspace _workspace;

    public AccessControlTimelineProvider(Workspace workspace)
    {
        _workspace = workspace;
        _workspace.Sdk.EventReceived += OnEventReceived;
    }

    public override void Query(ContentGroup contentGroup, DateTime startTime, DateTime endTime)
    {
        // Query historical events for the time range
        var events = QueryAccessEvents(startTime, endTime);
        InsertEvents(events);
        OnQueryCompleted();
    }

    private void OnEventReceived(object sender, EventReceivedEventArgs e)
    {
        if (IsAccessControlEvent(e.EventType))
        {
            var timelineEvent = CreateTimelineEvent(e);
            InsertEvent(timelineEvent);
        }
    }
}
```

### TimelineProvider API

| Method | Description |
|--------|-------------|
| `Query(ContentGroup, DateTime, DateTime)` | Abstract method to query events for time range |
| `InsertEvent(TimelineEvent)` | Add a single event to the timeline |
| `InsertEvents(IEnumerable<TimelineEvent>)` | Add multiple events to the timeline |
| `RemoveEvent(TimelineEvent)` | Remove an event from the timeline |
| `ClearCache()` | Clear all cached events |
| `OnQueryCompleted()` | Signal that query is complete |

## Timeline events

Create custom event types for display on the timeline:

```csharp
public class AccessTimelineEvent : TimelineEvent
{
    public AccessTimelineEvent(DateTime timestamp) : base(timestamp)
    {
    }

    public Guid CardholderGuid { get; set; }
    public string CardholderName { get; set; }
    public AccessResult Result { get; set; }
}
```

### TimelineEvent base class

The `TimelineEvent` base class provides:

| Property | Type | Description |
|----------|------|-------------|
| `Timestamp` | DateTime | When the event occurred (required, set via constructor) |
| `Priority` | int | Display priority, higher values appear topmost (default: 0) |

| Method | Description |
|--------|-------------|
| `GetVisual(Rect, double)` | Abstract method to create the visual representation |

Custom properties like `EntityGuid` or `Duration` should be added to your derived class.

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
    var query = (CardholderActivityQuery)Workspace.Sdk.ReportManager.CreateReportQuery(
        ReportType.CardholderActivity);
    query.TimeRange.SetTimeRange(start, end);

    ReportQueryAsyncResult results = await Workspace.Sdk.ReportManager
        .QueryAsync(query, CancellationToken.None);
    
    var rows = results.Results
        .SelectMany(r => r.ResultContainer.DataSet.Tables[0].AsEnumerable());

    return rows.Select(CreateTimelineEvent).ToList();
}

private TimelineEvent CreateTimelineEvent(DataRow row)
{
    return new AccessTimelineEvent(row.Field<DateTime>("Timestamp"))
    {
        CardholderGuid = row.Field<Guid>("CardholderGuid"),
        // Map other columns as needed
    };
}
```

```csharp
QueryCompletedEventArgs args = await Task.Factory.FromAsync(
    query.BeginQuery, query.EndQuery, null);

return args.Data.AsEnumerable()
    .Select(CreateTimelineEvent)
    .ToList();
```

See [Platform SDK Events](platform-sdk-events) for Platform SDK event handling.

## Real-time updates

Subscribe to Platform SDK events in your provider's constructor for real-time timeline updates:

```csharp
public sealed class MyTimelineProvider : TimelineProvider, IDisposable
{
    private readonly Workspace _workspace;

    public MyTimelineProvider(Workspace workspace)
    {
        _workspace = workspace;
        _workspace.Sdk.EventReceived += OnEventReceived;
    }

    public override void Query(ContentGroup contentGroup, DateTime startTime, DateTime endTime)
    {
        OnQueryCompleted();
    }

    private void OnEventReceived(object sender, EventReceivedEventArgs e)
    {
        if (ShouldDisplayEvent(e.EventType))
        {
            var timelineEvent = CreateEvent(e);
            InsertEvent(timelineEvent);
        }
    }

    public void Dispose()
    {
        _workspace.Sdk.EventReceived -= OnEventReceived;
    }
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

Register multiple builders for different event types:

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

The `Initialize(Workspace)` call is on the builder, not the provider. The builder's `CreateProvider()` method is called by the system when needed.

> For a complete example, see TimelineProvider in the SDK samples.
