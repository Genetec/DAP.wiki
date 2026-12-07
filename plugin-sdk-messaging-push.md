# Push in Security Center

Push means that the producer initiates delivery. It does **not** imply an acknowledgment. Use a custom event for an unsolicited announcement to eligible listeners, entity state for a latest-value display, or an addressed request when a particular connection must reply.

The publishing role and receiving client connect to the same Security Center system. A remote role can raise an event that is forwarded to eligible listeners on a Federation™ host. It cannot use the addressed request shown here to send a notice to an arbitrary client on that host. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant R as Publishing role
    participant E as Security Center
    participant C as Listening page
    R->>E: Raise status-change event
    E-->>C: EventReceived
    Note over R,C: No application reply
```

## Choose the mechanism

For a small announcement, use the source entity GUID and configured custom event ID agreed by sender and listeners. The message below is operator-facing text, not a secret or a command.

```csharp
using System;
using Genetec.Sdk.Events;
using Genetec.Sdk.Entities.CustomEvents;

public static void AnnounceChange(Genetec.Sdk.IEngine engine, Guid source, int eventId, string status)
{
    var change = (CustomEventInstance)engine.ActionManager.BuildEvent(Genetec.Sdk.EventType.CustomEvent, source);
    change.Id = new CustomEventId(eventId);
    change.Message = status;
    engine.ActionManager.RaiseEvent(change);
}
```

On a different logged-on connection, load the source, allow custom events in the filter, and subscribe to `EventReceived` before publication. The [fire-and-forget receiver](plugin-sdk-messaging-fire-and-forget#minimal-exchange) reads `Message` and detaches on close. To use it unchanged, pass `SystemConfiguration.SystemConfigurationGuid` and the configured custom event ID to `AnnounceChange`. The example uses event ID 1001. For a different source or event ID, change the receiver’s filter to match.

A custom event does not confirm that a particular page received it. If a late-opening page needs the latest value instead, have the role write `State` and [observe that entity](plugin-sdk-messaging-synchronization-replication); do not send repeated notifications just to reconstruct state. A report is a caller-initiated read, not an unsolicited update.

## Addressed push with a reply

Use the request manager when the publisher needs one addressed client to confirm processing. Use a custom event if every eligible listener may see the update and the publisher does not need replies.

The request manager supports requests in either direction. Your role initiates the send; your client controls when it returns the acknowledgment.

**Shared contract.** The integration defines the notice and its empty reply. The SDK does not require a business result.

```csharp
using System;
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

**Sender.** Address the receiving application by its connected client GUID.

```csharp
public static async Task PushAsync(IEngine engine, Guid client, string text)
{
    var notice = new Notice { Text = text };
    await engine.RequestManager.SendRequestAsync<Notice, EmptyResponse>(client, notice);
}
```

**Receiver.** The client returns an empty object, not C# `void`. The handler stores the latest notice on the receiving module before returning.

```csharp
private volatile string latestNotice;

public Task<EmptyResponse> Receive(Notice message, RequestManagerContext caller)
{
    latestNotice = message.Text;
    return Task.FromResult(new EmptyResponse());
}
```

### Registration and cleanup

In the receiving client module, `engine` is `Workspace.Sdk`. Register before providing the publisher with this client’s application GUID.

```csharp
engine.RequestManager.AddAsyncRequestHandler<Notice, EmptyResponse>(Receive);
```

When the receiving module unloads, remove the handler.

```csharp
engine.RequestManager.RemoveAsyncRequestHandler<Notice, EmptyResponse>(Receive);
```

### Use the exchange

In the publisher’s connection-loss callback, `publisher` is the role engine and `subscriber` is the application GUID recorded from the authorized subscription:

```csharp
await PushAsync(publisher, subscriber, "External connection lost");
```

## Production considerations

Get the client address from an authorized subscription, not an untrusted address in a payload. Authorize the publisher before acting on a notice. If a UI handler only queues work, the reply confirms acceptance, not display. The sender can still observe a failure. For no application reply at all, use [fire-and-forget](plugin-sdk-messaging-fire-and-forget).

## Federation considerations

Remote to host by forwarded event or state change. Use a notification or observe synchronized state. An empty typed reply from a particular host client is not supplied by either route. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
