# About access control units and interface modules

An *access control unit* is the controller that manages a set of doors. The Platform SDK exposes it through the `Unit` entity. A unit owns a collection of `Doors`, hosts a collection of `InterfaceModules` (the I/O boards that wire physical hardware to logical access points), reports input states for chassis-level alarms (`ACFailure`, `BatteryFailure`, `Tamper`), and belongs to an `AccessManagerRole`.

An *interface module* is one of the I/O boards installed under the unit (a Mercury LP series controller, a Honeywell PW board, a wireless lock gateway, and so on). Each interface module connects card readers, REX buttons, door sensors, door locks, buzzers, and other devices to the unit's logical access points.

## Common tasks

- [Enrolling a unit](platform-sdk-enrolling-an-access-control-unit): add a new access control unit to an `AccessManagerRole`.
- Attach interface modules: see "Adding an interface module" below.
- Read unit health: `IsOnline`, `IsRunning`, plus the chassis-input states `ACFailure`, `BatteryFailure`, `Tamper`.
- Move a unit to a different access manager role: `Engine.ActionManager.MoveAccessControlUnit(Unit unit, Role destinationRole)`.

## The Unit entity

The SDK class for the access control unit is `Unit` (in `Genetec.Sdk.Entities`).

```csharp
Unit unit = engine.GetEntity<Unit>(unitGuid);

Console.WriteLine(
    $"Unit at {unit.IPAddress}, firmware {unit.FirmwareVersion}");
Console.WriteLine($"Running: {unit.IsRunning}");
Console.WriteLine($"Doors: {unit.Doors.Count}");
Console.WriteLine($"Interface modules: {unit.InterfaceModules.Count}");
Console.WriteLine($"Extension: {unit.UnitExtensionType}");
```

A unit's parent role is `AccessManagerRole` (read-only). `UnitExtensionType` (read-only `AccessControlExtensionType`) reports which access-control extension the unit runs (for example, Synergis Cloud Link, SMC, or VertX). Identification (`SerialNumber`, `MacAddress`, `FirmwareVersion`) is read-only. Network properties (`IPAddress`, `TimeZone`) are read+write; the platform validates each property update independently (no atomic network-update method on `Unit`).

`Doors` lists the doors managed by the unit; `InterfaceModules` lists the I/O boards currently attached; `Devices` lists every device on the unit (readers, sensors, outputs).

Three chassis-level input states report alarm conditions: `ACFailure` (AC power loss), `BatteryFailure` (battery failure), and `Tamper` (tamper switch state). All three are `InputState` and read+write so applications can simulate the inputs in test environments. `IsRunning`, `IsOnline`, and the `IsOnlineChanged` event report runtime state. `UnitReplacementLastUpdate` reports the last hardware-swap event.

## Interface module model

Interface modules are organized hierarchically. The SDK exposes the structure through a small set of base classes:

- `AccessControlInterfaceBase`: the abstract root. Carries a `Guid` identifying the interface.
- `AccessControlInterfaceParentBase`: extends the base for *parent* interfaces, the controllers that connect to the unit through Ethernet or RS-485. Adds `IpAddress`, `Hostname`, `Port`, `Channel`, and a read-only `CustomSupervisedInputs` collection.
- `AccessControlInterfaceChildBase`: extends the base for *child* interfaces, the boards that hang off a parent through a bus.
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

// Configure connection and network settings through Properties.
// On GenericAccessControlInterface, settings such as channel and
// connection address are not strongly typed members.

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

## Strongly typed interface classes

