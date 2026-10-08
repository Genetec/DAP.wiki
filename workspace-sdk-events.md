# About event extenders

Event extenders add custom columns to the event list in Security Desk's Monitoring task. When events appear in the monitoring list, the system calls registered event extenders to populate additional field values for each event. These fields appear as new columns alongside the built-in event columns.

Common use cases include:

- Deserializing custom event payloads and displaying their contents as separate columns
- Looking up related entity data and adding it to event rows
- Computing derived values from event properties

## How event extenders work

1. The module registers an `EventExtender` with `IEventService` during `Load`.
2. The extender declares its fields through the `Fields` property. Each field becomes a column in the Monitoring task event list.
3. When an event appears in the Monitoring task, the system calls `Extend()` on each registered extender.
4. The extender reads the `Event` parameter, computes values, and writes them into the `FieldsCollection`.
5. The system displays the field values in the corresponding columns.

## EventExtender

Create an event extender by inheriting from `Genetec.Sdk.Workspace.Extenders.EventExtender`:

```csharp
public class MyEventExtender : EventExtender
{
    public override IList<Field> Fields { get; } =
    [
        new("CustomData", typeof(string)) { Title = "Custom Data", IsDisplayable = true },
        new("Priority", typeof(int)) { Title = "Priority", IsDisplayable = true }
    ];

    public override bool Extend(Event @event, FieldsCollection fields)
    {
        fields["CustomData"] = ComputeValue(@event);
        fields["Priority"] = 1;
        return true;
    }
}
```

### EventExtender members

| Member | Type | Description |
|--------|------|-------------|
| `Fields` | IList\<Field\> (virtual) | Fields to add to the event list. Default returns an empty list. |
| `Workspace` | Workspace | Workspace instance, available after initialization |
| `Initialize(Workspace)` | void | Called by the framework to set the `Workspace` property and call `Initialize()` |
| `Initialize()` | void (virtual) | Override to perform setup after `Workspace` is available |
| `Extend(Event, FieldsCollection)` | bool (abstract) | Populate field values for an event. Return `true` if fields were modified, `false` otherwise. |

## Field

Each `Field` defines a column in the Monitoring task event list. Create fields with a name and value type.

```csharp
public override IList<Field> Fields { get; } =
[
    new("DetectionLabel", typeof(string)) { Title = "Label", IsDisplayable = true },
    new("DetectionTime", typeof(DateTime)) { Title = "Detection Time", IsDisplayable = true },
    new("Thumbnail", typeof(byte[])) { Title = "Thumbnail", IsDisplayable = true, IsImage = true }
];
```

### Field members

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string (read-only) | Field name, set in the constructor. Used as the key in `FieldsCollection`. |
| `Type` | Type (read-only) | Value type of the field, set in the constructor. Use `byte[]` for image data. |
| `Title` | string | Column header text in the event list. Defaults to `Name`. |
| `IsDisplayable` | bool | Whether the field appears as a column. Set to `true` to display the field. |
| `IsImage` | bool | Whether the field contains image data stored as a `byte[]`. |
| `Icon` | ImageSource | Icon representing the field. |

## Use case: Extending custom events with payload data

The most common use case for event extenders is deserializing custom event payloads into separate columns. When a Platform SDK integration raises a `CustomEventInstance` with data in `ExtraHiddenPayload`, an event extender can parse that payload and display its contents as individual fields in the Monitoring task.

In this example, an analytics system raises custom events with a JSON payload containing detection data. The event extender deserializes the payload and populates the monitoring columns.

### Defining the payload

Create a class to represent the custom event data with serialization support:

```csharp
public class CustomEventPayload
{
    public string Text { get; set; }
    public int Numeric { get; set; }
    public bool Boolean { get; set; }
    public decimal Decimal { get; set; }
    public DateTime DateTime { get; set; }

    public string Serialize() => JsonConvert.SerializeObject(this);

    public static bool TryDeserialize(string json, out CustomEventPayload payload)
    {
        try
        {
            payload = JsonConvert.DeserializeObject<CustomEventPayload>(json);
            return true;
        }
        catch
        {
            payload = null;
            return false;
        }
    }
}
```

### EventExtender implementation

