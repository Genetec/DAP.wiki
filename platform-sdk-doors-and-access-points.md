# About doors, areas, elevators, and access points

The location layer of access control has four related entities. They share a base class — `AccessPointGroup` — that gives every location entity a uniform handle for partition behavior:

- `Door` — a barrier with two sides, each side having its own readers, access rules, and state.
- `Area` — a logical region of the system that contains doors, elevators, cameras, and other entities and that drives antipassback, max-occupancy, and threat-level policy.
- `Elevator` — a vertical access path with a `FloorCollection` and an optional cabin reader.
- `AccessPoint` — the per-side, per-device handle that links a logical access point (a card reader, a REX button, a door sensor) to the underlying hardware device.

Common use cases:

- Read a door's runtime state and inspect access rules per side.
- Lock or unlock a door programmatically, or override its unlock schedule for a one-off window.
- Wire a card reader, REX button, or door sensor to a door's access points during commissioning.
- Track occupancy in an area through people-count operations.
- Configure antipassback and max-occupancy enforcement on an area.
- Provision an elevator with floors and per-floor access rules.

## Doors

A `Door` is a barrier with two sides (`DoorSideIn`, `DoorSideOut`). Each side has its own readers, its own access rules, and its own state in the system. The door's runtime state is exposed by `IsLocked` and `IsOpen`, and a rich configuration surface controls timings, locking behavior, and schedule overrides.

```csharp
Door door = engine.GetEntity<Door>(doorGuid);

Console.WriteLine($"{door.Name}: locked={door.IsLocked}, open={door.IsOpen}");
Console.WriteLine($"Type: {door.DoorType}");
Console.WriteLine($"Standard grant: {door.StandardGrantTimeInSeconds}s");
```

### Door state and configuration

Runtime state (read+write where applicable):

- `IsLocked` (read+write `bool`).
- `IsOpen` (read+write `bool`).
- `IsManualStationActive` (read-only `bool`): whether a manual station is currently active.
- `MaintenanceModeActive` (read+write `bool`).
- `DoorForced` (read-only `DoorForced`) and `DoorHeld` (read-only `DoorHeld`): structured state objects describing forced-open and held-open behavior.
- `RequestToExit` (read-only `RequestToExit`): the REX configuration object.
- `TwoPersonRule` (read-only `TwoPersonRule`).
- `AutoUnlockOverride` (read-only `DoorAutoUnlockOverride`).

Timings (all `UInt32` seconds, read+write):

- `StandardGrantTimeInSeconds`, `ExtendedGrantTimeInSeconds`.
- `StandardEntryTimeInSeconds`, `ExtendedEntryTimeInSeconds`.
- `RelockDelayInSeconds`.

Behavior flags (read+write `bool`):

- `RelockOnClose`.
- `IgnoreAccessEventsWhenUnlockedBySchedule`.
- `IgnoreDoorOpenTooLongEventWhenUnlockedBySchedule`.

Membership and links (read-only):

- `Areas`: areas the door belongs to.
- `Units`: access control units associated with the door.
- `UnlockSchedules`, `UnlockExceptionSchedules`: `UnlockScheduleCollection` of unlock schedules and their exceptions.
- `VisitorEscort`: the visitor-escort enforcement policy on this door.

Permission level (read+write):

- `AccessPermissionLevel`.

### Access rules per side

Doors carry access rules per side. Use `Door.FetchAccessRulesForSide(AccessRuleSide side)` to enumerate rules:

```csharp
ReadOnlyCollection<AccessRuleRecord> rulesIn =
    door.FetchAccessRulesForSide(AccessRuleSide.In);

foreach (AccessRuleRecord rule in rulesIn)
{
    Console.WriteLine($"  Rule on IN side: {rule.AccessRule}");
}
```

To attach or detach rules:

- `AddAccessRule(Guid accessRuleGuid, AccessRuleSide side)`.
- `RemoveAccessRule(Guid accessRule, AccessRuleSide side)`.

For the structure of an access rule and its members, see [About access rules and schedules](platform-sdk-access-rules-and-schedules).

### Schedule overrides

Override the door's normal unlock schedule for a specific window:

