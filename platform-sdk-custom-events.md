# Custom events

Applications can raise custom events on entities, monitor them in real time, and use them to trigger actions.

## About custom events

Custom events are user-defined events that supplement the built-in Security Center events. They allow you to:

- Define events specific to your integration or workflow.
- Raise events on any entity in the system.
- Display events in the *Monitoring* task.
- Trigger event-to-action rules. See [Event-to-actions](platform-sdk-event-to-actions).

## Access the custom event service

Access `ICustomEventService` through the system configuration entity on a logged-on engine. The examples use `Genetec.Sdk`, `Genetec.Sdk.Entities`, `Genetec.Sdk.Entities.CustomEvents`, and `Genetec.Sdk.Events`, plus `System` and `System.Collections.Generic`.

```csharp
var systemConfig = (SystemConfiguration)engine.GetEntity(SystemConfiguration.SystemConfigurationGuid);
if (systemConfig == null)
    return;
ICustomEventService customEventService = systemConfig.CustomEventService;
```

## Custom event ownership

Custom events have an owner that determines who can delete them:

| Owner | Created by | Can be deleted by |
|-------|------------|-------------------|
| None; local event | SDK applications | Anyone with the `GeneralSettingsEvents` privilege |
| Plugin | Plugin roles | Anyone with the `GeneralSettingsEvents` privilege |
| Federated system | External Security Center | Cannot be deleted locally |

When a plugin creates a custom event, the event is automatically associated with that plugin's subtype GUID. This ensures the custom event remains available as long as the plugin is registered. Because it is a local custom event, any caller with the `GeneralSettingsEvents` privilege can remove it.

SDK applications create local custom events with no owner. These events can be deleted by any user with sufficient privileges.

Custom events from federated Security Center systems appear in your system but cannot be modified or deleted locally.

### Inspect ownership

For a configured event, read `Owner` to get its owner's GUID. If the definition is missing, `GetCustomEvent` throws an `SdkException` rather than returning null:

```csharp
CustomEvent evt = customEventService.GetCustomEvent(1001);
Guid owner = evt.Owner;
```

For local events created by SDK applications, `Owner` returns `Guid.Empty`. For plugin-owned events, `Owner` returns the plugin's subtype GUID. For federated events, `Owner` returns the GUID of the Security Center Federation role.

Use the `LocalCustomEvent` property to check whether a custom event can be deleted:

```csharp
if (evt.LocalCustomEvent)
{
    customEventService.Remove(evt);
}
```

This property returns `true` for local and plugin-owned events, and `false` for federated events. You can remove events only when this property returns `true`.

## Create custom events

Use `ICustomEventBuilder` to define a new custom event:

```csharp
ICustomEventBuilder builder = customEventService.CreateCustomEventBuilder();

CustomEvent customEvent = builder
    .SetName("Equipment Malfunction")
    .SetEntityType(EntityType.CustomEntity)
    .Build();
```

The `SetName()` and `SetEntityType()` methods are required. The entity type specifies which entities can raise this event.

### Specify a custom event identifier (ID)

By default, the system assigns the next available ID when the event is added. To specify a particular ID:

```csharp
CustomEvent customEvent = builder
    .SetName("Equipment Malfunction")
    .SetEntityType(EntityType.CustomEntity)
    .SetId(1001)
    .Build();
```

## Add custom events to the system

After building a custom event, add it to the system:

```csharp
CustomEventUpdateResult result = customEventService.Add(customEvent);

if (result.Success)
{
    int assignedId = result.Id;
}
```

The `CustomEvent.Id` property is also updated with the assigned ID after a successful add.

Adding, updating, and removing custom events require the caller to hold the `GeneralSettingsEvents` privilege. If the current user lacks the privilege, these methods throw an `SdkException` with `SdkError.UnsufficientPrivilege`. Building an event with `ICustomEventBuilder` does not require the privilege.

`ICustomEventBuilder.Build` and `ICustomEventService.Add` throw an `ArgumentException` if a custom event with the same name already exists in the system. Choose a distinct name or update the existing event instead.

### Ownership when adding

When called from a plugin, the custom event is automatically owned by that plugin. When called from an SDK application, the custom event is local and has no owner.

Plugins can create local custom events instead of plugin-owned events by passing `Guid.Empty`:

```csharp
CustomEventUpdateResult result = customEventService.Add(Guid.Empty, customEvent);
```

### Add multiple custom events

