# Streaming in Security Center

Use native report batching when a page should show the first records without waiting for the whole report. The client still submits **one** query. The role can send several batches of rows, then one completion. The client does not request page two or acknowledge each batch.

| When does the client need the rows? | SDK operation |
| --- | --- |
| After the query finishes | Await `ReportManager.QueryAsync`, then read the collected batches and their statuses. |
| As batches arrive | Call `BeginQuery` with a batch callback and a completion callback. Read each available table with `EndPageQuery`. Check the final outcome with `EndQuery`. |

For example, a role has retained four connection checks. The [connection history report](plugin-sdk-messaging-custom-reports#return-data-without-creating-a-report-task) sends them in one table. Here the role sends two tables of two observations so the client can process the first without waiting for the second.

```mermaid
sequenceDiagram
    participant C as Workspace client
    participant R as Reporting role
    C->>R: Begin one custom query
    R-->>C: SendQueryResult (first two rows)
    C->>C: EndPageQuery, show provisional rows
    R-->>C: SendQueryResult (next two rows)
    C->>C: EndPageQuery, show provisional rows
    R-->>C: SendQueryCompleted
    C->>C: EndQuery, check outcome
```

## Minimal exchange

### Plugin role: send two rows at a time

Keep the [report ID, registration, filter, result limit and completion handling](plugin-sdk-messaging-custom-reports#role-advertise-the-report-and-handle-the-query) unchanged. In `OnQueryReceived`, replace **only** `SendRows(request, rows);` with the following loop. `rows` is already filtered and limited. Each new table has the same columns; `SendRows` attaches it to a new result batch.

```csharp
const int batchSize = 2;
for (int first = 0; first < rows.Rows.Count; first += batchSize)
{
    DataTable batch = rows.Clone();
    int end = Math.Min(first + batchSize, rows.Rows.Count);
    for (int index = first; index < end; index++)
        batch.ImportRow(rows.Rows[index]);

    SendRows(request, batch);
}
```

Three rows produce a batch of two and a batch of one. Zero rows produce no data batch. The existing callback still sends **one completion**, including for zero rows, truncation, or failure. Two is a teaching example, not an SDK batch size. The [DAP custom report handler](https://github.com/Genetec/DAP/blob/main/Samples/Plugin%20SDK/CustomReportSample/Server/CustomReportHandler.cs#L32) uses the same principle with larger batches.

### Workspace client: read a batch and check completion

In an existing logged-on Workspace module, call `StartHistoryQuery()` from the command that displays history. This example writes to the client trace, not directly to a WPF control. The final argument to `BeginQuery` is the query itself, so each named callback can retrieve the correct query from `AsyncState`.

```csharp
using System;
using System.Data;
using System.Diagnostics;
using Genetec.Sdk;
using Genetec.Sdk.Queries;

private void StartHistoryQuery()
{
    var query = (CustomQuery)Workspace.Sdk.ReportManager.CreateReportQuery(ReportType.Custom);
    query.CustomReportId = RoleReport.Id;
    query.FilterData = "*";
    query.QueryTimeout = 30000; // Milliseconds.
    AsyncCallback onBatch = OnHistoryBatch;
    query.BeginQuery(OnHistoryCompleted, onBatch, query);
}

private void OnHistoryBatch(IAsyncResult pending)
{
    var query = (CustomQuery)pending.AsyncState;
    try
    {
        DataTable rows = query.EndPageQuery(pending)?.Data;
        if (rows == null)
            return;

        foreach (DataRow row in rows.Rows)
            Trace.WriteLine($"Provisional: {row["ObservedUtc"]:O}, connected = {row["Connected"]}");
    }
    catch (Exception error)
    {
        Trace.TraceError($"Could not display this batch: {error.Message}");
    }
}

private void OnHistoryCompleted(IAsyncResult pending)
{
    var query = (CustomQuery)pending.AsyncState;
    try
    {
        QueryCompletedEventArgs final = query.EndQuery(pending);
        if (final == null || !final.Success || final.Error != ReportError.None || final.SubQueryErrors.Count != 0)
        {
            Trace.TraceWarning($"History query incomplete: {final?.Error}. Do not rely on a complete history.");
            return;
        }

        Trace.WriteLine("History query completed without a reported error.");
    }
    catch (Exception error)
    {
        Trace.TraceError($"Could not read the query outcome: {error.Message}");
    }
}
```

**Expected result:** With four retained rows and no truncation, the batch callbacks can print four provisional observations. The completion callback reports the **query** outcome, not whether every display callback succeeded or finished. Do not print the merged final data again. Callbacks can be scheduled independently; do not infer completion, source count, or guaranteed callback order from the trace.

No persistent listener is installed. Keep the engine connected until completion. For a real page, marshal changes to the UI thread and discard updates after close. Handle a failure to start the query at the calling command as well as errors in the callbacks.

## Production considerations

| Requirement | Choose |
| --- | --- |
| Display arriving rows from one custom query | `BeginQuery` with `callbackPerQuery` and `EndPageQuery`. Treat displayed rows as provisional until final status is known. |
| Collect returned chunks, identify their sources, or pass a cancellation token | `ReportManager.QueryAsync(query, token)`. Read the chunks after completion. The callback overload above has no cancellation-token parameter. |
| Keep memory proportional to a specified range, regardless of total history | Issue separate [bounded range queries](plugin-sdk-messaging-custom-reports#bound-the-data-returned-by-one-query); consume and release each before the next. |
| Acknowledge, retry, or resume individual chunks | Use addressed requests and the transfer contract in [Alternative: paced or resumable payloads](#alternative-paced-or-resumable-payloads). |

A batch callback does not expose the chunk's progress status. For per-chunk status or warning codes on targets marked successful, use the validated `QueryAsync` reader instead. On the normal non-exporting callback path, the SDK can return **both** a page result and a merged final result. Do not process the final rows twice. Incremental display is not a constant-memory guarantee, a persistent transport stream, or flow control from the UI. Bound row counts and payload sizes at the role. See [Understanding callbackPerQuery](platform-sdk-report-manager#understanding-callbackperquery).

### Alternative: paced or resumable payloads

For a report display, the page and completion callbacks above are sufficient. Use the request manager to pace a byte transfer when the receiver must confirm each chunk. Use one bounded custom report query per range if the consumer must choose when to read. A runtime state property can replace a previous value, so it is not suitable for delivering every chunk.

Each addressed request carries a bounded chunk. The receiver replies after consuming it. Your integration supplies the transfer ID, sequence, size limit, and end condition; these are not SDK file-transfer operations. Do not retry blindly after a timeout: the receiver might already have written the bytes.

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
