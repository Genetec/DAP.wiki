# Publish/subscribe in Security Center

In publish/subscribe, a publisher sends updates. Subscribers register for the updates they need instead of requesting each one separately. Receiving an update does not, by itself, send a reply to the publisher.

Start with the SDK’s event or entity change notifications. To follow **what happened**, listen for the custom event that the role raises. To show **what is true now**, observe the custom entity and read its current state immediately. Neither requires the publisher to maintain a list of pages. Use an explicit subscribe request when the publisher must approve topic membership, address members individually, or return an acknowledgment.

The page and publishing role in this example connect to the same Security Center system. To display remote updates on a Federation™ host, listen for forwarded events or read the synchronized entity state. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant P as Page
    participant E as Workspace engine
    participant R as Owning role
    P->>E: Load entity, attach invalidation handler, read State
    R->>E: Update runtime state
    E-->>P: Entity invalidated
    P->>E: Reread State
```

## Choose the mechanism

For a status page, load the entity on the client by its known **instance GUID**. The owning role writes the agreed, serialized snapshot to `State` or `StateExtra`. The client attaches first and reads second, so it can display the current value even when no later notification arrives.

```csharp
using System;
using System.Linq;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.Entities;

private volatile string currentState;

public async Task ObserveWhileOpenAsync(IEngine engine, Guid entityId, Task closed)
{
    CustomEntity entity = engine.GetEntity<CustomEntity>(entityId);
    if (entity == null)
        return;

    void Read() => currentState = entity.State;
    void Changed(object sender, EntitiesInvalidatedEventArgs args)
    {
        if (!closed.IsCompleted && args.Entities.Any(item => item.EntityGuid == entityId))
            Read();
    }

    engine.EntitiesInvalidated += Changed;
    try
    {
        Read();
        await closed;
    }
    finally
    {
        engine.EntitiesInvalidated -= Changed;
    }
}
```

If your page only displays the latest state, use this observer. You do not need a subscriber list on the role. Pass the page's own close signal. Invalidation is a reason to reread, not a per-property message or a guarantee that every intermediate value was observed. For UI work, discard stale revisions after dispatch and reacquire the entity on reconnect. See [Synchronize current state](plugin-sdk-messaging-synchronization-replication).

If the page needs each announcement **while connected**, attach `EventReceived`, allow `EventType.CustomEvent`, and match the source and custom event ID. Detach on close. This [event listener](plugin-sdk-messaging-broadcast) has no application-managed join or leave request and no initial replay. An initial state read plus an event hint can serve both needs. Use a report for retained history.

## Publisher-managed topic membership

Use the request manager when the publisher must track its subscribers and return a snapshot in the subscribe reply. With custom events the client can listen for future updates, but must obtain current state separately, for example from a custom entity.

The SDK delivers each typed request to its registered handler. Your role keeps the topic membership and latest snapshot.

**Shared contract.** This example has one topic per role. Revision zero means nothing has been published. An empty reply acknowledges an update.

```csharp
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using System.Runtime.Serialization;
using Genetec.Sdk;
using Genetec.Sdk.Workflows;

[DataContract]
public sealed class Membership
{
    [DataMember] public bool Subscribe { get; set; }
}

[DataContract]
public sealed class Snapshot
{
    [DataMember] public long Revision { get; set; }
    [DataMember] public string Text { get; set; }
}

[DataContract]
public sealed class Receipt { }
```

**Sender.** The client subscribes by sending `Membership` to the role instance. Before calling this method, register the update handler described below. Use the **same** display path for its updates and the returned snapshot.

```csharp
public static Task<Snapshot> SetSubscriptionAsync(IEngine engine, Guid role, bool subscribe)
{
    var request = new Membership { Subscribe = subscribe };
    return engine.RequestManager.SendRequestAsync<Membership, Snapshot>(role, request);
}
```

**Receiver.** The role owns the subscriber list and the latest value. For this minimal example, the participants have already been authorized. The lock makes recording the address and capturing the snapshot one operation.

```csharp
public sealed class Topic
{
    private readonly HashSet<Guid> clients = new HashSet<Guid>();
    private Snapshot latest = new Snapshot();

