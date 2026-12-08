# Communication patterns in the Security Center SDK

Suppose a plugin role monitors an external device and a Config Tool page shows its status. Opening the page, asking the role to check the device **now**, and looking up earlier observations are three different operations. Start with what the operator needs, not with a messaging API.

## Why use the SDK instead of a separate protocol?

If both components already connect to Security Center, they can exchange data without opening a new network listener on the plugin. The Workspace module uses `Workspace.Sdk`, the plugin role uses its `Engine`, and a standalone SDK application uses its logged-on engine.

| Decision | Use the existing SDK connection | Add an endpoint or broker |
| --- | --- | --- |
| Network path, ports, and firewall | The Directory must be reachable on the configured port. The client can address a role instance by GUID without opening a second path to the role server. | Configure service discovery, ports, firewall rules, and routes between segments. A same-host named pipe needs a name and OS access controls instead. |
| Encryption and trust | Use the transport protection configured for Security Center. The SDK integration certificate and license identify the integration; they are not the server's transport certificate. | For TLS, decide who provisions and renews certificates, validates trust, protects keys, and deploys them to backup hosts. |
| Authentication and authorization | Reuse the logged-on Security Center identity. Check permission for the specific operation and data. A recipient GUID is an address, not a privilege. | Authenticate callers and authorize operations using the service, broker, identity provider, or OS. A plugin's SDK session does not authenticate callers of its HTTP listener. |
| Deployment and maintenance | Deploy compatible components on assigned servers. Maintain the message format, input validation, logging, and recovery. | Also maintain the listener or broker, credentials, patches, monitoring, protocol compatibility, and network exposure. Log request IDs and outcomes to distinguish a routing failure from a rejected operation. |
| Performance and interoperability | Use a mechanism suited to the data: one command, rows, a notice, or a current value. Measure latency and throughput with representative payloads. | Use the protocol the other participant supports. For example, a role can consume MQTT from a device broker and publish status to Security Desk through the SDK. A browser might need WebSockets; a continuous stream might suit gRPC. A durable broker can retain work for disconnected consumers. |

### What changes when a plugin role moves?

If server B takes over from server A, a request to the **role instance GUID** still addresses the role. An HTTPS client configured with server A's hostname still targets A. To make the separate endpoint available after failover, start it on B, provide discovery or health-aware routing, permit the new network path, and provide a certificate valid for the service name.

