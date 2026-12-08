# Publish/subscribe in Security Center

A Config Tool page needs updates only while the operator has it open. The role publishes changes as they happen. The page starts listening when it opens and stops when it closes. It does not ask the role for each update or send an application reply for each notification.

## Choose the mechanism

Suppose the role monitors an external connection. What should the operator see when the page opens?

| What the page needs | Use this implementation | Expected result |
| --- | --- | --- |
| **Current status**, even if the connection has not changed recently | [Read and observe the custom entity](plugin-sdk-messaging-synchronization-replication#minimal-exchange). The role must already publish the value on an entity the page can resolve and read. | The page displays the current value on open. When notified of a possible change, it reads the value again. |
| **New announcements** while the page is open | [Listen for the role's custom event](plugin-sdk-messaging-broadcast#minimal-exchange). The listener loads the source and matches both the source GUID and configured event ID. | The page receives a matching connection-loss notice while listening. Opening it later does not replay the notice. |

The diagram shows the current-status choice:

```mermaid
sequenceDiagram
    participant P as Config Tool page
    participant E as Workspace engine
    participant R as Plugin role
    P->>E: Attach change handler and read selected entity's State
    R->>E: Write new status on the owned entity
    E-->>P: Entity may have changed
    P->>E: Read State again
    P->>E: Detach handler on deactivation
```

In both examples, **subscribing means attaching a local SDK event handler**. Neither sends a join request to the role. Use the linked code unchanged, including the initial state read for status and cleanup on deactivation. If both needs apply, an event can prompt a fresh state read. If the operator needs retained history, use a report instead.

## Publisher-managed topic membership

Use explicit membership only when the **role** must approve and track subscribers, address them individually, or return the current value in the subscribe reply. A topic is the set of updates a client asks for. The [worked role-managed subscription](plugin-sdk-messaging-subscription-lifecycle#subscribe-and-receive-the-current-payload) uses one topic per role:

1. The client registers its notification handler, then sends a subscribe request to the selected role instance.
2. The role checks the caller's permission. It records the client's connection address and reads its latest value together, then returns that value if one exists.
3. The role sends later updates to authorized members. The client checks the publisher and subscription before applying an update. A newer update must not be overwritten by a delayed initial reply.
4. When the page closes, it removes its local handler first. If the role is online, the client also requests removal from the group.

The SDK delivers the requests and replies. Your integration owns the member list, the latest value, and the rules for who may receive it.

## Production considerations

Keep revision numbers scoped to the publisher's lifetime. Recheck access before delivery and expire abandoned subscriptions. If multiple views share an engine, register one handler per request type and route updates to those views locally. The [role watcher](plugin-sdk-messaging-subscription-lifecycle#request-manager-wait-for-the-selected-role-to-come-online) handles a role that is offline when the page opens or goes offline later; on reconnect it subscribes again for the current value.

## Federation considerations

Remote to host for events and state; host to remote for explicit reads. Use forwarded events or observe synchronized state. A host-side handler registration does not create remote membership or enable a reverse callback to that client. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
