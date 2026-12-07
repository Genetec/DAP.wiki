# Communicating across Security Center Federation

Use this guide when an SDK client is logged on to a **Federation™ host** and the plugin or entity it needs belongs to a **remote Security Center system**. One Security Center Federation role on the host connects to one remote system. Two SDK engines logged on to the same Directory do not exercise this boundary.

| Mechanism | Direction for one Federation connection | Address and contract |
| --- | --- | --- |
| Request manager | Host initiates; remote plugin replies to that request | Target a host-visible entity **owned by the remote plugin**. Send a federated action request with a string payload and request ID. |
| Custom reports | Host queries; eligible local and remote contributors return batches and completion | Set the shared report ID. Add the **host-side Federation role GUIDs** to `QueryEntities` to select remote systems. |
| Custom events | Selected remote events are forwarded to eligible host listeners | Match the source **as seen on the host** and the **host's custom event ID**. Do not depend on `ExtraHiddenPayload` surviving forwarding. |
| Custom entities | Eligible remote properties synchronize to the host; the host client reads its local representation | Resolve the **federated entity instance** and the matching custom type. Read current state, not a sequence of every write. |

A reply is not a reverse channel. A host-originated command that causes something to happen remotely is not the same as forwarding a custom event from host to remote.

## Compatibility by pattern

**Supported** identifies a dedicated SDK operation. **Conditional** means it depends on the connection, configuration, permissions, and compatible endpoints. **Application-defined** means the SDK supplies a building block, not the complete protocol. **Unsupported** refers to the stated route on one Federation connection. Do not rely on guaranteed pacing or replay.