    public Task<Snapshot> SetMembership(Membership request, RequestManagerContext caller)
    {
        lock (clients)
        {
            if (!request.Subscribe)
            {
                clients.Remove(caller.SourceApplication);
                return Task.FromResult(new Snapshot());
            }
            clients.Add(caller.SourceApplication);
            return Task.FromResult(latest);
        }
    }

    public async Task PublishAsync(IEngine engine, string text)
    {
        Snapshot update;
        Guid[] recipients;
        lock (clients)
        {
            update = new Snapshot { Revision = latest.Revision + 1, Text = text };
            latest = update;
            recipients = clients.ToArray();
        }
        foreach (Guid client in recipients)
        {
            try
            {
                await engine.RequestManager.SendRequestAsync<Snapshot, Receipt>(client, update);
            }
            catch (SdkException error)
            {
                System.Diagnostics.Trace.TraceWarning($"Delivery to {client} failed: {error.Message}");
            }
        }
    }
}
```

The client receives each later value as a **new** request. Use one display object per subscription. Both the initial reply and the update handler call `DisplayIfNewer`, so a delayed reply cannot replace a value that already appeared.

```csharp
public sealed class SubscriptionDisplay
{
    private readonly object sync = new object();
    public string CurrentText { get; private set; }
    private long displayedRevision;
    private bool closed;

    public void Close()
    {
        lock (sync)
            closed = true;
    }

    public void DisplayIfNewer(Snapshot value)
    {
        lock (sync)
        {
            if (closed || value.Revision <= displayedRevision)
                return;
            CurrentText = value.Text;
            displayedRevision = value.Revision;
        }
    }

    public Task<Receipt> ReceiveUpdate(Snapshot update, RequestManagerContext caller)
    {
        DisplayIfNewer(update);
        return Task.FromResult(new Receipt());
    }
}
```

### Registration and cleanup

In the publishing role’s load callback, register the `Topic` instance kept by that role.

```csharp
engine.RequestManager.AddAsyncRequestHandler<Membership, Snapshot>(topic.SetMembership);
```

In the role’s disposal callback, remove the membership handler. The client’s registration and cleanup appear in the page callback below.

```csharp
engine.RequestManager.RemoveAsyncRequestHandler<Membership, Snapshot>(topic.SetMembership);
```

### Use the exchange

On the role, call `await topic.PublishAsync(role, latestText)` from the integration’s status-change callback. On the client page, `client` is the workspace engine, `role` is the instance GUID, and `closed` completes when this view closes. Keep and observe the task running this code:

```csharp
var display = new SubscriptionDisplay();
client.RequestManager.AddAsyncRequestHandler<Snapshot, Receipt>(display.ReceiveUpdate);
try
{
    Snapshot current = await SetSubscriptionAsync(client, role, true);
    if (!closed.IsCompleted)
        display.DisplayIfNewer(current);
    await closed;
}
finally
{
    display.Close();
    client.RequestManager.RemoveAsyncRequestHandler<Snapshot, Receipt>(display.ReceiveUpdate);
    bool roleIsOffline = client.GetEntity(role) is Genetec.Sdk.Entities.Role target && !target.IsOnline;
    if (!roleIsOffline)
        await SetSubscriptionAsync(client, role, false);
}
```

## Production considerations

The SDK delivers requests; the integration owns membership, authorization, and revisions. Check the subscribing user, use `caller.SourceApplication` as the return address, and recheck access before delivery. Keep the last revision per publisher lifetime: an initial reply containing revision 1 must not overwrite an update at revision 2. Expire abandoned subscriptions. If multiple views share an engine, install one handler per request type and route updates locally.

See the [worked Config Tool subscription lifecycle](plugin-sdk-messaging-subscription-lifecycle) for the public parameterless page constructor, activation and cleanup, an offline role at activation, and a fresh snapshot on reconnect.

## Federation considerations

Remote to host for events and state; host to remote for explicit reads. Use forwarded events or observe synchronized state. A host-side handler registration does not create remote membership or enable a reverse callback to that client. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
