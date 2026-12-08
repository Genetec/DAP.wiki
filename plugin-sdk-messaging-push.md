# Push in Security Center

**Push means the producer starts the exchange.** When a plugin role loses its external connection, it can notify a Config Tool page immediately. The page does not need to poll the role. Whether the page must reply is a separate decision.

```mermaid
sequenceDiagram
    participant R as Plugin role
    participant S as Security Center
    participant C as Config Tool page
    R->>S: Raise connection-loss event
    S-->>C: Deliver the notice to a listening page
    Note over R,C: The page did not ask for this update
```

## Choose the mechanism

For an announcement, use the [connection-loss event example](plugin-sdk-messaging-broadcast#minimal-exchange). The page listens on activation and stops on deactivation. The role raises one event when the connection drops. An eligible open page can record **External connection lost** without asking the role for an update. **Stop here if the role does not need a reply.**

That event is push because the role initiates it, broadcast because all eligible listeners can receive it, and fire-and-forget because none of them replies. Do not send repeated notices to reconstruct current status. If the role already publishes status on a custom entity and the page can read it, [read that entity's current state](plugin-sdk-messaging-synchronization-replication) when the page opens. A report is a read initiated by the client, not a push from the role.

## Addressed push with a reply

Use an addressed request instead of the event when **one particular client must confirm acceptance**. The role still starts the exchange, but this time it sends the notice to that client's connection and awaits its reply. Do not raise the broadcast event as a first step.

```mermaid
sequenceDiagram
    participant R as Plugin role
    participant C as Approved client module
    R->>C: Send connection-loss notice to this client
    C->>C: Check publisher and record notice
    C-->>R: Empty reply confirming acceptance
```

### Shared project: define the notice and reply

Reference the same types in both projects. The notice carries text. The empty reply means the receiving handler accepted it; it does not mean that an operator saw it.

```csharp
using System.Runtime.Serialization;

[DataContract]
public sealed class ConnectionLostNotice
{
    [DataMember] public string Text { get; set; }
}

[DataContract]
public sealed class EmptyResponse { }
```

### Choose the two connections

For this same-system example, an administrator authorizes one running publisher and one running receiver. No subscribe message is needed.

| Where | Which value to use |
| --- | --- |
| Receiving Workspace module | Trust the publisher's **current** `Engine.ClientGuid`, obtained on the role through trusted setup. |
| Sending plugin role | Send only to the receiver's **current** `Workspace.Sdk.ClientGuid`, obtained on that client and approved for this notice. |

For this demonstration, start the role first. After it logs on, have the administrator read its `Engine.ClientGuid` and set `DAP_NOTICE_PUBLISHER` on the receiving computer **before loading the Workspace module**. This machine environment variable is administrator-controlled demonstration configuration, not an SDK setting. Once the receiver logs on, the administrator supplies its approved `Workspace.Sdk.ClientGuid` to the role. Neither endpoint takes its trusted address from the notice.

### Workspace module: check the sender and reply

The module reads the trusted address once in `Load`. If it is missing or invalid, the module does not install a handler. Reload the module after provisioning or changing the address. Each incoming request is still checked against the approved connection before its text is used.

```csharp
using System;
using System.Diagnostics;
using System.Threading.Tasks;
using Genetec.Sdk.Workflows;

private Guid trustedPublisherId;

public override void Load()
{
    string configuredId = Environment.GetEnvironmentVariable("DAP_NOTICE_PUBLISHER", EnvironmentVariableTarget.Machine);
    if (!Guid.TryParse(configuredId, out trustedPublisherId) || trustedPublisherId == Guid.Empty)
    {
        Trace.TraceWarning("No publishing connection is authorized.");
        return;
    }

    Workspace.Sdk.RequestManager.AddAsyncRequestHandler<ConnectionLostNotice, EmptyResponse>(OnConnectionLost);
}

private Task<EmptyResponse> OnConnectionLost(ConnectionLostNotice notice, RequestManagerContext caller)
{
    if (caller.SourceApplication != trustedPublisherId)
    {
        throw new UnauthorizedAccessException("The publishing connection is not authorized.");
    }

    Trace.WriteLine(notice.Text);
    return Task.FromResult(new EmptyResponse());
}

public override void Unload()
{
    if (trustedPublisherId != Guid.Empty)
        Workspace.Sdk.RequestManager.RemoveAsyncRequestHandler<ConnectionLostNotice, EmptyResponse>(OnConnectionLost);
}
```

`SourceApplication` identifies the **application connection**, not necessarily an individual plugin role. If several roles share that connection, this check does not distinguish them. Use this example only if the connection is an acceptable trust boundary. Do not use a role GUID supplied in the message as proof of the sender's identity.

### Plugin role: send to the approved receiver

In the integration's connection-loss callback, await this method with the approved receiver GUID from setup. That GUID is a destination address, not permission to send private data to it. Do not substitute an address taken from an untrusted request.

```csharp
private async Task NotifyClientOfConnectionLossAsync(Guid receiverApplicationId)
{
    var notice = new ConnectionLostNotice { Text = "External connection lost" };
    await Engine.RequestManager.SendRequestAsync<ConnectionLostNotice, EmptyResponse>(
        receiverApplicationId, notice);
}
```

**Expected result:** Only the addressed client handles the request. A successful reply confirms that the handler accepted the text, not that an operator saw it. An unauthorized sender gets no successful acknowledgment. The [DAP request manager sample on GitHub](https://github.com/Genetec/DAP/blob/main/Samples/Platform%20SDK/RequestManagerSample/Program.cs#L74) also sends to a receiving connection's GUID and awaits the response.

## Production considerations

Do not treat a connection GUID as a permanent user, role, or licensed Application ID. Unload the receiver to stop accepting notices, then remove the demonstration setting when the session ends. Removing the setting alone does not revoke a value already loaded by the module. In an integration with changing clients, a client can request membership from a known role instance. The role checks the calling user's permission and records the SDK-provided `SourceApplication` as that client's return address. The client obtains the publisher's connection GUID from the reply to its own request. Recheck access before sending, remove expired or disconnected members, and establish fresh addresses on reconnect. See [Config Tool subscriptions and role availability](plugin-sdk-messaging-subscription-lifecycle) for that alternative.

Observe send failures. A timeout is not proof that the client did nothing. If the handler only queues a UI update, its reply confirms that it queued the work. Use the custom event instead if no client acknowledgment is needed.

## Federation considerations

A remote role can notify eligible listeners on a Federation™ host through a forwarded event or a synchronized state change. Neither route supplies a typed acknowledgment from a particular host client. The local addressed-request example cannot target an arbitrary client across that connection. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
