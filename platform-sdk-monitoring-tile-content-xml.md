# Monitoring tile content XML reference

Use `ActionManager.GetTile` to read a tile in the *Monitoring* task and `ActionManager.DisplayInTile` to display its XML content on a Security Desk monitor. The XML describes a content group and its displayable items. It preserves only the attributes and child elements defined for those items.

The receiving Security Desk must have the modules required to display the content, and its operator must have access to the referenced entities.

For monitor discovery, method overloads, tile numbering, and task selection, see [Interacting with Security Desk](platform-sdk-security-desk). `DisplayEntityInSecurityDesk` accepts entity GUIDs instead of XML. `ClearTile` clears an addressed tile without requiring an XML document.

## Document structure

Use a content group as the root. The usual container is `TileContentGroup`, with a `Contents` element containing the items for one tile. A camera, map, web page, or tile-plugin element must be inside a group when sent to `DisplayInTile`. Nested groups are discarded: put individual content items directly inside the root group's `Contents`.

This example places two items in one tile and selects the second item. Replace the camera GUID and URL with values available to the target Security Desk.

```xml
<TileContentGroup Current="1">
  <Contents>
    <VideoContent Camera="11111111-1111-4111-8111-111111111111" VideoMode="Live" />
    <WebContent Url="https://example.com/" />
  </Contents>
</TileContentGroup>
```

| Item | Type | Required | Meaning |
|------|------|----------|---------|
| `Contents` | Child element | For nonempty content | Contains the individual items for the group. Omission produces an empty collection. Use `<Contents />` to express an empty group explicitly. |
| `Current` | Zero-based integer attribute | No | Index of the selected item within `Contents`. Defaults to `0`. An out-of-range value selects the first available item. |

The `Current` index is separate from the 1-based `tileId` passed to `ActionManager`. Multiple contents occupy one tile; they do not populate consecutive tiles.

Preserve element and attribute casing. Use elements without a namespace; adding a default namespace also changes the document. Write GUIDs in hyphenated form, booleans as `true` or `false`, and integers as decimal digits without grouping separators. Escape XML-sensitive characters in strings, such as writing `&amp;` for an ampersand in a URL.

Unrecognized attributes and child elements can be discarded. Well-formed XML alone does not establish that an attribute or element is supported.

> [!IMPORTANT]
> Malformed XML, an unrecognized root, or a leaf element sent without a group root can clear the addressed tile. `DisplayInTile` does not return a result confirming XML acceptance or successful display. Use `ClearTile` for an intentional clear.

## VideoContent

Place `VideoContent` inside a group's `Contents` to display camera video.

| Attribute | Type | Required | Omission behavior and meaning |
|-----------|------|----------|------------------------------|
| `Camera` | GUID string | Yes, for camera video | Identifies the camera. A missing or invalid GUID does not identify a usable camera. |
| `VideoMode` | Enumeration name | No | Defaults to `Live`. Use `Playback` for recorded video. |
| `CurrentTime` | Signed 64-bit integer | For `Playback` | Playback timestamp as .NET ticks in UTC. Defaults to `0`, which is not a usable playback timestamp. Ignored for live video. |
| `IsPaused` | Boolean | No | Defaults to `false`. Use `true` to request paused playback. |

One tick is 100 nanoseconds since `0001-01-01T00:00:00`. `CurrentTime` is not a Unix timestamp. Supply a real recording time; timestamps within 5 minutes of either `DateTime` limit are invalid for this content format.

Live video uses only the camera and mode:

```xml
<TileContentGroup>
  <Contents>
    <VideoContent Camera="11111111-1111-4111-8111-111111111111" VideoMode="Live" />
  </Contents>
</TileContentGroup>
```

Generate playback XML with an XML API so that values are formatted and escaped correctly. This method requires an Engine that is logged on, the monitor's logical ID, a valid tile position, a camera GUID, and a time for which recordings exist.

```csharp
using System;
using System.Xml.Linq;
using Genetec.Sdk;

public static class PlaybackTileExample
{
    public static void Display(Engine engine, int monitorLogicalId, int tileId, Guid cameraId, DateTimeOffset recordingTime, bool paused)
    {
        var content = new XElement("TileContentGroup",
            new XElement("Contents",
                new XElement("VideoContent",
                    new XAttribute("Camera", cameraId),
                    new XAttribute("VideoMode", "Playback"),
                    new XAttribute("CurrentTime", recordingTime.UtcDateTime.Ticks),
                    new XAttribute("IsPaused", paused))));

        engine.ActionManager.DisplayInTile(monitorLogicalId, tileId, content.ToString(SaveOptions.DisableFormatting));
    }
}
```