```csharp
DateTime start = new DateTime(2025, 1, 15, 8, 0, 0, DateTimeKind.Utc);
DateTime end = new DateTime(2025, 1, 15, 18, 0, 0, DateTimeKind.Utc);

door.SetAutoUnlockOverride(unlock: true, utcStart: start, utcEnd: end);

// Later, clear the override.
door.RemoveAutoUnlockOverride();
```

### Hardware connections

A door connects to its physical hardware through access points. Each access point is a typed handle (`AccessPointType` — `CardReader`, `Rex`, `DoorSensor`, `DoorLock`, `Buzzer`, `EntrySensor`, `LockSensor`, plus a few more) on a specific side.

`Door.AddConnection(Guid device, AccessPointType type)` adds a connection and returns the new access point's `Guid`. `Door.UpdateConnection(Guid accessPoint, Guid device)` rewires an existing connection. `Door.RemoveConnection(Guid accessPointGuid)` deletes the connection. `Door.RemoveConnectionByDevice(Guid deviceGuid)` removes any connection wired to a specific device. `Door.GetConnections(AccessPointType)` lists every existing connection of a given type.

```csharp
Guid readerAp = door.AddConnection(readerDeviceGuid, AccessPointType.CardReader);
Guid sensorAp = door.AddConnection(sensorDeviceGuid, AccessPointType.DoorSensor);
```

For batch standardization across many doors, see [Door templates](platform-sdk-door-templates).

### Preferred unit and interface

Doors can be steered toward a preferred access control unit and interface module:

- `SetPreferredUnit(Guid preferredUnitGuid)` and `RemovePreferredUnit()` set or clear the unit preference.
- `SetPreferredInterface(Guid preferredInterfaceGuid)` and `RemovePreferredInterface()` set or clear the interface module preference.
- `PreferredUnit` and `PreferredInterface` (read-only `Guid`) report the current values.

The `DoorLockDevice` (read+write `Guid`) names the device that physically locks the door.

### Operator commands

- `Door.SetIsLockedAndRaiseEvent(bool isLocked)`: sets the locked state and raises the corresponding event so the rest of the system reacts as if the door physically transitioned.
- `Door.SetIsOpenAndRaiseEvent(bool isOpen)`: sets the open state and raises the corresponding event.
- `Door.SetBuzzerState(bool active)`: drive the door's buzzer.
- `Door.SetMaintenanceMode(bool active)`: toggle maintenance mode on the door.
- `Door.AddEntityToAreaCaptiveDoor(Guid areaGuid)`: adds the door as a captive door of the given area.

For higher-level door operations through `Engine.ActionManager`, the action manager exposes `Open(Guid door)`, `UnlockDoor(Guid door)`, and `OverrideLockingScheduleOnDoor(Guid door, ...)` plus the per-door buzzer and maintenance toggles. Both paths are supported; the entity-level methods on `Door` operate on the entity directly while the `ActionManager` methods operate on a Guid.

## Areas

An `Area` is a logical region of the system. It contains doors, elevators, cameras, camera sequences, custom entities, and other entities. Areas drive policy: antipassback enforcement, max-occupancy enforcement, people counting, and per-area threat-level mappings.

```csharp
Area area = engine.GetEntity<Area>(areaGuid);

Console.WriteLine($"{area.Name}: {area.AllDoors.Count} doors");
Console.WriteLine($"Antipassback: {area.AntipassbackMode}");
Console.WriteLine($"Active threat level: {area.ActiveThreatLevel}");
Console.WriteLine($"People in area: {area.PeopleCount.Count}");
```

### Contents

Read-only collections describe what the area contains:

- `AllDoors`, `PerimeterDoors`: the doors associated with the area.
- `EntryAccessPoints`, `ExitAccessPoints`, `CaptiveAccessPoints`: the access points the area cares about for entry, exit, and captive enforcement.
- `Cameras`, `CameraSequences`: cameras and camera sequences placed in the area.
- `Elevators`: elevators in the area.
- `CashRegisters`, `LprUnits`, `ParkingZones`, `Patrollers`, `TilePlugins`, `TileLayouts`, `CustomEntities`, `AnalogMonitors`: other entity types placed in the area.
- `CaptiveAreas`: areas captive to this area.
- `MapId`: the map associated with this area.
- `IsExternalSystemRootArea`: whether the area is the root of a federated external system.
- `AccessControlSupport` (read+write): whether access control enforcement is enabled for this area.

