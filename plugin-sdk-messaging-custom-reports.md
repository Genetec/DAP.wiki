# Exchange rows and file ranges with custom reports

A client needs a table of connection observations from a plugin. It submits a custom report query. The plugin supplies the rows; the SDK returns them to the client. The client does not need a Security Desk report task, page, or results grid.

Start with one role that keeps its last four connection checks in memory. Each check adds a row, even when the status does not change. The role returns the retained rows in one batch, oldest first. For example, after a disconnect and a reconnect, the client sees both observations:

| RoleId | ObservedUtc | Connected |
| --- | --- | --- |
| Instance GUID of the reporting role | 09:30 UTC on the observation date | false |
| Same role | 09:32 UTC on the observation date | true |

## Return data without creating a report task

```mermaid
sequenceDiagram
    participant C as Logged-on SDK client
    participant R as Reporting plugin role
    C->>R: Query by report ID and filter
    opt Matching observations are available
        R-->>C: One batch containing the connection history table
    end
    R-->>C: Completion status
    C->>C: Check completion and read the rows
```

### Shared report contract

Put this identifier in a project referenced by both the plugin and the client. It identifies the **report**, not a role or server. Choose a new stable ID for your own report.

```csharp
using System;

public static class RoleReport
{
    public static readonly Guid Id = new Guid("bed7cee4-824e-41d8-b948-f259a7360e19");
}
```

Both sides agree on the table name `ConnectionHistory` and the three columns above. The example accepts `*` for all contributing roles, or a role instance GUID for that role's rows. This is your filter format, not a Directory routing instruction. It does not grant access.

### Role: advertise the report and handle the query

Add these overrides to an existing registered `Plugin` role. Keep any other report IDs, supported query types, and handlers your role already has. Advertising the report lets Security Center call `OnQueryReceived`; there is no request manager handler to register or remove.

This example is for non-private observations that every user permitted to run the report may read. For restricted data, enforce the integration's access policy before building or sending rows. Do not use `request.QuerySource` as a user identity: it identifies the requesting application.

```csharp
using System;
using System.Collections.Generic;
using System.Data;
using Genetec.Sdk;
using Genetec.Sdk.EventsArgs;
using Genetec.Sdk.Queries;

public override List<ReportQueryType> SupportedQueries => new List<ReportQueryType> { ReportQueryType.Custom };
public override List<Guid> SupportedCustomReports => new List<Guid> { RoleReport.Id };

protected override void OnQueryReceived(ReportQueryReceivedEventArgs request)
{
    if (!(request.Query is CustomQuery query) || query.CustomReportId != RoleReport.Id)
        return;

    ReportError outcome = ReportError.None;
    try
    {
        DataTable rows = ReadHistory(query.FilterData, query.MaximumResultCount, out bool truncated);
        SendRows(request, rows);
        if (truncated)
            outcome = ReportError.TooManyResults;
    }
    catch (Exception error)
    {
        System.Diagnostics.Trace.TraceError(error.ToString());
        outcome = ReportError.Unknown;
    }

    Engine.ReportManager.SendQueryCompleted(request.MessageId, request.QuerySource, PluginGuid,
        outcome == ReportError.None, outcome, outcome == ReportError.None ? string.Empty : outcome.ToString());
}

private void SendRows(ReportQueryReceivedEventArgs request, DataTable rows)
{
    if (rows.Rows.Count == 0)
        return;

    var data = new DataSet();
    data.Tables.Add(rows);
    var batch = new ReportQueryResults(request.Query.ReportQueryType)
    {
        QuerySource = request.QuerySource,
        ResultSource = PluginGuid,
        Results = data,
        Succeeded = true,
        WaitForCompletion = false
    };
    Engine.ReportManager.SendQueryResult(request.MessageId, batch);
}
```

**Where the rows come from.** Add these members to the same role. In its existing load callback, initialize the columns before starting device monitoring. Call `RecordConnectionState(connected)` whenever the integration records a check. `PluginGuid` identifies the running role. The lock keeps a query from reading the table halfway through an update. The SDK send happens after releasing the lock.

