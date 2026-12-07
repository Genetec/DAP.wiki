# Message queue with competing consumers in Security Center

Use a queue when several workers can process the same kind of work but only one should take a particular item. The producer asks the role to add an item. A worker requests an item, and the role removes it from the queue before returning it so another worker cannot take the same item. The request manager carries the requests and replies; the integration implements the queue.

The workers and the role that holds the queue connect to the same Security Center system. If a worker on a Federation™ host claims a job from a remote role, the integration must authorize that worker separately. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant P as Producer
    participant Q as Queue role
    participant A as Worker A
    participant B as Worker B
    P->>Q: Enqueue text
    Q-->>P: Accepted
    A->>Q: Take
    Q-->>A: Item
    B->>Q: Take
    Q-->>B: No item left
```

## Minimal exchange

Use requests to a queue-owning role when one worker must acquire a job. A custom report can show the backlog, but reading a row does not reserve the item. A custom event can wake idle workers; they must still claim through the owner. Runtime state is not durable job storage.

**Shared contract.** Define requests for adding and taking one item. Distinguish an empty queue from a job whose text is empty.

```csharp
using System;
using System.Threading.Tasks;
using System.Runtime.Serialization;
using Genetec.Sdk;
using Genetec.Sdk.Workflows;

[DataContract]
public sealed class Enqueue
{
    [DataMember] public string Text { get; set; }
}

[DataContract]
public sealed class Take { }

[DataContract]
public sealed class WorkItem
{
    [DataMember] public bool Available { get; set; }
    [DataMember] public string Text { get; set; }
}
```

**Sender.** A producer adds a job. Each worker independently calls `TakeAsync` and processes the returned text only if `Available` is true.

```csharp
public static Task<bool> EnqueueAsync(IEngine engine, Guid role, string text)
{
    return engine.RequestManager.SendRequestAsync<Enqueue, bool>(role, new Enqueue { Text = text });
}

public static Task<WorkItem> TakeAsync(IEngine engine, Guid role)
{
    return engine.RequestManager.SendRequestAsync<Take, WorkItem>(role, new Take());
}
```

**Receiver.** Use one queue instance in the role. `TryDequeue` removes the item atomically, so two concurrent workers cannot take the same entry.

```csharp
public sealed class QueueHandlers
{
    private readonly System.Collections.Concurrent.ConcurrentQueue<string> pending = new System.Collections.Concurrent.ConcurrentQueue<string>();

    public Task<bool> Add(Enqueue request, RequestManagerContext caller)
    {
        if (request.Text == null)
            return Task.FromResult(false);
        pending.Enqueue(request.Text);
        return Task.FromResult(true);
    }

    public Task<WorkItem> TakeOne(Take request, RequestManagerContext caller)
    {
        bool available = pending.TryDequeue(out string text);
        return Task.FromResult(new WorkItem { Available = available, Text = text });
    }
}
```

## Registration and cleanup

Use the same `QueueHandlers` instance for both operations. On partial registration failure, remove the handler that was already installed. On normal role disposal, remove both.

```csharp
public static void Start(IEngine role, QueueHandlers queue)
{
    role.RequestManager.AddAsyncRequestHandler<Enqueue, bool>(queue.Add);
    try
    {
        role.RequestManager.AddAsyncRequestHandler<Take, WorkItem>(queue.TakeOne);
    }
    catch
    {
        role.RequestManager.RemoveAsyncRequestHandler<Enqueue, bool>(queue.Add);
        throw;
    }
}

public static void Stop(IEngine role, QueueHandlers queue)
{
    role.RequestManager.RemoveAsyncRequestHandler<Take, WorkItem>(queue.TakeOne);
    role.RequestManager.RemoveAsyncRequestHandler<Enqueue, bool>(queue.Add);
}
```

### Use the exchange

In the producer callback, `producer` is the engine and `role` is the queue owner’s instance GUID. Here the job is a request to refresh device status. A positive reply means the role queued the job, not that a worker completed it:

```csharp
bool accepted = await EnqueueAsync(producer, role, "Refresh device status");
```

In each worker’s processing loop, pass its engine and the same role GUID. Process `item.Text` only if `item.Available` is true:

```csharp
WorkItem item = await TakeAsync(worker, role);
```

## Production considerations

The minimal queue loses an item if a worker disconnects after taking it. For retryable work, replace destructive take with a lease. Authorize producers and workers separately.

| Request | Queue owner implements |
| --- | --- |
| Enqueue | Authorize the producer. Add the item once by its stable ID and return a receipt. A retry with the same ID must not create a second job. |
| Claim | Under one lock, select a ready item, mark it leased to this worker, and issue a fresh claim token and expiry. Only then return the item. Return an explicit empty reply if none is ready. |
| Complete | Match the item ID, worker, and current claim token. Mark it completed under the same lock. Make a repeated completion for the same token harmless. |

Reading a job does not reserve it for a worker. Implement the claim in the role's claim handler:

```text
under the queue lock:
    find one ready item or an item whose lease expired
    if none exists: return Empty
    assign the item to the requesting worker with a new token and expiry
    return the item, token, and expiry
```

Keep processing outside the lock. If a worker stops responding, allow another worker to claim the item after expiry and reject completion with the old token. Lease expiry can cause repeat processing, so make the worker's operation idempotent. An in-memory queue loses its items and leases if the role restarts. Neither a custom event nor a non-persistent entity property supplies durable queue storage.

If the deployment already operates a durable message broker and jobs must survive a role restart, prefer its queue, worker acknowledgments, and redelivery facilities over rebuilding those features inside a plugin. Confirm the broker's persistence, retention, and acknowledgment settings; consumers still need idempotent processing. The small in-role queue fits short-lived work that may be lost on restart and workers already using the SDK.

## Federation considerations

Host workers can initiate claims against a remote queue-owning plugin. Address a federated entity owned by the queue role. Define worker authorization, leases, idempotency, and completion yourself. The remote envelope does not authenticate an original host worker identity. See [Federation requirements and limitations](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
