# Fire-and-forget in Security Center

Use fire-and-forget when the sender does not need confirmation from an application handler. A custom event fits this requirement. It does not prove that any receiver processed the message.

The sender and listener connect to the same Security Center system. To forward an announcement from a remote system, use an event source that is visible on the Federation™ host. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant A as Sender
    participant B as Listening connection
    B->>B: Load source and attach handler
    A->>B: Raise custom event with operator-facing text
    B->>B: Filter and read Message
```

## Minimal exchange

Prefer a custom event for an announcement with no application reply. If the goal is just to update what a page displays, publish entity state rather than a separate message. A report provides a completion status. A typed request still has a response even if the caller discards the task.

**Shared contract.** This example assumes both connections have access to the system configuration entity and the integration has configured custom event ID 1001. Use your configured ID, not an arbitrary number. The notice is operator-facing text in `Message`; no response type is needed.

**Sender.** Raise the event on the publishing connection:

```csharp
using System;
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Entities.CustomEvents;
using Genetec.Sdk.Events;

public static void Publish(IEngine engine, string text)
{
    var notice = (CustomEventInstance)engine.ActionManager.BuildEvent(
        EventType.CustomEvent, SystemConfiguration.SystemConfigurationGuid);
    notice.Id = new CustomEventId(1001);
    notice.Message = text;
    engine.ActionManager.RaiseEvent(notice);
}
```

**Receiver.** Listen on a different connection. Match the definition and the source before reading the message:

```csharp
private volatile string latestNotice;

public void Receive(object sender, EventReceivedEventArgs args)
{
    if (!(args is CustomEventReceivedEventArgs notice) || notice.CustomEventId != 1001 ||
        notice.SourceGuid != SystemConfiguration.SystemConfigurationGuid)
        return;

    latestNotice = notice.Message;
}
```

## Registration and cleanup

Call `Start` on each receiving connection and check the result before publishing on a separate connection. Call `Stop` on close. Do not clear a shared engine’s event filter.

```csharp
public bool Start(IEngine listener)
{
    if (listener.GetEntity(SystemConfiguration.SystemConfigurationGuid) == null)
        return false;

    listener.AddToEventFilter(EventType.CustomEvent);
    listener.EventReceived += Receive;
    return true;
}

public void Stop(IEngine listener)
{
    listener.EventReceived -= Receive;
}
```

### Use the exchange

In the publishing role’s connection-loss callback, `sender` is its engine. The same call works from a logged-on client. Publish once, regardless of the number of listeners:

```csharp
Publish(sender, "External connection lost");
```

## Production considerations

Fire-and-forget describes the absence of an application reply; broadcast describes the recipient set. This example has both characteristics. Use [push with an empty response](plugin-sdk-messaging-push) when one addressed client must confirm acceptance. Dropping the task from `SendRequestAsync` loses the chance to observe failure; it does not turn that exchange into one-way delivery. Do not include credentials or private content in the event.

## Federation considerations

An eligible remote custom event can convey operator-facing text to the host without an application reply. For a remote event, use a source entity that is federated to the host. The local example uses `SystemConfiguration.SystemConfigurationGuid`. On the host, that GUID identifies the host’s own system configuration, not the remote site’s. Host-to-remote federated actions still use request/response even if the caller ignores the task. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
