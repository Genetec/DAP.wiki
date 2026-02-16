# Extending events

Event extenders add custom fields to Security Center events as they are displayed in the UI. This allows workspace modules to enrich event data with additional information.

## EventExtender base class

Create an event extender by inheriting from `Genetec.Sdk.Workspace.Extenders.EventExtender`:

```csharp
public class MyEventExtender : EventExtender
{
    public override IList<Field> Fields => _fields;

    public override bool Extend(Event @event, FieldsCollection fields)
    {
        fields["MyField"] = ComputeValue(@event);
        return true;
    }
}
```

### EventExtender API

| Member | Type | Description |
|--------|------|-------------|
| `Fields` | IList\<Field\> (virtual) | Fields to add to events |
| `Workspace` | Workspace | Workspace instance |
| `Initialize(Workspace)` | void | Initialize with workspace |
| `Initialize()` | void (virtual) | Called after Workspace is set |

### Abstract methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `Extend(Event, FieldsCollection)` | bool | Add values to event fields. Return true if fields were modified, false otherwise. |

## Defining fields

Define the fields your extender adds by overriding the `Fields` property:

```csharp
private readonly List<Field> _fields = new List<Field>
{
    new Field("CustomData", typeof(string)),
    new Field("Priority", typeof(int))
};

public override IList<Field> Fields => _fields;
```

Each `Field` specifies a name and data type.

## Extending events

The `Extend` method is called for each event. Use the `FieldsCollection` to set field values:

```csharp
public override bool Extend(Event @event, FieldsCollection fields)
{
    // Add custom data based on event properties
    if (@event.Type == EventType.AccessGranted)
    {
        fields["CustomData"] = "Access event processed";
        fields["Priority"] = 1;
        return true;
    }
    else
    {
        fields["CustomData"] = "Other event";
        fields["Priority"] = 0;
        return true;
    }
}
```

Access the Platform SDK Engine through `Workspace.Sdk` to query additional entity data:

```csharp
public override bool Extend(Event @event, FieldsCollection fields)
{
    var entity = Workspace.Sdk.GetEntity(@event.SourceEntity);
    if (entity != null)
    {
        fields["EntityName"] = entity.Name;
        return true;
    }
    return false;
}
```

## Registering event extenders

Register extenders using `IEventService`:

```csharp
public override void Load()
{
    var eventService = Workspace.Services.Get<IEventService>();

    _extender = new MyEventExtender();
    _extender.Initialize(Workspace);
    eventService.RegisterEventExtender(_extender);
}
```

Unregister in `Unload`:

```csharp
public override void Unload()
{
    var eventService = Workspace.Services.Get<IEventService>();
    eventService.UnregisterEventExtender(_extender);
}
```

## Platform SDK events

Event extenders work with Platform SDK events received through `Engine.EventReceived`. See [Platform SDK Events](platform-sdk-events) for details on the Platform SDK event system.

The `Event` parameter in `Extend` is the same event type from the Platform SDK, providing access to:

| Property | Description |
|----------|-------------|
| `Type` | Event type enumeration |
| `SourceEntity` | Source entity GUID |
| `Timestamp` | Event timestamp (UTC) |
| `GroupId` | Event context identifier |
| `RelatedEntities` | Related entity GUIDs |

## Field visibility

Extended fields appear in the Monitoring task in Security Desk.

The field title becomes the column header. By default, the title equals the field name, but you can set a different title:

```csharp
new Field("InternalName", typeof(string))
{
    Title = "Display Name"
}
```

> For a complete example, see EventExtenderSample in the SDK samples.
