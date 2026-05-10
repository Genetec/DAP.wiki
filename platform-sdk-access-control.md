# About access control

In Security Center, access control is a policy-and-hardware system that decides who can go where, when, and through which doors. The Platform SDK exposes it as four conceptual layers:

- **Identity**: `Cardholder` (the person), `CardholderGroup` (logical grouping), `Credential` (the token: card, PIN, biometric, mobile).
- **Locations**: `Door` (a barrier with two sides), `Area` (a logical space containing doors and other entities), `Elevator` and its `Floor` collection, plus `AccessPoint` for the per-side reader and sensor wiring.
- **Policy**: `AccessRule` ties cardholders or groups to a `Schedule` and a set of access points. `ThreatLevel` lets the system override door behavior temporarily.
- **Hardware**: an access control unit (the SDK class is `Unit`) hosts `InterfaceModule` boards. Each interface module wires physical readers, REX buttons, door sensors, and door locks to the door's logical access points.

Common use cases:

- Onboard a new cardholder with credentials and access rules from a third-party HR workflow.
- Replace a credential format when migrating from one card technology to another.
- Synchronize access rules and schedules across multiple sites from a central administrative tool.
- Activate a threat level in response to an external alert (a fire panel, an emergency drill, a building lockdown).
- Read a cardholder's last access point as part of a guard-tour or audit integration.
- Provision a new access control unit and apply a door template across freshly enrolled doors.

## Cardholders and credentials

A `Cardholder` represents a person known to the system. A `Credential` is a physical or logical authentication token assigned to a cardholder (a card, a PIN, a biometric template, a mobile credential). One cardholder can carry multiple credentials.

Read a cardholder and inspect identity and access:

```csharp
Cardholder cardholder = engine.GetEntity<Cardholder>(cardholderGuid);

Console.WriteLine(
    $"{cardholder.FirstName} {cardholder.LastName} - {cardholder.EmailAddress}");
Console.WriteLine($"Status: {cardholder.Status}");
Console.WriteLine($"Last access point: {cardholder.LastAccessPoint?.AccessPoint}");

foreach (Guid credentialGuid in cardholder.Credentials)
{
    Credential credential = engine.GetEntity<Credential>(credentialGuid);
    Console.WriteLine(
        $"  Credential: {credential.Name} ({credential.Type}, {credential.Status})");
}
```

`Cardholder` carries identification (`FirstName`, `LastName`, `EmailAddress`, `MobilePhoneNumber`, `Picture`), a `Status` (`CardholderAccessStatus`: `Active`, `Inactive`, `Expired`, etc.), an inherited or overridden `AccessPermissionLevel`, an `AntipassbackExemption` flag, and a read-only `AccessRules` collection that lists every rule that grants this cardholder access.

`CardholderGroup` is the logical grouping mechanism. Use `AddCardholderIntoGroup(Guid)` and `RemoveCardholderFromGroup(Guid)` to manage membership. Groups can nest (`Parents`, `Children`) and inherit access permission levels. `IsVisitorGroup` flags groups that hold visitor records.

`Credential` is the assigned token. Each credential has a `CredentialType` (`None`, `Keypad`, `UndecodedWiegand`, `LicensePlate`, `CardRequest`), a `CredentialFormat` (the binary card format definition for card-based credentials), and a `Status` (`CredentialAccessStatus`). Two methods change the format on an existing credential:

- `ChangeCredentialFormat(Guid formatGuid)` — switch to a previously defined format.
- `SetCredentialFormat(string formatName, byte[] rawData)` — assign raw credential bytes against a named format.

`Credential.HasAccess(DoorSide, DateTime)` and `Credential.HasAccess(Floor, DateTime)` evaluate, at a given moment, whether the credential currently grants access at a door side or to an elevator floor. This is the same evaluation the access control runtime performs when a card is presented; SDK applications use it for what-if checks without involving the hardware.

For the cardholder and credential lifecycle in depth, status methods (`Activate`, `Deactivate`, `MarkAsLost`, `MarkAsStolen`), the credential builder workflow, and credential requests, see [About cardholders and credentials](platform-sdk-cardholders-and-credentials). For mobile credentials specifically, see [Mobile credentials](platform-sdk-mobile-credentials).

