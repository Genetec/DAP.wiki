# About access control

In Security Center, access control is a policy-and-hardware system that decides who can go where, when, and through which doors. The Platform SDK exposes it as four conceptual layers:

- **Identity**: `Cardholder` (the person), `CardholderGroup` (logical grouping), `Credential` (the token: card, PIN, biometric, mobile).
- **Locations**: `Door` (a barrier with two sides), `Area` (a logical space containing doors and other entities), `Elevator` and its `Floor` collection, plus `AccessPoint` for the per-side reader and sensor wiring.
- **Policy**: `AccessRule` ties cardholders or groups to a `Schedule` and a set of access points. `ThreatLevel` lets the system override door behavior temporarily.
- **Hardware**: an access control unit (the SDK class is `Unit`) hosts `InterfaceModule` boards. Each interface module wires physical readers, REX buttons, door sensors, and door locks to the door's logical access points.

Deny rules at an access point take precedence over grant rules at the same point. Outside a rule's schedule (or its `StartTime`/`EndTime` window), the rule does not grant access.

## Where to go next

- **Cardholder and credential lifecycle, status methods, builder workflow, credential requests**: see [About cardholders and credentials](platform-sdk-cardholders-and-credentials).
- **Doors, areas, elevators, and per-access-point wiring**: see [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points).
- **Access-rule creation, member management, schedule construction, twilight coverage**: see [About access rules and schedules](platform-sdk-access-rules-and-schedules).
- **Access control units, interface modules, and the peripheral type families**: see [About access control units and interface modules](platform-sdk-access-control-units).
- **Reusable door configuration applied to many doors at once**: see [Door templates](platform-sdk-door-templates).
- **Active and archived visitors, recreation of returning visitors**: see [Visitors](platform-sdk-visitors).
- **Mobile credentials**: see [Mobile credentials](platform-sdk-mobile-credentials).

## What if checks without the hardware

`Credential.HasAccess(DoorSide, DateTime)` and `Credential.HasAccess(Floor, DateTime)` evaluate, at a given moment, whether the credential currently grants access at a door side or to an elevator floor. This is the same evaluation the access control runtime performs when a card is presented, so SDK applications can validate rule setup without involving the reader.

## Threat levels

A `ThreatLevel` is a system-wide override that changes door behavior temporarily, typically during an incident. Activating a threat level on the system or on a specific area triggers configured `ActivationActions` (and matching `DeactivationActions` when the threat level is cleared).

`ThreatLevel.ActivateOnSystem()` activates the threat level across the entire system. `Activate(Guid area)` scopes the activation to one area. `Deactivate(Guid area)` and `DeactivateFromSystem()` clear the corresponding activation.

```csharp
ThreatLevel level = engine.GetEntity<ThreatLevel>(threatLevelGuid);

// Activate on a specific area, then clear when the incident ends.
level.Activate(areaGuid);
level.Deactivate(areaGuid);
```

Areas track their currently active threat level through `Area.ActiveThreatLevel` and their per-threat-level access-point group mappings through `Area.ThreatLevelMappings`.

## See also

- [About cardholders and credentials](platform-sdk-cardholders-and-credentials): cardholder and credential lifecycle in depth.
- [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points): the location entities and their per-access-point wiring.
- [About access rules and schedules](platform-sdk-access-rules-and-schedules): the policy and time-coverage layer.
- [About access control units and interface modules](platform-sdk-access-control-units): unit and interface-module construction.
- [Door templates](platform-sdk-door-templates): reusable door configuration projected across many doors.
- [Visitors](platform-sdk-visitors): active and archived visitor lifecycle.
- [Mobile credentials](platform-sdk-mobile-credentials): mobile credential issuance and lifecycle.
- [Privileges](platform-sdk-privileges): operator permissions and the privilege model.
