# Communicating across Security Center Federation

Use this guide when an SDK client is logged on to a **Federation™ host** and the plugin or entity it needs belongs to a **remote Security Center system**. One Security Center Federation role on the host connects to one remote system. Two SDK engines logged on to the same Directory do not exercise this boundary.

| Mechanism | Direction for one Federation connection | Address and contract |
| --- | --- | --- |
| [Request manager](#request-manager-address-a-remote-plugin) | Host initiates; remote plugin replies to that request | Target a host-visible entity **owned by the remote plugin**. Send a federated action request with a string payload and request ID. |
| [Custom reports](#custom-reports-query-two-remote-sites) | Host queries; eligible local and remote contributors return batches and completion | Set the shared report ID. Add the **host-side Federation role GUIDs** to `QueryEntities` to select remote systems. |
| [Custom events](#custom-events-use-a-forwarded-notification-as-a-hint) | Selected remote events are forwarded to eligible host listeners | Match the source **as seen on the host** and the **host's custom event ID**. Do not depend on `ExtraHiddenPayload` surviving forwarding. |
| [Custom entities](#custom-entities-read-the-synchronized-host-representation) | Eligible remote properties synchronize to the host; the host client reads its local representation | Resolve the **federated entity instance** and the matching custom type. Read current state, not a sequence of every write. |

A reply is not a reverse channel. A host-originated command that causes something to happen remotely is not the same as forwarding a custom event from host to remote.

For a first implementation, try a **read**. Suppose the remote role already publishes **Connected** on a custom entity. The role continues to write locally. The Config Tool page on the host reads the synchronized instance with its **host engine**. It does not open a connection to the remote plugin. Follow the [setup](#configure-the-connection-and-identities) and [state example](#custom-entities-read-the-synchronized-host-representation). For a particular pattern, go directly to the [compatibility matrix](#compatibility-by-pattern).

## Configure the connection and identities

A Federation role GUID selects a remote site for a report. A federated entity instance GUID selects an entity on that site. Obtain both from the host, and use the one the operation requires.

1. On each remote system, configure a Federation user with the **Federation** application privilege, access to the required entities, and only the other privileges the operation needs.
2. On the host, configure a Security Center Federation role for that remote Directory and account. Select the necessary **Federated entity types** and **Federated events**. Give the host user access to the partition containing the federated entities.
3. Wait for synchronization. Resolve each target using the host engine and distinguish its entity instance GUID from its type GUID, the local Federation role GUID, and the GUID of a role on the remote system. For custom entities, confirm that the type descriptor is available on the host.
4. Check connectivity, enabled features, and compatibility on **both** systems. Use the Administrator Guide topics *Creating and configuring a Security Center Federation user*, *Creating and configuring a Security Center Federation role*, and *About federated entities* for the installed release on [Genetec TechDocs](https://techdocs.genetec.com/).

The host user authenticates to the host. The Federation role authenticates separately to the remote system. Host visibility and the remote account's permissions are separate checks. Neither a GUID nor a caller name included in application data establishes authorization.

## Custom entities: read the synchronized host representation

### Example: publish one runtime value and observe it on the host

**Register the type.** On each Directory, use the integration's same stable custom type GUID and a descriptor with `CustomEntityTypeCapabilities.CanBeFederated`. This is an administrative setup step, not something to repeat on every page activation. Preserve existing capabilities and use the [type upgrade procedure](plugin-sdk-custom-entities) if the descriptor already exists. The [DAP custom entity sample](https://github.com/Genetec/DAP/blob/main/Samples/Platform%20SDK/CustomEntitySample/CustomEntitySample.cs) shows how to register a type and create an instance; it is not a Federation deployment.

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

Resolve `config` from that Directory's system configuration entity. If the helper returns false, the existing type needs an upgrade. `IsVisible` allows selection in the UI. Neither capability creates an instance or grants access.

**Create the instance on the remote system only.** Use the **role's engine**. From provisioning code running **off the engine thread**, await the transaction as in the [DAP custom entity sample](https://github.com/Genetec/DAP/blob/main/Samples/Platform%20SDK/CustomEntitySample/CustomEntitySample.cs#L89):

```csharp
CustomEntity ownedStatus = await Engine.TransactionManager.ExecuteTransactionAsync(
    () => Engine.CreateCustomEntity("Integration status", typeId));
```

Keep the delegate synchronous. If `Engine.IsEngineThread` is true and you need to start a transaction, use `ExecuteTransaction` with the same delegate, not `ExecuteTransactionAsync`. If provisioning already runs inside a transaction, call `CreateCustomEntity` there and let its owner commit. See [plugin transaction context](platform-sdk-transactions#plugin-applications).

Save the instance GUID only after the transaction succeeds. Resolve that instance on restart instead of creating another. The transaction groups changes; the role's engine establishes [plugin ownership](plugin-sdk-entity-ownership). Registering the type alone does neither. Publish the current value at startup and on changes using the [plain-string writer](plugin-sdk-messaging-synchronization-replication#minimal-exchange).

**Read the synchronized instance.** Give the remote Federation account access, enable the custom entity type on the host's Federation connection, and wait for synchronization. Give the host reader access to the federated instance's partition. Reuse the [local page observer](plugin-sdk-messaging-synchronization-replication#config-tool-page-read-the-selected-entity-and-listen-for-changes), including its selection, attach-before-read, and detach-on-close code. Replace its `DisplayCurrentStatus` method with the following host-specific read.

The page's `selectedEntityId` is the selected **host-visible instance GUID**. Supply `expectedTypeId` from the integration's registered type and `expectedFederationRoleId` from the host's configured Federation role for the intended site. Neither is the remote plugin role GUID.

```csharp
private void DisplayCurrentStatus()
{
    if (!listening)
        return;

    CustomEntity status = Workspace.Sdk.GetEntity<CustomEntity>(selectedEntityId);
    if (status == null || status.OwnerRoleType != RoleType.SecurityCenter ||
        status.OwnerRole != expectedFederationRoleId || status.CustomEntityType != expectedTypeId)
    {
        statusText.Text = "Status entity unavailable";
        return;
    }

    string value = status.State;
    statusText.Text = string.IsNullOrEmpty(value) ? "No status published" : value;
}
```

These checks run on the initial read and every reread, not just when the tab opens. A local instance of the same type, an instance from the wrong site, or a different type does not supply the displayed value. No separate observer or remote subscribe request is needed.

### Which properties can the host read?

| SDK value | What to expect on the Federation host |
| --- | --- |
| `Xml` | The first persistent configuration string is copied when its configuration data is synchronized. |
| `XmlExtra` | The second persistent configuration string has a separate synchronization path. Do not assume an atomic read with `Xml`. |
| `State` | The first non-persistent runtime string is copied on the corresponding state update. Read the current value; it is not a message queue. |
| `StateExtra` | The second runtime string is also copied on its own update. Put values that must agree in one versioned snapshot. |
| `RunningState` | The synchronization path updates the running state for eligible entities with their own running state. Configure the type's running-state capability if the integration supplies device availability. |
| `IsOnline` | A view of the host entity's running state, not a separately replicated field or an end-to-end probe of the device. Loss of the Federation link can affect the host's view independently of the remote device. |
| `EntitiesInvalidated` | Subscribe on the **host engine** for a loaded, accessible entity. A host invalidation is a reason to reread its properties. It is not the original remote callback, a field name, a receipt, or proof of one notification per remote write. |

Treat a cached value as stale while disconnected. After resynchronization, resolve the host entity again, restore observation if needed, and reread. A restarted owner might need to republish runtime state. Do not assume an order, deadline, or replay after an outage. There is no per-reader reply or cancellation for a property change. To edit remote data, request an authorized operation at its owner. Validate application data and put values that must agree in one versioned snapshot.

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

Reuse the [local event listener](plugin-sdk-messaging-broadcast#minimal-exchange) on the host. Replace its system configuration source and local event ID with the resolved host instance and host definition ID. Do not parse the local example's optional hidden payload. If using the notice as a refresh hint, also read state on open and on host invalidation: a matching event can arrive before the new property value.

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

The SDK dispatches this override; do not register a typed handler for the envelope. From a host Workspace page, call `await CheckCapacityAsync(Workspace.Sdk, hostInstanceId, Guid.NewGuid())` with the selected federated instance owned by the remote plugin. For a local call with the same contract, use the local role GUID. Keep the original request ID when retrying one operation. This read takes another measurement on retry; for a command with side effects, the integration must handle duplicate requests.

If the SDK federated action feature is disabled, sending raises `SdkException` with `SdkError.InvalidOperation`. An unresolved recipient fails before dispatch. Observe failures at the caller; the timeout is a bound on waiting, not proof of cancellation, replay, or exactly-once execution. See [Federated action requests](plugin-sdk-request-manager#federated-action-requests).

## Custom reports: query two remote sites

Start with the [local connection history report](plugin-sdk-messaging-custom-reports#return-data-without-creating-a-report-task) unchanged on the participating roles. Each role retains up to four observations; it normally sends one batch and signals completion even with no rows. A positive query limit can truncate the returned rows. The host uses the same report ID, filter, column types and completion checks.

**What changes in the client:** In the local report reader, take the two selected **host-side Federation role** GUIDs as additional inputs, then insert the following lines immediately before `engine.ReportManager.QueryAsync(query, token)`. Here `engine` is logged on to the host. For just one site, validate and add only that site's role.

```csharp
Role siteA = engine.GetEntity<Role>(firstFederationRoleId);
Role siteB = engine.GetEntity<Role>(secondFederationRoleId);
if (siteA?.Type != RoleType.SecurityCenter || siteB?.Type != RoleType.SecurityCenter ||
    firstFederationRoleId == secondFederationRoleId)
{
    throw new ArgumentException("Select two different Security Center Federation roles on the host.");
}

query.QueryEntities.Add(siteA.Guid);
query.QueryEntities.Add(siteB.Guid);
```

An invalid selection means **no query was sent**, not an empty success. To explicitly include a local reporting role, verify that the host selection is a plugin role and add its instance GUID. Selecting Federation roles requests propagation. It does not guarantee dispatch only to those roles, or prove that a given remote handler ran. `FilterData = "*"` includes each participating role's authorized observations; it does not route the query. Federation filters entity selections for the remote site, so a remote handler must not use the host-side Federation role GUID as a remote business entity ID.

### Interpret partial or missing results

Reuse the [validated result reader](plugin-sdk-messaging-custom-reports#client-execute-the-report-and-read-the-rows). If a summary needs to distinguish sites, keep the batch's `QueryResultSource` **alongside** each row's `RoleId` before flattening the rows. A forwarding Federation role can be the batch source. A completion entry's `SystemGuid` identifies a dispatch target, not necessarily the plugin that wrote the row. Do not join them by GUID equality. Do not count a failed site as zero observations.

If the host must confirm that every expected plugin answered, define a per-plugin completion record in your report contract. Each plugin must return one even when it has no matching rows. Compare those records with the expected contributors at each site. Treat a missing record as an unknown outcome, not as zero matches.

For the overall result and each subresult, check the error code even when the **success flag** is true. A query that selects an offline Federation role can return overall success, no rows, and a successful target status with `NotSupportedOnTargetVersion`. That does not identify the remote release or prove that the remote handler ran. A disconnected site can report a failure, and an incompatible remote query path can complete successfully with no rows. Other sites or a local contributor can still return results. Use a known marker from each tested site when validating deployment. Use [scatter/gather](plugin-sdk-messaging-scatter-gather) for chunk and status handling.

Roles may send multiple batches with `SendQueryResult` before completing. Federation forwards results and remote completion. For progressive display on the host, use [report page callbacks](plugin-sdk-messaging-streaming) with `BeginQuery`, `EndPageQuery`, and final `EndQuery`. Display page rows provisionally: the page does not expose the original chunk's progress state, and the merged completion can omit warnings from targets marked successful. Do not assume stable batch boundaries, arrival order across sites, bounded total memory, or a callback per remote role.

Use `QueryAsync` when you need to check each chunk's `ProgressState` or inspect the error code on a successful host dispatch target. It collects results and accepts a cancellation token.

The Federation role forwards cancellation for a tracked remote query. The remote plugin must stop its own pending work. Connection loss, timeout, or cancellation does not guarantee that every remote handler stopped synchronously. Start a fresh query after reconnect rather than assuming that missing batches will be replayed.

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

## Version and verification limits

| Evidence | What it establishes |
| --- | --- |
| Documented operations | The [federated action reference](plugin-sdk-request-manager#federated-action-requests), [report reference](platform-sdk-report-manager), and [custom entity capabilities](plugin-sdk-custom-entities) describe specific APIs. A supported operation is not a guarantee for every route in the matrix. |
| Implementation inspection | The inspected request path distinguishes local typed requests from federated actions. The inspected report path can return a successful target flag with `NotSupportedOnTargetVersion`. These findings explain why the examples use a different request API and check error codes as well as flags. They are not cross-version guarantees. |
| Compilation | Building the examples checks the types, members, and integration code against the referenced assemblies. It cannot check account permissions, event mapping, propagation, or restored state. |
| Runtime verification | End-to-end verification requires **distinct host and remote Directories**. Two engines on one Directory, or an empty federated result, do not establish delivery. |

Custom report propagation depends on remote compatibility. On the releases you deploy, exercise an allowed and a denied operation, return a known row from each site, compare both event payload fields, change the entity properties separately, then disconnect and resynchronize. Verify what the host actually receives before relying on it.
