# Request/response in Security Center

Use request/response when the caller needs data back from one recipient. The SDK routes a typed request and completes the sender’s task with the handler’s return value.

The client sends a typed request to a role on the same Security Center system. If the client must use the same request format for both local and federated roles, use a federated action request. See [Federation considerations](#federation-considerations).

In the following example, the client requests the available disk space before an export. The role checks its configured volume when it receives the request and returns the byte count rather than a previously recorded value.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Plugin role
    C->>R: CheckExportCapacity
    R-->>C: Available bytes measured on the role host
```

## Minimal exchange

A command or fresh read addressed to one running role justifies a request handler. If you need only the latest integration health published on a custom entity, read its state instead. Use a report for a filtered result set. An event notifies listeners of an occurrence; it does not match a reply to this caller’s request.

**Shared contract.** Reference this type from both projects. This request has no fields; the reply is the available byte count (`long`).

```csharp
using System;
using System.Threading.Tasks;
using System.Runtime.Serialization;
using Genetec.Sdk;
using Genetec.Sdk.Workflows;

[DataContract]
public sealed class CheckExportCapacity
{ }
```

**Sender.** Pass the role **instance** GUID, not the plugin type GUID. Use `Workspace.Sdk` on a Workspace page or the logged-on engine in a standalone application.

```csharp
public static Task<long> CheckCapacityAsync(IEngine engine, Guid role)
{
    var request = new CheckExportCapacity();
    return engine.RequestManager.SendRequestAsync<CheckExportCapacity, long>(role, request, TimeSpan.FromSeconds(10));
}
```

**Receiver.** The role reads `AvailableFreeSpace` when the request arrives, under its service identity. The volume root comes from role configuration, not the request. The minimal handler assumes the caller is authorized to read this operational measurement; otherwise check the caller before accessing the volume.

```csharp
public sealed class CapacityHandler
{
    private readonly System.IO.DriveInfo volume;

    public CapacityHandler(string volumeRoot) => volume = new System.IO.DriveInfo(volumeRoot);

    public Task<long> Read(CheckExportCapacity request, RequestManagerContext caller)
    {
        caller.RequestCancellationToken.ThrowIfCancellationRequested();
        return Task.FromResult(volume.AvailableFreeSpace);
    }
}
```

## Registration and cleanup

Construct `handler` once with the configured local export volume root. Register it in `OnPluginLoaded` and remove the same instance on disposal. See the [plugin lifecycle reference](plugin-sdk-lifecycle) for host callbacks.

```csharp
engine.RequestManager.AddAsyncRequestHandler<CheckExportCapacity, long>(handler.Read);
```

In the role’s disposal path, remove the same handler from the same engine.

```csharp
engine.RequestManager.RemoveAsyncRequestHandler<CheckExportCapacity, long>(handler.Read);
```

### Use the exchange

In the client page’s asynchronous pre-export check, `client` is the workspace engine and `roleId` is the selected role instance GUID:

```csharp
long availableBytes = await CheckCapacityAsync(client, roleId);
```

## Production considerations

Authorize the caller before disclosing capacity. A drive read can fail, and the reply is a measurement, not a reservation or a guarantee that an export will fit. Do not convert failure into zero bytes. If all clients only need the latest periodic measurement, publish it as runtime state instead.

After a timeout, the caller cannot determine from the timeout alone whether the handler processed the request. If retrying can repeat work, give the operation a stable message ID and have the handler recognize duplicates. Await the task on a UI path; discarding it does not make the message one-way. A synchronous sender can use an asynchronous handler and vice versa.

A role can also send to another role or a connected client. Register on the actual receiver and use the receiving engine's `ClientGuid` to address a client on the same system. This is an application address, not a user GUID or licensed Application ID; the sender must be able to resolve the running entity. A reply goes back to the caller automatically. Starting a new request in the opposite direction requires a handler at that other endpoint.

### What a reply confirms

| Exchange | What to implement |
| --- | --- |
| One-way notification, no acknowledgment | Raise a custom event. The sender does not wait for a recipient to confirm receipt. |
| One-way application message with acknowledgment | Send a typed request. Have the handler return a receipt with the message ID **after** the step it acknowledges, such as accepting the message into a queue. The handler replies with a receipt rather than the result of the operation. |
| Two-way request and response | Return the requested data from the handler. A separate acknowledgment is unnecessary if the result itself confirms completion. After a timeout, the caller cannot tell from the timeout alone whether the handler processed the request. |
| Two independent one-way messages | Send the second message through an independently established route. Include the first message's ID if the receiver must associate them. Neither message implies an acknowledgment of the other. |
| Acceptance now, result later | Have the handler return an operation ID. The caller requests the result by ID later. An event can notify the caller that the result is ready. Acknowledge acceptance and completion separately only if the caller needs both. |

See [Federation](plugin-sdk-messaging-patterns#communicate-across-federation-systems) before addressing remote entities.

## Federation considerations

The host sends the request to the remote owner and receives the reply. Use the federated envelope and a plugin-owned federated entity. A local typed handler is not the remote receiver. See [Federation requirements and limitations](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
