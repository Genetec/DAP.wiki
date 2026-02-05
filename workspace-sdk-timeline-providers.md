# Creating timeline providers

Timeline providers supply event data for Security Desk's timeline visualizations. Custom providers can display alarm events, analytics data, or any time-series information alongside video playback. Use a timeline provider when you need to overlay custom event markers on the timeline during video review.

The example in this guide creates an alarm timeline provider that displays active alarms as markers on the timeline. When a user acknowledges an alarm in Security Desk, the corresponding marker is removed from the timeline. This demonstrates querying historical events, inserting timeline markers, and removing them in response to real-time events.

## How timeline providers work

Timeline providers follow a lifecycle managed by Security Desk:

1. **Registration**: Your module creates a `TimelineProviderBuilder`, calls `Initialize(Workspace)`, and registers it with `Workspace.Components`.

2. **Provider instantiation**: When the timeline needs your provider, the system calls your builder's `CreateProvider()` method. Your provider constructor runs and subscribes to SDK events.

3. **Querying**: When the user navigates the timeline, the system calls your `Query()` method with a time range. You query historical data, call `InsertEvents()` to add markers, then call `OnQueryCompleted()` to signal completion.

4. **Real-time updates**: As SDK events occur, your event handlers call `InsertEvent()` or `RemoveEvent()` to update the timeline dynamically.

5. **Cleanup**: When your module unloads, your provider's `Dispose()` method unsubscribes from events, and your builder is unregistered.

## Registering providers

Register the builder in your module:

```csharp
public class SampleModule : Module
{
    private AlarmTimelineProviderBuilder m_builder;

    public override void Load()
    {
        if (Workspace.ApplicationType == ApplicationType.SecurityDesk)
        {
            m_builder = new AlarmTimelineProviderBuilder();
            m_builder.Initialize(Workspace);
            Workspace.Components.Register(m_builder);
        }
    }

    public override void Unload()
    {
        if (m_builder != null)
        {
            Workspace.Components.Unregister(m_builder);
            m_builder = null;
        }
    }
}
```

The `Initialize(Workspace)` call is on the builder, not the provider. The builder's `CreateProvider()` method is called by the system when needed.

> [!NOTE]
> Timeline providers require a certificate file to load. See [Workspace SDK certificates](workspace-sdk-certificates) for details.

## TimelineProviderBuilder

Create a timeline provider by inheriting from `TimelineProviderBuilder`:

```csharp
public class AlarmTimelineProviderBuilder : TimelineProviderBuilder
{
    public override string Name => nameof(AlarmTimelineProviderBuilder);
    public override string Title => "Active Alarms";
    public override Guid UniqueId { get; } = new Guid("...");

    public override TimelineProvider CreateProvider()
    {
        return new AlarmTimelineProvider(Workspace);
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

```csharp
public class AlarmTimelineProvider : TimelineProvider, IDisposable
{
    private readonly Workspace m_workspace;

    public AlarmTimelineProvider(Workspace workspace)
    {
        m_workspace = workspace;
        m_workspace.Sdk.AlarmAcknowledged += OnAlarmAcknowledged;
    }

    public override void Query(ContentGroup contentGroup, DateTime startTime, DateTime endTime)
    {
        Task.Run(async () =>
        {
            var query = (AlarmActivityQuery)m_workspace.Sdk.ReportManager
                .CreateReportQuery(ReportType.AlarmActivity);
            query.TriggeredTimeRange.SetTimeRange(startTime, endTime);
            query.States.Add(AlarmState.Active);
            query.States.Add(AlarmState.AknowledgeRequired);
            query.States.Add(AlarmState.SourceConditionInvestigating);

            QueryCompletedEventArgs result = await Task.Factory
                .FromAsync(query.BeginQuery, query.EndQuery, null);

            var events = result.Data.AsEnumerable().Select(row =>
            {
                var alarmGuid = row.Field<Guid>(AlarmActivityQuery.AlarmColumnName);
                var instanceId = row.Field<int>(AlarmActivityQuery.InstanceIdColumnName);
                var triggerTime = row.Field<DateTime>(AlarmActivityQuery.TriggerTimeColumnName);

                return new AlarmTimelineEvent(alarmGuid, instanceId, triggerTime);
            });

            InsertEvents(events);
            OnQueryCompleted();
        });
    }

    private void OnAlarmAcknowledged(object sender, AlarmAcknowledgedEventArgs e)
    {
        foreach (AlarmTimelineEvent timelineEvent in GetEvents().OfType<AlarmTimelineEvent>()
                     .Where(t => t.AlarmGuid == e.AlarmGuid && t.InstanceId == e.InstanceId))
        {
            RemoveEvent(timelineEvent);
        }
    }

    public void Dispose()
    {
        m_workspace.Sdk.AlarmAcknowledged -= OnAlarmAcknowledged;
    }
}
```

### TimelineProvider API

| Method | Description |
|--------|-------------|
| `Query(ContentGroup, DateTime, DateTime)` | Abstract method to query events for time range |
| `InsertEvent(TimelineEvent)` | Add a single event to the timeline |
| `InsertEvents(IEnumerable<TimelineEvent>)` | Add multiple events to the timeline |
| `GetEvents()` | Retrieve all cached timeline events |
| `RemoveEvent(TimelineEvent)` | Remove an event from the timeline |
| `ClearCache()` | Clear all cached events |
| `OnQueryCompleted()` | Signal that query is complete |

## Timeline events

Create custom event types for display on the timeline by inheriting from `TimelineEvent` and implementing `GetVisual`:

```csharp
public class AlarmTimelineEvent : TimelineEvent
{
    private static readonly Size s_size = new Size(16, 16);
    private static readonly BitmapImage s_image;

    static AlarmTimelineEvent()
    {
        s_image = EntityType.Alarm.GetIcon();
        s_image.Freeze();
    }

    public AlarmTimelineEvent(Guid alarmGuid, int instanceId, DateTime dateTime)
        : base(dateTime)
    {
        AlarmGuid = alarmGuid;
        InstanceId = instanceId;
    }

    public Guid AlarmGuid { get; }
    public int InstanceId { get; }

    public override TimelineVisual GetVisual(Rect constraint, double msPerPixel)
    {
        var drawingVisual = new DrawingVisual();
        DrawingContext drawingContext = drawingVisual.RenderOpen();

        drawingContext.DrawImage(s_image,
            new Rect(new Point(constraint.X, (constraint.Height - 16) / 2), s_size));

        drawingContext.Close();

        return new TimelineVisual(drawingVisual)
        {
            AlignmentY = AlignmentY.Center,
            AlignmentX = AlignmentX.Center
        };
    }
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

Custom properties like `AlarmGuid` and `InstanceId` should be added to your derived class.
