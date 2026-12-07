# Aggregation in Security Center

Aggregation combines data from several sources into one result. The SDK supplies the events, rows, state values, or replies. The integration decides how to group and combine them.

In this example, the client counts disconnect events separately for each source. Each role raises a custom event when its connection drops. The client groups the events by source and counts each disconnect it observes once, even if it receives the same event twice.

If you need historical records, current state, or the results of individual operations instead, [choose the mechanism for those inputs](#choose-the-mechanism).

The client counts events from roles on the same Security Center system. On a Federation™ host, use report rows for historical records or read synchronized entity state for current values. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant A as Source A
    participant B as Source B
    participant C as Collector
    A-->>C: Disconnect occurrence 1 from A
    A-->>C: Redelivery of occurrence 1
    B-->>C: Disconnect occurrence 2 from B
    C->>C: Count one occurrence for A and one for B
```

## Count disconnect occurrences while listening

Have each publishing role raise a custom event when its external connection changes **from connected to disconnected**. Do not raise it on every failed poll. The collecting client counts distinct disconnect occurrences by source. A later reconnect does not remove an earlier occurrence.

**Shared contract.** Use one configured disconnect event ID, the role instance GUID as source, and a GUID identifying this occurrence in `ExtraHiddenPayload`. Generate the occurrence ID once at detection and retain it if you resend the notice. It is not the numeric custom event definition ID.

**Sender.** Raise the disconnect event with the occurrence ID assigned by the integration:

```csharp
using System;
using System.Collections.Generic;
using Genetec.Sdk;
using Genetec.Sdk.Events;
using Genetec.Sdk.Entities.CustomEvents;

public static void Publish(IEngine engine, Guid source, int eventId, Guid occurrenceId)
{
    var message = (CustomEventInstance)engine.ActionManager.BuildEvent(EventType.CustomEvent, source);
    message.Id = new CustomEventId(eventId);
    message.ExtraHiddenPayload = occurrenceId.ToString("D");
    engine.ActionManager.RaiseEvent(message);
}
```

**Receiver.** Count each source and occurrence ID pair once in this listening window. Do not infer a disconnect merely because the latest state is `Disconnected`.

```csharp
public sealed class AggregateView
{
    private readonly object sync = new object();
    private readonly HashSet<(Guid Source, Guid Occurrence)> seen = new HashSet<(Guid, Guid)>();
    private readonly Dictionary<Guid, int> counts = new Dictionary<Guid, int>();
    private readonly HashSet<Guid> sources;
    private readonly int eventId;

    public AggregateView(IEnumerable<Guid> sources, int eventId)
    {
        this.sources = new HashSet<Guid>(sources);
        this.eventId = eventId;
    }

    public void Receive(object sender, EventReceivedEventArgs args)
    {
        if (!(args is CustomEventReceivedEventArgs message) || message.CustomEventId != eventId ||
            !sources.Contains(message.SourceGuid) || string.IsNullOrEmpty(message.ExtraHiddenPayload))
            return;

        if (!Guid.TryParse(message.ExtraHiddenPayload, out Guid occurrence) || occurrence == Guid.Empty)
            return;
        lock (sync)
        {
            if (!seen.Add((message.SourceGuid, occurrence)))
                return;
            counts.TryGetValue(message.SourceGuid, out int count);
            counts[message.SourceGuid] = count + 1;
        }
    }

    public Dictionary<Guid, int> GetCounts()
    {
        lock (sync)
            return new Dictionary<Guid, int>(counts);
    }
}
```

### Registration and cleanup

Load each selected source, register once, and keep the same view for cleanup. Start a new view for each observation window. `GetCounts` returns a copy.

```csharp
public static AggregateView Start(IEngine client, IEnumerable<Guid> sources, int eventId)
{
    var loaded = new List<Guid>();
    foreach (Guid source in sources)
        if (client.GetEntity(source) != null)
            loaded.Add(source);

    var view = new AggregateView(loaded, eventId);
    client.AddToEventFilter(EventType.CustomEvent);
    client.EventReceived += view.Receive;
    return view;
}

public static void Stop(IEngine client, AggregateView view)
{
    client.EventReceived -= view.Receive;
}
```

### Use the exchange

In the role’s disconnect transition callback, `role` is its engine, `roleId` its instance GUID, and `eventId` the configured disconnect event ID:

```csharp
Guid occurrenceId = Guid.NewGuid();
Publish(role, roleId, eventId, occurrenceId);
```

In the client’s refresh callback, use the `AggregateView` returned by `Start`:

```csharp
Dictionary<Guid, int> observedDisconnects = view.GetCounts();
```

## Choose the mechanism

| Input | Implementation | What the result means |
| --- | --- | --- |
| Historical records | Submit one [custom report across supporting roles](plugin-sdk-messaging-scatter-gather) with a common filter. Group successful rows by role and time period. | Count records, not chunks. State whether failed or missing sources make the aggregate partial. |
| Current entity state | Resolve each selected custom entity, attach `EntitiesInvalidated`, and read its current `State`. On invalidation, replace only that entity's entry. | A latest-value view, not a count of transitions. Mark missing/offline sources unavailable; reread after reconnect. |
| Arriving custom events | Listen on the receiving engine and filter on event ID and source. Increment the counter for the source of each distinct occurrence. | Occurrences received during the observation window, not current status or a complete historical result. Repeated delivery of one occurrence is not another occurrence. |
| Individually addressed results | Send an authorized request per designated role. Collect each result or error, then apply the same combining rule to successful replies. | Operation outcomes; a failed request is not a zero measurement. |

### Count historical observations

When consuming the `ConnectionHistory` table from the report example, accumulate matching rows across **all** successful chunks. Create the dictionary once per query, not once per chunk:

```csharp
using System.Data;

public static void CountDisconnectedObservations(DataTable rows, Dictionary<Guid, int> counts)
{
    foreach (DataRow row in rows.Rows)
    {
        if (row.Field<bool>("Connected"))
            continue;
        Guid role = row.Field<Guid>("RoleId");
        counts.TryGetValue(role, out int count);
        counts[role] = count + 1;
    }
}
```

This counts observations in the disconnected state, not transitions into that state. The [worked report](plugin-sdk-messaging-custom-reports) retains a bounded history per role; it does not represent all past disconnects. If the same records can be returned twice, include a stable record ID and deduplicate before counting.

### Display current values

For a dashboard of **current** values, use the custom entity as the source instead. Keep the dictionary on the thread that owns the view. Call this once per selected entity on open, then only for the selected IDs reported by `EntitiesInvalidated`:

```csharp
public static void RefreshEntry(IEngine engine, Guid entityId, IDictionary<Guid, string> currentByEntity)
{
    var entity = engine.GetEntity<Genetec.Sdk.Entities.CustomEntity>(entityId);
    string snapshot = entity?.State;
    if (string.IsNullOrEmpty(snapshot))
        currentByEntity.Remove(entityId);
    else
        currentByEntity[entityId] = snapshot;
}
```

Attach before the initial read and detach on close, as in [state observation](plugin-sdk-messaging-publish-subscribe#choose-the-mechanism). This map contains the latest serialized snapshot per entity. It does not count changes. If you need to know whether each of several commands succeeded, gather their individual replies instead of inferring success from a status display.

## Production considerations

Use an event definition and sources appropriate to the data’s sensitivity; a source GUID alone does not authenticate a producer. Keep the observation window bounded: the deduplication set grows with distinct occurrences. A missing source has no observed events, not necessarily zero actual disconnects. After a listener disconnects, recover missed occurrences from retained records with occurrence IDs if the integration needs a complete count. Rereading entity state can restore the current status, not the missing event history.

## Federation considerations

Remote records, state, or announcements to a host collector. Use reports for retained records and state for current values. The occurrence-counting example cannot rely on a hidden occurrence ID after forwarding; reconstruct a complete count from retained records with stable IDs. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-reports-query-two-remote-sites).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
