# Message queue with competing consumers in Security Center

Two workers are available to refresh device status, but only one should take the next job. A producer sends the job to a plugin role. Each worker asks that **same role** for one job. The role removes the job before replying, so the other worker cannot take the same entry.

The request manager delivers the requests and replies. The plugin owns the in-memory queue. Security Center does not supply a durable message broker for this pattern.

```mermaid
sequenceDiagram
    participant P as Producer
    participant R as Queue-owning role
    participant A as Worker A
    participant B as Worker B
    P->>R: Enqueue "Refresh device status"
    R-->>P: Accepted
    A->>R: Take
    R-->>A: Available, "Refresh device status"
    B->>R: Take
    R-->>B: Not available
```

## Minimal exchange

### Shared project: two requests and one job reply

Reference these types from the role, producer, and workers. `Enqueue` carries the job text; its reply is a `bool`. `Take` needs no fields. The worker checks `Available` before reading `Text`, so an empty queue is not mistaken for a job with empty text.

```csharp
using System.Runtime.Serialization;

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

### Plugin role: add or take one item

Add these members to the existing `Plugin` class. For this local example, replace the example user GUIDs with the Security Center user instance GUIDs approved to produce and take jobs, respectively. Two worker applications may log on as the same authorized worker user. These are authorization checks, not the role address. Keep production access rules in trusted configuration.

```csharp
using System;
using System.Collections.Concurrent;
using System.Threading.Tasks;
using Genetec.Sdk.Workflows;

private static readonly Guid ProducerUserId = new Guid("354a36a8-c315-4df9-8ab1-b25c999a9301");
private static readonly Guid WorkerUserId = new Guid("e7739aed-edeb-4754-8c8e-d21b493533bf");
private readonly ConcurrentQueue<string> pendingJobs = new ConcurrentQueue<string>();

private Task<bool> AddJob(Enqueue request, RequestManagerContext caller)
{
    if (caller.SourceUser != ProducerUserId)
        throw new UnauthorizedAccessException("Not authorized to add jobs.");

    if (request.Text == null)
        return Task.FromResult(false);

    pendingJobs.Enqueue(request.Text);
    return Task.FromResult(true);
}

private Task<WorkItem> TakeJob(Take request, RequestManagerContext caller)
{
    if (caller.SourceUser != WorkerUserId)
        throw new UnauthorizedAccessException("Not authorized to take jobs.");

    bool available = pendingJobs.TryDequeue(out string text);
    return Task.FromResult(new WorkItem { Available = available, Text = text });
}
```

Use `TryDequeue` rather than first checking whether an item exists and then removing it. Two worker requests can arrive together. The concurrent queue selects and removes one entry in a single operation. With no job, the method returns immediately with `Available = false`; the worker does not wait inside the role.

### Register the two methods on the role

Register on load and remove the handlers on disposal. If the second registration fails, undo the first. Merge these operations into the existing role callbacks rather than replacing its other initialization or cleanup.

```csharp
private bool queueHandlersRegistered;

protected override void OnPluginLoaded()
{
    Engine.RequestManager.AddAsyncRequestHandler<Enqueue, bool>(AddJob);
    try
    {
        Engine.RequestManager.AddAsyncRequestHandler<Take, WorkItem>(TakeJob);
        queueHandlersRegistered = true;
    }
    catch
    {
        Engine.RequestManager.RemoveAsyncRequestHandler<Enqueue, bool>(AddJob);
        throw;
    }
}

protected override void Dispose(bool disposing)
{
    if (disposing && queueHandlersRegistered)
    {
        Engine.RequestManager.RemoveAsyncRequestHandler<Take, WorkItem>(TakeJob);
        Engine.RequestManager.RemoveAsyncRequestHandler<Enqueue, bool>(AddJob);
        queueHandlersRegistered = false;
    }
}
```

### Producer and workers: call the same role

In each logged-on SDK application, `engine` is that application's engine. `queueRoleId` is the instance GUID of the configured queue-owning plugin role, not the plugin type GUID. Use one role instance for this queue.

**Producer:** In the asynchronous submit operation, send one job and check its reply. Acceptance means queued, not processed.

```csharp
var job = new Enqueue { Text = "Refresh device status" };
bool accepted = await engine.RequestManager.SendRequestAsync<Enqueue, bool>(queueRoleId, job);
Console.WriteLine(accepted ? "Job queued." : "Job rejected.");
```

**Worker A and worker B:** Run this code independently on each worker connection. The console shows which job that worker took; in an integration, process it locally after the reply.

```csharp
WorkItem item = await engine.RequestManager.SendRequestAsync<Take, WorkItem>(queueRoleId, new Take());
if (item.Available)
    Console.WriteLine($"Took job: {item.Text}");
else
    Console.WriteLine("No job available.");
```

**Expected result:** Start with an empty queue. After one accepted submission, exactly one of two successful takes returns the job, regardless of which worker reaches the role first. An SDK failure or denied request is not an empty-queue reply. Do not turn arbitrary job text into an executable command.

## Production considerations

Use a report to display a backlog, not to reserve a job. A custom event can notify idle workers, but they still have to claim through the owner. Entity runtime state is not durable storage. Bound queue growth and control the rate at which idle workers ask again.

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