Fetching live video does not preserve a playback timestamp or pause state. Fetching playback includes its current video timestamp and pause state. Audio, looping selection, stream selection, digital zoom, and pan-tilt-zoom commands are not attributes of this XML element. Adding attributes with those names does not configure those features.

## Maps, web pages, and tile plugins

These elements are individual content items. Enclose each in `TileContentGroup/Contents`, or add it to an existing group's `Contents`.

| Element | Attributes | Meaning |
|---------|------------|---------|
| `Map` | `Map`: GUID; `Center`: string; `ZoomLevel`: double; `ViewArea`: string | Identifies a map and optionally its displayed position. The position attributes are described below. |
| `WebContent` | `Url`: string; `Map`: GUID | Opens the URL. If `Map` identifies a tile plugin with a configured URL, that URL replaces `Url`. Omit `Map` for an independent URL. |
| `TilePlugin` | `TilePlugin`: GUID | Identifies a tile plugin entity. |

Provide the entity GUID for a map or tile plugin, or a URL for a web page. Omitted GUID attributes have the empty-GUID value; an omitted URL has no value. These omission values do not identify usable content.

For `Map`, `Center` contains `latitude,longitude`, and `ViewArea` contains `north,west,south,east`. `ZoomLevel` is a numeric zoom value and defaults to `0`. Omitted position strings have no value, and malformed coordinate strings are ignored. Preserve position strings returned by the target Security Desk: coordinate interpretation depends on its regional number settings. Layer selection, map rotation, and minimap settings are not included.

For example, replace the map GUID with an accessible map entity:

```xml
<TileContentGroup>
  <Contents>
    <Map Map="22222222-2222-4222-8222-222222222222" />
  </Contents>
</TileContentGroup>
```

The `Map` XML element corresponds to `MapContent` in the Workspace SDK. `TilePlugin` corresponds to `TilePluginContent`. XML element names do not always match SDK class names.

## EntityContent and EntityContentGroup

`EntityContent` is an individual item with an `Entity` GUID attribute. `EntityContentGroup` associates a group with an entity and adds `Entity` to the group attributes. Use an accessible entity GUID; omission produces the empty GUID.

`EntityContentGroup` can be the document root. Its `Contents` element contains the displayable items, and its optional `Current` attribute selects an item. Supplying an `Entity` GUID does not replace the need to supply the group's contents.

```xml
<EntityContentGroup Entity="11111111-1111-4111-8111-111111111111">
  <Contents>
    <VideoContent Camera="11111111-1111-4111-8111-111111111111" VideoMode="Live" />
  </Contents>
</EntityContentGroup>
```

To let Security Desk choose content for an entity, use `DisplayEntityInSecurityDesk`. In a Workspace extension, use `IContentBuilderService.Build` to build a group before serializing it.

## EventContent and CustomEventContent

Event content is a group, so `EventContent` or `CustomEventContent` must be the root. Both use `Contents` and `Current` and preserve selected event metadata. Their `Contents` contains individual items, not nested event groups.

| Attribute | Type | Omission value | Meaning |
|-----------|------|----------------|---------|
| `Source` | GUID | Empty GUID | Source entity of the event |
| `Type` | XML enumeration token | `EVENT_NONE` | Event type. Preserve the exact token returned by `GetTile`. |
| `SubType` | Signed 32-bit integer | `0` | Event subtype |
| `Time` | Signed 64-bit integer | `0` | Event timestamp in .NET ticks |
| `CustomEventId` | Signed 32-bit integer | `0` | Positive custom event ID; applies only to `CustomEventContent` |

The omission values describe missing attributes, not sufficient values for a useful event tile. Preserve a fetched event group's attributes and contents when redisplaying it. The XML `Type` value is not the name returned by `Genetec.Sdk.EventType.ToString()`; do not substitute SDK enum names for the returned token.

`Time` carries ticks without a time-zone offset or `DateTime.Kind`. Preserve the value from the fetched XML. The event XML does not contain the complete event record, custom data, or every field available to a content builder. Redisplaying it does not raise a new Security Center event.

## Alarm content

`AlarmContent` is a Workspace SDK content-group type, but `<AlarmContent>` is not a root for this tile XML format. Fetching an alarm tile returns a `TileContentGroup` containing its serializable display items and selected item index.