## Doors, areas, elevators, and access points

The location layer has four related entities. They share a base class, `AccessPointGroup`, which gives every location entity a uniform handle for grouping and partition behavior.

**Doors**

A `Door` is a barrier with two sides (`DoorSideIn`, `DoorSideOut`). Each side has its own reader, its own access rules, and its own state in the system. The door's runtime state is exposed by `IsLocked` and `IsOpen`. Configuration covers timings (`StandardGrantTimeInSeconds`, `ExtendedGrantTimeInSeconds`, `StandardEntryTimeInSeconds`, `ExtendedEntryTimeInSeconds`, `RelockDelayInSeconds`), behavior flags (`RelockOnClose`, `IgnoreAccessEventsWhenUnlockedBySchedule`, `IgnoreDoorOpenTooLongEventWhenUnlockedBySchedule`), and unlock schedules (`UnlockSchedules`, `UnlockExceptionSchedules`).

```csharp
Door door = engine.GetEntity<Door>(doorGuid);

Console.WriteLine($"{door.Name}: locked={door.IsLocked}, open={door.IsOpen}");
Console.WriteLine($"Type: {door.DoorType}");

ReadOnlyCollection<AccessRuleRecord> rulesIn =
    door.FetchAccessRulesForSide(AccessRuleSide.In);
foreach (AccessRuleRecord rule in rulesIn)
{
    Console.WriteLine($"  Rule on IN side: {rule.AccessRule}");
}
```

Use `Door.AddAccessRule(Guid accessRule, AccessRuleSide side)` and `RemoveAccessRule(Guid, AccessRuleSide)` to attach or detach access rules per side. Use `SetAutoUnlockOverride(bool unlock, DateTime utcStart, DateTime utcEnd)` to override the unlock schedule for a one-off window, and `RemoveAutoUnlockOverride()` to clear it.

A door connects to physical hardware through its access points. `Door.AddConnection(Guid device, AccessPointType type)` adds a connection (creating the underlying access point), `Door.RemoveConnection(Guid accessPointGuid)` deletes it, and `Door.GetConnections(AccessPointType)` lists existing connections of a given type.

**Areas**

An `Area` is a logical region of the system. It contains doors (`AllDoors`), elevators, cameras, zones, and other entities. Areas drive antipassback enforcement (`AntipassbackMode`, `AntipassbackSchedule`, `AntipassbackStrict`, `AntipassbackTimeout`), max-occupancy enforcement (`MaxOccupancyMode`, `MaxOccupancyLimit`), people counting (`PeopleCount`, `ModifyPeopleCount`, `ResetPeopleCount`), and threat-level mappings (`ThreatLevelMappings`, `ActiveThreatLevel`).

```csharp
Area area = engine.GetEntity<Area>(areaGuid);

Console.WriteLine($"{area.Name}: {area.AllDoors.Count} doors");
Console.WriteLine($"Antipassback mode: {area.AntipassbackMode}");
Console.WriteLine($"People in area: {area.PeopleCount.Count}");
```

The `Area` surface is large because the entity acts as a container: methods named `AddDoor`, `AddElevator`, `AddCamera`, `AddZone`, etc., add other entities to the area, and the matching `Remove*` methods detach them.

**Elevators**

An `Elevator` is a vertical access path. It owns a `FloorCollection` (`Floors`), a cabin reader (`SetCabinReader`, `RetrieveCabinReader`, `ClearCabinReader`), and access rules (`AccessRules`).

```csharp
Elevator elevator = engine.GetEntity<Elevator>(elevatorGuid);

foreach (Guid floorGuid in elevator.Floors)
{
    Floor floor = engine.GetEntity<Floor>(floorGuid);
    Console.WriteLine($"  Floor: {floor.Name}");
}
```

Use `AddFloor(Guid)`, `RemoveFloor(Guid)`, `AddAccessRule(Guid)`, and `RemoveAccessRule(Guid)` to manage the elevator's structure.

**Access points**

