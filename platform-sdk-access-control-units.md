# About access control units and interface modules

An *access control unit* is the controller that manages a set of doors. The Platform SDK exposes it through the `Unit` entity. A unit owns a collection of `Doors`, hosts a collection of `InterfaceModules` (the I/O boards that wire physical hardware to logical access points), reports input states for chassis-level alarms (`ACFailure`, `BatteryFailure`, `Tamper`), and belongs to an `AccessManagerRole`.

An *interface module* is one of the I/O boards installed under the unit — a Mercury LP series controller, a Honeywell PW board, a wireless lock gateway, and so on. Each interface module connects card readers, REX buttons, door sensors, door locks, buzzers, and other devices to the unit's logical access points.

Common use cases:

- Provision a new access control unit and attach the appropriate interface modules during installation.
- Wire physical readers, REX buttons, door sensors, and door locks to a unit's logical access points.
- Read unit health (online, AC failure, battery failure, tamper) for a monitoring integration.
- Identify which interface modules a unit currently hosts for inventory or audit reporting.
- Move a unit to a different access manager role.

## The Unit entity

The SDK class for the access control unit is `Unit` (in `Genetec.Sdk.Entities`). The same `Unit` class is used for other unit kinds in the system (intrusion units, LPR units), but its access-control members — `Doors`, `InterfaceModules`, `AccessManagerRole`, `AddAccessControlInterfaces`, the chassis input states — are the surface that matters for access control.

```csharp
Unit unit = engine.GetEntity<Unit>(unitGuid);

Console.WriteLine(
    $"Unit at {unit.IPAddress}, firmware {unit.FirmwareVersion}");
Console.WriteLine($"Running: {unit.IsRunning}");
Console.WriteLine($"Doors: {unit.Doors.Count}");
Console.WriteLine($"Interface modules: {unit.InterfaceModules.Count}");
Console.WriteLine($"Extension: {unit.UnitExtensionType}");
```

### Identity and parent role

- `AccessManagerRole` (read-only `Role`) and `AccessManagerGuid` (read-only `Guid`): the parent access manager role that owns the unit.
- `UnitExtensionType` (read+write `AccessControlExtensionType`): which access-control extension the unit runs (for example, Synergis Cloud Link or HID).
- `Manufacturer`, `Model`, `SerialNumber`, `MacAddress`, `FirmwareVersion`: identification, all read-only.
- `GeographicalLocation` (read+write `GeographicalLocation`): the unit's geographic position, useful for map placement.

### Network configuration

`Unit` exposes its network configuration as read+write properties:

- `IPAddress`, `Hostname`, `TimeZone`.

For atomic network changes, `Unit` does not expose a unit-wide validation method; the platform validates each property update independently.

To move a unit to a different access manager role, use `Engine.ActionManager.MoveAccessControlUnit(Unit unit, Role destinationRole)`.

### Doors and interface modules

- `Doors` (read-only `ReadOnlyCollection<Guid>`): the doors managed by this unit.
- `InterfaceModules` (read-only `IReadOnlyCollection<Guid>`): the interface modules currently attached.
- `Devices` (read-only `List<Guid>`): all devices on the unit (readers, sensors, outputs).

```csharp
Unit unit = engine.GetEntity<Unit>(unitGuid);

foreach (Guid doorGuid in unit.Doors)
{
    Door door = engine.GetEntity<Door>(doorGuid);
    Console.WriteLine($"  Door: {door.Name}");
}
```

### Status inputs and runtime state

Three chassis-level input states report alarm conditions:

- `ACFailure` (read+write `InputState`): AC power loss.
- `BatteryFailure` (read+write `InputState`): battery failure.
- `Tamper` (read+write `InputState`): tamper switch state.

Runtime properties:

- `IsRunning` (read-only `bool`): whether the unit is currently running.
- `IsOnline` (read-only `bool`, inherited from `Entity`): connectivity.
- `RunningState` (read-only `State`, inherited from `Entity`): the operational state machine.
- `IsOnlineChanged` event: fires when connectivity transitions.

### Replacement tracking

`UnitReplacementLastUpdate` (read-only `UnitReplacementEvent`) reports the last time the unit was replaced (typically used during hardware swap workflows).

## Interface module model

Interface modules are organized hierarchically. The SDK exposes the structure through a small set of base classes:

