# Multicast in Security Center

Use multicast when only members of a selected group should receive the update. The role sends one addressed request per member. This is application-level group delivery, not IP multicast.

The role and the clients in its group connect to the same Security Center system. The role cannot use those clients’ application GUIDs to send requests to clients on another system. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant R as Role
    participant A as Group member A
    participant B as Group member B
    R->>A: Notice
    A-->>R: Empty reply
    R->>B: Same notice
    B-->>R: Empty reply
```

## Minimal exchange

Use one addressed request per authorized group member when the sender must control membership or collect replies. For a non-private interest group, a filtered custom event avoids the membership registry. An entity snapshot is a good alternative for shared current data; report filters select rows, not message recipients.

**Shared contract.** Both endpoints use a notice and a reply with no data.

```csharp
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using System.Runtime.Serialization;
using Genetec.Sdk;
using Genetec.Sdk.Workflows;

[DataContract]
public sealed class Notice
{
    [DataMember] public string Text { get; set; }
}

[DataContract]
public sealed class EmptyResponse { }
```

**Sender.** Pass a snapshot of authorized group members. Unlike a broadcast, the sender chooses the destinations and can identify each failed send.

```csharp
public static async Task<Dictionary<Guid, SdkException>> SendToGroupAsync(IEngine engine,
    IEnumerable<Guid> members, string text)
{
    var failures = new Dictionary<Guid, SdkException>();
    var notice = new Notice { Text = text };
    foreach (Guid client in members.Distinct())
    {
        try
        {
            await engine.RequestManager.SendRequestAsync<Notice, EmptyResponse>(client, notice);
        }
        catch (SdkException error)
        {
            failures.Add(client, error);
        }
    }
    return failures;
}
```

**Receiver.** Every participating connection registers the same handler.

```csharp
private volatile string latestNotice;

public Task<EmptyResponse> Receive(Notice message, RequestManagerContext caller)
{
    latestNotice = message.Text;
    return Task.FromResult(new EmptyResponse());
}
```

## Registration and cleanup

Each group member registers on its own client engine before joining the group.

```csharp
engine.RequestManager.AddAsyncRequestHandler<Notice, EmptyResponse>(Receive);
```

When that client leaves, release its group membership and remove its handler.

```csharp
engine.RequestManager.RemoveAsyncRequestHandler<Notice, EmptyResponse>(Receive);
```

### Use the exchange

When the role reconnects, use its engine and a snapshot of the authorized client application GUIDs. Check which recipients failed:

```csharp
Dictionary<Guid, SdkException> failures = await SendToGroupAsync(role, members, "External connection restored");
// Only entries in failures need attention.
```

## Production considerations

Maintain membership by connection and topic. Two client instances logged on to the same account are distinct recipients. Copy membership under the role’s lock and release it before sending. Expire stale members and check access when publishing. The loop deliberately sends sequentially; bounded concurrency can reduce delays for a large group. One failure must not cancel delivery to unrelated recipients.

## Federation considerations

Host to selected remote plugin owners, one request per target. For named remote owners, send one federated request per eligible entity. The client application GUIDs in the local member list do not address clients across systems. Event filters are not private groups. See [Federation requirements and limitations](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
