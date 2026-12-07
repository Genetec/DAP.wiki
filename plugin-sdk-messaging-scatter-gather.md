# Scatter/gather in Security Center

In scatter/gather, one caller requests data from several sources and collects the responses. When several roles support the same custom report, the client can submit one query instead of sending a separate request to each role. Security Center distributes the query to participating sources and collects their results. Use separate request manager calls when you need an operation on **these exact role instance GUIDs** with a separate outcome or deadline for each.

The client queries roles on the same Security Center system. To include a remote site, add that site's Security Center Federation role to the query on the host. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant C as Client
    participant M as Report manager
    participant A as Supporting role A
    participant B as Supporting role B
    C->>M: One custom query
    M->>A: Dispatch
    M->>B: Dispatch
    A-->>M: Rows in one or more batches, then completion
    B-->>M: Completion, possibly without rows
    M-->>C: Result chunks and completion status
```

## Minimal exchange

**Shared contract and role registration.** This example reuses the [connection history report](plugin-sdk-messaging-custom-reports) to show how one query collects rows from several roles. Each contributing role advertises `ReportQueryType.Custom` in `SupportedQueries` and the same report GUID in `SupportedCustomReports`. Its handler accepts `*` for all authorized sources, sends zero or more batches with `SendQueryResult`, and calls `SendQueryCompleted` even when it has no rows. Each row contains `RoleId`, `ObservedUtc`, and `Connected`. The report GUID, filter meaning, schema, and row authorization belong to the integration.

**Client.** Supply an empty dictionary for this query and the report ID advertised by the roles. The client does not enumerate roles, start a task per server, or implement a reply collector. The `*` filter is interpreted by this example's role handler, not by the Directory as an instruction to contact every role or Federation system. This example groups successful chunks by source and returns the SDK result, including partial failures; a caller that requires a complete answer should stop if the overall status or any required source indicates failure or truncation.

```csharp
using System;
using System.Data;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.EventsArgs.Query;
using Genetec.Sdk.Queries;
using Genetec.Sdk.Queries.AsyncResult;

public static async Task<ReportQueryAsyncResult> ReadAcrossRolesAsync(IEngine engine, Guid reportId,
    CancellationToken token, IDictionary<Guid, DataTable> rowsBySource)
{
    var query = (CustomQuery)engine.ReportManager.CreateReportQuery(ReportType.Custom);
    query.CustomReportId = reportId;
    query.FilterData = "*";

    ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);
    if (result.CompletionResult == null || result.Results == null)
        return result;
    foreach (IReportQueryResultReceivedEventArgs chunk in result.Results)
    {
        if (chunk.ProgressState != ReportQueryResultProgressState.Success)
            continue;
        DataTable rows = chunk.ResultContainer?.DataSet?.Tables["ConnectionHistory"];
        if (rows == null)
            continue;
        if (!rowsBySource.TryGetValue(chunk.QueryResultSource, out DataTable collected))
        {
            collected = rows.Clone();
            rowsBySource.Add(chunk.QueryResultSource, collected);
        }
        collected.Merge(rows);
    }
    return result;
}
```

**Usage and cleanup.** In the client task, await `ReadAcrossRolesAsync(engine, RoleReport.Id, cancellationToken, rowsBySource)`. Cancel the task's token on close and observe the query task. The client does not register a result handler for each role. A long-running role handler must honor `OnQueryCancelled` and release its own pending work.

## Production considerations

Check the flag and error code for the overall query and for every reported dispatch target, even when the overall code is `None`: `TooManyResults` indicates a result limit, not a complete dataset. A source may contribute several chunks or none. Keep these identifiers separate:

| Identifier | Meaning in this report |
| --- | --- |
| `chunk.QueryResultSource` | The result-source GUID carried by this **chunk**. The example role sets `ReportQueryResults.ResultSource = PluginGuid`; another producer or forwarding role can supply a different source. |
| `row["RoleId"]` | The **role that owns the observation**, explicitly written into the application’s row schema. Use this column to group the history by originating role. |
| `subResult.SystemGuid` in `CompletionResult.SubResults` | The **dispatched system or target** to which this subquery status applies. It is not a row identifier or a guaranteed inventory of individual plugin roles. In a direct local query the example passes its role GUID to `SendQueryCompleted`; a Federation role can report completion to the host under its own GUID for the remote query. |

Do not join rows to subresults by GUID equality unless that mapping is established for the specific query and topology. Subresults can be empty even when chunks were returned. If the caller needs proof that **each named role** completed, use an explicit per-role reply or an application-defined result identifying each contributor, including roles with zero matching rows. Neither an empty success nor a missing subresult proves what a particular plugin executed. See [Handling partial failures](platform-sdk-report-manager#handling-partial-failures).

### Alternative: explicitly address each role

Use individual requests when the caller must choose the roles and track each reply, timeout, or failure separately. Here the integration supplies the role list, concurrency limit, and partial-result policy. Individual events do not indicate when all addressed roles have replied. Entity state can supply current snapshots but not a shared query completion.

The SDK returns one task per role. Your caller chooses the targets and collects their individual outcomes.

**Shared contract.** This example applies the [request/response capacity check](plugin-sdk-messaging-request-response#minimal-exchange) to several roles. Each returns the available byte count for its own configured volume.

```csharp
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using System.Runtime.Serialization;
using Genetec.Sdk;
using Genetec.Sdk.Workflows;