```csharp
private readonly DataTable history = new DataTable("ConnectionHistory");

protected override void OnPluginLoaded()
{
    history.Columns.Add("RoleId", typeof(Guid));
    history.Columns.Add("ObservedUtc", typeof(DateTime)).DateTimeMode = DataSetDateTime.Utc;
    history.Columns.Add("Connected", typeof(bool));
}

private void RecordConnectionState(bool connected)
{
    lock (history)
    {
        if (history.Rows.Count == 4)
            history.Rows.RemoveAt(0);
        history.Rows.Add(PluginGuid, DateTime.UtcNow, connected);
    }
}

private DataTable ReadHistory(string filter, int maximumRows, out bool truncated)
{
    lock (history)
    {
        DataTable rows = history.Clone(); // Same columns, initially no rows.
        truncated = false;
        if (filter != "*" && (!Guid.TryParse(filter, out Guid roleId) || roleId != PluginGuid))
            return rows;

        foreach (DataRow observation in history.Rows)
        {
            if (maximumRows > 0 && rows.Rows.Count == maximumRows)
            {
                truncated = true; // Another matching observation exists.
                break;
            }
            rows.ImportRow(observation);
        }
        return rows;
    }
}
```

Four is the role's **retention** limit, not the SDK query limit. No observations after restart means no rows, not “disconnected.” With four retained rows and a positive `MaximumResultCount` of two, the role sends two rows and completes with `TooManyResults`. With exactly two retained rows and the same limit, it completes successfully. This check limits one role's contribution. The client must also check the overall result and every reported target.

### Client: execute the report and read the rows

Use a logged-on Platform SDK client. Create **one query** with the shared report ID. The client below waits for completion before exposing any rows. It treats failure, truncation, and cancellation differently from an empty successful result.

```csharp
using System;
using System.Collections.Generic;
using System.Data;
using System.Threading;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.Queries;
using Genetec.Sdk.Queries.AsyncResult;
using Genetec.Sdk.EventsArgs.Query;

private static async Task<List<DataRow>> ReadConnectionHistoryAsync(
    Engine engine, string filter, CancellationToken token)
{
    var query = (CustomQuery)engine.ReportManager.CreateReportQuery(ReportType.Custom);
    query.CustomReportId = RoleReport.Id;
    query.FilterData = filter;

    ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);
    token.ThrowIfCancellationRequested();
    IReportQueryCompletedEventArgs completion = result.CompletionResult;
    if (completion == null || !completion.IsSuccessful || completion.Error != ReportError.None)
        throw new InvalidOperationException($"Connection history incomplete: {completion?.Error}");

    if (completion.SubResults != null)
    {
        foreach (var target in completion.SubResults)
        {
            if (!target.IsSuccessful || target.Error != ReportError.None)
                throw new InvalidOperationException($"Incomplete result from {target.SystemGuid}: {target.Error}");
        }
    }

    var rows = new List<DataRow>();
    if (result.Results != null)
    {
        foreach (var batch in result.Results)
        {
            if (batch.ProgressState == ReportQueryResultProgressState.WaitingForResults)
                continue;
            if (batch.ProgressState != ReportQueryResultProgressState.Success)
                throw new InvalidOperationException($"Incomplete batch from {batch.QueryResultSource}.");

            DataSet data = batch.ResultContainer?.DataSet;
            if (data == null || data.Tables.Count == 0)
                continue; // A successful status need not carry rows.

            DataTable table = data.Tables["ConnectionHistory"];
            if (table == null)
                throw new InvalidOperationException("Expected a ConnectionHistory table in the data batch.");

            foreach (DataRow row in table.Rows)
                rows.Add(row);
        }
    }
    return rows;
}
```

In a console client based on the DAP samples, use the logged-on `engine` and cancellation token supplied to `RunAsync`:

```csharp
protected override async Task RunAsync(Engine engine, CancellationToken token)
{
    List<DataRow> rows = await ReadConnectionHistoryAsync(engine, "*", token);
    Console.WriteLine($"{rows.Count} observation(s)");
    foreach (DataRow row in rows)
        Console.WriteLine($"{row["RoleId"]}: {row["ObservedUtc"]:O}, connected = {row["Connected"]}");
}
```

**Expected result:** With the two observations shown above, one supporting role sends one batch and the console prints two rows. A later check adds another row; it does not overwrite the previous status. With no observations, it prints zero after successful completion. An exception or cancellation does not produce a successful zero count. An empty result does not prove a particular role executed the query.

To see truncation, record a third observation and set `query.MaximumResultCount = 2;` before calling `QueryAsync`. The role sends at most two rows. The client reports an incomplete query instead of printing those rows as the entire history.