An `AccessPoint` is a per-side, per-device handle. Each access point identifies its `AccessPointType` (`CardReader`, `Rex`, `DoorSensor`, `DoorLock`, `Buzzer`, etc.), its `AccessPointSide` (`Alpha`, `Omega`, `In`, `Out`), the parent group (`AccessPointGroup`), the underlying device (`Device`), the door it belongs to (`Door`), and any access rules and cameras attached to it.

```csharp
AccessPoint ap = engine.GetEntity<AccessPoint>(accessPointGuid);

Console.WriteLine($"{ap.AccessPointType} on {ap.AccessPointSide} side");
Console.WriteLine($"Device: {ap.Device}, Door: {ap.Door}");
```

Bind cardholders or cardholder groups directly to an access point with `AddCardholder(Guid)` / `AddCardholderGroup(Guid)` and the matching remove methods. Use `SetDevice(Guid)` / `RemoveDevice()` to wire or unwire the underlying physical device.

For door operations, area lifecycle, elevator floor management, and per-access-point configuration in depth, see [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points).

## Access rules and schedules

An `AccessRule` is the policy that grants (or denies) access to one or more cardholders or cardholder groups, at one or more access points, on a schedule. The rule has three pillars:

- **Who**: `AccessRule.Cardholders` lists the cardholders the rule applies to. `AddCardholders(Guid)`, `AddCardholders(IEnumerable<Guid>)`, `RemoveCardholders(...)`, and `ClearCardholders()` mutate the membership. `IsMember(Guid)` checks whether a specific entity is currently covered.
- **When**: `AccessRule.Schedule` (or `ScheduleGuid`) is the schedule the rule honors. Outside the schedule, the rule does not grant access. Optional `StartTime` and `EndTime` further bound the rule's validity window.
- **What**: `AccessRule.RelatedAccessPoints` lists every access point the rule was attached to. The attachment is bidirectional: doors and elevators add or remove rules through `Door.AddAccessRule(Guid, AccessRuleSide)` and `Elevator.AddAccessRule(Guid)`.

`AccessRule.AccessRuleType` reports the rule type. `IsDenyingRule` distinguishes rules that explicitly deny access from rules that grant. `IsSystemRule` flags built-in rules created by Security Center itself.

```csharp
AccessRule rule = engine.GetEntity<AccessRule>(ruleGuid);

Console.WriteLine($"{rule.Name}: type={rule.AccessRuleType}, denying={rule.IsDenyingRule}");
Console.WriteLine($"Cardholders: {rule.Cardholders.Count}");
Console.WriteLine(
    $"Schedule: {rule.Schedule?.Name}, valid {rule.StartTime:d} to {rule.EndTime:d}");
```

A `Schedule` defines time coverage. `Schedule.Coverage` carries the day-of-week, time-of-day, and date-range information. `IsTimeCovered(DateTime)` evaluates whether a specific moment falls inside the schedule. `Reset()` clears the schedule's coverage. `SupportTwilightCoverage` reports whether the schedule supports astronomical sunset/sunrise rules.

```csharp
Schedule schedule = engine.GetEntity<Schedule>(scheduleGuid);

bool open = schedule.IsTimeCovered(DateTime.UtcNow);
Console.WriteLine($"Schedule open right now: {open}");
```

For access-rule creation, member management at scale, schedule construction, and twilight coverage, see [About access rules and schedules](platform-sdk-access-rules-and-schedules).

## Door templates

A *door template* is a reusable bundle of door configuration that you project onto one or more doors. Templates standardize door behavior, hardware mapping, card-and-pin policy, and access-rule assignments across an installation.

For the full surface — feature toggles, descriptors for hardware mapping and card-and-pin settings, access-rule descriptors, and the `Apply` workflow — see [Door templates](platform-sdk-door-templates).

## Access control units and interface modules

An access control unit is the controller that manages a set of doors. The SDK exposes it through the `Unit` entity. Each unit belongs to an `AccessManagerRole`, owns a collection of `Doors` and a collection of `InterfaceModules` (the I/O boards that wire physical hardware to the unit), and reports input states for chassis-level alarms (`ACFailure`, `BatteryFailure`, `Tamper`).