Redisplaying the returned group displays those items. It does not recreate the alarm instance, its priority or trigger metadata, acknowledgement state, or alarm-management controls. Use the alarm APIs for alarm operations rather than adding alarm attributes to a `TileContentGroup`.

## Additional video content

These video items are children of a group. Each has the four `VideoContent` attributes in addition to the attributes listed here.

| Element | Additional attributes | Meaning |
|---------|-----------------------|---------|
| `VideoFileContent` | `FilePath`: string | Video file path on the receiving Security Desk computer. Playback mode is enforced, so supply a valid `CurrentTime` even if `VideoMode` is omitted. |
| `SupportCamerasVideoContent` | `SupportCamerasEntity`: GUID | Entity whose associated cameras provide the video context |
| `AccessPointGroupVideoContent` | `AccessPointGroup`: GUID; `Floor`: GUID | Access-point group and access point associated with the video. Despite its name, `Floor` contains an access-point GUID. |

Omitted added GUIDs have the empty-GUID value, and an omitted file path has no value. Preserve the additional attributes when redisplaying fetched content.

## Entity-specific groups

Each element in this table is a root group with `Contents` and optional `Current`. GUID attributes identify the corresponding entity and default to the empty GUID when omitted. Supply accessible entities and displayable child items.

| Root element | Additional attributes | Meaning |
|--------------|-----------------------|---------|
| `AccessPointGroupContent` | `AccessPointGroup`: GUID | Access-point group |
| `AreaContent` | `AccessPointGroup`: GUID | Area. The attribute is named `AccessPointGroup`, not `Area`. |
| `DoorContent` | `AccessPointGroup`: GUID; `Door`: GUID | Door. Set both attributes to the door GUID; `Door` takes precedence if the values differ. |
| `ElevatorContent` | `AccessPointGroup`: GUID; `Elevator`: GUID | Elevator. Set both attributes to the elevator GUID; `Elevator` takes precedence if the values differ. |
| `UnitContent` | `Unit`: GUID | Unit |
| `SequenceContent` | `Sequence`: GUID; `IsRunning`: boolean | Camera sequence. `IsRunning` defaults to `false`. |
| `AnalogMonitorContent` | `AnalogMonitor`: GUID | Analog monitor |
| `CashRegisterContent` | `CashRegister`: GUID | Cash register. Search keywords and transaction playback limits are not included. |
| `IntrusionAreaContentGroup` | `IntrusionArea`: GUID | Intrusion detection area |
| `IntrusionInputContentGroup` | `IntrusionInput`: GUID | Intrusion input |
| `ParkingZoneContent` | `ParkingZone`: GUID | Parking zone |

For example, a door group can contain its associated camera. Replace both door GUID attributes and the camera GUID with entities from your system.

```xml
<DoorContent AccessPointGroup="33333333-3333-4333-8333-333333333333" Door="33333333-3333-4333-8333-333333333333">
  <Contents>
    <VideoContent Camera="11111111-1111-4111-8111-111111111111" VideoMode="Live" />
  </Contents>
</DoorContent>
```

## Entity-specific items

These elements are individual children of a root group's `Contents`. Their only attribute is the entity GUID listed in the table. Omission gives the empty GUID; supply an accessible entity of the corresponding type.

| Child element | GUID attribute | Entity |
|---------------|----------------|--------|
| `CardholderContent` | `Cardholder` | Cardholder |
| `VisitorContent` | `Cardholder` | Visitor. The attribute is named `Cardholder`, not `Visitor`. |
| `AssetContent` | `Asset` | Asset |
| `IntrusionAreaContent` | `IntrusionArea` | Intrusion detection area |
| `IntrusionInputContent` | `IntrusionInput` | Intrusion input |
| `ParkingZoneInfoContent` | `ParkingZone` | Parking zone |
| `ZoneTileContent` | `ZoneId` | Zone |

## Entity-specific event groups

These are root groups with `Contents` and optional `Current`. Preserve the returned event metadata and entity identifiers when redisplaying them. All GUID attributes default to the empty GUID, integer attributes to `0`, and event `Type` to `EVENT_NONE` when omitted.

The first four formats use the same `Source`, `Type`, `SubType`, and tick-based `Time` attributes as `EventContent`:

| Root element | Additional GUID attributes | Meaning |
|--------------|----------------------------|---------|
| `AccessControlEventContent` | `Cardholder` | Cardholder associated with an access control event |
| `AssetEventContent` | `Asset` | Asset associated with an event |
| `DoorContentEvent` | `AccessPointGroup`, `Door` | Door event. Set both entity attributes to the door GUID. This element has no `Cardholder` attribute. |
| `ZoneContentEvent` | `AccessPointGroup` | Zone event. This element has no `Zone` or `Cardholder` attribute. |

The intrusion event formats use a different timestamp representation:

| Root element | Complete additional attributes | Meaning |
|--------------|--------------------------------|---------|
| `IntrusionAreaContentEvent` | `IntrusionArea`: GUID; `Cardholder`: GUID; `SubType`: integer; `Time`: XML dateTime; `Type`: XML enumeration token | Intrusion area event |
| `IntrusionInputContentEvent` | `IntrusionInput`: GUID; `Cardholder`: GUID; `SubType`: integer; `Time`: XML dateTime; `Type`: XML enumeration token | Intrusion input event |

For these two formats, `Time` is an XML dateTime such as `2026-11-06T10:00:00Z`, not ticks. Omission gives the minimum date/time value. They have no `Source` attribute. Preserve the returned timestamp and `Type` token instead of converting the document to a generic `EventContent`.

An entity-specific custom event can use one of these event formats without a `CustomEventId` attribute. Do not assume that every custom event is represented by `CustomEventContent`.

## Other returned content and limitations

Some content has an XML representation that does not recreate all of its behavior. Treat these formats as read results with the limits stated here.

| Element or content | Representation | Redisplay limit |
|--------------------|----------------|-----------------|
| `ZoneContent` | Group attributes, `Contents`, and `AccessPointGroup`: GUID | Zone-specific group behavior is not preserved. Use the zone entity with `DisplayEntityInSecurityDesk` to request newly built content. |
| Alarm, incident, activity-trail, or video-export-package content | `TileContentGroup` with serializable children | The original content's identity and specialized metadata are not restored. |
| Video snapshot content | `VideoContent` | Snapshot-specific data is not preserved. |
| Still-frame content | `EntityContent` | The still-frame image is not preserved. |
| Video analytics event content | `EventContent` | Only the event attributes and serializable children described above are retained. |
| Image content or sequential playback content without a tile XML representation | Omitted from the returned group | The omitted item cannot be restored from that XML. |

`TileLayoutContent` has a string `Pattern` attribute and uses `<Entities>GUID</Entities>` for each entity, rather than a `Contents` collection. Its omitted `Pattern` has no value, and omitted `Entities` supplies no entities.

## Reading and redisplaying a tile

Preserve the returned root name, attributes, and contained items. `GetTile` can return a specialized group rather than a generic `TileContentGroup`. An empty string can mean an empty tile, an active page without tile content, an unresolved monitor, or no response within 30 seconds.

This method requires valid source and destination monitor logical IDs and tile positions. It replaces the destination content only when the source returns XML. It leaves the destination unchanged when the result is empty.

```csharp
using System;
using Genetec.Sdk;

public static class CopyTileExample
{
    public static bool Copy(Engine engine, int sourceMonitorLogicalId, int sourceTileId, int destinationMonitorLogicalId, int destinationTileId)
    {
        string xml = engine.ActionManager.GetTile(sourceMonitorLogicalId, sourceTileId);
        if (string.IsNullOrEmpty(xml))
        {
            return false;
        }

        engine.ActionManager.DisplayInTile(destinationMonitorLogicalId, destinationTileId, xml);
        return true;
    }
}
```

The `true` result means that `DisplayInTile` returned without throwing; it does not confirm display. Use `BeginGetTile` and `EndGetTile` when your application must avoid waiting synchronously for the read.

A second `GetTile` result need not be byte-for-byte identical to the first. Playback time advances, default attributes can be omitted, invalid items can be removed, and items without a tile XML representation are omitted. The selected index is adjusted to the serialized items. These documents are not complete backups of a *Monitoring* task.

## Workspace serialization

`ContentGroup.Serialize(workspace)` produces the group XML used by these actions. `ContentGroup.Deserialize(workspace, xml)` reads group XML inside a Workspace extension. `Content.Serialize(workspace)` can produce an individual item, so enclose that item in a group before sending it to `DisplayInTile`.

For building and modifying content objects, see [About content builders](workspace-sdk-content-builders). The available object properties extend beyond the fields retained by tile XML; use the attribute tables here when constructing a document.