For complete projects, see [report registration and callbacks in CustomReportSample](https://github.com/Genetec/DAP/blob/main/Samples/Plugin%20SDK/CustomReportSample/Server/SamplePlugin.cs), [its row builder and sender](https://github.com/Genetec/DAP/blob/main/Samples/Plugin%20SDK/CustomReportSample/Server/CustomReportHandler.cs), and [the client query in CustomReportQuerySample](https://github.com/Genetec/DAP/blob/main/Samples/Platform%20SDK/CustomReportQuerySample/CustomReportQuerySample.cs#L25). Those samples use a different filter and columns.

### Completion, cancellation, and cleanup

There is nothing to detach after this short query. Keep normal role disposal and observe the client task, including cancellation. For a long-running query, use `OnQueryCancelled` to stop the correct pending operation and release its resources. Do not report partial work as a complete answer. Check both the success flag and the error code: `TooManyResults` can indicate truncation even when a flag is true.

### Choose how the client consumes results

Stop at the example above for a small history. For more records, use [incremental report callbacks](plugin-sdk-messaging-streaming#minimal-exchange) to send several fresh tables for one query. Enforce the result limit across all batches, not once per batch. For a large history, read bounded batches from the data source instead of constructing a complete table first.

The same client query can [collect results from several roles](plugin-sdk-messaging-scatter-gather). To display provisional rows before the query finishes, use [incremental report callbacks](plugin-sdk-messaging-streaming). For remote sites, the host must [select the host-side Federation roles](plugin-sdk-messaging-federation#custom-reports-query-two-remote-sites) in `QueryEntities`; the row filter does not select a remote system.

## Bound the data returned by one query

If you only need rows, the previous example is complete. Continue here if the client must retrieve a large file in bounded ranges.

A byte-array result is not a file stream. `QueryAsync` returns the collected result batches when the query finishes. Sending 10 large files in 10 batches within one query does not limit the client to keeping one file in memory.

For a large file, one integration-defined alternative is a *range query*: send a file ID, immutable version, offset, and maximum byte count in each query. Return one bounded chunk, its actual offset, total length, and version. Append only the expected range, release that query result before requesting the next, and verify length and digest before making the finished file available. Reject a version change rather than combining bytes from different files. Check access on every request.

Use one bounded report result per range; the file need not be embedded in JSON, XML, or an event.

### Send a file from a client to a plugin

The custom query above sends bytes from the answering role to the caller. For the opposite direction, avoid placing the entire file in a query filter or request body. Use bounded request manager messages and verify the received length and digest on the server before reporting success.

Define `BeginUpload`, `WriteChunk`, and `CompleteUpload` request contracts. The role returns a transfer ID and the next expected offset. Associate the transfer ID with the authorized caller. Verify the caller’s access to that transfer before accepting a chunk or completing the upload.

The client sends one chunk at a time and advances only after the role confirms the offset it committed. On retry, acknowledge a matching duplicate rather than writing those bytes twice. Reject overlapping or out-of-order data that does not match.

Enforce per-transfer and total storage limits, expire abandoned transfers, and never let a caller supply an unrestricted destination path. These are application-defined operations, not SDK file-transfer methods. Test the transfer with representative payload sizes and concurrent clients before choosing the chunk size.

## Implement pagination separately from report batching

For request manager pagination, put the filter, page size, and continuation token in the request contract. Return the records and next token in the response. For custom report pagination, put the same inputs in `FilterData`. Define how the client receives the next token, for example as a result column on the final row. Define an empty first page as complete. The token format and end condition belong to the integration.

Order by a stable key with a unique tie-breaker. For example, order by timestamp and record ID together. Return rows strictly after the last pair. If the server reads one more record than the requested page size, return only the requested rows and issue the token for the **last returned** row. Omit the token on the last page.

When all pages must describe a fixed snapshot, bind the token to the caller, filter, and dataset version. Read each page from that version. If it is no longer available, reject the token and have the caller start again. Enforce the maximum page size at the role.

For example, suppose the ordered record IDs for a fixed filter are 31, 32, and 33. The client asks for two records. The role reads three, returns 31 and 32, and issues a token for 32. On the second request it resumes **after 32**, returns 33, and omits the token. If it issued a token for 33 on the first request, the client would silently skip that record. With the request manager, the client sends two requests and receives a response to each. With a custom report, the client executes two queries, each with its own completion.

In contrast, a report handler can call `SendQueryResult` several times for **one** query before signaling completion. The caller does not request page two when batch two arrives. A query result limit is not a continuation token. See [Streaming](plugin-sdk-messaging-streaming#minimal-exchange) for the role and client code that handles batches.

See [Streaming](plugin-sdk-messaging-streaming) for paced delivery and the [messaging overview](plugin-sdk-messaging-patterns) for other exchanges.