- `AccessControlInterfaceBase`: the abstract root. Carries a `Guid` identifying the interface.
- `AccessControlInterfaceParentBase`: extends the base for *parent* interfaces — the controllers that connect to the unit through Ethernet or RS-485. Adds `IpAddress`, `Hostname`, `Port`, `Channel`, and a read-only `CustomSupervisedInputs` collection.
- `AccessControlInterfaceChildBase`: extends the base for *child* interfaces — the boards that hang off a parent through a bus.
- `AccessControlInterfaceSubChildBase`: extends the base for *sub-child* interfaces (devices behind a child board, such as individual door locks). Adds `DoorLockNumber`.

These bases are abstract and have no public constructors. Developers do not instantiate them directly. Instead, they construct a `GenericAccessControlInterface` and select the family with an enum value.

## Adding an interface module: GenericAccessControlInterface

`GenericAccessControlInterface` is the unified construction class for every supported interface module type. The constructor takes an `AccessControlInterfacePeripheralsType` value that selects the family:

```csharp
var controller = new GenericAccessControlInterface(
    AccessControlInterfacePeripheralsType.LP1502)
{
    Name = "Lobby controller",
};

// Set network properties — these live on the parent base class for parent-style interfaces.
// (Properties inherited from AccessControlInterfaceParentBase.)

var mr52 = new GenericAccessControlInterface(
    AccessControlInterfacePeripheralsType.MR52)
{
    Name = "MR52 (lobby door)",
    Parent = controller.Guid,
};

unit.AddAccessControlInterfaces(new List<GenericAccessControlInterface>
{
    controller,
    mr52,
});
```

`Unit.AddAccessControlInterfaces(List<GenericAccessControlInterface>)` persists the interface set onto the unit. Pass parents and children together: the SDK persists them as a connected set.

`GenericAccessControlInterface` exposes:

- `Name` (read+write `string`): the interface module's display name.
- `Parent` (read+write `Guid?`): the parent interface's `Guid`, when this is a child or sub-child interface. Null for parent interfaces.
- `InterfaceType` (read-only `AccessControlInterfacePeripheralsType`): the family selector chosen at construction.
- `Properties` (read-only `ReadOnlyDictionary<AccessControlInterfaceProperty, object>`): the dynamic property dictionary populated based on the chosen `InterfaceType`.

## The peripherals type enum

`AccessControlInterfacePeripheralsType` (in `Genetec.Sdk.Entities.AccessControl.AccessControlInterfaces`) is the family selector. It covers parent controllers, child boards, and standalone wireless lock ecosystems. The supported families:

- **Mercury LP series controllers**: `LP1501`, `LP1501WithExpansion`, `LP1502`, `LP2500`, `LP4502`.
- **Mercury MP series controllers**: `MP1501`, `MP1501WithExpansion`, `MP1502`, `MP2500`, `MP4502`.
- **Mercury EP series controllers**: `EP1501`, `EP1501WithExpansion`, `EP1502`, `EP2500`, `EP4502`.
- **Mercury MR child boards**: `MR50`, `MR51e`, `MR52`, `MR62e`, `MR16In`, `MR16Out`.
- **HID Mercury M-series children**: `M5IC`, `MSICS`, `MSACS`, `M52RP`, `M52K`, `M52SRP`, `M58RP`, `M516Do`, `M516Dor`, `M520In`, `MSI8S`, `MSR8S`.
- **Honeywell PW boards**: `PW5K1In`, `PW5K1Out`, `PW5K1R1`, `PW5K1R2`, `PW6K1IC`, `PW6K1In`, `PW6K1Out`, `PW6K1R2`, `PW7K1IC`, `PW7K1In`, `PW7K1Out`, `PW7K1R1`, `PW7K1R2`.
- **PRO panels**: `PRO22R1`, `PRO32IC`, `PRO32In`, `PRO32Out`, `PRO32R2`, `PRO42IC`, `PRO42In`, `PRO42Out`, `PRO42R1`, `PRO42R2`.
- **Wireless lock ecosystems**: `AD300`, `AD400`, `NDEAD400`, `EngageGateway`, `PIM400`, `SimonVossGatewayNode`, `SmartHandle`, `SmartHandleWithInputs`, `Padlock`, `Cylinder`, `CylinderWithInputs`.
- **Sentinel**: `None = 0`.

The enum is `byte`-backed. Pick the value that matches the physical hardware being installed.

## Configuring interface module properties

The properties available on a `GenericAccessControlInterface` depend on the chosen `InterfaceType`. The SDK populates a property dictionary at construction time. Read it through `Properties`, identify the key you want, and call `SetProperty(key, value)` to mutate:

