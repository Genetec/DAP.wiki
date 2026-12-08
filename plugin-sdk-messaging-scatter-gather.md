# Scatter/gather in Security Center

**One custom report query can collect rows from several plugin roles.** The client asks once. Security Center distributes the query to roles that support the report, gathers the batches and returns the query outcome. The client does not need to find each role or send each one a message.

For example, run the [connection history report](plugin-sdk-messaging-custom-reports#return-data-without-creating-a-report-task) with two roles. Suppose role A has just one retained observation, a successful connection check, and role B has just one, a failed connection check. One query now returns two rows. If either role retained more observations, it can contribute more than one row. A row saying **disconnected** is a valid observation, not a report failure.

```mermaid
sequenceDiagram
    participant C as Client
    participant M as Report manager
    participant A as Role A
    participant B as Role B
    C->>M: One connection history query
    M->>A: Dispatch
    M->>B: Dispatch
    A-->>M: Role A row, then completion
    B-->>M: Role B row, then completion
    M-->>C: Result batches and completion status
```

## Minimal exchange

1. **Plugin roles:** Use the [same report ID, row schema, and role code](plugin-sdk-messaging-custom-reports#shared-report-contract) unchanged on both roles. Each advertises the shared report ID but writes its own instance GUID into `RoleId`. A role with no observation completes without sending a row.
2. **Client:** Run the [same query and result reader](plugin-sdk-messaging-custom-reports#client-execute-the-report-and-read-the-rows) unchanged. It calls `await engine.ReportManager.QueryAsync(query, token)` **once**, not once per role. Set `FilterData` to `"*"` as in the example. Each role interprets that as “include my rows”; the SDK distributes the query.
3. **Expected result:** If both roles contribute a row and no failure is reported, the client prints two rows with different role IDs. It doesn't matter which row arrives first. No dictionary, table merge, or client-side registration is needed.

## Production considerations

Check the flag and error code for the overall query and for every reported dispatch target, even when the overall code is `None`: `TooManyResults` indicates a result limit, not a complete dataset. A source may contribute several chunks or none. Keep these identifiers separate:

| Identifier | Meaning in this report |
| --- | --- |
| `chunk.QueryResultSource` | The result-source GUID carried by this **chunk**. The example role sets `ReportQueryResults.ResultSource = PluginGuid`; another producer or forwarding role can supply a different source. |
| `row["RoleId"]` | The **role that owns the observation**, explicitly written into the application’s row schema. Use this column to group the history by originating role. |
| `subResult.SystemGuid` in `CompletionResult.SubResults` | The **dispatched system or target** to which this subquery status applies. It is not a row identifier or a guaranteed inventory of individual plugin roles. In a direct local query the example passes its role GUID to `SendQueryCompleted`; a Federation role can report completion to the host under its own GUID for the remote query. |

Do not join rows to subresults by GUID equality unless that mapping is established for the specific query and topology. Subresults can be empty even when chunks were returned. If the caller needs proof that **each named role** completed, use an explicit per-role reply or an application-defined result identifying each contributor, including roles with zero matching rows. Neither an empty success nor a missing subresult proves what a particular plugin executed. See [Handling partial failures](platform-sdk-report-manager#handling-partial-failures).

### Alternative: explicitly address each role

Use individual requests instead of a report when the operation must run on **these exact role instances** and the caller needs a reply, failure, or deadline for each one. For example, check available export capacity on two selected roles. Use the [request type, plugin handler, registration, and cleanup](plugin-sdk-messaging-request-response#minimal-exchange) unchanged on both roles.

In the Workspace client, the operator selects the role **instance** GUIDs. For each selected role, use the same `Workspace.Sdk.RequestManager.SendRequestAsync<CheckExportCapacity, long>` call as for one role. Associate its outcome with that role's GUID. An SDK failure is not a reply of zero bytes, and a timeout does not prove the handler never ran.

For example, in a Workspace page's asynchronous capacity check, `firstRoleId` and `secondRoleId` are the two distinct role instances selected by the operator. Start both requests before waiting. Each call below catches its own SDK failure so it cannot hide the other role's result.

```csharp
using System;
using System.Diagnostics;
using System.Threading.Tasks;
using Genetec.Sdk;

private async Task CheckBothRolesAsync(Guid firstRoleId, Guid secondRoleId)
{
    await Task.WhenAll(CheckOneRoleAsync(firstRoleId), CheckOneRoleAsync(secondRoleId));
}

private async Task CheckOneRoleAsync(Guid roleId)
{
    try
    {
        long bytes = await Workspace.Sdk.RequestManager.SendRequestAsync<CheckExportCapacity, long>(
            roleId, new CheckExportCapacity(), TimeSpan.FromSeconds(10));
        Trace.WriteLine($"{roleId}: {bytes:N0} bytes available");
    }
    catch (SdkException error)
    {
        Trace.TraceWarning($"{roleId}: capacity check failed: {error.Message}");
    }
}
```

For more than two concurrent checks, start requests for a bounded group before awaiting their tasks. Observe every started task and record its outcome separately. Finish one group before starting the next. Retry only the intended destinations when repeating an operation could have side effects. Two capacity replies are not necessarily additive: both roles might use the same volume. A custom event does not tell the caller when all chosen roles replied; reading current entity state does not provide a shared query completion either.

## Federation considerations

On the host, add the host-side Federation role GUID for each remote site to `QueryEntities`. Eligible local roles can also contribute. Keep the dispatch target, batch source, and row owner separate, and inspect target status even when the overall query succeeds. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-reports-query-two-remote-sites).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
