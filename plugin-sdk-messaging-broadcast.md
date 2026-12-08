# Broadcast in Security Center

Use broadcast when several clients should receive the same announcement. The sender raises **one** custom event. It does not address the clients individually or collect replies. Security Center delivers the event to eligible listeners, not to every device on the network.

For example, a plugin role detects that its connection to an external system has dropped. Two open Config Tool pages are listening. Both can receive the same text: **External connection lost**.

```mermaid
sequenceDiagram
    participant R as Plugin role
    participant S as Security Center
    participant A as Config Tool client A
    participant B as Config Tool client B
    A->>S: Listen for custom events
    B->>S: Listen for custom events
    R->>S: Raise one connection-loss event
    S-->>A: Event with notice text
    S-->>B: Same event
```

## Minimal exchange

### Shared setup: agree on the source and event ID

Use a plugin role and a separate logged-on client on the same Directory. Both must have access to the event source. For this system-wide announcement, the source is the system configuration entity; the SDK supplies its GUID.

[Create the custom event definition](platform-sdk-custom-events#create-custom-events) with `SetEntityType(EntityType.SystemConfiguration)`, then [add it to the system](platform-sdk-custom-events#add-custom-events-to-the-system). The definition's entity type must match the type of the source on which the role raises the event. Replace `1001` on **both** sides with the numeric ID of the added definition. You do not need a C# message class.

### Plugin role: raise the event once

In the existing `Plugin` class, call this method when the integration detects the change from connected to disconnected. It is your device connection code, not an SDK plugin lifecycle callback, that detects the loss.

```csharp
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Entities.CustomEvents;
using Genetec.Sdk.Events;

private void AnnounceConnectionLoss()
{
    var notice = (CustomEventInstance)Engine.ActionManager.BuildEvent(
        EventType.CustomEvent, SystemConfiguration.SystemConfigurationGuid);
    notice.Id = new CustomEventId(1001);
    notice.Message = "External connection lost";
    Engine.ActionManager.RaiseEvent(notice);
}
```

The [DAP custom event sample on GitHub](https://github.com/Genetec/DAP/blob/main/Samples/Platform%20SDK/CustomEventSample/CustomEventSample.cs#L83) uses the same build, set, and raise sequence with a camera as the source.

### Config Tool page: listen while the tab is open

Add these members to an existing registered `ConfigPage`. Keep its public parameterless constructor and view initialization. The handler writes the notice to the client trace so you can see receipt without adding UI-thread code.

```csharp
using System.Diagnostics;
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Events;

private bool listening;

protected override void Activate()
{
    if (listening)
        return;

    if (Workspace.Sdk.GetEntity(SystemConfiguration.SystemConfigurationGuid) == null)
    {
        Trace.TraceWarning("Cannot listen: the event source is unavailable.");
        return;
    }

    Workspace.Sdk.AddToEventFilter(EventType.CustomEvent);
    Workspace.Sdk.EventReceived += OnEventReceived;
    listening = true;
}

private void OnEventReceived(object sender, EventReceivedEventArgs args)
{
    if (args is CustomEventReceivedEventArgs notice &&
        notice.SourceGuid == SystemConfiguration.SystemConfigurationGuid &&
        notice.CustomEventId == 1001)
    {
        Trace.WriteLine(notice.Message);
    }
}

protected override void Deactivate()
{
    if (!listening)
        return;

    Workspace.Sdk.EventReceived -= OnEventReceived;
    listening = false;
}
```

Activate the page on two eligible client connections **before** the role raises the event. With a trace listener enabled, each client should record **External connection lost**. The role raises the event only once and receives no application reply. Closing one tab detaches that page's handler without clearing the shared Workspace engine's event filter.

## Production considerations

- **Choice of mechanism:** Use addressed requests for a private recipient list or individual replies. A report returns data to a querying client. For a page that opens later and needs the current value, read published entity state instead. A connection does not receive the custom events it raises itself.
- **Source:** For an integration-owned source, use the **instance GUID** of an existing custom entity on both sides. A [single-instance type](plugin-sdk-custom-entities#restricting-to-a-single-instance) limits the number of instances; it does not create one. Omit `CustomEntityTypeCapabilities.IsVisible` if the type should not appear in the system UI. SDK listeners do not need to select the source in the Monitoring task.
- **Data and access:** Put operator-facing text in `Message`. If listeners need structured data, agree on its format and validate `ExtraHiddenPayload` before using it. Hidden does not mean secret. A recipient ID inside the payload does not restrict delivery. Do not broadcast credentials, private content, or files.
- **Receipts:** Counting sends does not count recipients. If receipt tracking is required, define the expected recipients and have each send a separate receipt with the original message ID.

## Federation considerations

A Federation™ host can receive eligible events forwarded from a remote system. Use a federated source visible on the host, then match the **host's** source GUID and custom event ID. The local system configuration GUID in this example identifies the host's own configuration there. Do not rely on `ExtraHiddenPayload` being forwarded. Use the event as a notification and read synchronized entity state or run a report for the data. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
