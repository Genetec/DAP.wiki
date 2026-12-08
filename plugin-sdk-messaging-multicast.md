# Multicast in Security Center

Use multicast when only a **selected group** should receive the same notice. For example, a role loses its external connection and notifies two authorized client connections, but not a third client outside that group. The role sends one addressed request per member. This is not a network multicast packet or a custom event broadcast.

```mermaid
sequenceDiagram
    participant R as Plugin role
    participant A as Authorized client A
    participant B as Authorized client B
    R->>A: ConnectionLostNotice
    A-->>R: EmptyResponse
    R->>B: Same notice
    B-->>R: EmptyResponse
```

## Minimal exchange

**Shared and client code:** Use the [addressed Push contract and receiver](plugin-sdk-messaging-push#addressed-push-with-a-reply) unchanged on each client. Each Workspace module registers its handler, checks the publishing connection before accepting the notice, and removes the handler on unload. Installing a receiver does **not** add the client to the group.

**Plugin role:** Start with the same [single-client send method](plugin-sdk-messaging-push#plugin-role-send-to-the-approved-receiver). Only the choice of recipients changes. In your asynchronous connection-loss callback, pass the method below a copy of the group's **distinct, currently authorized** client connection GUIDs. For the two-client example these are the two administrator-approved `Workspace.Sdk.ClientGuid` values, not user GUIDs. Do not let the incoming notice choose the recipients.

```csharp
using System;
using System.Diagnostics;
using System.Threading.Tasks;
using Genetec.Sdk;

private async Task NotifyGroupOfConnectionLossAsync(Guid[] authorizedClientIds)
{
    foreach (Guid clientId in authorizedClientIds)
    {
        try
        {
            await NotifyClientOfConnectionLossAsync(clientId);
        }
        catch (SdkException error)
        {
            Trace.TraceWarning($"Could not notify {clientId}: {error.Message}");
        }
    }
}
```

**Expected result:** Each addressed client can record **External connection lost** and return a reply. A client outside the list gets no request. If the first send throws `SdkException`, the role logs it and attempts the second. Other exceptions are not caught by this loop and can stop delivery to the remaining clients. Store failures by client ID instead of just logging them if the caller needs a delivery summary.

## Production considerations

Maintain authorized membership by topic and connection. Two sessions of the same user can have different connection GUIDs. For dynamic groups, authorize the user when subscribing, use the SDK's caller address, and recheck access when publishing. Copy the membership list under its lock and release the lock before awaiting sends. Remove stale addresses when sessions end. The loop sends sequentially; limit the number of concurrent sends if a larger group needs faster delivery.

For a public interest group, listeners can filter a [broadcast event](plugin-sdk-messaging-broadcast); a filter does not make the event private. For a shared current value, observe entity state. A report filter selects rows, not recipients.

## Federation considerations

For named remote owners, send one federated request per eligible entity. The client application GUIDs in the local member list do not address clients across systems. Event filters are not private groups. See [Federation requirements and limitations](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