| Pattern | Classification | Direction and applicable route |
| --- | --- | --- |
| [Request/response](plugin-sdk-messaging-request-response) | Supported, conditional | Host to remote owner; response to host. [Request manager: address a remote plugin](#request-manager-address-a-remote-plugin). |
| [Publish/subscribe](plugin-sdk-messaging-publish-subscribe) | Conditional / application-defined | Remote to host for events and state; host to remote for explicit reads. [Custom events: use a forwarded notification as a hint](#custom-events-use-a-forwarded-notification-as-a-hint). |
| [Broadcast](plugin-sdk-messaging-broadcast) | Conditional; do not rely on the hidden payload across Federation | Selected remote event to eligible host listeners. [Custom events: use a forwarded notification as a hint](#custom-events-use-a-forwarded-notification-as-a-hint). |
| [Multicast](plugin-sdk-messaging-multicast) | Application-defined; direct remote client addressing unsupported | Host to selected remote plugin owners, one request per target. [Request manager: address a remote plugin](#request-manager-address-a-remote-plugin). |
| [Push](plugin-sdk-messaging-push) | Conditional; addressed reverse push unsupported | Remote to host by forwarded event or state change. [Custom events: use a forwarded notification as a hint](#custom-events-use-a-forwarded-notification-as-a-hint). |
| [Pull and polling](plugin-sdk-messaging-pull-polling) | Conditional / application-defined | Host requests; remote values or rows return to host. [Request manager: address a remote plugin](#request-manager-address-a-remote-plugin). |
| [Streaming](plugin-sdk-messaging-streaming) | Conditional for report batches; the consumer cannot require a particular delivery rate | Remote report rows to the host that initiated the query. [Custom reports: query two remote sites](#custom-reports-query-two-remote-sites). |
| [Bidirectional streaming](plugin-sdk-messaging-bidirectional-streaming) | Unsupported for the demonstrated peer-to-peer route | One host-initiated exchange has a return path, not two independent senders. [Request manager: address a remote plugin](#request-manager-address-a-remote-plugin). |
| [Message queue / competing consumers](plugin-sdk-messaging-competing-consumers) | Application-defined | Host workers can initiate claims against a remote queue-owning plugin. [Request manager: address a remote plugin](#request-manager-address-a-remote-plugin). |
| [Scatter/gather](plugin-sdk-messaging-scatter-gather) | Conditional native query propagation | Host fans out through selected Federation roles; remote and eligible local batches return. [Custom reports: query two remote sites](#custom-reports-query-two-remote-sites). |
| [Aggregation](plugin-sdk-messaging-aggregation) | Application-defined over conditional inputs | Remote records, state, or announcements to a host collector. [Custom reports: query two remote sites](#custom-reports-query-two-remote-sites). |
| [Fire-and-forget](plugin-sdk-messaging-fire-and-forget) | Conditional | Remote event to host without an application reply. [Custom events: use a forwarded notification as a hint](#custom-events-use-a-forwarded-notification-as-a-hint). |
| [Synchronization and replication](plugin-sdk-messaging-synchronization-replication) | Conditional; do not rely on replay after reconnect | Remote owner to host representation. [Custom entities: read the synchronized host representation](#custom-entities-read-the-synchronized-host-representation). |

## Configure the connection and identities

1. On each remote system, configure a Federation user with the **Federation** application privilege, access to the required entities, and only the other privileges the operation needs.
2. On the host, configure a Security Center Federation role for that remote Directory and account. Select the necessary **Federated entity types** and **Federated events**. Give the host user access to the partition containing the federated entities.
3. Wait for synchronization. Resolve each target using the host engine and distinguish its entity instance GUID from its type GUID, the local Federation role GUID, and the GUID of a role on the remote system. For custom entities, confirm that the type descriptor is available on the host.
4. Check connectivity, enabled features, and compatibility on **both** systems. Use the Administrator Guide topics *Creating and configuring a Security Center Federation user*, *Creating and configuring a Security Center Federation role*, and *About federated entities* for the installed release on [Genetec TechDocs](https://techdocs.genetec.com/).

The host user authenticates to the host. The Federation role authenticates separately to the remote system. Host visibility and the remote account's permissions are separate checks. Neither a GUID nor a caller name included in application data establishes authorization.

## Request manager: address a remote plugin

Ordinary `SendRequest` and `SendRequestAsync` reject a federated recipient. Their local typed-handler contract is not the Federation forwarding contract. Roles themselves are not imported as federated entities. Knowing a remote plugin role GUID therefore does not give the host a local recipient representing that role. Use a federated entity owned by the plugin; its owner on the remote system receives the request.

```mermaid
sequenceDiagram
    participant C as Host SDK client
    participant F as Host Federation role
    participant P as Remote plugin
    C->>F: Federated request addressed to plugin-owned entity
    F->>P: Forward request to remote owner
    P-->>F: Response string
    F-->>C: Response to original call
```

### Choose a local typed handler or a shared envelope

If the same Config Tool page must work locally and on a Federation host, it can use the same `SendFederatedRequestAsync` call and the same plugin override in both deployments. The address changes; the application contract does not.

| Comparison | Local typed request | Federated action API, local or federated |
| --- | --- | --- |
| Recipient | Local plugin role, local entity it owns, or supported connected recipient | Local plugin role or local entity it owns; on a Federation host, the visible entity owned by the remote plugin |
| Contract | Shared request and response types | The application encodes and validates request and response strings; `SdkFederationActionRequest` also carries a request ID |
| Caller and authorization | The handler gets `RequestManagerContext.SourceUser` and `SourceApplication` for its access check | The override receives neither authenticated original user nor caller context, **even for local use**. Do not authorize using a user ID inside the string. |
| Waiting and cancellation | The handler can observe `RequestCancellationToken` | Both synchronous and asynchronous sends have timeout overloads. The override receives no handler cancellation token; timing out does not undo the operation. |

### Example: check the owner's available export space

This is the same on-demand measurement as the [local typed capacity check](plugin-sdk-messaging-request-response). The client chooses the recipient; only the role chooses the volume. Use this envelope variant **only** where the site's policy allows every permitted envelope caller to read the measurement. If disclosure requires an authenticated per-user decision, keep the typed local operation or implement independently verifiable authorization. A disabled button is not a remote access check.

**Sender.** Send the operation name and a request ID. Interpret only a nonnegative, invariant-format byte count as a successful measurement. A null result below means the reply contained no valid measurement; it does not mean zero free bytes. A send failure faults the task.

```csharp
using System;
using System.Globalization;
using System.IO;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.Requests;

public static async Task<long?> CheckCapacityAsync(IEngine engine, Guid recipient, Guid requestId)
{
    var request = new SdkFederationActionRequest("CheckExportCapacity", requestId);
    SdkFederationActionResponse reply = await engine.RequestManager.SendFederatedRequestAsync(
        recipient, request, TimeSpan.FromSeconds(10));

    if (long.TryParse(reply?.Response, NumberStyles.None, CultureInfo.InvariantCulture, out long bytes))
        return bytes;
    return null;
}
```

**Receiver.** Put these members in the existing plugin role. On load or configuration change, call `ConfigureCapacityRead` with the role's configured local volume root if the site permits the read, or null to disable it. The field starts disabled. The request supplies no filesystem path.

```csharp
private volatile DriveInfo capacityVolume;

private void ConfigureCapacityRead(string permittedVolumeRoot)
{
    capacityVolume = string.IsNullOrWhiteSpace(permittedVolumeRoot) ? null : new DriveInfo(permittedVolumeRoot);
}

protected override SdkFederationActionResponse OnSdkFederationActionRequestReceived(
    SdkFederationActionRequest request)
{
    DriveInfo volume = capacityVolume;
    if (request.Request != "CheckExportCapacity" || volume == null)
        return new SdkFederationActionResponse("Unavailable");

    try
    {
        long bytes = volume.AvailableFreeSpace;
        return new SdkFederationActionResponse(bytes.ToString(CultureInfo.InvariantCulture));
    }
    catch (IOException)
    {
        return new SdkFederationActionResponse("Unavailable");
    }
    catch (UnauthorizedAccessException)
    {
        return new SdkFederationActionResponse("Unavailable");
    }
}
```

The SDK dispatches this override; do not register a typed handler for the envelope. With the feature enabled, pass the local role GUID for a local call or the host-visible plugin-owned entity GUID for a federated call. Keep the request ID if you retry one operation. This read takes another measurement on retry; for a command with side effects, the integration must handle duplicate requests.

If the SDK federated action feature is disabled, sending raises `SdkException` with `SdkError.InvalidOperation`. An unresolved recipient fails before dispatch. Observe failures at the caller; the timeout is a bound on waiting, not proof of cancellation, replay, or exactly-once execution. See [Federated action requests](plugin-sdk-request-manager#federated-action-requests).

## Custom reports: query two remote sites

To collect rows from multiple federated systems, the host submits one custom query and selects a Federation role for each remote system.

In this example, sites A and B each run a plugin that advertises the [connection history report](plugin-sdk-messaging-custom-reports). The report GUID, filter format, column names, and types must match. On the host, select the **two local** Security Center Federation roles, not the remote plugin role IDs. Optionally include a local reporting role.

```mermaid
sequenceDiagram
    participant C as Host client
    participant A as Federation role A
    participant B as Federation role B
    C->>C: Build one query with both Federation role GUIDs
    par Site A
        C->>A: Propagate to eligible remote contributors
        A-->>C: Result batches and site completion
    and Site B
        C->>B: Propagate to eligible remote contributors
        B-->>C: Batches, empty result, or failure
    end
```

```csharp
using System;
using System.Threading;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Queries;
using Genetec.Sdk.Queries.AsyncResult;

public static Task<ReportQueryAsyncResult> ReadSitesAsync(IEngine host, Guid reportId,
    Guid siteA, Guid siteB, Guid? localRole, CancellationToken token)
{
    Role federationA = host.GetEntity<Role>(siteA);
    Role federationB = host.GetEntity<Role>(siteB);
    if (siteA == siteB || federationA?.Type != RoleType.SecurityCenter ||
        federationB?.Type != RoleType.SecurityCenter)
        return Task.FromResult<ReportQueryAsyncResult>(null);
    if (localRole.HasValue && host.GetEntity<Role>(localRole.Value)?.Type != RoleType.Plugin)
        return Task.FromResult<ReportQueryAsyncResult>(null);

    var query = (CustomQuery)host.ReportManager.CreateReportQuery(ReportType.Custom);
    query.CustomReportId = reportId;
    query.FilterData = "*";
    query.QueryEntities.Add(federationA.Guid);
    query.QueryEntities.Add(federationB.Guid);
    if (localRole.HasValue)
        query.QueryEntities.Add(localRole.Value);
    return host.ReportManager.QueryAsync(query, token);
}
```

The SDK enum value for a Security Center Federation role is `RoleType.SecurityCenter`. Pass `null` for `localRole` if you do not need to include a host plugin role explicitly. If the awaited result is `null`, the selection was invalid: the client did not send a query.

Selecting a Federation role requests propagation to its remote site. It does not restrict dispatch to the selected roles or confirm that a particular handler ran. `"*"` is the example plugin's filter for all rows; it has no built-in Federation routing meaning. The Federation role filters entity selections for the remote site. Do not design a remote handler that expects a host Federation-role GUID to identify a remote business entity.

**Interpret a two-site result.** Check `CompletionResult.IsSuccessful`, `Error`, and any `SubResults` for reported problems. A Federation role reports the remote query's overall status to the host, not a separate status for every remote plugin.

Group successful chunks by `QueryResultSource` and their rows by the application's `RoleId` column. A forwarded chunk can identify the host's Federation role. A completion `SystemGuid` identifies a dispatch target, not necessarily the individual remote plugin. If both sites return the same role identifier in application data, keep the host-side source GUID with the row to distinguish the sites. Do not report zero matches for a site that failed.

If the host must confirm that every expected plugin answered, define a per-plugin completion record in your report contract. Each plugin must return one even when it has no matching rows. Compare those records with the expected contributors at each site. Treat a missing record as an unknown outcome, not as zero matches.

For example, count returned observations by **both** identifiers. Pass the result of `await ReadSitesAsync(host, RoleReport.Id, siteA, siteB, localRole, token)` to the method below. A null dictionary means no query was sent. The caller keeps the SDK completion object: the counts alone do not distinguish a complete result from a partial one.

```csharp
using System.Collections.Generic;
using System.Data;
using Genetec.Sdk.EventsArgs.Query;

public static Dictionary<(Guid Source, Guid Role), int> CountReturnedRows(ReportQueryAsyncResult result)
{
    var counts = new Dictionary<(Guid Source, Guid Role), int>();
    if (result == null)
        return null; // Invalid site selection, not an empty result.
    if (result.Results == null)
        return counts;
    foreach (IReportQueryResultReceivedEventArgs chunk in result.Results)
    {
        if (chunk.ProgressState != ReportQueryResultProgressState.Success)
            continue;
        DataTable rows = chunk.ResultContainer?.DataSet?.Tables["ConnectionHistory"];
        if (rows == null)
            continue;
        foreach (DataRow row in rows.Rows)
        {
            (Guid Source, Guid Role) key = (chunk.QueryResultSource, row.Field<Guid>("RoleId"));
            counts.TryGetValue(key, out int previous);
            counts[key] = previous + 1;
        }
    }
    return counts;
}
```

For the overall result and each subresult, check the error code even when the **success flag** is true. A query that selects an offline Federation role can return overall success, no rows, and a successful target status with `NotSupportedOnTargetVersion`. That does not identify the remote release or prove that the remote handler ran. A disconnected site can report a failure, and an incompatible remote query path can complete successfully with no rows. Other sites or a local contributor can still return results. Use a known marker from each tested site when validating deployment. Use [scatter/gather](plugin-sdk-messaging-scatter-gather) for chunk and status handling.

Roles may send multiple batches with `SendQueryResult` before completing. Federation forwards results and remote completion. For progressive display on the host, use [report page callbacks](plugin-sdk-messaging-streaming) with `BeginQuery`, `EndPageQuery`, and final `EndQuery`. Display page rows provisionally: the page does not expose the original chunk's progress state, and the merged completion can omit warnings from targets marked successful. Do not assume stable batch boundaries, arrival order across sites, bounded total memory, or a callback per remote role.

Use `QueryAsync` when you need to check each chunk's `ProgressState` or inspect the error code on a successful host dispatch target. It collects results and accepts a cancellation token.

The Federation role forwards cancellation for a tracked remote query. The remote plugin must stop its own pending work. Connection loss, timeout, or cancellation does not guarantee that every remote handler stopped synchronously. Start a fresh query after reconnect rather than assuming that missing batches will be replayed.

## Custom events: use a forwarded notification as a hint

Enable forwarding of the remote custom events and entity types that the host should monitor. On the host, resolve the event definition used for the intended site, load the visible source, allow `EventType.CustomEvent`, and subscribe to `Engine.EventReceived`. Compare the received custom event ID with the **host-side** definition. Federation can create a definition or reuse an existing one; neither numeric equality nor the display name alone identifies the originating site. Recheck the mapping after definition changes.

| Received value | What to rely on |
| --- | --- |
| Source entity | Match the host-visible federated source. An eligible plugin-owned custom entity is a better explicit source than a remote role. Forwarding can exclude a source that is unavailable or map certain source types to a visible entity. |
| `Message` | A forwarded custom event can carry operator-facing text in `Message`. Treat it as visible to eligible listeners, not a private application channel. |
| `ExtraHiddenPayload` | Do not rely on the host receiving this field. If the host needs JSON, occurrence IDs, or receipts, do not send them only in the hidden payload. The local example still works between eligible connections on the same system. |
| Sender identity and delivery | Do not treat host receipt as proof of the original user, receipt by every listener, or successful processing. A host-raised custom event is not forwarded back by the same inbound event subscription. |

For a status page, let the remote owner publish current state and raise an optional event indicating that it changed. On the host, reread the visible entity or run a report. For historical occurrences that must survive an interruption, return retained records with stable occurrence IDs through a report. Do not infer replay of missed events after reconnect.

Event forwarding has no application request timeout, cancellation token, or negative acknowledgment to indicate to the remote publisher that a host listener missed a notice. Detaching `EventReceived` stops that client's observation; it does not retract an event already raised.

For example, in the host's event handler, use the synchronized definition ID and entity instance GUID agreed for this site. This code deliberately reads the snapshot instead of deserializing the forwarded event's hidden payload:

```csharp
public static bool TryReadNotifiedState(IEngine host, EventReceivedEventArgs args,
    Guid hostEntityId, int hostEventId, out string snapshot)
{
    snapshot = null;
    if (!(args is CustomEventReceivedEventArgs notice) ||
        notice.CustomEventId != hostEventId || notice.SourceGuid != hostEntityId)
        return false;
    CustomEntity entity = host.GetEntity<CustomEntity>(hostEntityId);
    if (entity == null)
        return false;
    snapshot = entity.State;
    return true;
}
```

A matching event can precede the property update. Also observe entity invalidation, read on open, and compare application revisions when freshness matters. A true return with a null snapshot means that the entity was found but currently has no published value.

## Custom entities: read the synchronized host representation

Configure an eligible remote instance, select its entity type for Federation, and make the matching custom type descriptor available on the host with `CustomEntityTypeCapabilities.CanBeFederated`. Set the capability on the integration’s type definition; it does not create an instance, grant access, or enable arbitrary property synchronization. See [custom entity capabilities](plugin-sdk-custom-entities) and the [DAP custom entity sample on GitHub](https://github.com/Genetec/DAP/tree/main/Samples/Platform%20SDK/CustomEntitySample).

| SDK value | What to expect on the Federation host |
| --- | --- |
| `Xml` | The first persistent configuration string is copied when its configuration data is synchronized. |
| `XmlExtra` | The second persistent configuration string has a separate synchronization path. Do not assume an atomic read with `Xml`. |
| `State` | The first non-persistent runtime string is copied on the corresponding state update. Read the current value; it is not a message queue. |
| `StateExtra` | The second runtime string is also copied on its own update. Put values that must agree in one versioned snapshot. |
| `RunningState` | The synchronization path updates the running state for eligible entities with their own running state. Configure the type's running-state capability if the integration supplies device availability. |
| `IsOnline` | A view of the host entity's running state, not a separately replicated field or an end-to-end probe of the device. Loss of the Federation link can affect the host's view independently of the remote device. |
| `EntitiesInvalidated` | Subscribe on the **host engine** for a loaded, accessible entity. A host invalidation is a reason to reread its properties. It is not the original remote callback, a field name, a receipt, or proof of one notification per remote write. |

On page open, attach before the initial read; on close, detach. The [state observation example](plugin-sdk-messaging-synchronization-replication) works against the host-visible instance. Treat snapshots as stale during disconnection. After the Federation role reconnects and synchronizes, resolve the host entity again, restore the observer if necessary, and reread. If the remote owner restarted, it may have to publish runtime state again. Read the synchronized configuration and runtime state from the host entity. After an outage, do not rely on a particular restoration order, deadline, or replay of intermediate values. To change remote state, request an authorized operation at its owner rather than treating the host replica as writable remote storage.

There is no per-reader reply or remote cancellation operation for a property change. A missing or inaccessible host entity, an unset runtime property, and a known current value are different outcomes. The XML and runtime strings are application data; agree on a schema, validate it before use, and store the revision with the data when they must agree.

### Example: publish one runtime value and observe it on the host

Register the same type GUID on **both Directories**. As an administrator, register the descriptor below during setup. Use a stable type GUID allocated to your integration. For an existing descriptor, preserve its other capabilities and follow the [type upgrade procedure](plugin-sdk-custom-entities); do not replace it on every startup. `CanBeFederated` makes instances eligible, not automatically visible. `IsVisible` is included here so an administrator can select the instance.

```csharp
public static bool EnsureFederatableType(SystemConfiguration config, Guid typeId)
{
    CustomEntityTypeDescriptor existing = config.GetCustomEntityTypeDescriptor(typeId);
    if (existing != null)
        return existing.Capabilities.HasFlag(CustomEntityTypeCapabilities.CanBeFederated);

    var descriptor = new CustomEntityTypeDescriptor(typeId, "Integration status",
        CustomEntityTypeCapabilities.CanBeFederated | CustomEntityTypeCapabilities.IsVisible,
        new Version(1, 0));
    config.AddOrUpdateCustomEntityType(descriptor);
    return true;
}
```

Resolve `config` with `engine.GetEntity<SystemConfiguration>(SystemConfiguration.SystemConfigurationGuid)` on each system. If the method returns false, upgrade the integration's existing type before continuing.

Create the instance **once on the remote system**. In the plugin's provisioning code, use its role engine and the registered type GUID:

```csharp
CustomEntity ownedStatus = Engine.CreateCustomEntity("Integration status", typeId);
```

Retain the new **instance GUID** in role configuration and resolve it again on restart. Registering the descriptor does not assign ownership of a subsequently created instance; creating it with the plugin role's engine does. See [plugin entity ownership](plugin-sdk-entity-ownership).

**Publish from the owner.** In the role's external connection callback, use the observed connection state and the owned instance:

```csharp
ownedStatus.State = connected ? "Connected" : "Disconnected";
```

Publish the current value after initialization too. Both endpoints agree on plain text in `State`; no event, query, or write from the host is needed.

Make the instance visible to the host. On the remote system give the Federation account access to the instance. On the host enable the custom entity type for the Federation connection, wait for synchronization, and give the local reader access to the containing partition. Select the federated **instance** on the host; neither the descriptor GUID nor the remote plugin role GUID identifies the snapshot to read.

**Attach, then read.** The host-side component below resolves that instance by GUID, listens for invalidation, and reads immediately, even if the owner publishes nothing else. A null value means that there is no current state. An unrelated invalidation does not clear the value.

```csharp
using System.Linq;

public sealed class FederatedStatusReader : IDisposable
{
    private readonly object sync = new object();
    private readonly IEngine host;
    private readonly CustomEntity entity;
    private bool closed;
    private volatile string current;
    public string Current => current;

    private FederatedStatusReader(IEngine host, CustomEntity entity)
    {
        this.host = host;
        this.entity = entity;
    }

    public static FederatedStatusReader Open(IEngine host, Guid hostInstanceId)
    {
        CustomEntity entity = host.GetEntity<CustomEntity>(hostInstanceId);
        if (entity == null)
            return null;

        var reader = new FederatedStatusReader(host, entity);
        host.EntitiesInvalidated += reader.OnInvalidated;
        try
        {
            reader.Read();
            return reader;
        }
        catch
        {
            reader.Dispose();
            throw;
        }
    }

    private void Read()
    {
        lock (sync)
        {
            if (!closed)
                current = entity.State;
        }
    }

    private void OnInvalidated(object sender, EntitiesInvalidatedEventArgs args)
    {
        if (args.Entities.Any(update => update.EntityGuid == entity.Guid))
            Read();
    }

    public void Dispose()
    {
        lock (sync)
            closed = true;
        host.EntitiesInvalidated -= OnInvalidated;
    }
}
```

Call `FederatedStatusReader.Open(Workspace.Sdk, hostInstanceId)` on page open. A null reader means the entity did not resolve. Dispose the reader on close or source change. During an outage, mark the display stale; after resynchronization, open a new reader and use its initial value rather than assuming the last event was replayed. For versioned payloads and the option to use `StateExtra` instead, see [state synchronization](plugin-sdk-messaging-synchronization-replication).

## Version and verification limits

Check that the installed SDKs provide the members your integration uses: the federated request methods, request and response types, plugin override, `QueryEntities`, or `CanBeFederated`. Their presence alone does not establish that the host and remote systems can exchange data. Custom report propagation depends on the remote version. Test the operations you need on the installed host and remote releases before deploying a mixed-version integration.

For acceptance testing, use distinct host and remote Directories. Verify one allowed and one denied operation; return a known row from each remote handler; compare both event payload fields; change each custom entity property separately; and repeat the reads after a controlled disconnect and resynchronization. A local call, a successful compilation, or an empty federated result does not establish end-to-end delivery.
