# Bidirectional streaming in Security Center

In bidirectional streaming, the client and the role can each send the next part of their data without waiting for the other to request it.

This example uses the request manager in both directions. Each side sends one chunk at a time and waits for the receiver to acknowledge it before sending the next. The two send operations are independent; they do not share a native full-duplex stream.

The client and plugin role connect to the same Security Center system. Across a Federation™ connection, the remote role can reply to the host’s request, but it cannot use that request to start a separate transfer back to the client. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Role
    par Outbound from client
    C->>R: Client chunk 0
    R-->>C: Accepted
    and Outbound from role
    R->>C: Role chunk 0
    C-->>R: Accepted
    end
```

## Minimal exchange

Use two independent sequences of addressed requests only when each endpoint must send bounded payloads and acknowledge the payloads it receives. For rows in one direction, use native [custom report callbacks](plugin-sdk-messaging-streaming); independent notices can use custom events, and two entity snapshots suffice if only the latest value in each direction matters.

**Shared contract.** Use one agreed stream ID and a sequence starting at zero. A `bool` reply indicates whether the receiver consumed this chunk. The examples use `System.IO.Stream` for the local input and output; the SDK carries only typed messages.

```csharp
using System;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using System.Runtime.Serialization;
using Genetec.Sdk;
using Genetec.Sdk.Workflows;

[DataContract]
public sealed class Chunk
{
    [DataMember] public Guid StreamId { get; set; }
    [DataMember] public long Sequence { get; set; }
    [DataMember] public byte[] Data { get; set; }
}
```

**Sender.** Run this loop independently at each endpoint. The client supplies the role instance GUID; the role supplies the subscribing application GUID. Use the same session ID and a separate sequence counter for each direction.

```csharp
public static async Task<bool> SendChunksAsync(IEngine engine, Guid recipient, Guid streamId, System.IO.Stream input)
{
    byte[] buffer = new byte[4096];
    long sequence = 0;
    int count;
    while ((count = await input.ReadAsync(buffer, 0, buffer.Length)) > 0)
    {
        var chunk = new Chunk { StreamId = streamId, Sequence = sequence, Data = buffer.Take(count).ToArray() };
        bool accepted = await engine.RequestManager.SendRequestAsync<Chunk, bool>(recipient, chunk);
        if (!accepted)
            return false;
        sequence++;
    }
    return true;
}
```

**Receiver.** Each endpoint maintains its own receive state and output stream. The inbound handler never waits for its own outbound loop.

```csharp
public sealed class ChunkReceiver
{
    private readonly object sync = new object();
    private readonly Guid streamId;
    private readonly System.IO.Stream output;
    private long next;

    public ChunkReceiver(Guid streamId, System.IO.Stream output)
    {
        this.streamId = streamId;
        this.output = output;
    }

    public Task<bool> Write(Chunk chunk, RequestManagerContext caller)
    {
        lock (sync)
        {
            if (chunk.StreamId != streamId || chunk.Sequence != next ||
                chunk.Data == null || chunk.Data.Length == 0 || chunk.Data.Length > 4096)
                return Task.FromResult(false);

            output.Write(chunk.Data, 0, chunk.Data.Length);
            next++;
            return Task.FromResult(true);
        }
    }
}
```

## Registration and cleanup

Run this on **both** receiving connections before either send loop starts. Each endpoint creates its own `handler` with `new ChunkReceiver(session, output)` for its inbound stream.

```csharp
engine.RequestManager.AddAsyncRequestHandler<Chunk, bool>(handler.Write);
```

At session close, each endpoint removes its own handler and finalizes its own output stream.

```csharp
engine.RequestManager.RemoveAsyncRequestHandler<Chunk, bool>(handler.Write);
```

### Use the exchange

In the client’s send loop, `client` is its engine, `roleId` is the receiving role, `session` is the agreed stream ID, and `input` is its readable stream:

```csharp
bool sent = await SendChunksAsync(client, roleId, session, input);
```

Independently, in the role’s send loop, use the role engine, the subscribed client’s application GUID, and the role’s own input stream. Do not start this call inside the inbound handler:

```csharp
bool sent = await SendChunksAsync(role, clientApp, session, input);
```

## Production considerations

For continuous full-duplex traffic or a strict throughput or latency budget, consider a transport designed for that workload, such as bidirectional gRPC streaming or WebSockets. The two SDK send loops below the diagram model independent exchanges, not a full-duplex transport guarantee. Measure the cost of serialization and per-chunk round trips at the intended payload size. Keep the SDK approach when bounded integration messages and per-message acceptance are the requirement.

One slow direction must not block the other. Do not wait for a reverse request from inside the inbound handler: both peers could wait indefinitely. Track independent close states and the final sequence in each direction. Cancel or expire abandoned sessions and verify the caller on every chunk.

The minimal exchange assumes one already authorized sender, one transfer per receiver, and no automatic retries. A missing reply is ambiguous: the receiver might have written the chunk. Do not retry from zero into the same output. For concurrent transfers, register one handler and dispatch by transfer ID and authorized caller. See [stream setup, retries, and finalization](plugin-sdk-messaging-streaming#alternative-paced-or-resumable-payloads).

## Federation considerations

One host-initiated exchange has a return path, not two independent senders. The two local send loops cannot be carried across one Federation link unchanged. Host polling and remote event hints are an alternative design, not a full-duplex stream. See [Federation requirements and limitations](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
