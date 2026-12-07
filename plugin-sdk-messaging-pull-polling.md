# Pull and polling in Security Center

With pull, the client requests data when it needs it. With polling, the client repeats the request at intervals instead of waiting for the role to send an update. Use the request manager when the client needs a separate reply from the role each time.

In this example, a diagnostics page measures how long the role takes to reply. When the diagnostics page opens, it starts a timer and sends the role a request. When the reply arrives, the page stops the timer and records how long it waited. It waits five seconds, then checks again.

This example is for a page and a plugin role on the same Security Center system. If the role is on a federated system, see [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Role
    loop While the page is open
    C->>C: Start timer
    C->>R: Probe
    R-->>C: ProbeReply
    C->>C: Stop timer, record elapsed time, then wait
    end
```

## Minimal exchange

Use a typed read when one role must perform an operation or compute a fresh answer for this caller. For rows, time ranges, or multiple contributors, submit a filtered custom report. For already-published current state, eliminate the polling loop: attach an entity invalidation handler, read once, and reread only on change. A custom event can prompt a read but does not supply the initial value.

**Shared contract.** Both the probe and its reply are empty. The client measures elapsed time with a monotonic timer, so the two hosts do not need synchronized clocks.

```csharp
using System;
using System.Diagnostics;
using System.Threading;
using System.Threading.Tasks;
using System.Runtime.Serialization;
using Genetec.Sdk;
using Genetec.Sdk.Workflows;

[DataContract]
public sealed class Probe { }

[DataContract]
public sealed class ProbeReply { }
```

**Sender.** For one measurement, time one request and its reply. For polling, start the delay only after the preceding measurement completes. If the send fails, the value stays unset; let the page observe the fault rather than displaying an old reading as current.

```csharp
public long? LastRoundTripMilliseconds { get; private set; }

public async Task PollAsync(IEngine engine, Guid role, TimeSpan interval, CancellationToken closed)
{
    while (!closed.IsCancellationRequested)
    {
        LastRoundTripMilliseconds = null;
        Stopwatch elapsed = Stopwatch.StartNew();
        await engine.RequestManager.SendRequestAsync<Probe, ProbeReply>(role, new Probe(), TimeSpan.FromSeconds(10));
        elapsed.Stop();
        if (closed.IsCancellationRequested)
            return;
        LastRoundTripMilliseconds = elapsed.ElapsedMilliseconds;
        await Task.Delay(interval, closed);
    }
}
```

**Receiver.** Reply when the probe reaches the role. The measured time includes SDK routing, scheduling, and handler execution; it is not a network-only latency measurement.

```csharp
public static Task<ProbeReply> Reply(Probe request, RequestManagerContext caller)
{
    return Task.FromResult(new ProbeReply());
}
```

### When not to poll

If the role already writes the value on a custom entity, load that entity, attach `EntitiesInvalidated`, and read `State` immediately. Reread only when the selected entity is invalidated; detach on page close. This gives a newly opened page its first value without waiting one interval and does not repeatedly ask the role for an unchanged value. Use the [state observation example](plugin-sdk-messaging-publish-subscribe#choose-the-mechanism).

If the client asks for several rows or history from multiple supporting roles, use `CreateReportQuery(ReportType.Custom)`, set `CustomReportId` and `FilterData`, and await `ReportManager.QueryAsync(query, token)`. Check completion and source status before consuming the rows. Repeat the query only if the application really needs periodic refreshes. See [distributed report retrieval](plugin-sdk-messaging-scatter-gather).

## Registration and cleanup

Register the reply handler on the role engine when the role loads.

```csharp
engine.RequestManager.AddAsyncRequestHandler<Probe, ProbeReply>(Reply);
```

On disposal, remove the same handler. Cancel and observe the polling task separately on the client.

```csharp
engine.RequestManager.RemoveAsyncRequestHandler<Probe, ProbeReply>(Reply);
```

### Use the exchange

In the client page’s asynchronous polling operation, `closed` is its cancellation token. Cancel it when the page closes and observe the operation:

```csharp
try
{
    await PollAsync(client, role, TimeSpan.FromSeconds(5), closed);
}
catch (OperationCanceledException) when (closed.IsCancellationRequested)
{
    // Normal page closure.
}
```

## Production considerations

Run one polling task per open diagnostics view. A missing reply is a failed measurement, not a duration of zero. Keep operational status separate from the last successful measurement. Require a positive interval. Cancellation of the delay can cancel the polling task; it does not abort an already sent request with this overload. Decide how to handle an offline role before repeating failed reads. For rows rather than one value, use a [custom report](plugin-sdk-messaging-custom-reports).

### Let subscribers retrieve pending messages

For plugin-to-client delivery with explicit subscriber membership, one pattern is to let each client retrieve its messages through the request manager. This does not require the plugin to open a new connection to the client. Define the following request types in your integration:

| Exchange | Client | Plugin role |
| --- | --- | --- |
| Subscribe | Send the topic to each role of interest. Keep each returned subscription ID with the role GUID. | Authorize the caller. For the subscription, record the topic, subscription ID, caller identity, expiry, and initial read position. Distinguish two sessions of the same user. |
| Read | Send the subscription ID, last processed sequence, and maximum count. | Verify ownership and return only this subscriber's pending messages, in sequence, plus a continuation position. An empty page means no messages are available now. |
| Acknowledge | After processing, send the last contiguous processed sequence, either separately or with the next read. | Advance that subscriber's acknowledged position. Repeat delivery must be safe if the acknowledgment is lost. |
| Unsubscribe | Renew the subscription while the client remains active. Release it when the client closes. | Remove it on unsubscribe or expiry; do not rely on a clean disconnect. Define whether subscribers must start again after role restart. |

This pattern delivers role-originated **data** in a client-initiated **response**. One role can serve many clients without broadcasting private content. To relay a private client-to-client message, the sending client posts it to the role; the role checks who may send to the destination and makes it available only through the recipient's authorized read. If clients need only an indication to read sooner, publish a custom event without the private body. Receiving that event is not a prerequisite for the next read.

## Federation considerations

The host requests a value or report rows from the remote system. Use a federated read-only operation for a fresh answer, a federated report for rows, or the host copy for latest state. A state read is not a round trip to the remote device. See [Federation requirements and limitations](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