Mutate the area's contents through paired Add/Remove methods. The most commonly used in access-control integrations:

- `AddDoor(Guid door)` / `RemoveDoor(Guid door)`.
- `AddElevator(Guid elevator)` / `RemoveElevator(Guid elevator)`.
- `AddCamera(Guid camera)` / `RemoveCamera(Guid camera)`.
- `AddCameraSequence(Guid sequence)` / `RemoveCameraSequence(Guid sequence)`.
- `AddCaptiveDoor(Guid door)` and `AddCaptiveArea(Guid area)` / `RemoveCaptiveArea(Guid area)` for captive enforcement.
- `SwitchPerimeterDoorSides(Guid door)` to flip a perimeter door's in/out side assignment.
- `UnlockAllPerimeterDoors()` to unlock every perimeter door at once.

### Antipassback enforcement

Antipassback prevents a credential from being used to enter the area twice without a corresponding exit:

- `AntipassbackMode` (read+write `AntipassbackMode` enum): the enforcement mode.
- `AntipassbackSchedule` (read+write `Guid`): the schedule during which antipassback is enforced.
- `AntipassbackStrict` (read+write `bool`): when `true`, the system rejects credentials that violate antipassback. When `false`, violations are logged but access is granted.
- `AntipassbackTimeout` (read+write `int`): how long an entry remains "open" before the system forgets it for antipassback purposes.

To clear an antipassback violation on a specific cardholder, `Engine.ActionManager.ForgiveAntipassback(Guid entity)` resets the entity's antipassback state.

### Max occupancy and people counting

Areas can enforce a maximum occupancy and track people count:

- `MaxOccupancyMode` (read+write `MaxOccupancyMode` enum): how occupancy is enforced.
- `MaxOccupancyLimit` (read+write `int`): the maximum number of people allowed in the area.
- `PeopleCount` (read-only): current cardholders detected in the area.
- `ModifyPeopleCount(bool inAccess, Guid cardholder)` and `ModifyPeopleCount(bool inAccess, IEnumerable<Guid> cardholders)`: programmatically add or remove cardholders from the area's people count.
- `ResetPeopleCount()`: clears the current count.
- `GetPeopleCount()`: returns the current list of cardholder Guids in the area.

```csharp
List<Guid> peopleInArea = area.GetPeopleCount();
Console.WriteLine($"Currently {peopleInArea.Count} people in {area.Name}");
```

### Threat level mappings

Each area can carry per-threat-level configuration:

- `ActiveThreatLevel` (read-only `Guid`): the threat level currently active on the area, if any.
- `ThreatLevelMappings` (read+write `List<AccessPointGroupThreatLevelMapping>`): per-threat-level configuration that maps access point groups to specific behavior under each threat level.

For activating and deactivating threat levels, see the threat-level section of [About access control](platform-sdk-access-control).

### Maps

`Area.CreateMap(MapCreationInfo creationInfo)` creates a map associated with the area and returns the new `Map` entity. `Area.DeleteMap()` deletes the map. `Area.MapId` (read-only) reports the map's Guid.

For working with map objects on the resulting map (placing cameras, doors, areas, shapes, labels), see [Maps](platform-sdk-maps).

### Access permission level

`Area.AccessPermissionLevel` (read+write `int`) sets the area's permission level. Cardholders with a permission level lower than the area's required level are denied access regardless of access rules.

## Elevators

An `Elevator` is a vertical access path. It owns a `FloorCollection` (`Floors`), a cabin reader, and access rules.

```csharp
Elevator elevator = engine.GetEntity<Elevator>(elevatorGuid);

foreach (Guid floorGuid in elevator.Floors)
{
    Floor floor = engine.GetEntity<Floor>(floorGuid);
    Console.WriteLine($"  Floor: {floor.Name}");
}

Guid cabinReader = elevator.RetrieveCabinReader();
```

