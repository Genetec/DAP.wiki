# About threat levels

A `ThreatLevel` is a system-wide override that the operator (or an SDK application) raises during an incident: a fire alarm, a building lockdown, an emergency drill, a hostile-event procedure. Activating a threat level fires a configured list of actions — locking perimeter doors, masking certain alarms, triggering recording boosts, sending notifications, anything wired into `ActivationActions`. Deactivating runs the matching `DeactivationActions`. Threat levels are not a door behavior or an access-control feature; they are an installation-wide event-and-action mechanism that *can* affect access control, video, alarms, and any other action the system supports.

## Activation and deactivation

A threat level can be activated on the entire system or scoped to a single area:

```csharp
ThreatLevel level = engine.GetEntity<ThreatLevel>(threatLevelGuid);

// System-wide.
level.ActivateOnSystem();
// ...
level.DeactivateFromSystem();

// Area-scoped.
level.Activate(areaGuid);
// ...
level.Deactivate(areaGuid);
```

System and area scopes are independent: a level activated on the system applies everywhere; a level activated on a specific area applies inside that area only. Multiple threat levels can be active simultaneously across different areas.

## Activation and deactivation actions

`ThreatLevel.ActivationActions` is the list of actions the system runs when the level is activated. `DeactivationActions` runs when the level is cleared. The actions are arbitrary system actions, not limited to access control. Typical wiring:

- Lock perimeter doors on the affected area.
- Boost recording quality on cameras in the area.
- Mask or suppress certain alarms for the duration.
- Send a notification to security operations.
- Run a macro that orchestrates several of the above.

The deactivation list is what undoes the change cleanly. Treat it as the inverse so the system returns to its pre-incident state when the threat level clears.

## Operator display

`ThreatLevel.Color` is the visual color used in Security Desk so operators can see the active level at a glance. Set it on the entity when configuring the level.

## How areas consume a threat level

Areas observe the active threat level through:

- `Area.ActiveThreatLevel` (read-only `Guid`): the threat level currently active on the area, if any.
- `Area.ThreatLevelMappings` (read+write `List<AccessPointGroupThreatLevelMapping>`): per-threat-level configuration that maps access point groups to specific behavior under each threat level.

The mappings are how an installation configures area-level differences without writing one big actions list. For example: under threat level "Lockdown," the perimeter access point group can be configured to refuse all credentials except those of security staff; under threat level "Drill," the same group might just log warnings.

## See also

- [About access control](platform-sdk-access-control): the access control hub. Areas reference active threat levels, and threat-level actions are commonly wired against access-control entities.
- [About alarms](platform-sdk-alarms): alarm masking and triggering are common targets of threat-level actions.
- [About video](platform-sdk-video): recording-boost and protection actions are common targets of threat-level actions.
- [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points): the area entity that consumes threat-level mappings.
