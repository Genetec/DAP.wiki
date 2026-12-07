# Streaming in Security Center

A client can start displaying report rows before the query finishes. The client submits one custom report query, and the role returns the rows in batches. The client displays each batch provisionally, then checks the query outcome. It does not request or acknowledge each batch.

If the receiver must acknowledge bytes, retry a chunk, or resume at an offset, use the separate [paced transfer example](#alternative-paced-or-resumable-payloads). For a memory limit independent of the total result size, use [bounded range queries](plugin-sdk-messaging-custom-reports#bound-the-data-returned-by-one-query).

The client and reporting role connect to the same Security Center system. To receive batches from a remote site, select that site's Security Center Federation role in the query on the host. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant C as Client
    participant M as Report manager
    participant R as Reporting role
    C->>M: BeginQuery with page and completion callbacks
    M->>R: Dispatch custom query
    loop Each result batch
        R-->>M: SendQueryResult
        M-->>C: Display provisional rows with EndPageQuery
    end
    R-->>M: SendQueryCompleted
    M-->>C: Check final status with EndQuery
```

## Minimal exchange

**Role.** This example uses the [connection history report](plugin-sdk-messaging-custom-reports). The same page and completion callbacks work with other custom report schemas. Each contributing role advertises `ReportQueryType.Custom` in `SupportedQueries` and the same report GUID in `SupportedCustomReports`. Its handler accepts `*` for all authorized sources, sends zero or more batches with `SendQueryResult`, and calls `SendQueryCompleted` even when it has no rows. Each row contains `RoleId`, `ObservedUtc`, and `Connected`. The report GUID, filter meaning, schema, and row authorization belong to the integration. In the worked handler the role sends batches of at most four rows. It never waits for the UI to acknowledge a row. There is no page callback to rely on for a role with no matching rows.

In `OnQueryReceived`, after validating the caller and matching the custom query type and report ID, send each **fresh** nonempty table of rows. Here `request` is the original query event, `roleId` is the reporting role instance, and `engine` is its engine:

```csharp
using System;
using System.Data;
using Genetec.Sdk;
using Genetec.Sdk.Queries;

public static void SendRows(IEngine engine, Genetec.Sdk.EventsArgs.ReportQueryReceivedEventArgs request,
    Guid roleId, DataTable rows)
{
    if (rows.Rows.Count == 0)
        return;
    var data = new DataSet();
    data.Tables.Add(rows);
    var batch = new ReportQueryResults(request.Query.ReportQueryType)
    {
        QuerySource = request.QuerySource,
        ResultSource = roleId,
        Results = data,
        Succeeded = true,
        WaitForCompletion = false
    };
    engine.ReportManager.SendQueryResult(request.MessageId, batch);
}
```

After the **last** batch, call `engine.ReportManager.SendQueryCompleted(request.MessageId, request.QuerySource, roleId, true, ReportError.None, string.Empty)` on success. On failure send unsuccessful completion, not a successful partial answer. In a long-running handler stop the pending operation on cancellation; do not confuse cancellation with an empty success.

**Client.** Supply the report ID and query filter. Give the page callback the explicit `AsyncCallback` type to use the non-obsolete overload. Pass its argument to `EndPageQuery`; use `EndQuery` in the final callback. These are callbacks for one query execution, not independent requests for subsequent pages.

```csharp
using System;
using System.Data;
using Genetec.Sdk;
using Genetec.Sdk.Queries;

public static void ShowBatches(IEngine engine, Guid reportId, Action<DataTable> processRows,
    Action<QueryCompletedEventArgs> completed)
{
    var query = (CustomQuery)engine.ReportManager.CreateReportQuery(ReportType.Custom);
    query.CustomReportId = reportId;
    query.FilterData = "*";
    query.QueryTimeout = 30000; // Milliseconds for this example.

    AsyncCallback onPage = pending =>
    {
        QueryCompletedEventArgs page = query.EndPageQuery(pending);
        DataTable rows = page?.Data;
        if (rows == null)
            return;
        processRows(rows);
    };

    query.BeginQuery(pending =>
    {
        QueryCompletedEventArgs final = query.EndQuery(pending);
        completed(final);
    }, onPage, null);
}
```

**Usage and cleanup.** For the supplied report contract, call `ShowBatches(engine, RoleReport.Id, processRows, completed)` after logon. Keep the engine connected until completion. Supply the application’s batch consumer and completion handler.

The page callback does not expose chunk status. Display its rows provisionally. Inspect the final `Success`, `Error`, and `SubQueryErrors` before accepting the query outcome. For per-chunk status or error codes on successful targets, use `QueryAsync` and inspect `ProgressState` and `SubResults` instead. No persistent event handler is attached. In a workspace, marshal display updates onto the UI thread, stop applying them after close, and handle errors inside the callbacks. Page callbacks and final notification can be scheduled independently: do not use callback count to infer the number of contributing roles or assume the UI has processed all rows when the final callback starts.

## Production considerations

| Requirement | Choose |
| --- | --- |
| Display arriving rows from one custom query | `BeginQuery` with `callbackPerQuery` and `EndPageQuery`. Treat displayed rows as provisional until final status is known. |
| Collect returned chunks, identify their sources, or pass a cancellation token | `ReportManager.QueryAsync(query, token)`. Read the chunks after completion. The callback overload above has no cancellation-token parameter. |
| Keep memory proportional to a specified range, regardless of total history | Issue separate [bounded range queries](plugin-sdk-messaging-custom-reports#bound-the-data-returned-by-one-query); consume and release each before the next. |
| Acknowledge, retry, or resume individual chunks | Use addressed requests and the transfer contract in [Alternative: paced or resumable payloads](#alternative-paced-or-resumable-payloads). |

On the normal non-exporting callback path, the SDK can return **both** a page result and a merged final result. Do not process the final rows twice. Incremental display is not a constant-memory guarantee, a persistent transport stream, or flow control from the UI. Bound row counts and payload sizes at the role. See [Understanding callbackPerQuery](platform-sdk-report-manager#understanding-callbackperquery).

## Alternative: paced or resumable payloads

For a report display, the page and completion callbacks above are sufficient. Use the request manager to pace a byte transfer when the receiver must confirm each chunk. Use one bounded custom report query per range if the consumer must choose when to read. A runtime state property can replace a previous value, so it is not suitable for delivering every chunk.

Each SDK call sends one chunk and returns a reply. Your integration defines the session, sequence, size limit, and end of the transfer.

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

**Sender.** Read only the next chunk and await its acknowledgment before reusing the buffer. The 4096-byte limit belongs to this example, not the SDK.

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

**Receiver.** Process each chunk immediately instead of accumulating the entire input. Reject a mismatched stream, size, or sequence.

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

### Register and remove the chunk handler

On the receiving connection, construct `handler` as `new ChunkReceiver(streamId, output)` using the negotiated stream ID and the open destination stream. Register before accepting the first chunk.

```csharp
engine.RequestManager.AddAsyncRequestHandler<Chunk, bool>(handler.Write);
```

After completion or abort, remove the same handler. The caller owns the output stream and finalizes or discards it.

```csharp
engine.RequestManager.RemoveAsyncRequestHandler<Chunk, bool>(handler.Write);
```

### Send the transfer

In the producer’s transfer callback, `input` is the readable source stream and `receiver` is the remote entity GUID. Use the stream ID agreed at open:

```csharp
bool accepted = await SendChunksAsync(producer, receiver, streamId, input);
```

### Recovery and finalization

The minimal exchange assumes one already authorized sender, one transfer per receiver, and no automatic retries. A missing reply is ambiguous: the receiver might have written the chunk. Do not retry from zero into the same output. For concurrent transfers, register one handler and dispatch by transfer ID and authorized caller.

| Request | Producer sends | Consumer does before replying |
| --- | --- | --- |
| Open | Stream ID, data format, and any starting position | Authorize the caller, allocate a bounded receive buffer, and return the next expected sequence. |
| Chunk | Stream ID, sequence, and bounded payload | Verify ownership and sequence, process the chunk, then acknowledge the next expected sequence. |
| Close | Stream ID and final sequence | Confirm there are no missing chunks, finalize the result, and release the stream. |

In protocol pseudocode, the sender advances only after the receiver accepts the current chunk:

```text
next = Open(streamId).nextSequence
for each chunk starting at next:
    reply = SendChunk(streamId, next, chunk)
    if reply timed out: retry the same chunk with the same sequence only if duplicate detection is implemented
    if reply.nextSequence is not next + 1: stop and reconcile
    next = reply.nextSequence
Close(streamId, next)
```

Start with one chunk outstanding. Awaiting each acknowledgment prevents the producer from outrunning the consumer. On a timeout, retry the same sequence; acknowledge an identical, already processed chunk without processing it twice. Reject conflicting data for the same sequence. Expire abandoned streams. For files, see [upload offsets and completion](plugin-sdk-messaging-custom-reports#send-a-file-from-a-client-to-a-plugin).

Use a dedicated streaming or file-transfer transport when the consumer needs a continuous byte stream, sustained throughput, tight latency, or large payloads for which repeated request serialization and acknowledgment are unsuitable. A custom report is for rows, not a media transport. An SDK request can still authorize or coordinate a transfer without carrying its bytes. Test representative payload sizes and concurrency; these examples establish no rate or latency guarantee.

A **pull stream** reverses who requests each chunk. Send the offset and maximum length in a custom report filter, return one bounded chunk, consume it, and issue the next query. Do not substitute a single `QueryAsync` call that returns all batches at completion.

## Federation considerations

Remote roles return report rows to the host that initiated the query. Use a propagated report and host page callbacks. Do not carry binary chunks in hidden event payloads or infer a byte stream, backpressure, or hard memory bound. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-reports-query-two-remote-sites).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