Properties:

- `Floors` (read-only `FloorCollection`): the floors the elevator serves.
- `AccessRules` (read-only collection): rules that grant elevator access.
- `Cameras` (read-only collection): cameras placed in the elevator cabin or near it.
- `AccessPermissionLevel` (read+write `int`).

Methods:

- `AddFloor(Guid floorGuid)` / `RemoveFloor(Guid floorGuid)`.
- `AddAccessRule(Guid accessRule)` / `RemoveAccessRule(Guid accessRule)`.
- `AddCamera(Guid camera)` / `RemoveCamera(Guid camera)`.
- `SetCabinReader(Guid cabinReader)`, `RetrieveCabinReader()`, `ClearCabinReader()`.

`Floor` is itself an entity. Each floor can have associated `FloorInput` and `FloorOutput` devices for floor-level I/O.

For floor-specific schedule overrides, `Engine.ActionManager.OverrideLockingScheduleOnFloor(...)` is the action-manager equivalent of the per-door override.

## Access points

An `AccessPoint` is a per-side, per-device handle. It is the SDK's representation of one logical reader, REX button, door sensor, door lock, buzzer, or other I/O point on a specific side of a door, area, or elevator. Doors create and manage access points indirectly through `Door.AddConnection(...)`; the `AccessPoint` entity exposes the resulting handle and lets integrations attach further behavior.

```csharp
AccessPoint ap = engine.GetEntity<AccessPoint>(accessPointGuid);

Console.WriteLine($"{ap.AccessPointType} on {ap.AccessPointSide} side");
Console.WriteLine($"Door: {ap.Door}, Device: {ap.Device}");
```

Read-only properties:

- `AccessPointType` (`AccessPointType` enum): the role this access point plays. Values include `CardReader`, `Rex`, `DoorSensor`, `DoorLock`, `Buzzer`, `EntrySensor`, `LockSensor`, plus floor-level (`FloorInput`, `FloorOutput`) and area-direction values.
- `AccessPointSide` (`AccessPointSide` enum): which side of the door, area, or elevator this access point serves. Values include `Alpha`, `Omega`, `In`, `Out`, plus direction-aware variants.
- `AccessPointGroup` (`Guid`): the parent group (door, area, elevator) the access point belongs to.
- `Door` (`Guid`): the door the access point belongs to, when applicable.
- `Device` (`Guid`): the underlying physical device (the reader, the input, the relay).
- `AccessRules`: the rules attached to this access point.
- `Cameras`: cameras associated with this access point.

Methods:

- `SetDevice(Guid deviceGuid)` / `RemoveDevice()`: wire or unwire the underlying device.
- `AddCamera(Guid camera)` / `RemoveCamera(Guid camera)`: attach or detach cameras.
- `AddCardholder(Guid cardholderGuid)` / `RemoveCardholder(Guid cardholderGuid)`: directly grant or revoke access for a cardholder at this access point. This bypasses the access-rule mechanism and is rarely the right approach for most integrations.
- `AddCardholderGroup(Guid cardholderGroupGuid)` / `RemoveCardholderGroup(Guid cardholderGroupGuid)`: same, for a group.

For shunting an input access point (suppressing its alarms temporarily), `Engine.ActionManager.ShuntAccessPointDevice(Guid accessPoint, bool shunt)` toggles the shunt state. `ShuntAccessPointGroupInputs(...)` does the same across many access point groups at once.

## See also

- [About access control](platform-sdk-access-control): the access control hub.
- [About cardholders and credentials](platform-sdk-cardholders-and-credentials): identity entities that doors, areas, and elevators authorize.
- [About access rules and schedules](platform-sdk-access-rules-and-schedules): the policy that grants access at specific access points and door sides.
- [About access control units](platform-sdk-access-control-units): the controllers that host the doors and access points.
- [Door templates](platform-sdk-door-templates): reusable door configuration projected across many doors.
- [Maps](platform-sdk-maps): placing doors, areas, elevators, and access points on operator maps.
- [Web SDK access control](web-sdk-access-control): the Web SDK angle on doors, areas, and elevators.
