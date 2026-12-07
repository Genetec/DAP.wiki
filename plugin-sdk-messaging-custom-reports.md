# Exchange rows and file ranges with custom reports

Use a custom report when a client needs a set of records. The client submits a query, and each participating role returns matching rows. Your integration defines the columns and the filter.

In this example, the client requests connection history. Each row describes one observation recorded by a plugin role. A row for a disconnect contains:

| `RoleId` | `ObservedUtc` | `Connected` |
| --- | --- | --- |
| The GUID of the role that recorded the observation | The UTC time it recorded the disconnect | `false` |

The role supplies the rows. The client runs the query and reads the result table directly, without creating a Security Desk task, report page, or results grid.

For a host query spanning remote Security Center systems, see [Federated custom reports](plugin-sdk-messaging-federation#custom-reports-query-two-remote-sites). Add a Federation role to `QueryEntities` to select a remote site. Set `FilterData` to select the rows your integration returns.

## Return data without creating a report task

The client asks for recent connection history. Use a role instance GUID to include one role's data, or the literal `*` to include data from all participating roles. Each matching role returns up to its last 10 observations, oldest first within that role. The filter selects rows; it does not grant access or specify a physical server. The report ID selects the report. The filter selects the data.

```mermaid
sequenceDiagram
    participant C as SDK client
    participant R as Supporting role
    C->>R: Custom query with report ID and filter
    alt Role matches and history is available
        loop Up to four rows per batch
            R-->>C: Rows with role GUID, UTC time, and connection state
        end
    else No match or no observations
        R->>R: No row to send
    end
    R-->>C: Query completed
    C->>C: Check completion, then read rows
```

### Shared report contract

Both projects use the same report ID and filter format. The filter is a role GUID string or `*`. Each row contains three columns: `RoleId` is a `Guid`, `ObservedUtc` is a `DateTime` in UTC, and `Connected` is a `bool`. `Connected` describes the external connection at the observation time, not the current online state of the Security Center role. The report ID below identifies this example; choose a unique ID for a new report and keep it across versions.

```csharp
using System;
using System.Collections.Generic;
using System.Data;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.EventsArgs;
using Genetec.Sdk.EventsArgs.Query;
using Genetec.Sdk.Plugin;
using Genetec.Sdk.Queries;
using Genetec.Sdk.Queries.AsyncResult;

public static class RoleReport
{
    public static readonly Guid Id = new Guid("bed7cee4-824e-41d8-b948-f259a7360e19");

    public static DataTable BuildRows(Guid reportingRole, string filter,
        IEnumerable<(DateTime Utc, bool Connected)> observations)
    {
        var table = new DataTable("ConnectionHistory");
        table.Columns.Add("RoleId", typeof(Guid));
        table.Columns.Add("ObservedUtc", typeof(DateTime)).DateTimeMode = DataSetDateTime.Utc;
        table.Columns.Add("Connected", typeof(bool));
        if (filter == "*" || (Guid.TryParse(filter, out Guid requestedRole) && requestedRole == reportingRole))
        {
            foreach ((DateTime utc, bool connected) in observations)
                table.Rows.Add(reportingRole, utc, connected);
        }
        return table;
    }
}
```

### Role: advertise the report and handle the query

Start with a registered Plugin SDK role. For the registration steps, see [Plugin development workflow](plugin-sdk-overview#development-workflow). Add the overrides below to that role class; retain its existing plugin descriptor and any other supported reports. The role's plugin type GUID and the report GUID serve different purposes.

Advertising the report makes the role eligible to handle it; the SDK dispatches matching queries to `OnQueryReceived`. Do not also attach a request manager handler.

This example assumes that any user allowed to run the report may read the recorded connection statuses. A filter is not an access check. For restricted history, enforce the integration’s access policy before returning rows; `QuerySource` identifies the requesting application, not the user.

```csharp
public class ReportingRole : Plugin
{
    private readonly Queue<(DateTime Utc, bool Connected)> history = new Queue<(DateTime Utc, bool Connected)>();

    // Call from the integration's external connection callback.
    public void RecordConnectionState(bool connected)
    {
        lock (history)
        {
            if (history.Count == 10)
                history.Dequeue();
            history.Enqueue((DateTime.UtcNow, connected));
        }
    }

    public override List<ReportQueryType> SupportedQueries => new List<ReportQueryType> { ReportQueryType.Custom };
    public override List<Guid> SupportedCustomReports => new List<Guid> { RoleReport.Id };

    protected override void OnQueryReceived(ReportQueryReceivedEventArgs request)
    {
        if (!(request.Query is CustomQuery query) || query.CustomReportId != RoleReport.Id)
            return;

        try
        {
            (DateTime Utc, bool Connected)[] snapshot;
            lock (history)
                snapshot = history.ToArray();
            DataTable rows = RoleReport.BuildRows(PluginGuid, query.FilterData, snapshot);
            const int batchSize = 4;
            for (int offset = 0; offset < rows.Rows.Count; offset += batchSize)
            {
                DataTable part = rows.Clone();
                int end = Math.Min(offset + batchSize, rows.Rows.Count);
                for (int index = offset; index < end; index++)
                    part.ImportRow(rows.Rows[index]);

                var data = new DataSet();
                data.Tables.Add(part);
                var batch = new ReportQueryResults(query.ReportQueryType)
                {
                    QuerySource = request.QuerySource,
                    ResultSource = PluginGuid,
                    Results = data,
                    Succeeded = true,
                    WaitForCompletion = false
                };
                Engine.ReportManager.SendQueryResult(request.MessageId, batch);
            }
        }
        catch (Exception error)
        {
            Engine.ReportManager.SendQueryCompleted(request.MessageId, request.QuerySource, PluginGuid,
                false, ReportError.Unknown, error.Message);
            return;
        }
        Engine.ReportManager.SendQueryCompleted(request.MessageId, request.QuerySource, PluginGuid,
            true, ReportError.None, string.Empty);
    }

    protected override void Dispose(bool disposing)
    {
        // This synchronous handler owns no subscriptions or background work.
    }
}
```

Call `RecordConnectionState(true)` when the integration establishes its external connection and `RecordConnectionState(false)` when it loses that connection. The history is bounded and in memory. After a role restart, the report stays empty until the integration records another observation.

The four-row batch size makes the example observable with a short history. It is not an SDK limit. Send completion once per handled query, not once per batch. For large histories, read and send bounded batches at the data source instead of building a complete table first.

### Client: execute the report and read the rows

Use `DataTable history = await ReadConnectionHistoryAsync(engine, selectedRoleGuid, cancellationToken)` on a logged-on client. A null result means incomplete; it is not an empty successful history. Pass the selected role instance GUID, not its plugin type GUID. A matching role with history returns its available observations. With clean completion statuses and no row batches, the method returns an empty table. That does not prove that a particular role handled the query.

```csharp
public static async Task<DataTable> ReadConnectionHistoryAsync(IEngine engine, Guid selectedRoleGuid, CancellationToken cancellationToken)
{
    var query = (CustomQuery)engine.ReportManager.CreateReportQuery(ReportType.Custom);
    query.CustomReportId = RoleReport.Id;
    query.FilterData = selectedRoleGuid.ToString("D");

    ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, cancellationToken);
    cancellationToken.ThrowIfCancellationRequested();
    IReportQueryCompletedEventArgs completion = result.CompletionResult;
    if (completion == null || !completion.IsSuccessful || completion.Error != ReportError.None ||
        completion.SubResults?.Any(target => !target.IsSuccessful || target.Error != ReportError.None) == true)
    {
        return null;
    }

    var history = new DataTable("ConnectionHistory");
    if (result.Results == null)
        return history;
    foreach (IReportQueryResultReceivedEventArgs batch in result.Results)
    {
        if (batch.ProgressState == ReportQueryResultProgressState.WaitingForResults)
            continue;
        if (batch.ProgressState != ReportQueryResultProgressState.Success)
            return null;

        DataTable table = batch.ResultContainer?.DataSet?.Tables["ConnectionHistory"];
        if (table == null)
            continue;
        history.Merge(table);
    }
    return history;
}
```

### Completion, cancellation, and cleanup

Send completion for every handled query, even if it produced no rows. In this local handler, `ResultSource`, the `RoleId` column, and the `systemGuid` argument to `SendQueryCompleted` all use `PluginGuid` by design. They identify the source of the chunk, the role that recorded the row, and the target reporting completion, respectively. Their values need not coincide for other producers or through Federation.

Check the flag and error code separately at both levels. For example, `ReportError.TooManyResults` means the answer was truncated even when the overall flag is true. Only merge successful batches. Do not treat partial results from a failed or canceled query as a complete answer. Observe the client task, including cancellation. This bounded synchronous example has no per-query worker to stop or event handler to remove. For a longer query, override `OnQueryCancelled`, correlate cancellation with the correct pending query, stop producing rows, and release the per-query resources. Preserve the rest of your role's disposal logic.

The [DAP client sample](https://github.com/Genetec/DAP/blob/main/Samples/Platform%20SDK/CustomReportQuerySample/CustomReportQuerySample.cs) and [plugin handler](https://github.com/Genetec/DAP/blob/main/Samples/Plugin%20SDK/CustomReportSample/Server/CustomReportHandler.cs) on GitHub show a larger filter and binary column.

### Choose how the client consumes results

Use [scatter/gather with `QueryAsync`](plugin-sdk-messaging-scatter-gather) when you need source-tagged chunks, overall and reported dispatch-target statuses, or a cancellation token. Use [incremental report callbacks](plugin-sdk-messaging-streaming) when the page should process rows while the same query is still running. In both cases the role sends batches and one completion; the client consumption API is different.

## Bound the data returned by one query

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