Stable addressing does not preserve an in-flight request, an in-memory queue, or a client subscription. Check role availability, [resubscribe and read the current value](plugin-sdk-messaging-subscription-lifecycle#request-manager-wait-for-the-selected-role-to-come-online), and reconcile uncertain command outcomes before retrying. For network settings, transport trust, and standby prerequisites, consult the installed release's Administrator and Hardening guides on [Genetec TechDocs](https://techdocs.genetec.com/). See also [SDK certificates and licensing](platform-sdk-certificates) and [plugin server management](plugin-sdk-server-management).

## Which SDK mechanism fits the data or operation?

| The client needs... | Choose | What the integration supplies |
| --- | --- | --- |
| An answer from **one running recipient** | [Request manager](plugin-sdk-messaging-request-response). Send a typed request to a role instance or connected application. The SDK matches the handler's reply to the request. | Define the request and result, register and remove the receiver's handler, and check the caller's permission. A timeout does not undo the operation. |
| **Rows** that match a filter | [Custom report](plugin-sdk-messaging-custom-reports). The client submits one query. Supporting roles return batches and completion; no Security Desk report task is required. | Agree on a report ID, filter and columns. Advertise the report on the role, enforce access and result limits, and check partial failures before accepting the rows. |
| A notice about **what just happened** | [Custom event](plugin-sdk-messaging-broadcast). Raise one event. A separate logged-on client listens for the configured event ID and source. | Define the event for the source entity type. Put operator text in `Message`. A payload filter does not make delivery private; there is no replay or per-listener reply. |
| **What is true now**, even if the page opens after the change | [Custom entity runtime state](plugin-sdk-messaging-synchronization-replication). The owner writes `State`; a reader with access attaches a change handler, reads immediately, and rereads when notified. | Agree on the entity instance and property. Republish non-persistent state when needed and detach on close. The selected plugin role is not itself the custom entity. |

The [connection history report](plugin-sdk-messaging-custom-reports) retains **up to four observations per role** and sends matching rows in one batch by default. A second disconnected check adds another historical observation; the entity's current status is still **Disconnected**. A positive query limit can restrict the returned rows further. The streaming variant sends the same limited rows in batches of two, without changing retention.

For SDK types, members, and configuration details, see the [request manager reference](plugin-sdk-request-manager), [report manager reference](platform-sdk-report-manager), [custom events reference](platform-sdk-custom-events), and [custom entities reference](plugin-sdk-custom-entities).

## Choose a communication pattern

Which pattern fits the requirement? More than one name can describe the same exchange. The table points to shared implementations so you do not build a different sender for every pattern.

Count who sends and who receives **one kind of message**. A client or a role can start an exchange. These arrows show example directions, not replies or required network connections.

```mermaid
flowchart TB
    subgraph one["One-to-one"]
        C1[Client] --> R1[Role]
    end
    subgraph broadcast["One-to-many"]
        R2[Role] --> C2[Client A]
        R2 --> C3[Client B]
    end
    subgraph collect["Many-to-one"]
        R3[Role A] --> C4[Client]
        R4[Role B] --> C4
    end
    subgraph group["Many-to-many"]
        C5[Client A] --> R5[Role A]
        C5 --> R6[Role B]
        C6[Client B] --> R5
        C6 --> R6
    end
```

| Requirement | Pattern and implementation |
| --- | --- |
| Ask a role for a fresh capacity measurement | [Request/response](plugin-sdk-messaging-request-response): one request and one reply. [Pull and polling](plugin-sdk-messaging-pull-polling) repeats that same read only if the client needs periodic measurements. |
| Announce a lost connection to every eligible listener without waiting for a receipt | The **same custom event** is [broadcast](plugin-sdk-messaging-broadcast) because of who can receive it, [push](plugin-sdk-messaging-push) because the role starts it, and [fire-and-forget](plugin-sdk-messaging-fire-and-forget) because no application replies. |
| Send only to a selected group and check individual replies | [Multicast](plugin-sdk-messaging-multicast): reuse addressed push once per authorized client connection. The role owns group membership. |
| Follow updates while a page is open | [Publish/subscribe](plugin-sdk-messaging-publish-subscribe): listen for new events or [synchronize the current value](plugin-sdk-messaging-synchronization-replication). Use a role-managed subscription only when the role needs to track or address subscribers. |
| Collect observations from several roles, then calculate a total | [Scatter/gather](plugin-sdk-messaging-scatter-gather) uses the SDK to collect rows for one report query. [Aggregation](plugin-sdk-messaging-aggregation) is the client's calculation on the validated rows. For an outcome from each *named* role, use individual requests instead. |
| Start processing rows before the query finishes | [Streaming](plugin-sdk-messaging-streaming): send several batches for the same report and process each provisionally. This does not imply bounded memory or a receipt per batch. |
| Let the client and role each send a sequence independently | [Bidirectional streaming](plugin-sdk-messaging-bidirectional-streaming): use addressed requests in both directions on the same system. Each request still has its own reply; this is not a native full-duplex stream. |
| Give a job to only one of several workers | [Competing consumers](plugin-sdk-messaging-competing-consumers): one role owns the queue. Workers ask it for work; the SDK carries the messages but does not provide durable storage or redelivery. |

A request can be asynchronous and still require a reply. A successful acknowledgment confirms only the step the handler completed. Neither asynchronous code nor push guarantees a delivery time. For page activation, selection changes, and reconnects, see [Config Tool subscriptions and role availability](plugin-sdk-messaging-subscription-lifecycle).

## Communicate across Federation systems

What changes if the client logs on to a host and the role runs on another Directory? The host user and the Federation role's remote account have different permissions. A local role GUID or connected client address is not automatically a valid remote destination.

Use the [Federation route guide and compatibility matrix](plugin-sdk-messaging-federation) before choosing a remote operation. A host can address an eligible remote plugin owner through a federated action or select remote sites in a report query. In the other direction, the host can receive eligible forwarded events or read synchronized entity state. A reply to a host request does not let the remote role initiate a separate request to the host client. Federation does not discover or authorize a plugin's independent HTTP or TCP endpoint.