Use `AddAsync` to add multiple custom events in one asynchronous operation:

```csharp
CustomEvent event1 = builder.SetName("Event One").SetEntityType(EntityType.Camera).Build();
CustomEvent event2 = builder.SetName("Event Two").SetEntityType(EntityType.Door).Build();

CustomEventUpdateResult[] results = await customEventService.AddAsync(event1, event2);
```

## Localize custom event names

`CustomEvent.Id` is the value used to reference the custom event definition in SDK operations. `Name` is stored display text, and Security Center does not resolve it through a per-client resource key. Native Security Center pages display the same stored name after the client language changes.

Create one custom event for the event meaning, not one event per language. Use its ID in integration logic. A custom Workspace view can map that ID to an integration resource key and resolve the label with `Workspace.Culture`. For this pattern, see [Workspace SDK localization](workspace-sdk-localization#distinguish-display-labels-from-identifiers).

## Retrieve custom events

After creating custom events, you can inspect the full collection or retrieve individual definitions by identifier.

### Get all custom events

```csharp
IReadOnlyList<CustomEvent> allEvents = customEventService.CustomEvents;

foreach (CustomEvent evt in allEvents)
{
    Console.WriteLine($"ID: {evt.Id}, Name: {evt.Name}, EntityType: {evt.SourceEntityType}");
}
```

### Get a specific custom event

Retrieve by ID:

```csharp
CustomEvent evt = customEventService.GetCustomEvent(1001);
```

For plugin-owned custom events, retrieve by ID and owner:

```csharp
CustomEvent evt = customEventService.GetCustomEvent(1001, ownerRoleGuid);
```

Retrieve by name:

```csharp
CustomEvent evt = customEventService.GetCustomEvent("Equipment Malfunction");
```

### Check whether a custom event exists

```csharp
bool exists = customEventService.Contains(1001);
```

## Update custom events

Update a custom event's name using `CustomEventUpdateInfo`:

```csharp
var updateInfo = new CustomEventUpdateInfo
{
    Id = 1001,
    Name = "Equipment Failure"
};

CustomEventUpdateResult result = customEventService.Update(updateInfo);
```

To get the updated `CustomEvent` object:

```csharp
CustomEventUpdateResult result = customEventService.Update(updateInfo, out CustomEvent updatedEvent);
```

## Remove custom events

Remove by ID:

```csharp
CustomEventUpdateResult result = customEventService.Remove(1001);
```

Remove by name:

```csharp
CustomEventUpdateResult result = customEventService.Remove("Equipment Malfunction");
```

Remove by object:

```csharp
CustomEventUpdateResult result = customEventService.Remove(customEvent);
```

You can remove any local custom event, whether it has no owner or is plugin-owned, if you have the `GeneralSettingsEvents` privilege. Custom events from a federated system are not local and cannot be removed.

## Raise custom events

To raise a custom event on an entity:

1. Build the event using `ActionManager.BuildEvent`.
2. Cast to `CustomEventInstance` and set the event ID and message.
3. Call `RaiseEvent`.

```csharp
var eventInstance = (CustomEventInstance)engine.ActionManager.BuildEvent(
    EventType.CustomEvent,
    sourceEntityGuid);

eventInstance.Id = new CustomEventId(1001);
eventInstance.Message = "External connection lost";

engine.ActionManager.RaiseEvent(eventInstance);
```

Custom event IDs must be 1 or greater. Passing 0 or a negative value to `CustomEventId` throws an `ArgumentException`.

### Report access control custom events

An Access Manager role records custom events raised on supported access control entities that it manages. By default, the role excludes events raised on source entities owned by a plugin. This restriction concerns the source entity, not the owner of the custom event definition.

To retrieve a recorded event, use the activity report query that matches the source entity type:

| Source entity | Native report query | Key result columns |
|---------------|---------------------|--------------------|
| Access-control area | `AreaActivityQuery` | `SourceGuid`, `AccessPointGroupGuid`, `CustomEventMessage` |
| Cardholder | `CardholderActivityQuery` | `SourceGuid`, `CardholderGuid`, `CustomEventMessage` |
| Credential | `CredentialActivityQuery` | `SourceGuid`, `CredentialGuid`, `CustomEventMessage` |
| Door | `DoorActivityQuery` | `SourceGuid`, `AccessPointGroupGuid`, `CustomEventMessage` |

To query only specific custom events, create a new activity report query. Before executing it, clear its `Events` and `CustomEvents` collections, and then add the required IDs to `CustomEvents`. Create a new query when changing the event filters after execution. Door activity queries include event filters by default.

Use the positive custom event ID when you filter a report query by custom event. The returned row exposes the same custom event ID as a negative `EventType` value. For example, a custom event with ID `1001` appears as `-1001` in the activity report results.

`AccessControlRawEventQuery` can also show that the Access Manager recorded the event in its raw stream, but it is an incremental stream query and does not expose `CustomEventMessage`. Use the native activity report when your application needs the custom event message or the entity-specific report columns.

For area events, use an access control area that participates in the access control topology. Use the activity report queries listed above to retrieve recorded custom events.

A camera associated with a door-side access point or an area remains the source of any custom event raised on that camera. These associations do not cause the Access Manager role to record camera-sourced custom events. To create a door activity record, raise the custom event on the door.

### Add related entities

Associate additional entities with the event:

```csharp
eventInstance.AddRelatedEntity(relatedCameraGuid);
eventInstance.AddRelatedEntities(new[] { entity1Guid, entity2Guid });
```

### Include hidden payload

On the same system, set `ExtraHiddenPayload` **before** calling `RaiseEvent` for data that SDK listeners need but operators do not need to see.

**Federation™ feature:** For a remote event forwarded to a host, match the host-visible source and translated event ID. The Security Center 5.14 forwarding path described in the Federation guide preserves `Message` but not `ExtraHiddenPayload`. Do not use hidden JSON for required cross-system data. See [forwarded custom events](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

```csharp
eventInstance.ExtraHiddenPayload = "{\"connected\": false}";
```

## Subscribe to custom events

An SDK connection does not receive the custom events it raises through `ActionManager.RaiseEvent`. To receive a custom event that your application raises, use a separate `Engine` connection logged on to the same Directory.

The receiving connection's event filter must allow `EventType.CustomEvent`. Subscribe to `Engine.EventReceived` on that connection before raising the event, and check for `CustomEventReceivedEventArgs`:

```csharp
public void Start(IEngine engine)
{
    engine.AddToEventFilter(EventType.CustomEvent);
    engine.EventReceived += OnEventReceived;
}

public void Stop(IEngine engine)
{
    engine.EventReceived -= OnEventReceived;
}

private void OnEventReceived(object sender, EventReceivedEventArgs e)
{
    if (e is CustomEventReceivedEventArgs customEventArgs)
    {
        int eventId = customEventArgs.CustomEventId;
        string message = customEventArgs.Message;
        string hiddenPayload = customEventArgs.ExtraHiddenPayload;
        Guid sourceEntity = customEventArgs.SourceGuid;

        // Match the source and event ID before using the message or decoding the payload.
    }
}
```

> [!NOTE]
> To receive events for an entity, that entity must be loaded in the `Engine` entity cache. Use `engine.GetEntity` to load the entity before expecting to receive its events. Call `Start` once on that connection and `Stop` on the same connection when the listener closes. Do not clear a shared engine’s event filter.

## Monitor custom event definition changes

Subscribe to changes in the custom event definitions. The handler in this example refreshes the custom event collection after a change:

```csharp
public void StartWatching(SystemConfiguration config)
{
    config.CustomEventsChanged += OnCustomEventsChanged;
}

public void StopWatching(SystemConfiguration config)
{
    config.CustomEventsChanged -= OnCustomEventsChanged;
}

private void OnCustomEventsChanged(object sender, EventArgs e)
{
    if (sender is SystemConfiguration config)
    {
        IReadOnlyList<CustomEvent> events = config.CustomEventService.CustomEvents;
        // Refresh the displayed definitions from this collection.
    }
}
```

## Custom events with custom entity types

When defining a custom entity type, specify which custom events it supports:

```csharp
var descriptor = new CustomEntityTypeDescriptor(
    id: customTypeGuid,
    name: "Evidence Locker",
    capabilities: CustomEntityTypeCapabilities.IsVisible,
    version: new Version(1, 0, 0));

descriptor.SupportedCustomEvents = new[] { 1001, 1002, 1003 };
```

## See also

- [Working with Security Center events](platform-sdk-events): Receiving operational events from Security Center.
- [About the ReportManager](platform-sdk-report-manager): Creating and executing report queries.
- [Access control raw events](platform-sdk-access-control-raw-events): Reading the raw Access Manager event stream.
- [Receiving actions](platform-sdk-actions): Receiving actions directed at entities.