```csharp
var controller = new GenericAccessControlInterface(
    AccessControlInterfacePeripheralsType.LP1502);

// Inspect the available properties for this peripheral type.
foreach (var key in controller.Properties.Keys)
{
    Console.WriteLine($"  {key.PropertyName}: {key.PropertyType.Name}");
}

// Find a key by name and set its value.
AccessControlInterfaceProperty connectionTypeKey = controller.Properties.Keys
    .FirstOrDefault(k => k.PropertyName == "ConnectionType");

if (connectionTypeKey != null)
{
    controller.SetProperty(connectionTypeKey, /* value */);
}
```

`AccessControlInterfaceProperty` carries `PropertyName` (string) and `PropertyType` (the runtime `Type`). The property has only an internal constructor; do not try to construct keys yourself. Read keys from the `Properties.Keys` collection and pass the existing key to `SetProperty`.

## Custom supervised inputs

Parent interfaces (`AccessControlInterfaceParentBase` subclasses) expose a `CustomSupervisedInputs` collection. Each entry is an `AccessControlInterfaceCustomSupervisedInput` describing a custom-supervised input's voltage thresholds and resistor configuration:

- `NormalLow`, `NormalHigh` (int): the analog range for the "normal" state.
- `ActiveLow`, `ActiveHigh` (int): the analog range for the "active" state.
- `ADLimitRow` (`AccessControlInterfaceADLimitRow`): the resistor-limit row identifying which supervised-input pattern this entry uses.

Custom supervised inputs let an installation map non-standard analog levels to the system's supervised-input states (normal, active, trouble, cut, short).

## Enrolling a unit

The end-to-end workflow to add a new access control unit to an `AccessManagerRole`. After successful enrollment, the unit appears as a `Unit` entity owned by the access manager and is ready to receive interface modules.

### Prerequisites

- The target access manager role must be running.
- You must know the unit's IP address, the access control extension type the unit runs (for example, `CloudLink`, `SMC`, `HID`), the port, and login credentials.
- Only one access control unit enrollment can be in progress at a time. `EnrollAccessControlUnit` throws `SdkException` when called while another enrollment is pending.

### Procedure

1. Subscribe to the three enrollment events on `IAccessControlUnitManager` before sending the request.

   ```csharp
   engine.AccessControlUnitManager.UnitEnrollmentUpdated +=
       (sender, e) => Console.WriteLine($"State: {e.State}, progress: {e.ProgressPercent}%");
   engine.AccessControlUnitManager.UnitEnrollmentSucceeded +=
       (sender, e) => Console.WriteLine($"Enrolled: {e.UnitEndPoint}");
   engine.AccessControlUnitManager.UnitEnrollmentFailed +=
       (sender, e) => Console.WriteLine($"Failed: {e.UnitEndPoint}, {e.ActionDetails}");
   ```

2. Build an `AddAccessControlUnitInfo` with the unit's address, extension type, port, and credentials.

   ```csharp
   var unitInfo = new AddAccessControlUnitInfo(
       address: IPAddress.Parse("192.168.1.100"),
       extensionType: AccessControlExtensionType.CloudLink,
       port: 443,
       username: "admin",
       password: ToSecureString("admin-password"));
   ```

3. Call `EnrollAccessControlUnit` with the unit info and the access manager role guid. The return value indicates whether the request was sent, not whether enrollment succeeded.

   ```csharp
   bool requestSent = engine.AccessControlUnitManager
       .EnrollAccessControlUnit(unitInfo, accessManagerRoleGuid);
   ```

4. Wait for `UnitEnrollmentSucceeded` to fire. The system raises an `EntitiesAdded` event for the new `Unit` shortly after; resolve the entity through `engine.GetEntity<Unit>` once that event arrives.

5. Attach interface modules to the newly enrolled unit. See [Adding an interface module](#adding-an-interface-module-genericaccesscontrolinterface) earlier on this page for the construction details.

For HID VertX units running newer firmware, secure mode must be enabled, or FTP, Telnet, and SSH must be enabled on the controller's web page, before enrollment will succeed. The `AddAccessControlUnitInfo` constructor with the `secureMode` and `translatedHostIp` parameters covers this case.

## See also

- [About access control](platform-sdk-access-control): the access control hub.
- [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points): the location entities the unit's interface modules wire hardware to.
- [Door templates](platform-sdk-door-templates): templates project standardized hardware mappings (and other configuration) onto many doors at once.
- [Maps](platform-sdk-maps): placing access control units and doors on operator maps.
- [Web SDK access control](web-sdk-access-control): the Web SDK angle on access control units.
