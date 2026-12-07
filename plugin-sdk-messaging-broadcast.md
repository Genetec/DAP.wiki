# Broadcast in Security Center

Use broadcast to announce the same information to all eligible listeners without collecting individual replies. In Security Center, the source, filters, and access rights determine which listeners can receive the event. Broadcast does not mean every device on the network receives it.

The publishing role and the listening clients connect to the same Security Center Directory. In this example, the role raises one custom event for all eligible listeners. It stores the message as JSON in `ExtraHiddenPayload`; JSON is the example’s choice of format. If the event is forwarded to a Federation™ host, do not rely on the host receiving that field. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant A as Publisher
    participant B as Listening client B
    participant C as Listening client C
    B->>B: Load source and attach receiver
    C->>C: Load source and attach receiver
    A->>A: Raise one custom event
    par Eligible listener B
        A-->>B: Event with source, ID, and JSON
        B->>B: Filter and deserialize
    and Eligible listener C
        A-->>C: Same event
        C->>C: Filter and deserialize
    end
```

## Minimal exchange

Raise one custom event when every eligible listener may receive the same announcement. A report returns data only to a querying client; state observation is better for a late-opening view. Use addressed requests only when the recipient set must be restricted or each recipient must reply.

**Shared contract.** This example assumes both connections have access to the system configuration entity and the integration has configured custom event ID 1001. Use your configured ID, not an arbitrary number. The payload is a JSON string in `ExtraHiddenPayload`.

**Sender.** Raise the event on the publishing connection:

```csharp
using System;
using System.Text.Json;
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Entities.CustomEvents;
using Genetec.Sdk.Events;

public static void Publish(IEngine engine, string text)
{
    var notice = (CustomEventInstance)engine.ActionManager.BuildEvent(
        EventType.CustomEvent, SystemConfiguration.SystemConfigurationGuid);
    notice.Id = new CustomEventId(1001);
    notice.ExtraHiddenPayload = JsonSerializer.Serialize(text);
    engine.ActionManager.RaiseEvent(notice);
}
```

**Receiver.** Listen on a different connection. Match the definition and the source before reading the payload:

```csharp
private volatile string latestNotice;

public void Receive(object sender, EventReceivedEventArgs args)
{
    if (!(args is CustomEventReceivedEventArgs notice) || notice.CustomEventId != 1001 ||
        notice.SourceGuid != SystemConfiguration.SystemConfigurationGuid)
        return;

    if (string.IsNullOrEmpty(notice.ExtraHiddenPayload))
        return;

    try
    {
        latestNotice = JsonSerializer.Deserialize<string>(notice.ExtraHiddenPayload);
    }
    catch (JsonException error)
    {
        System.Diagnostics.Trace.TraceWarning($"Invalid message from {notice.SourceGuid}: {error.Message}");
    }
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

For system-wide data, both sides can use `SystemConfiguration.SystemConfigurationGuid` in `Genetec.Sdk.Entities`. For an integration-owned source, use the existing custom entity **instance** GUID. A [single-instance type](plugin-sdk-custom-entities#restricting-to-a-single-instance) limits instances; it does not create one. Omit `CustomEntityTypeCapabilities.IsVisible` if the type should not appear in the system UI. The SDK receiver need not select the source in the Monitoring task.

Hidden data is not secret. A recipient ID in JSON does not restrict delivery. Do not include credentials, files, or private data. Handle missing or malformed payloads before updating the UI. A connection does not receive the custom events it raises itself. Listening alone does not retrieve a previous value. For receipt tracking, send a separate receipt with the original message ID and track receipts from the expected recipients instead of counting how many times the event was raised. See [custom event examples](platform-sdk-custom-events#subscribe-to-custom-events).

## Federation considerations

On the host, match the forwarded event using the host’s custom event ID and source entity. Use the event as a notification, then read the synchronized entity state or run a report to get the data. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