[DataContract]
public sealed class CheckExportCapacity
{ }
```

**Sender.** This is one bounded batch of distinct roles. The tasks start in the first loop, before the second loop awaits any reply.

```csharp
public static async Task GatherAsync(IEngine engine, IReadOnlyCollection<Guid> batch,
    IDictionary<Guid, long> replies, IDictionary<Guid, SdkException> failures)
{
    var requests = new Dictionary<Guid, Task<long>>();
    var message = new CheckExportCapacity();
    foreach (Guid role in batch.Distinct())
        requests.Add(role, engine.RequestManager.SendRequestAsync<CheckExportCapacity, long>(role, message));

    foreach (KeyValuePair<Guid, Task<long>> request in requests)
    {
        try
        {
            replies[request.Key] = await request.Value;
        }
        catch (SdkException error)
        {
            failures[request.Key] = error;
        }
    }
}
```

**Receiver.** Register the handler on **each** target role. Keep one handler per role and read the configured local volume when a request arrives.

```csharp
public sealed class CapacityHandler
{
    private readonly System.IO.DriveInfo volume;

    public CapacityHandler(string volumeRoot) => volume = new System.IO.DriveInfo(volumeRoot);

    public Task<long> Read(CheckExportCapacity request, RequestManagerContext caller)
    {
        caller.RequestCancellationToken.ThrowIfCancellationRequested();
        return Task.FromResult(volume.AvailableFreeSpace);
    }
}
```

#### Register and remove the addressed handler

On each role, construct `handler` with its configured local export volume root. Register on load and remove on disposal. Check the caller’s permission before exposing this operational data.

```csharp
engine.RequestManager.AddAsyncRequestHandler<CheckExportCapacity, long>(handler.Read);
```

In each role’s disposal path, remove its handler.

```csharp
engine.RequestManager.RemoveAsyncRequestHandler<CheckExportCapacity, long>(handler.Read);
```

#### Run the addressed check

In the client’s pre-export check, pass the selected role instance GUIDs. Keep replies separate from failures:

```csharp
var replies = new Dictionary<Guid, long>();
var failures = new Dictionary<Guid, SdkException>();
await GatherAsync(client, new[] { firstRole, secondRole }, replies, failures);
```

#### Limit the fan-out

Limit the batch size before starting requests. Await one batch before creating the next. Return structured per-role results or errors when another component consumes them. A failed request does not mean zero bytes are available. Two roles can use the same volume; their replies are not necessarily additive. Decide whether a partial result is useful. Retry only failed destinations when sending again could repeat successful work.

## Federation considerations

Host fans out through selected Federation roles; remote and eligible local batches return. Add each host Federation role GUID to the query separately. Keep the dispatch target GUID, the chunk source GUID, and the row’s originating role ID separate. Check completion errors even when the overall query succeeds. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-reports-query-two-remote-sites).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
