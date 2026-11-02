# About access control

In Security Center, access control is a policy-and-hardware system that decides who can go where, when, and through which doors. The Platform SDK exposes it as four conceptual layers:

- **Identity**: `Cardholder` (the person), `CardholderGroup` (logical grouping), `Credential` (the token: card, PIN, biometric, mobile).
- **Locations**: `Door` (a barrier with two sides), `Area` (a logical space containing doors and other entities), `Elevator` and its `Floor` collection, plus `AccessPoint` for the per-side reader and sensor wiring.
- **Policy**: `AccessRule` ties cardholders or groups to a `Schedule` and a set of access points.
- **Hardware**: an access control unit (the SDK class is `Unit`) hosts `InterfaceModule` boards. Each interface module wires physical readers, REX buttons, door sensors, and door locks to the door's logical access points.

Deny rules at an access point take precedence over grant rules at the same point. Outside a rule's schedule, the rule does not grant access. A temporary access rule (`AccessRuleType.Temporary`) adds a `StartTime`/`EndTime` activation window and grants no access outside it; a permanent rule is governed by its schedule alone.

## What if checks without the hardware

`Credential.HasAccess(Door.DoorSide, DateTime)` and `Credential.HasAccess(Floor, DateTime)` return an `AccessResult` reporting whether the credential's configured access rights grant access at a door side or an elevator floor at a given moment. Use them to validate rule setup, credential status, and schedule coverage without involving the reader.

The result reflects configuration, not the cardholder's current position in the system. Where antipassback is enforced, a result of `Granted` means the configuration allows access, not that the reader will grant it on the next presentation.

## See also

- [About cardholders and credentials](platform-sdk-cardholders-and-credentials): Cardholder and credential lifecycle, status methods, builder workflow, and credential requests.
- [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points): The location entities and their per-access-point wiring.
- [About access rules and schedules](platform-sdk-access-rules-and-schedules): Access-rule creation, member management, schedule construction, and twilight coverage.
- [About access control units and interface modules](platform-sdk-access-control-units): Unit and interface-module construction and peripheral types.
- [Door templates](platform-sdk-door-templates): Reusable door configuration applied to many doors at once.
- [Visitors](platform-sdk-visitors): Active and archived visitor lifecycle and recreation of returning visitors.
- [Mobile credentials](platform-sdk-mobile-credentials): Mobile credential issuance and lifecycle.
- [Privileges](platform-sdk-privileges): Operator permissions and the privilege model.
