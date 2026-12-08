# Request/response in Security Center

Use request/response when one component needs an answer from another. The caller sends a request to one running role. The role handles the request and returns a value. The SDK delivers that value to the caller; you do not send a second message.

For example, before an export, a Config Tool page asks its plugin role how many bytes are free on the export drive. The role measures free space on its own server when asked. Both components in this example connect to the same Security Center system.

```mermaid
sequenceDiagram
    participant C as Config Tool page
    participant R as Plugin role
    C->>R: CheckExportCapacity
    R-->>C: Available bytes
```

## Minimal exchange

### Shared project: name the request

Reference this type from the client and server projects. The request needs no fields: the role chooses the drive, not the caller. The reply is a C# `long`, so it does not need a class.

```csharp
using System.Runtime.Serialization;

[DataContract]
public sealed class CheckExportCapacity { }
```

### Plugin role: register the method that answers

Add these members to your existing `Plugin` class. If it already overrides the load and disposal methods, add the indicated SDK calls to the existing overrides. The example assumes that D: is the configured export drive and that every caller allowed to invoke this operation may read its free space. If access is restricted, check the requesting user (`caller.SourceUser`) against your access policy **before** reading the drive.

```csharp
using System.IO;
using System.Threading.Tasks;
using Genetec.Sdk.Workflows;

protected override void OnPluginLoaded()
{
    Engine.RequestManager.AddAsyncRequestHandler<CheckExportCapacity, long>(ReadAvailableBytes);
}

private Task<long> ReadAvailableBytes(CheckExportCapacity request, RequestManagerContext caller)
{
    caller.RequestCancellationToken.ThrowIfCancellationRequested();
    var exportDrive = new DriveInfo(@"D:\");
    return Task.FromResult(exportDrive.AvailableFreeSpace);
}

protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        Engine.RequestManager.RemoveAsyncRequestHandler<CheckExportCapacity, long>(ReadAvailableBytes);
    }
}
```

The SDK calls `ReadAvailableBytes` for this request type. The drive read is synchronous; `Task.FromResult` returns its value in the form the registered handler requires. In your role, use the drive from role configuration.

### Config Tool page: send the request and use the reply

Use an existing configuration page for this plugin role. Config Tool supplies the selected role's **instance GUID** through the page's `Entity` setter. Keep that GUID when the selection changes. The plugin type GUID identifies a type, not the running role that should answer.

```csharp
using System;
using System.Threading.Tasks;
using Genetec.Sdk;

private Guid selectedRoleId;

protected override Guid Entity
{
    set { selectedRoleId = value; }
}

public async Task<string> CheckExportSpaceAsync()
{
    try
    {
        long availableBytes = await Workspace.Sdk.RequestManager
            .SendRequestAsync<CheckExportCapacity, long>(
                selectedRoleId, new CheckExportCapacity(), TimeSpan.FromSeconds(10));

        return $"{availableBytes:N0} bytes available";
    }
    catch (SdkException error)
    {
        return $"Capacity check failed: {error.Message}";
    }
}
```

Keep any role type and visibility checks already in your page's setter. In the view's asynchronous button-click handler, display the returned text: `resultText.Text = await page.CheckExportSpaceAsync();`. Here `page` is the configuration page for the view and `resultText` is its result text block. For example, a reply of `1048576` displays **1,048,576 bytes available** with English number formatting. No client reply handler needs to be registered.

For the same registration pattern in a complete project, see [the DAP plugin configuration sample's `OnPluginLoaded` method](https://github.com/Genetec/DAP/blob/main/Samples/Plugin%20SDK/PluginConfigurationSample/Server/SamplePlugin.cs#L25). Its handler updates configuration rather than checking a drive.

## Production considerations

Use this exchange for a fresh answer from a particular role. For an already published value, read the entity's state. For filtered rows, use a custom report. A custom event announces an occurrence without returning an answer to the caller.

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
