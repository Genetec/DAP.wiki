# Aggregation in Security Center

Aggregation combines values **after** they have arrived. For example, two roles return connection observations. One row says connected and the other says disconnected. The client counts the disconnected rows and displays **1 of 2 observations reported disconnected**. The report delivers the rows; the count is ordinary C#.

```mermaid
sequenceDiagram
    participant A as Role A
    participant B as Role B
    participant M as Report manager
    participant C as Client
    A-->>M: Observation: connected
    B-->>M: Observation: disconnected
    M-->>C: Results of the client's query
    C->>C: Validate results, then count disconnected rows
```

## Count the returned observations

Use the [connection history report](plugin-sdk-messaging-custom-reports#return-data-without-creating-a-report-task) unchanged. [Scatter/gather](plugin-sdk-messaging-scatter-gather) explains how several roles contribute to one query. Aggregation starts where that example ends: in the client, after `ReadConnectionHistoryAsync` has checked the outcome and returned the rows.

In the same console client's `RunAsync` method, replace the row-by-row display with this count. No new report type, handler, or subscription is needed.

```csharp
List<DataRow> rows = await ReadConnectionHistoryAsync(engine, "*", token);
int disconnected = 0;
foreach (DataRow observation in rows)
{
    if (!observation.Field<bool>("Connected"))
        disconnected++;
}

Console.WriteLine($"{disconnected} of {rows.Count} observations reported disconnected.");
```

Count **rows**, not batches or reply messages. With no returned rows and no reported failure, the result is **0 of 0 observations**. That does not mean every expected role was online. If the query fails, is canceled, or reports truncation, the shared reader does not return rows for this summary. If your application displays a partial count instead, label it as partial.

## Choose the mechanism

| What do you want to combine? | Reuse this exchange | What to count or display |
| --- | --- | --- |
| Recorded observations | [Custom report](plugin-sdk-messaging-custom-reports) | Count matching rows. Two observations of a disconnected device do not necessarily mean it disconnected twice. |
| Latest known status for selected devices | [Custom entity state](plugin-sdk-messaging-synchronization-replication#minimal-exchange) | Read each accessible entity on open. Replace its previous value when notified of a change. Show unavailable sources as unknown. |
| New disconnects while a page is listening | [Custom event sender and listener](plugin-sdk-messaging-broadcast#minimal-exchange) | Count occurrences during the listening period, not current device states. For a per-source count, use a distinct permitted source for each producer. |
| Outcomes of commands on named roles | [Request/response](plugin-sdk-messaging-request-response#minimal-exchange) | Count successful replies and report failures separately. Do not infer command success from a status display. |

## Production considerations

**Counting occurrences instead of observations:** Raise a disconnect event only when the connection changes from connected to disconnected, not on every failed check. If the integration resends events, give each occurrence a stable ID when detected. For same-system listeners, the event can carry it in `ExtraHiddenPayload`. Keep the same ID when resending. It is **not** the numeric custom event definition ID, which is shared by all occurrences.

In the listener, match the configured definition and selected sources before accepting data. Count a (source GUID, occurrence ID) pair only the first time it arrives. If callbacks can update the count concurrently, protect the duplicate check and increment together. Bound the observation period so the list of seen IDs does not grow indefinitely. Choose event sources and permissions appropriate to the data; the source GUID alone does not authenticate the producer.

**After a disconnect:** A current-state display can resolve its entities again and reread their values. A listener that must recover *every missed occurrence* needs retained records with stable IDs. Reconcile these with the already counted occurrences. Neither a fresh status read nor an empty event count proves that nothing happened while the listener was offline.

## Federation considerations

A host can aggregate remote report rows, synchronized state, or eligible forwarded events. Use reports for retained records and state for current values. Do not rely on hidden occurrence IDs surviving event forwarding. For a complete occurrence count, retrieve retained records with stable IDs. See [Federated custom reports](plugin-sdk-messaging-federation#custom-reports-query-two-remote-sites).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
