# About threat levels

A `ThreatLevel` is a system-wide override that the operator (or an SDK application) raises during an incident: a fire alarm, a building lockdown, an emergency drill, a hostile-event procedure. Activating a threat level fires a configured list of actions: locking perimeter doors, masking certain alarms, triggering recording boosts, sending notifications, anything wired into `ActivationActions`. Deactivating runs the matching `DeactivationActions`. Threat levels are not a door behavior or an access-control feature; they are an installation-wide event-and-action mechanism that *can* affect access control, video, alarms, and any other action the system supports.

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

System and area scopes are independent: a level activated on the system applies everywhere; a level activated on a specific area applies inside that area only. Multiple threat levels can be active simultaneously across different areas. These calls require the SDK engine to be connected. For area-scoped calls, pass the `Guid` of an `Area`; if the `Guid` does not resolve to an area, the call throws `SdkException` with `SdkError.UnableToRetrieveEntity`.

## Activation and deactivation actions

`ThreatLevel.ActivationActions` is the list of actions the system runs when the level is activated. `DeactivationActions` runs when the level is cleared. The actions are arbitrary system actions, not limited to access control. Typical wiring:

- Lock perimeter doors on the affected area.
- Boost recording quality on cameras in the area.
- Mask or suppress certain alarms for the duration.
- Send a notification to security operations.
- Run a macro that orchestrates several of the above.

The deactivation list is what undoes the change cleanly. Treat it as the inverse so the system returns to its pre-incident state when the threat level clears.

## Observing threat level changes

A connected SDK application is notified of threat level activation and deactivation through `Engine.EventReceived`. The event argument is an `EventReceivedEventArgs` that can be cast to `ThreatLevelActivatedEventArgs` or `ThreatLevelDeactivatedEventArgs`. Both expose `ThreatLevel` (the level that changed) and `Target` (where it applied: the system for a system-wide change, or the area for an area-scoped one).

```csharp
private void OnEventReceived(object sender, EventReceivedEventArgs e)
{
    if (e is ThreatLevelActivatedEventArgs activated)
    {
        Guid level = activated.ThreatLevel;
        Guid target = activated.Target;
    }
    else if (e is ThreatLevelDeactivatedEventArgs deactivated)
    {
        Guid level = deactivated.ThreatLevel;
        Guid target = deactivated.Target;
    }
}
```

For how to subscribe to and filter engine events, see [About events](platform-sdk-events).

## Operator display

`ThreatLevel.Color` is the visual color used in Security Desk so operators can see the active level at a glance. Set it on the entity when configuring the level.

## How areas consume a threat level

Areas observe the active threat level through:

- `Area.ActiveThreatLevel` (read-only `Guid`): the threat level currently active on the area, if any.
- `Area.ThreatLevelMappings` (read+write `List<AccessPointGroupThreatLevelMapping>`): per-threat-level action configuration for this area. Each mapping identifies a threat level through `ThreatLevelId` and provides `ActivationActions` and `DeactivationActions`.

The mappings are how an installation configures area-level differences without putting every response in the threat level's global action lists. For example, an area can run stronger lockdown actions for one threat level and lighter drill actions for another.

## See also

- [About access control](platform-sdk-access-control): Door locking and access policy, possible action targets.
- [About alarms](platform-sdk-alarms): Alarm triggering and masking, possible action targets.
- [About doors, areas, elevators, and access points](platform-sdk-doors-and-access-points): The `Area` entity reads `ActiveThreatLevel` and `ThreatLevelMappings`.
- [About video](platform-sdk-video): Recording boost and video protection, possible action targets.