Each supported interface module also has a dedicated class that exposes its settings as typed properties instead of dictionary entries. Parent controllers (subclasses of `AccessControlInterfaceParentBase`, such as `MercuryLP1502`) expose `IpAddress`, `Hostname`, `Port`, and `Channel`, along with the `CustomSupervisedInputs` collection described below. Child boards (subclasses of `AccessControlInterfaceChildBase`, such as `MercuryMR52`) and sub-child devices (subclasses of `AccessControlInterfaceSubChildBase`, which add `DoorLockNumber`) follow the same pattern. Each class has a public parameterless constructor. These classes are defined in `Genetec.Sdk.Entities.AccessControl.AccessControlInterfaces`, in its `AccessControlInterfaceParent`, `AccessControlInterfaceChild`, and `AccessControlInterfaceSubChild` namespaces.

These typed classes are not `GenericAccessControlInterface` instances, so you cannot pass them to `Unit.AddAccessControlInterfaces`. Persist them through the access-control peripherals builder from `Engine.EntityManager`:

```csharp
using Genetec.Sdk.Entities.AccessControl.AccessControlInterfaces.AccessControlInterfaceParent;
using Genetec.Sdk.Entities.AccessControl.AccessControlInterfaces.AccessControlInterfaceChild;

var controller = new MercuryLP1502
{
    IpAddress = IPAddress.Parse("192.168.1.50"),
    Port = 3001,
};

var mr52 = new MercuryMR52();

engine.EntityManager.GetAccessControlInterfacePeripheralsBuilder(unitGuid)
    .AddAccessControlBusInterface("Lobby controller", controller)
    .AddAccessControlChildInterface("MR52 (lobby door)", mr52, controller.Guid)
    .Build();
```

Use the typed classes for compile-time-checked network and connection settings, or `GenericAccessControlInterface` with `SetProperty` for a single construction class that covers every module type.

## The peripherals type enum

`AccessControlInterfacePeripheralsType` (in `Genetec.Sdk.Entities.AccessControl.AccessControlInterfaces`) is the family selector and covers Mercury LP/MP/EP series controllers, Mercury MR child boards, HID Mercury M-series children, Honeywell PW boards, PRO panels, and wireless lock ecosystems (AD300/AD400, Schlage NDE, Engage gateway, PIM400, SimonVoss, SmartHandle, Padlock, Cylinder, and others). Pick the value that matches the physical hardware being installed; the IDE will show the full set.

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

// Find a key by name and set its value. For LP1502, ChannelIpPort
// holds the controller's channel address as "ip:port".
AccessControlInterfaceProperty channelIpPortKey = controller.Properties.Keys
    .FirstOrDefault(k => k.PropertyName == "ChannelIpPort");

if (channelIpPortKey != null)
{
    controller.SetProperty(channelIpPortKey, value: "192.168.1.50:3001");
}
```

`AccessControlInterfaceProperty` carries `PropertyName` (string) and `PropertyType` (the runtime `Type`). The property has only an internal constructor; do not try to construct keys yourself. Read keys from the `Properties.Keys` collection and pass the existing key to `SetProperty`.

## Custom supervised inputs

Parent interfaces (`AccessControlInterfaceParentBase` subclasses) expose a `CustomSupervisedInputs` collection. Each entry is an `AccessControlInterfaceCustomSupervisedInput` describing a custom-supervised input's voltage thresholds and resistor configuration:

- `NormalLow`, `NormalHigh` (int): the analog range for the "normal" state.
- `ActiveLow`, `ActiveHigh` (int): the analog range for the "active" state.
- `ADLimitRow` (`AccessControlInterfaceADLimitRow`): the resistor-limit row identifying which supervised-input pattern this entry uses.

Custom supervised inputs let an installation map non-standard analog levels to the system's supervised-input states (normal, active, trouble, cut, short).

## See also

- [About access control](platform-sdk-access-control): The access control hub.
- [Enrolling a unit](platform-sdk-enrolling-an-access-control-unit): Standalone procedure for adding a new unit.
- [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points): The location entities and their per-access-point wiring.
- [Door templates](platform-sdk-door-templates): Reusable door configuration projected across many doors.
- [Maps](platform-sdk-maps): Placing entities on operator maps.
