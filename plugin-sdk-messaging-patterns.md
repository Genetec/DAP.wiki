# Communication patterns in the Security Center SDK

Use the request manager, custom reports, custom events, and custom entity runtime state to exchange data between Security Center applications and plugin roles.

A Config Tool or Security Desk module uses `Workspace.Sdk`. A standalone application uses its logged-on `Engine`. A plugin uses its role’s `Engine`. Client and server describe participants, not the direction of every message: a role can initiate a request to a client.

In [request/response](plugin-sdk-messaging-request-response#minimal-exchange), the client sends a request to the plugin role. The role handles the request and returns its response to the client.

## Four SDK mechanisms for exchanging data

Identify what the sender addresses: one recipient, a report contract, an event source, or an entity whose current state readers can access.

### Request manager: address one recipient

Use `engine.RequestManager.SendRequestAsync<TRequest, TResponse>` for a command or read that needs a reply. The receiving engine registers a handler with `AddAsyncRequestHandler` and removes it with `RemoveAsyncRequestHandler`. Clients, plugin roles, and standalone applications can initiate or receive requests. Use the plugin **role instance GUID** or the receiving engine's **client application GUID**, not the plugin type, user, or licensed Application ID. The handler gets the caller's `SourceUser` and `SourceApplication` from `RequestManagerContext`.

The SDK correlates one response with one request. The integration defines the shared types, checks access, and manages any groups, queues, or stream sessions. An empty response is still a reply; a timeout does not undo the operation. See [About plugin request handling](plugin-sdk-request-manager).

For a client deployed either locally or on a Federation™ host, [one federated action contract](plugin-sdk-messaging-federation#choose-a-local-typed-handler-or-a-shared-envelope) can serve both. It uses string serialization and a timeout, but the plugin override has no authenticated original user or handler cancellation token. Keep the local typed contract when those are required.

### Custom reports: ask for rows

A client or role can use `ReportManager.CreateReportQuery(ReportType.Custom)` to create a `CustomQuery`. Set `CustomReportId` to identify the **report contract** and `FilterData` to the agreed filter. A plugin advertises the report through `SupportedQueries` and `SupportedCustomReports` and handles it in `OnQueryReceived`. A report ID is not a destination role GUID: more than one supporting role can contribute. The role sends rows with `SendQueryResult` and signals the end with `SendQueryCompleted`. The caller checks completion and reads the rows; no report task is required.

Use reports for filtered reads, batches, and aggregation. Roles can send several result batches for one query. Use `BeginQuery` page callbacks for incremental display, or await `QueryAsync` for collected chunks and dispatch-target completion statuses. Neither example guarantees bounded total memory. The integration defines columns, access checks, pagination, and any continuation token. See the [client and role example](plugin-sdk-messaging-custom-reports).

### Custom events: notify eligible listeners

A role, Workspace module, or standalone application can build a `CustomEventInstance` with `ActionManager.BuildEvent`, assign its custom event ID, and call `RaiseEvent`. Listeners on other connections load the **source entity GUID**, allow `EventType.CustomEvent` in the filter, and handle `Engine.EventReceived`. Match both source and event ID in `CustomEventReceivedEventArgs`. Use `Message` for operator-facing text and `ExtraHiddenPayload` for a small application payload.

This suits broadcast, push, or fire-and-forget notifications. There is no per-listener receipt, private recipient list, or initial snapshot. A recipient ID in JSON is a client-side filter, not access control. See [Raise custom events](platform-sdk-custom-events#raise-custom-events) and [Subscribe to custom events](platform-sdk-custom-events#subscribe-to-custom-events).

### Custom entities: share current runtime state

For a plugin-owned `CustomEntity`, the owning role can write a serialized current value to `State` or `StateExtra`. A connected reader with access resolves the **custom entity instance GUID**, reads the agreed property, and can reread it when `Engine.EntitiesInvalidated` identifies that entity. Attach before the first read; detach when the reader closes. Invalidation identifies an entity, not the property that changed.

Use this for a current-state view or snapshot synchronization. The two strings are non-persistent, unlike `Xml` and `XmlExtra`. They are neither a queue nor a change history. The integration defines serialization, revisions, and how the owner republishes after state is lost. See [Storing entity data](plugin-sdk-custom-entities#storing-entity-data) and [Entity change events](platform-sdk-entity-change-event-reference).

## Architectural considerations when choosing a communication mechanism

If the client and plugin role are connected to Security Center, they can exchange data through the SDK without opening a separate connection to each other. When a plugin communicates with an external system, it can use a protocol that system supports. If you introduce a separate connection, decide how the client locates the service, who manages any certificates it needs, and how it reconnects after an interruption.

| Decision | Reuse a Security Center SDK mechanism | Introduce an endpoint or broker |
| --- | --- | --- |
| Address and network path | An SDK client still needs a reachable Directory. Once connected, a typed request can target a role instance GUID instead of the host’s IP address and port. Reusing an allowed path can avoid an additional plugin listener and its firewall rule. | Decide how clients discover the endpoint or broker. Configure hostnames or IP addresses, ports, and permitted traffic between network segments. A local named pipe instead needs a pipe name and OS access controls. |
| Encryption and trust | Use the protection configured for the applicable Security Center connection. Check the SDK-to-Directory port, transport settings, and firewall rules for the installed release. Reusing the connection does not remove those requirements. | Select protection for that protocol and network. For an HTTPS, secure WebSocket, gRPC, or MQTT endpoint using TLS, assign responsibility for certificate issuance, private-key access, trust validation, renewal, and deployment to backup hosts. |
| Authentication and authorization | A logged-on engine can reuse a Security Center identity without a separate authentication service. Authentication still occurs. For typed requests, use the caller context, then check whether that caller may perform the requested operation on the selected data. A GUID is not a privilege. | Decide which user or service identity to trust, how to authenticate it, and how to authorize each operation. An existing identity provider, broker policy, or OS identity may suffice. A plugin’s Security Center session does not authenticate callers of its HTTP listener. |
| Deployment and support | Administrators manage the Security Center connections and role assignments. The integration team still deploys compatible plugin components on the assigned servers and maintains message contracts, input validation, logging, and recovery. | Assign ownership for the listener or broker, dependencies, credentials, patches, monitoring, and protocol compatibility. An extra reachable service adds an attack surface; limit who can reach it and what it accepts. Log request IDs and outcomes so support can distinguish a routing failure from an application rejection. |
| Performance and delivery | Choose a mechanism that matches the payload: a typed reply, a report batch, a small event, or current state. An acknowledgment can confirm only the step the handler completed. | TCP, UDP, or a streaming protocol can be a better fit for a device’s framing, traffic volume, or latency requirements. Broker retention and redelivery can suit intermittently connected consumers. Measure payload size, concurrency, latency, and throughput on the intended deployment; selecting a protocol does not establish a timing or delivery guarantee. |

Do not confuse the [SDK certificate and license](platform-sdk-certificates) that identify an integration with the server certificate used for transport trust, or with the credentials used to [log on to Security Center](platform-sdk-getting-started). In [Genetec TechDocs](https://techdocs.genetec.com/), select the installed Security Center release. Consult its default ports list for network requirements and its Administrator and Hardening guides for Directory authentication and server certificate trust.

### What changes when a plugin role moves?

Suppose the role runs on server A and exposes its own HTTPS endpoint. An external client connects to server A’s hostname. If failover is configured and server B takes over, starting the role on B does **not** change the address stored by that client. Its next connection still targets A. To resume service, the listener must start on B, the client must discover or be routed to B, the network path must be permitted, and the certificate must be valid for the name the client uses. A stable service name with health-aware routing is one option; publishing the active endpoint and reconnecting is another. Check the standby-server and database prerequisites in the Administrator Guide for the installed release.

An SDK client that addresses the **same role instance GUID** does not need to replace server A’s address with server B’s in its request. That solves addressing, not continuity. A request can fail or time out during the transition. Check that the role is available, [resubscribe and obtain current state](plugin-sdk-messaging-subscription-lifecycle#request-manager-wait-for-the-selected-role-to-come-online), and reconcile an uncertain command outcome before retrying. If pending work must survive relocation, the integration must store and recover it; do not depend on an in-memory queue or an open connection moving with the role. See [Plugin SDK server management](plugin-sdk-server-management).

### Where a separate protocol fits

Use a protocol that the other participant can support. An external management application might already use an HTTP/REST API, a browser might need WebSockets, or two services might share a gRPC contract. An integration can consume MQTT from an existing device broker and publish the latest value through custom entity state for Security Desk. A same-host helper can use a named pipe if both processes will be deployed together on every eligible host. None of these choices requires exposing an additional endpoint to the SDK clients that do not need it.

A **Federation boundary** is a separate decision. The Federation role connects under a remote account whose rights and privileges limit what the host can do. Check [Federation support for the chosen SDK mechanism](#communicate-across-federation-systems). Do not assume Federation discovers, forwards, or authorizes a plugin-defined TCP or HTTP endpoint. Configure access to the plugin endpoint separately from the Federation connection. Specify how clients reach the endpoint and which connections it trusts.

Do not assume a particular payload ceiling, throughput, failover interruption, or exactly-once completion. Test those requirements with the actual plugin, network segments, and primary and backup hosts.

## One integration, four exchanges

A plugin role monitors its connection to an external system. It writes its **latest** connection status to its custom entity’s `State` property and records recent connection changes in its own bounded history. The same integration can answer four different needs:

| When the operator... | The integration uses... |
| --- | --- |
| Opens a status page | **Runtime state:** read the current snapshot by custom entity instance GUID. Show “unknown” if the role has not published a value. |
| Requests a fresh connection check | **Request manager:** send a typed request to the role instance GUID and await the outcome of that check. |
| Has a page open when the connection drops | **Custom event:** after updating the snapshot, the role raises a status-change event with the custom entity as its source. The page filters by source and event ID and rereads the snapshot. |
| Looks back at recent changes | **Custom report:** run the agreed history report, filter by role, and display the observation time and status in each row. |

The event is a notification, not the current value or a historical record. The page can still read the latest state after a missed event. Only changes actually retained by the integration are available to its report.

## Choose a communication pattern

| If you need to... | Choose | Across Security Center Federation |
| --- | --- | --- |
| Run an operation on one chosen role and get a reply | [Request/response](plugin-sdk-messaging-request-response) | Host to remote owner through the federated action API. |
| Show current status immediately and receive changes while a page is open | [Publish/subscribe](plugin-sdk-messaging-publish-subscribe) | Remote events or state to host; no reverse subscription callback. |
| Announce the same change to all eligible listeners | [Broadcast](plugin-sdk-messaging-broadcast) | Remote to host; use visible source and host event ID. |
| Send only to an authorized group of clients | [Multicast](plugin-sdk-messaging-multicast) | Host can address selected remote owners, not a remote client group. |
| Notify a client of a change without waiting for it to poll | [Push](plugin-sdk-messaging-push) | Remote event or state to host; no per-client receipt. |
| Let a client decide when or how often to read | [Pull and polling](plugin-sdk-messaging-pull-polling) | Host initiates; remote reply or report returns. |
| Process report batches before completion or transfer one bounded chunk at a time | [Streaming](plugin-sdk-messaging-streaming) | Remote rows to host; no transport stream or guaranteed pacing. |
| Send chunks in both directions independently | [Bidirectional streaming](plugin-sdk-messaging-bidirectional-streaming) | Two independent send loops not supported on one link. |
| Have one worker take each available job | [Competing consumers](plugin-sdk-messaging-competing-consumers) | Host-initiated claims; leases and worker identity are application-defined. |
| Collect distributed rows in one query, or track a separate operation per chosen role | [Scatter/gather](plugin-sdk-messaging-scatter-gather) | Host query to selected sites; check site and overall status. |
| Combine independent role updates into one view | [Aggregation](plugin-sdk-messaging-aggregation) | Remote inputs to host; hidden occurrence IDs are not preserved. |
| Notify without an application-level reply | [Fire-and-forget](plugin-sdk-messaging-fire-and-forget) | Remote event to host without a receipt. |
| Keep a client copy of the role's latest state | [Synchronization and replication](plugin-sdk-messaging-synchronization-replication) | Remote to host for eligible properties; no durable replay. |

## Select by the data the caller needs

| Caller needs | Start with | Integration responsibility |
| --- | --- | --- |
| Run a command or get an answer from one specific role | Request manager | Authorize the operation; define the reply and what to do after a timeout. |
| Retrieve rows from one or more supporting roles | Custom report | Advertise the report, enforce access, define the filter/schema, and handle partial completion. Let the SDK distribute the query and collect results. |
| Announce something that just happened | Custom event | Define the source and event ID; listeners filter and validate the payload. Do not depend on replay, a private recipient list, or a reply. |
| Display what is true now, including on open | Custom entity runtime state | The owner writes the snapshot; clients observe invalidation and reread. Rebuild non-persistent state when necessary. |

Combine mechanisms when requirements differ. For example, use entity state for the initial view, a custom report for retained history, and an addressed request only for the operator's explicit refresh command. A second notification is unnecessary if the view already rereads the entity on invalidation.

## Compare SDK and application responsibilities

**SDK** means the mechanism provides the indicated exchange. **App** means your integration supplies the listed behavior. **Not used** means this guide does not use that mechanism for the pattern; it does not rule out other combinations.

| Pattern | Request manager | Custom reports | Custom events | Runtime state |
| --- | --- | --- | --- | --- |
| [Request/response](plugin-sdk-messaging-request-response) | SDK: addressed request and reply | SDK: query and result rows | Not used | Not used |
| [Publish/subscribe](plugin-sdk-messaging-publish-subscribe) | App: topic membership and initial snapshot | Not used | SDK: receive matching events; app: topic selection | SDK: initial read and invalidation; app: map topic to entity |
| [Broadcast](plugin-sdk-messaging-broadcast) | App: enumerate and send to each recipient | Not used | SDK: notify eligible listeners | Not used |
| [Multicast](plugin-sdk-messaging-multicast) | App: group membership and one send per member | Not used | App: listeners filter; **not private group delivery** | Not used |
| [Push](plugin-sdk-messaging-push) | SDK: role initiates an addressed request | Not used | SDK: producer raises a notification | SDK: state invalidation; app: reread the snapshot |
| [Pull and polling](plugin-sdk-messaging-pull-polling) | SDK: one read request; app: polling interval | SDK: one query; app: repeat or paginate | Not used | SDK: read latest property |
| [Streaming](plugin-sdk-messaging-streaming) | App: acknowledged chunks when required | SDK: incremental result batches; app: independent ranges for a memory bound | Not used | Not used |
| [Bidirectional streaming](plugin-sdk-messaging-bidirectional-streaming) | App: two independent chunk sequences | Not used | Not used | Not used |
| [Competing consumers](plugin-sdk-messaging-competing-consumers) | App: queue owner, claims and completion | Not used | App: wake workers, not assign jobs | Not used |
| [Scatter/gather](plugin-sdk-messaging-scatter-gather) | App: send per role and collect outcomes | SDK: gather chunks and dispatch-target statuses; app: combine rows | Not used | Not used |
| [Aggregation](plugin-sdk-messaging-aggregation) | App: combine per-source replies | SDK: gather result chunks; app: group and combine rows | App: combine source updates | App: combine current snapshots |
| [Fire-and-forget](plugin-sdk-messaging-fire-and-forget) | Not used: even an empty result is a reply | Not used | SDK: no application reply | Not used |
| [Synchronization and replication](plugin-sdk-messaging-synchronization-replication) | App: reconcile revisions | App: return snapshots or missing rows | App: signal that a refresh is needed | SDK: share current state; app: reconcile versions |

Start with [Request/response](plugin-sdk-messaging-request-response) for a first typed exchange. Put the shared contracts in an assembly referenced by both endpoints. Each page groups its C# imports with the first snippet. Use those imports in the corresponding client and role files. Put the receiver's registration and cleanup methods with its handler, and use the call-site excerpts in the client or role callback identified above each block. Examples on different pages are independent: do not register two handlers for the same request type on one connection. For hosted page activation and role reconnects, see [Config Tool subscriptions and role availability](plugin-sdk-messaging-subscription-lifecycle).

## Identify the topology and data direction

Count senders and recipients for the operation you are describing. A one-to-many operation can consist of several one-to-one requests. Client and server are not fixed synonyms for sender and receiver.

```mermaid
flowchart TB
    subgraph one["One-to-one"]
        direction LR
        C1[Client] --> R1[Role]
    end
    subgraph out["One-to-many: fan-out"]
        direction LR
        C2[Client] --> R2[Role A]
        C2 --> R3[Role B]
    end
    subgraph into["Many-to-one: fan-in"]
        direction LR
        R4[Role A] --> C3[Client]
        R5[Role B] --> C3
    end
    subgraph many["Many-to-many"]
        direction LR
        C4[Client A] --> R6[Role A]
        C4 --> R7[Role B]
        C5[Client B] --> R6
        C5 --> R7
    end
```

Read each arrow as the direction of the indicated request or payload, not as a restriction on replies. Many-to-many does not require every client to communicate with every role.

| Direction | Example | Direction of the resulting data |
| --- | --- | --- |
| Client to server | A page subscribes to a role. | The request goes to the role; the current payload comes back to the page in the reply. |
| Client to servers | A client executes a custom report supported by several roles. | The query fans out; result batches and completion fan in. |
| Server to clients | A role pushes the same update to subscribed clients. | The payload fans out; if delivery uses typed requests, each client replies to the role. |
| Servers to client | Several roles publish changes to one client. | Updates fan in. The client can aggregate them without first scattering a request. |

## Describe delivery characteristics separately

| Characteristic | What it describes |
| --- | --- |
| Synchronous or asynchronous | Whether the calling thread blocks for completion. An asynchronous call can still require a reply. |
| Unicast | One addressed recipient per send. Repeated unicast sends can implement fan-out. |
| Simplex, half-duplex, or full-duplex | Whether data can be sent in one direction only, in either direction in turn, or in both directions simultaneously. |
| Stateful or stateless | Whether a later exchange depends on stored information from an earlier exchange. A role that stores subscriber membership is stateful. |
| Event-driven or polled | Whether a change triggers delivery or a consumer checks at intervals. |
| Batch | Several items are delivered together. A batch can be pushed or pulled. |
| Real-time | Delivery must meet a defined timing requirement. Push or asynchronous delivery alone does not establish that guarantee. |
| Store-and-forward | An intermediary retains data for later forwarding. Immediate notification alone does not promise offline delivery. |

Patterns can overlap. One role pushing data to three subscribers uses one-to-many fan-out and publish/subscribe. If each subscriber returns an empty reply, each delivery also uses request/response. An empty reply is not fire-and-forget.

## Communicate across Federation systems

For a host client accessing a remote Security Center system, see [Communicating across Security Center Federation](plugin-sdk-messaging-federation). It distinguishes federated action requests, propagated custom reports, forwarded events, and synchronized custom entity properties, with a compatibility matrix for all 13 patterns. Local typed requests, hidden event payloads, and client application addresses do not carry across the boundary unchanged.