The extender declares one field per payload property and populates them when a matching custom event arrives:

```csharp
public class SampleEventExtender : EventExtender
{
    public override IList<Field> Fields { get; } =
    [
        new("Text", typeof(string)) { Title = "Text", IsDisplayable = true },
        new("Numeric", typeof(int)) { Title = "Number", IsDisplayable = true },
        new("Boolean", typeof(bool)) { Title = "Boolean", IsDisplayable = true },
        new("Decimal", typeof(decimal)) { Title = "Decimal", IsDisplayable = true },
        new("DateTime", typeof(DateTime)) { Title = "Date/Time", IsDisplayable = true }
    ];

    public override bool Extend(Event @event, FieldsCollection fields)
    {
        if (@event is CustomEventInstance instance && CustomEventPayload.TryDeserialize(instance.ExtraHiddenPayload, out CustomEventPayload payload))
        {
            fields["Text"] = payload.Text;
            fields["Numeric"] = payload.Numeric;
            fields["Boolean"] = payload.Boolean;
            fields["Decimal"] = payload.Decimal;
            fields["DateTime"] = payload.DateTime;
            return true;
        }
        return false;
    }
}
```

The `Extend` method checks whether the event is a `CustomEventInstance` and attempts to deserialize its `ExtraHiddenPayload`. If the payload matches the expected format, the method populates the field values and returns `true`. For all other events, the method returns `false` to indicate no fields were modified.

### Using extended fields in content builders

Event extenders and content builders work together. When an event extender populates fields, those values become available in the `FieldsCollection` passed to content builders. A content builder can read the extended fields to configure how the tile displays the event.

For an example of this integration, see the custom event video playback use case in [About content builders](workspace-sdk-content-builders).

## Accessing entity data

Access the Platform SDK through `Workspace.Sdk` to query entity data within the `Extend` method. Security Desk can call `Extend` with a null event and populated fields, including for the Maps event panel. Check `@event` before reading its properties; this example returns `false` when no event is supplied.

```csharp
public override bool Extend(Event @event, FieldsCollection fields)
{
    if (@event == null)
    {
        return false;
    }

    var entity = Workspace.Sdk.GetEntity(@event.SourceEntity);
    if (entity != null)
    {
        fields["EntityName"] = entity.Name;
        return true;
    }

    return false;
}
```

## Platform SDK events

The `Event` parameter in `Extend` is the same event type from the Platform SDK, providing access to:

| Member | Type | Description |
|----------|------|-------------|
| `Type` | EventType | Event type enumeration |
| `SourceEntity` | Guid | Source entity GUID |
| `Timestamp` | DateTime | Event timestamp (UTC) |
| `GroupId` | Guid | Event context identifier |
| `RelatedEntities` | IEnumerable\<Guid\> | Related entity GUIDs |

Cast to specific event subclasses to access additional data. For example, `CustomEventInstance` exposes `ExtraHiddenPayload` for custom event data.

## Registering event extenders

> [!NOTE]
> Event extenders require a certificate file to load. See [About Workspace SDK certificates](workspace-sdk-certificates) for certificate requirements.

Register extenders using `IEventService` in Security Desk:

```csharp
public class SampleModule : Module
{
    private MyEventExtender m_extender;

    public override void Load()
    {
        if (Workspace.ApplicationType == ApplicationType.SecurityDesk)
        {
            m_extender = new MyEventExtender();
            m_extender.Initialize(Workspace);
            Workspace.Services.Get<IEventService>().RegisterEventExtender(m_extender);
        }
    }

    public override void Unload()
    {
        if (m_extender != null)
        {
            Workspace.Services.Get<IEventService>().UnregisterEventExtender(m_extender);
        }
    }
}
```

### IEventService

| Method | Description |
|--------|-------------|
| `RegisterEventExtender(EventExtender)` | Register an event extender |
| `UnregisterEventExtender(EventExtender)` | Unregister an event extender |

## See also

- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About workspace services](workspace-sdk-services): Built-in workspace services and how to consume them.
- [About workspace commands](workspace-sdk-commands): Workspace command system and registration.
- [About workspace modules](workspace-sdk-modules): Workspace module class and Load/Unload lifecycle.