```csharp
Unit unit = engine.GetEntity<Unit>(unitGuid);

Console.WriteLine(
    $"Unit at {unit.IPAddress}, firmware {unit.FirmwareVersion}");
Console.WriteLine($"Running: {unit.IsRunning}");
Console.WriteLine($"Doors: {unit.Doors.Count}");
Console.WriteLine($"Interface modules: {unit.InterfaceModules.Count}");

foreach (Guid doorGuid in unit.Doors)
{
    Door door = engine.GetEntity<Door>(doorGuid);
    Console.WriteLine($"  Door: {door.Name}");
}
```

`Unit.UnitExtensionType` reports which access-control extension the unit runs (for example, Synergis Cloud Link or HID). `Unit.AccessManagerRole` and `Unit.AccessManagerGuid` point to the parent role.

To attach interface modules — the boards that wire card readers, REX buttons, door sensors, door locks, buzzers, and so on to the unit's logical access points — call `Unit.AddAccessControlInterfaces(List<GenericAccessControlInterface>)`. A `GenericAccessControlInterface` carries an `AccessControlInterfacePeripheralsType` (the family selector covering Mercury LP/MP/EP boards, Honeywell PW boards, AD/NDE wireless locks, SimonVoss/Engage wireless ecosystems, and many more) plus the per-family configuration properties.

For the full interface-module construction surface — the `GenericAccessControlInterface` builder, the `AccessControlInterfacePeripheralsType` family selector, per-family property dictionaries, and custom supervised inputs — see [About access control units and interface modules](platform-sdk-access-control-units).

## Threat levels

A `ThreatLevel` is a system-wide override that changes door behavior temporarily, typically during an incident. Activating a threat level on the system or on a specific area triggers configured `ActivationActions` (and matching `DeactivationActions` when the threat level is cleared).

`ThreatLevel.ActivateOnSystem()` activates the threat level across the entire system. `Activate(Guid area)` scopes the activation to one area. `Deactivate(Guid area)` and `DeactivateFromSystem()` clear the corresponding activation.

```csharp
ThreatLevel level = engine.GetEntity<ThreatLevel>(threatLevelGuid);

// Activate this threat level on a specific area.
level.Activate(areaGuid);

// Later, clear it.
level.Deactivate(areaGuid);
```

`ThreatLevel.Color` carries the visual color for operator displays. The activation and deactivation action lists let the integration script side-effects (lock all perimeter doors, mask alarms, record video) that fire when the level changes state.

Areas track their currently active threat level through `Area.ActiveThreatLevel` and their per-threat-level access-point group mappings through `Area.ThreatLevelMappings` and `AccessPointGroupThreatLevelMapping` entries.

## Visitors

A *visitor* is a temporary cardholder modeled as a `Visitor` entity (a subtype of `Cardholder`). Active visitors live in the system while they are checked in. When checked out, the visitor's data is archived for later retrieval or recreation.

For the full workflow — querying active and archived visitors, retrieving an `ArchivedVisitor`, and recreating a returning visitor through `Engine.VisitorManager` — see [Visitors](platform-sdk-visitors).

## See also

- [About cardholders and credentials](platform-sdk-cardholders-and-credentials): cardholder and credential lifecycle in depth.
- [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points): the location entities and their per-access-point wiring.
- [About access rules and schedules](platform-sdk-access-rules-and-schedules): the policy and time-coverage layer.
- [About access control units and interface modules](platform-sdk-access-control-units): unit and interface-module construction.
- [Door templates](platform-sdk-door-templates): reusable door configuration projected across many doors.
- [Visitors](platform-sdk-visitors): active and archived visitor lifecycle.
- [Mobile credentials](platform-sdk-mobile-credentials): mobile credential issuance and lifecycle.
- [Privileges](platform-sdk-privileges): operator permissions and the privilege model.
- [Maps](platform-sdk-maps): placing access control entities on operator maps.
- [Web SDK access control](web-sdk-access-control): the Web SDK angle on cardholders, doors, and access rules.
- [Web SDK custom card formats](web-sdk-custom-card-formats): credential format design from the Web SDK.
- [Workspace SDK credential encoders](workspace-sdk-credential-encoders), [Workspace SDK credential readers](workspace-sdk-credential-readers), [Workspace SDK badge printers](workspace-sdk-badge-printers): operator-side extension surfaces.
