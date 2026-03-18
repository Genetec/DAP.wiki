# The /action endpoint

The `/action` endpoint provides programmatic control over Security Center operations through method calls. Actions allow you to perform real-time operations like unlocking doors, starting recordings, sending notifications, controlling PTZ cameras, and managing intrusion areas.

## Overview

The `/action` endpoint uses the `q=` query syntax to call methods.

**HTTP Method:** POST

**Endpoint format:**
```http
POST /action?q=MethodName({arg1},{arg2})
```

**Key characteristics:**
- All operations use POST (not GET)
- Uses `q=` parameter for method calls
- Most methods return void (success indicated by `Status: "Ok"`)
- Multiple methods can be executed in a single request
- Method names are case-insensitive

> [!IMPORTANT]
> When using curl for POST requests, include the `Content-Length: 0` header since there is no request body. Without this header, curl will fail with HTTP 411 "Length Required" error. Other HTTP clients handle this automatically.

### Multiple method calls

Execute multiple actions in a single request by separating methods with commas:

```http
POST /action?q=UnlockDoor({door-guid}),StartRecording({camera-guid},00:05:00)
```

**Response with multiple results:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": []
  }
}
```

**Behavior:**
- Reduced network overhead (one HTTP request instead of multiple)
- Actions execute sequentially in the order specified
- If a method fails, the request returns immediately with `Rsp.Status: "Fail"` and remaining methods are not executed
- Earlier successful side effects are not rolled back

## Access control actions

### Door control

**Unlock a door:**
```http
POST /action?q=UnlockDoor({door-guid})
```
Unlocks the specified door.

**Parameters:**
- `door` (Guid): The door entity GUID to unlock

**Open a door (momentary unlock):**
```http
POST /action?q=Open({door-guid})
```
Momentarily unlocks the door, allowing one-time access.

**Parameters:**
- `door` (Guid): The door entity GUID to open momentarily

**Set door maintenance mode:**
```http
POST /action?q=SetMaintenanceModeOnDoor({door-guid},true)
```
Enables (`true`) or disables (`false`) maintenance mode on the door.

**Parameters:**
- `door` (Guid): The door entity GUID
- `maintenanceEnabled` (bool): `true` to enable maintenance mode, `false` to disable maintenance mode

**Set maintenance mode on entities:**
```http
POST /action?q=SetMaintenanceModeOnEntity({{door-guid1},{door-guid2}},true,true,00:00:00,Scheduled maintenance)
```
Enables or disables maintenance mode on one or more entities, with optional duration and reason.

**Parameters:**
- `entities` (IEnumerable<Guid>): List of entity GUIDs. Use `{guid}` for one entity, or `{{guid1},{guid2}}` for multiple entities.
- `maintenanceEnabled` (bool): `true` to enable maintenance mode, `false` to disable maintenance mode
- `isInfinite` (bool): `true` for indefinite maintenance, `false` to use the specified duration
- `duration` (TimeSpan): Maintenance duration (format: hours:minutes:seconds). Ignored when `isInfinite` is `true`
- `reason` (string): Maintenance reason text (URL encode if it contains spaces)

**Control door buzzer:**
```http
POST /action?q=SetBuzzerState({door-guid},true)
```
Activates (`true`) or deactivates (`false`) the door buzzer.

**Parameters:**
- `door` (Guid): The door entity GUID
- `active` (bool): `true` to sound the buzzer, `false` to silence the buzzer

**Override locking schedule:**
```http
POST /action?q=OverrideLockingScheduleOnDoor({door-guid},true,2025-01-15T08:00:00Z,2025-01-15T18:00:00Z)
```
Temporarily unlocks (`true`) or locks (`false`) a door during the specified time period (start/end DateTime in UTC).

**Parameters:**
- `door` (Guid): The door entity GUID
- `isUnlocking` (bool): `true` to unlock the door during the time period, `false` to lock the door
- `startTime` (DateTime): The start time for the override (UTC)
- `endTime` (DateTime): The end time for the override (UTC)

**Override locking schedule by relative duration:**
```http
POST /action?q=OverrideLockingScheduleOnDoor({door-guid},true,Hour,4)
```
Temporarily unlocks (`true`) or locks (`false`) a door for a duration that starts when the action runs.

**Parameters:**
- `door` (Guid): The door entity GUID
- `isUnlocking` (bool): `true` to unlock the door during the override, `false` to lock the door
- `relativeTimeUnit` (SdkRelativeTimeUnit enum): The duration unit. Use `Hour`, `Minute`, or `Day`
- `relativeTimeValue` (int): The number of `relativeTimeUnit` units to apply

**Override floor locking schedule:**
```http
POST /action?q=OverrideLockingScheduleOnFloor({elevator-guid},{floor-guid},true,false,2025-01-15T08:00:00Z,2025-01-15T18:00:00Z)
```
Temporarily unlocks (`true`) or locks (`false`) a floor during the specified time period (start/end DateTime in UTC).

**Parameters:**
- `elevator` (Guid): The elevator entity GUID
- `floor` (Guid): The floor entity GUID
- `isUnlocking` (bool): `true` to unlock the floor during the time period, `false` to lock the floor
- `isAllFloors` (bool): `true` to apply the override to all floors on the elevator, `false` to apply it only to the specified floor
- `startTime` (DateTime): The start time for the override (UTC)
- `endTime` (DateTime): The end time for the override (UTC)

**Override floor locking schedule by relative duration:**
```http
POST /action?q=OverrideLockingScheduleOnFloor({elevator-guid},{floor-guid},true,false,Hour,4)
```
Temporarily unlocks (`true`) or locks (`false`) a floor for a duration that starts when the action runs.

**Parameters:**
- `elevator` (Guid): The elevator entity GUID
- `floor` (Guid): The floor entity GUID
- `isUnlocking` (bool): `true` to unlock the floor during the override, `false` to lock the floor
- `isAllFloors` (bool): `true` to apply the override to all floors on the elevator, `false` to apply it only to the specified floor
- `relativeTimeUnit` (SdkRelativeTimeUnit enum): The duration unit. Use `Hour`, `Minute`, or `Day`
- `relativeTimeValue` (int): The number of `relativeTimeUnit` units to apply

**Monitoring action results:** To monitor door state changes and access events in real-time after executing door actions, see the [Events and Alarms Guide](web-sdk-events-and-alarms) for event subscription details.

### Emergency door operations

**Emergency grant REX:**
```http
POST /action?q=EmergencyDoorGrantRex({door-guid},{unit-guid})
```
Grants emergency REX (Request to Exit) for the specified door on the unit.

**Parameters:**
- `doorId` (Guid): The emergency door entity GUID
- `unitId` (Guid): The access control unit GUID controlling the emergency door

**Emergency unlock postpone:**
```http
POST /action?q=EmergencyDoorUnlockPostpone({door-guid},{unit-guid})
```
Postpones emergency unlock for the specified door.

**Parameters:**
- `doorId` (Guid): The emergency door entity GUID
- `unitId` (Guid): The access control unit GUID controlling the emergency door

**Emergency door reset:**
```http
POST /action?q=EmergencyDoorReset({door-guid},{unit-guid})
```
Resets the emergency state for the specified door.

**Parameters:**
- `doorId` (Guid): The emergency door entity GUID
- `unitId` (Guid): The access control unit GUID controlling the emergency door

**Emergency keep alive:**
```http
POST /action?q=EmergencyDoorKeepAlive({door-guid},{unit-guid})
```
Sends a keep-alive signal to maintain the emergency door state.

**Parameters:**
- `doorId` (Guid): The emergency door entity GUID
- `unitId` (Guid): The access control unit GUID controlling the emergency door

### Area and people count management

**Reset people count:**
```http
POST /action?q=ResetPeopleCount({area-guid})
```
Resets the people count for the specified area to zero.

**Parameters:**
- `area` (Guid): The area entity GUID to reset the people count for

**Modify people count:**
```http
POST /action?q=ModifyPeopleCount({area-guid},{cardholder-guid},true)
```
Adjusts area occupancy count based on cardholder access: `true` for entry, `false` for exit.

**Parameters:**
- `area` (Guid): The area entity GUID
- `cardholder` (Guid): The cardholder entity GUID
- `inAccess` (bool): `true` to simulate an in access (increment count), `false` to simulate an out access (decrement count)

**Forgive antipassback violation:**
```http
POST /action?q=ForgiveAntipassback({cardholder-guid})
```
Clears antipassback violation for the specified cardholder.

**Parameters:**
- `entity` (Guid): The cardholder or cardholder group entity GUID to forgive antipassback violation for

### Output control

**Trigger output:**
```http
POST /action?q=TriggerOutput({output-guid},{behavior-guid})
```
Activates the specified output using the defined behavior.

**Parameters:**
- `output` (Guid): The output device entity GUID
- `outputBehavior` (Guid): The output behavior entity GUID to apply

### Access point shunting

**Shunt access point device:**
```http
POST /action?q=ShuntAccessPointDevice({access-point-guid},true)
```
Shunts (`true`) or unshunts (`false`) the specified access point device. Shunting temporarily disables a device (sensor, reader, or REX) so it does not generate events.

**Parameters:**
- `accessPoint` (Guid): The access point entity GUID
- `shunt` (bool): `true` to shunt the device, `false` to unshunt the device

**Shunt access point group inputs:**
```http
POST /action?q=ShuntAccessPointGroupInputs(true,{{access-point-group-guid1},{access-point-group-guid2}})
```
Shunts (`true`) or unshunts (`false`) input devices across one or more access point groups.

**Parameters:**
- `shunt` (bool): `true` to shunt the inputs, `false` to unshunt them
- `accessPointGroupIds` (IEnumerable<Guid>): List of access point group entity GUIDs. Use `{guid}` for one group, or `{{guid1},{guid2}}` for multiple groups.
- `accessPointTypeFilter` (AccessPointType enum, optional): Filter to shunt only a specific input type. Possible values: `None` (default, all types), `CardReader`, `Rex`, `DoorSensor`

---

## Video actions

### Recording control

**Start recording:**
```http
POST /action?q=StartRecording({camera-guid},00:10:00,false)
```
Starts manual recording on the camera for the specified duration (TimeSpan format: hours:minutes:seconds). Third parameter: `true` to lock the recording (prevents automatic deletion), `false` for normal recording.

**Parameters:**
- `camera` (Guid): The camera entity GUID to start recording on
- `recordingLength` (TimeSpan): The desired recording duration (format: hours:minutes:seconds, e.g., 00:10:00 for 10 minutes)
- `locked` (bool): `true` to lock the recording (prevents automatic deletion, sets recording state to LockedOn), `false` for normal recording (sets recording state to On)

> [!NOTE]
> If the camera's recording mode is configured as Off in the archiver role, the recording request is silently ignored. When `locked` is `true`, the recording cannot be stopped by a Security Desk user until the requested duration has elapsed. If multiple recording requests overlap, the archiver continues recording until all requested durations have expired.

**Start recording on a specific archiver:**
```http
POST /action?q=StartRecording({camera-guid},00:10:00,false,{archiver-role-guid})
```
Starts manual recording on a specific archiver role instead of the camera's default archiver.

**Parameters:**
- `camera` (Guid): The camera entity GUID to start recording on
- `recordingLength` (TimeSpan): The desired recording duration (format: hours:minutes:seconds)
- `locked` (bool): `true` to lock the recording, `false` for normal recording
- `targetedRole` (Guid): The archiver role entity GUID to record on

**Stop recording:**
```http
POST /action?q=StopRecording({camera-guid})
```
Immediately stops manual recording on the camera.

**Parameters:**
- `camera` (Guid): The camera entity GUID to stop recording on

**Stop recording on a specific archiver:**
```http
POST /action?q=StopRecording({camera-guid},{archiver-role-guid})
```
Stops recording on a specific archiver role.

**Parameters:**
- `camera` (Guid): The camera entity GUID to stop recording on
- `targetedRole` (Guid): The archiver role entity GUID to stop recording on

### Camera bookmarks

**Add camera bookmark:**
```http
POST /action?q=AddCameraBookmark({camera-guid},2025-01-15T10:30:00Z,Incident at front door)
```
Creates a bookmark at the specified timestamp with a description. **Important:** DateTime MUST be UTC (throws exception if not UTC).

**Parameters:**
- `cameraGuid` (Guid): The camera entity GUID
- `bookmarkTimestamp` (DateTime): The timestamp for the bookmark (MUST be UTC, DateTime.Kind must be DateTimeKind.Utc)
- `description` (string): The description text for the bookmark

**Edit bookmark:**
```http
POST /action?q=EditCameraBookmark({camera-guid},2025-01-15T10:30:00Z,Updated description)
```
Updates the description of an existing bookmark at the specified timestamp.

**Parameters:**
- `cameraGuid` (Guid): The camera entity GUID
- `bookmarkTimestamp` (DateTime): The timestamp of the existing bookmark (MUST be UTC, DateTime.Kind must be DateTimeKind.Utc)
- `description` (string): The new description text for the bookmark

**Delete bookmark:**
```http
POST /action?q=DeleteCameraBookmark({camera-guid},2025-01-15T10:30:00Z)
```
Removes the bookmark at the specified timestamp.

**Parameters:**
- `cameraGuid` (Guid): The camera entity GUID
- `bookmarkTimestamp` (DateTime): The timestamp of the bookmark to delete (MUST be UTC, DateTime.Kind must be DateTimeKind.Utc)

### PTZ camera control

**Send PTZ command:**
```http
POST /action?q=SendPtzCommand({camera-guid},StartPanTilt,-50,0)
```

**Common PTZ commands:**

**Pan/Tilt Control:**
- `StartPanTilt` - Start pan/tilt movement (parameter1: horizontal speed -100 to 100, parameter2: vertical speed -100 to 100)
- `StopPanTilt` - Stop pan/tilt movement

**Zoom Control:**
- `StartZoom` - Start zooming (parameter1: zoom speed, negative = zoom out, positive = zoom in)
- `StopZoom` - Stop zooming

**Focus Control:**
- `StartFocus` - Start focus adjustment (parameter1: focus direction, negative = near, positive = far)
- `StopFocus` - Stop focus adjustment

**Iris Control:**
- `StartIris` - Start iris adjustment (parameter1: iris direction, negative = close, positive = open)
- `StopIris` - Stop iris adjustment

**Preset Control:**
- `GoToPreset` - Move to preset position (parameter1: preset number)
- `SetPreset` - Save current position as preset (parameter1: preset number)
- `ClearPreset` - Delete a preset (parameter1: preset number)
- `Home` - Return to home position

**Pattern and Tour Control:**
- `StartPattern` - Start recording a pattern
- `StopPattern` - Stop recording a pattern
- `RunPattern` - Execute a saved pattern (parameter1: pattern number)
- `ClearPattern` - Delete a pattern (parameter1: pattern number)
- `StartPresetTour` - Start a preset tour (parameter1: tour number)
- `StopPresetTour` - Stop current preset tour

**Examples:**
```http
# Pan left at 50% speed
POST /action?q=SendPtzCommand({camera-guid},StartPanTilt,-50,0)

# Zoom in at 75% speed
POST /action?q=SendPtzCommand({camera-guid},StartZoom,75,0)

# Go to preset 5
POST /action?q=SendPtzCommand({camera-guid},GoToPreset,5,0)

# Return to home position
POST /action?q=SendPtzCommand({camera-guid},Home,0,0)

# Focus far
POST /action?q=SendPtzCommand({camera-guid},StartFocus,50,0)

# Stop all movement
POST /action?q=SendPtzCommand({camera-guid},StopPanTilt,0,0)
```

**Parameters:**
- `camera` (Guid): The PTZ camera entity GUID
- `commandType` (PtzCommandType enum): The PTZ command to execute. Possible values: `StartPanTilt`, `StopPanTilt`, `StartZoom`, `StopZoom`, `StartFocus`, `StopFocus`, `StartIris`, `StopIris`, `GoToPreset`, `SetPreset`, `ClearPreset`, `Home`, `StartPattern`, `StopPattern`, `RunPattern`, `ClearPattern`, `StartPresetTour`, `StopPresetTour` (case-insensitive)
- `parameter1` (int): Command-specific parameter - for `StartPanTilt`: horizontal speed (-100 to 100), for `StartZoom`/`StartFocus`/`StartIris`: speed/direction (negative values reverse direction), for preset/pattern commands: preset or pattern number
- `parameter2` (int): Command-specific parameter - for `StartPanTilt`: vertical speed (-100 to 100), for most other commands: 0 or unused

### Video protection

**Add video protection:**
```http
# Protect single camera
POST /action?q=AddVideoProtection({camera-guid},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)

# Protect multiple cameras at once
POST /action?q=AddVideoProtection({{camera1},{camera2},{camera3}},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)
```
Protects video footage from automatic deletion. Parameters: camera GUID(s), start time (UTC), end time (UTC), protection duration (TimeSpan: days.hours:minutes:seconds).

**Parameters:**
- `cameraGuids` (IEnumerable<Guid>): List of camera entity GUIDs to protect. Use `{guid}` for one camera, or `{{guid1},{guid2}}` for multiple cameras.
- `startTime` (DateTime): The start time of the video sequence to protect (UTC, DateTimeKind.Utc or DateTimeKind.Local)
- `endTime` (DateTime): The end time of the video sequence to protect (UTC, DateTimeKind.Utc or DateTimeKind.Local)
- `duration` (TimeSpan): The duration for which the video should be protected (format: days.hours:minutes:seconds, e.g., 365.00:00:00 for 1 year). Minimum duration is 1 day. Use TimeSpan.MaxValue to protect indefinitely

> [!NOTE]
> `startTime` must be before or equal to `endTime`, and `endTime` cannot be in the future. DateTime values must include timezone information (for example, the `Z` suffix for UTC). A DateTime without timezone information is rejected.

**Remove video protection:**
```http
# Remove protection from single camera
POST /action?q=RemoveVideoProtection({camera-guid},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)

# Remove protection from multiple cameras
POST /action?q=RemoveVideoProtection({{camera1},{camera2}},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)
```
Removes video protection from the specified time range. Accepts single or multiple camera GUIDs.

**Parameters:**
- `cameraGuids` (IEnumerable<Guid>): List of camera entity GUIDs to unprotect. Use `{guid}` for one camera, or `{{guid1},{guid2}}` for multiple cameras.
- `startTime` (DateTime): The start time of the video sequence to unprotect (UTC)
- `endTime` (DateTime): The end time of the video sequence to unprotect (UTC)
- `duration` (TimeSpan): The protection duration to remove (format: days.hours:minutes:seconds)

> [!NOTE]
> Protection is not removed immediately. As a security measure, the video remains protected for 24 hours before protection is dropped. After that, the video is deleted according to the archiver role's automatic cleanup schedule.

---

## Intrusion actions

### Area control

**Arm intrusion area:**
```http
POST /action?q=ArmIntrusionArea({area-guid},ArmingData(Master,DefaultDelay,00:05:00,Normal))
```
Arms the intrusion area with custom arming configuration.

**Parameters:**
- `area-guid` (Guid): The intrusion area entity GUID
- `armingData` (ArmingData): Arming configuration object with the following constructor parameters:
  - `scope` (ArmScope enum): `Master` or `Perimeter` - defines the arming scope
  - `timing` (ArmTiming enum): `Instant`, `DefaultDelay`, or `CustomDelay` - defines when the area will arm
  - `customDelay` (TimeSpan): Custom delay duration (e.g., `00:05:00` for 5 minutes) - only used when timing is `CustomDelay`
  - `type` (ArmType enum): `Normal`, `Forced`, or `Bypass` - defines the arming type

**Examples:**
```http
# Instant master arm
POST /action?q=ArmIntrusionArea({area-guid},ArmingData(Master,Instant,00:00:00,Normal))

# Delayed perimeter arm with default delay
POST /action?q=ArmIntrusionArea({area-guid},ArmingData(Perimeter,DefaultDelay,00:00:00,Normal))

# Custom delay master arm (5 minute delay)
POST /action?q=ArmIntrusionArea({area-guid},ArmingData(Master,CustomDelay,00:05:00,Normal))

# Forced master arm with instant timing
POST /action?q=ArmIntrusionArea({area-guid},ArmingData(Master,Instant,00:00:00,Forced))

# Bypass and arm perimeter with custom delay
POST /action?q=ArmIntrusionArea({area-guid},ArmingData(Perimeter,CustomDelay,00:02:00,Bypass))
```

**Disarm intrusion area:**
```http
POST /action?q=DisarmIntrusionArea({area-guid})
```
Disarms the specified intrusion area.

**Parameters:**
- `intrusionArea` (Guid): The intrusion area entity GUID to disarm

**Postpone arming:**
```http
POST /action?q=PostponeIntrusionAreaArming({area-guid},00:05:00)
```
Postpones arming for the specified duration (5 minutes in this example).

**Parameters:**
- `intrusionArea` (Guid): The intrusion area entity GUID
- `postponeDelay` (TimeSpan): The delay duration to postpone arming (format: hours:minutes:seconds, e.g., 00:05:00 for 5 minutes)

**Cancel postponed arming:**
```http
POST /action?q=CancelPostponeIntrusionAreaArming({area-guid},00:05:00)
```
Cancels a previously scheduled postponement that used the same delay value.

**Parameters:**
- `intrusionArea` (Guid): The intrusion area entity GUID
- `postponeDelay` (TimeSpan): The postponement duration to cancel (format: hours:minutes:seconds)

### Alarm management

**Trigger intrusion alarm:**
```http
POST /action?q=TriggerIntrusionAreaAlarm({area-guid})
```
Manually triggers an intrusion alarm for the specified area.

**Parameters:**
- `intrusionArea` (Guid): The intrusion area entity GUID to trigger alarm on

**Silence intrusion alarm:**
```http
POST /action?q=SilenceIntrusionAreaAlarm({area-guid})
```
Silences the audible alarm while keeping the alarm active in the system.

**Parameters:**
- `intrusionArea` (Guid): The intrusion area entity GUID to silence alarm on

**Acknowledge intrusion alarm:**
```http
POST /action?q=AcknowledgeIntrusionAreaAlarm({area-guid})
```
Acknowledges and clears the intrusion alarm.

**Parameters:**
- `intrusionArea` (Guid): The intrusion area entity GUID to acknowledge alarm on

### Input device management

**Bypass intrusion input:**
```http
POST /action?q=BypassIntrusionInputDevice({input-guid})
```
Bypasses an intrusion input device (sensor/contact), allowing the area to be armed while the device is offline or malfunctioning.

**Parameters:**
- `intrusionInputDevice` (Guid): The intrusion input device entity GUID to bypass

**Clear input bypass:**
```http
POST /action?q=ClearIntrusionInputDeviceBypass({input-guid})
```
Removes the bypass from an intrusion input device, returning it to normal operation.

**Parameters:**
- `intrusionInputDevice` (Guid): The intrusion input device entity GUID to clear bypass from

### Zone control

**Arm zone:**
```http
POST /action?q=ArmZone({zone-guid})
```
Arms a specific intrusion zone.

**Parameters:**
- `zoneId` (Guid): The intrusion zone entity GUID to arm

**Disarm zone:**
```http
POST /action?q=DisarmZone({zone-guid})
```
Disarms a specific intrusion zone.

**Parameters:**
- `zoneId` (Guid): The intrusion zone entity GUID to disarm

**Arm all area zones:**
```http
POST /action?q=ArmAreaZones({area-guid})
```
Arms all zones within the specified intrusion area.

**Parameters:**
- `areaId` (Guid): The intrusion area entity GUID whose zones will be armed

**Disarm all area zones:**
```http
POST /action?q=DisarmAreaZones({area-guid})
```
Disarms all zones within the specified intrusion area.

**Parameters:**
- `areaId` (Guid): The intrusion area entity GUID whose zones will be disarmed

---

## Security Desk actions

### Notifications

**Send message to Security Desk user:**
```http
POST /action?q=SendMessage({user-guid},Alert: Door left open,30)
```
Displays a message to the Security Desk user for the specified duration in seconds (30 seconds in this example).

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID receiving the message
- `message` (string): The message text to display
- `timeout` (int): The timeout in seconds (0 means no timeout, message stays until user closes it)

> [!NOTE]
> If `timeout` is omitted, the message auto-dismisses after 10 seconds. Pass `0` to keep the message until the user closes it.

**Send email:**
```http
POST /action?q=SendEmail({user-guid},Alert message body)
```
Sends an email to the specified recipient with a message body.

**Parameters:**
- `recipient` (Guid): The user, user group, cardholder, cardholder group, or visitor entity GUID to send email to
- `message` (string): The email message content

**Send email to address directly:**
```http
POST /action?q=SendEmail(admin@example.com,Alert notification)
```
Sends email directly to an email address (bypasses user lookup).

**Parameters:**
- `recipient` (string): The email address to send to (must be a valid email address)
- `message` (string): The email message content

**Play sound:**
```http
POST /action?q=PlaySound({user-guid},{sound-file-guid})
```
Plays the specified sound file on the user's Security Desk instance.

**Parameters:**
- `recipientId` (Guid): The user or user group entity GUID to play the sound to
- `soundFileId` (Guid): The sound file entity GUID to play

### Display control

**Display entity in Security Desk:**
```http
POST /action?q=DisplayEntityInSecurityDesk({user-guid},{entity-guid},true)
```
Displays an entity (camera, door, etc.) in the user's Security Desk. Third parameter: `true` to force display (overrides current tile), `false` to display only if tile is available.

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID to send the action to
- `entity` (Guid): The entity GUID to be displayed (camera, door, etc.)
- `forceDisplay` (bool): `true` to force display in a tile (overrides current content), `false` to display only in a free tile

**Display with audio:**
```http
POST /action?q=DisplayEntityInSecurityDesk({user-guid},{entity-guid},true,true)
```
Displays entity with audio enabled. Fourth parameter: `true` enables audio, `false` disables audio.

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID to send the action to
- `entity` (Guid): The entity GUID to be displayed
- `forceDisplay` (bool): `true` to force display in a tile, `false` to display only in a free tile
- `enableAudio` (bool): `true` to automatically enable audio for cameras that support it, `false` to disable audio

**Display to multiple users:**
```http
POST /action?q=DisplayEntityInSecurityDesk({{user1},{user2}},{{camera1},{camera2}},true)
```
Displays multiple entities to multiple users simultaneously.

**Parameters:**
- `recipients` (IEnumerable<Guid>): List of user or user group entity GUIDs to send the action to (for multiple values, use `{{guid1},{guid2}}`)
- `entities` (IEnumerable<Guid>): List of entity GUIDs to be displayed (for multiple values, use `{{guid1},{guid2}}`)
- `forceDisplay` (bool): `true` to force display in tiles, `false` to display only in free tiles

### Tile and monitor management

**Get tile content:**
```http
POST /action?q=GetTile(1,5)
```
Retrieves the content of tile 5 on monitor 1. Returns the tile's XML content.

**Parameters:**
- `monitorId` (int): The monitor's logical ID
- `tileId` (int): The tile number to get content from

**Display XML in tile:**
```http
POST /action?q=DisplayInTile(1,5,<xmlContent>,true)
```
Displays custom XML content in tile 5 on monitor 1. Fourth parameter: `true` to force display.

**Parameters:**
- `monitorId` (int): The monitor's logical ID
- `tileId` (int): The tile number in which the content should be displayed
- `xmlContent` (string): The content to be displayed in XML format
- `forceDisplay` (bool): `true` to force display (switches to an existing/new Monitoring page if needed), `false` to display only if the active page can accommodate it

> [!NOTE]
> If `tileId` is omitted, the content is displayed in the first available tile. Omitting `forceDisplay` is equivalent to `false`.
> URL-encode XML characters in `xmlContent` (for example, `<` as `%3C`, `>` as `%3E`, `&` as `%26`).

**Clear tile:**
```http
POST /action?q=ClearTile(1,5)
```
Clears the content of tile 5 on monitor 1.

**Parameters:**
- `monitorId` (int): The monitor's logical ID
- `tileId` (int): The tile number to be cleared

**Clear all tasks on monitor:**
```http
POST /action?q=ClearTasksOnMonitor(1)
```
Clears all active tasks from monitor 1.

**Parameters:**
- `monitorId` (int): The monitor ID to clear tasks from

**Send user task to monitor:**
```http
POST /action?q=SendUserTaskToMonitor(1,{task-guid})
```
Sends a user task to monitor 1 for display.

**Parameters:**
- `monitorId` (int): The monitor ID to send the user task to
- `userTaskId` (Guid): The user task entity GUID to display on the monitor

### Stream control

**Show original streams:**
```http
POST /action?q=ShowOriginalStreamsForAllTiles({user-guid})
```
Switches all tiles to display original (non-protected) video streams for the specified user.

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID to send the action to

**Show original streams to multiple users:**
```http
POST /action?q=ShowOriginalStreamsForAllTiles({{user1},{user2}})
```
Switches multiple users to original streams.

**Parameters:**
- `recipients` (IEnumerable<Guid>): List of user or user group entity GUIDs to send the action to (for multiple values, use `{{guid1},{guid2}}`)

**Show protected streams:**
```http
POST /action?q=ShowProtectedStreamsForAllTiles({user-guid})
```
Switches all tiles to display protected video streams for the specified user.

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID to send the action to

**Show protected streams to multiple users:**
```http
POST /action?q=ShowProtectedStreamsForAllTiles({{user1},{user2}})
```
Switches multiple users to protected streams.

**Parameters:**
- `recipients` (IEnumerable<Guid>): List of user or user group entity GUIDs to send the action to (for multiple values, use `{{guid1},{guid2}}`)

### Analog monitor control

**Display on analog monitor:**
```http
POST /action?q=DisplayOnAnalogMonitor({monitor-guid},{entity-guid})
```
Displays an entity on the specified analog monitor.

**Parameters:**
- `analogMonitor` (Guid): The analog monitor entity GUID
- `entity` (Guid): The camera or sequence entity GUID to display

**Remove from analog monitor:**
```http
POST /action?q=RemoveFromAnalogMonitor({monitor-guid})
```
Clears the content from the specified analog monitor.

**Parameters:**
- `analogMonitor` (Guid): The analog monitor entity GUID to clear

---

## System actions

### Macro control

**Start macro:**
```http
POST /action?q=StartMacro({macro-guid})
```
Starts execution of the specified macro.

**Parameters:**
- `macroId` (Guid): The macro entity GUID to start

**Stop macro:**
```http
POST /action?q=StopMacro({execution-id})
```
Stops a currently running macro using its execution ID.

**Parameters:**
- `executionId` (Guid): The instance GUID of the running macro execution to abort

### Action plan execution

**Execute action plan:**
```http
POST /action?q=ExecuteActionPlan({action-plan-guid})
```
Executes the specified action plan, triggering all configured actions in sequence.

**Parameters:**
- `actionPlan` (Guid): The action plan entity GUID to execute

### Custom action execution

**Send custom action:**
```http
POST /action?q=SendCustomAction({descriptor-guid},{{entity-guid1},{entity-guid2}},payload text)
```
Executes a custom action on one or more recipient entities.

**Parameters:**
- `descriptorGuid` (Guid): The custom action type descriptor GUID
- `recipients` (List<Guid>): List of entity GUIDs on which the custom action should be executed. Use `{{guid1},{guid2}}` for multiple recipients. Must contain at least one recipient.
- `payload` (string): The action payload (cannot be empty, URL encode if it contains spaces)

### Custom alarm acknowledgement

**Custom acknowledge alarm:**
```http
POST /action?q=CustomAcknowledgeAlarm({alarm-guid},{ack-reason},{instance-id})
```
Acknowledges an alarm instance with a custom acknowledgement reason code.

**Parameters:**
- `alarm` (Guid): The alarm entity GUID
- `ackReason` (int): Custom acknowledgement reason code
- `alarmInstanceId` (int): The alarm instance ID to acknowledge

### Report distribution

**Email report:**
```http
POST /action?q=EmailReport({user-guid},{task-guid},Pdf)
```
Emails a report to the specified user. Third parameter: export type (`Pdf`, `Excel`).

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID to email the report to
- `userTask` (Guid): The report task entity GUID
- `exportType` (ReportExportType enum): The export format. Possible values: `Pdf`, `Excel` (case-insensitive)

**Email report to multiple users:**
```http
POST /action?q=EmailReport({{user1},{user2}},{task-guid},Pdf)
```
Emails a report to multiple users.

**Parameters:**
- `recipients` (IEnumerable<Guid>): List of user or user group entity GUIDs to email the report to (for multiple values, use `{{guid1},{guid2}}`)
- `userTask` (Guid): The report task entity GUID
- `exportType` (ReportExportType enum): The export format. Possible values: `Pdf`, `Excel`

---

## LPR actions

### LPR protection

**Protect LPR hit:**
```http
POST /action?q=ProtectHit({hit-guid},{source-guid},2025-01-15T10:30:00Z)
```
Protects an LPR hit from automatic deletion forever.

**Parameters:**
- `hitId` (Guid): The LPR hit entity GUID
- `sourceId` (Guid): The source entity GUID (e.g., LPR unit ID, patroller ID)
- `hitTimestampUtc` (DateTime): The hit timestamp in UTC

**Protect hit with duration:**
```http
POST /action?q=ProtectHit({hit-guid},{source-guid},2025-01-15T10:30:00Z,365)
```
Protects an LPR hit for the specified number of days (365 days in this example).

**Parameters:**
- `hitId` (Guid): The LPR hit entity GUID
- `sourceId` (Guid): The source entity GUID (e.g., LPR unit ID, patroller ID)
- `hitTimestampUtc` (DateTime): The hit timestamp in UTC
- `days` (ushort): Number of days to protect (e.g., 365 for one year)

**Protect hit with detailed duration:**
```http
POST /action?q=ProtectHit({hit-guid},{source-guid},2025-01-15T10:30:00Z,30,6,1)
```
Protects an LPR hit for 1 year, 6 months, and 30 days.

**Parameters:**
- `hitId` (Guid): The LPR hit entity GUID
- `sourceId` (Guid): The source entity GUID (e.g., LPR unit ID, patroller ID)
- `hitTimestampUtc` (DateTime): The hit timestamp in UTC
- `days` (ushort): Number of days to protect (e.g., 30)
- `months` (ushort): Number of months to protect (e.g., 6)
- `years` (ushort): Number of years to protect (e.g., 1)

**Unprotect LPR hit:**
```http
POST /action?q=UnprotectHit({hit-guid},{source-guid},2025-01-15T10:30:00Z)
```
Removes protection from an LPR hit, allowing automatic deletion.

**Parameters:**
- `hitId` (Guid): The LPR hit entity GUID
- `sourceId` (Guid): The source entity GUID (e.g., LPR unit ID, patroller ID)
- `hitTimestampUtc` (DateTime): The hit timestamp in UTC

**Protect LPR read:**
```http
POST /action?q=ProtectRead({read-guid},{source-guid},2025-01-15T10:30:00Z)
```
Protects an LPR read from automatic deletion forever.

**Parameters:**
- `readId` (Guid): The LPR read entity GUID
- `sourceId` (Guid): The source entity GUID (e.g., LPR unit ID, patroller ID)
- `readTimestampUtc` (DateTime): The read timestamp in UTC

**Protect read with duration:**
```http
POST /action?q=ProtectRead({read-guid},{source-guid},2025-01-15T10:30:00Z,365)
```
Protects an LPR read for the specified number of days.

**Parameters:**
- `readId` (Guid): The LPR read entity GUID
- `sourceId` (Guid): The source entity GUID (e.g., LPR unit ID, patroller ID)
- `readTimestampUtc` (DateTime): The read timestamp in UTC
- `days` (ushort): Number of days to protect

**Protect read with detailed duration:**
```http
POST /action?q=ProtectRead({read-guid},{source-guid},2025-01-15T10:30:00Z,30,6,1)
```
Protects an LPR read for 1 year, 6 months, and 30 days.

**Parameters:**
- `readId` (Guid): The LPR read entity GUID
- `sourceId` (Guid): The source entity GUID (e.g., LPR unit ID, patroller ID)
- `readTimestampUtc` (DateTime): The read timestamp in UTC
- `days` (ushort): Number of days to protect (e.g., 30)
- `months` (ushort): Number of months to protect (e.g., 6)
- `years` (ushort): Number of years to protect (e.g., 1)

**Unprotect LPR read:**
```http
POST /action?q=UnprotectRead({read-guid},{source-guid},2025-01-15T10:30:00Z)
```
Removes protection from an LPR read.

**Parameters:**
- `readId` (Guid): The LPR read entity GUID
- `sourceId` (Guid): The source entity GUID (e.g., LPR unit ID, patroller ID)
- `readTimestampUtc` (DateTime): The read timestamp in UTC

**Trigger read on LPR unit:**
```http
POST /action?q=TriggerReadOnLprUnit({device-guid})
```
Manually triggers a read operation on the specified LPR unit/camera.

**Parameters:**
- `deviceId` (Guid): The LPR unit or LPR camera entity GUID to trigger a read on

**Trigger past read matching:**
```http
POST /action?q=TriggerPastReadMatching({role-guid})
```
Triggers past-read matching for the specified LPR Manager role.

**Parameters:**
- `roleId` (Guid): The LPR Manager role entity GUID (must be a License Plate Management role with HitMatcher module active)

---

## Parking actions

### Parking management

**Reset parking zone inventory:**
```http
POST /action?q=ResetParkingZoneInventory({parking-lot-guid})
```
Resets the vehicle inventory count for the specified parking zone to zero.

**Parameters:**
- `parkingLotId` (Guid): The parking zone entity GUID to reset inventory for

**Set parking zone occupancy:**
```http
POST /action?q=SetParkingZoneOccupancy({parking-lot-guid},50)
```
Sets the current occupancy count for the parking zone (50 vehicles in this example).

**Parameters:**
- `parkingLotId` (Guid): The parking zone entity GUID
- `occupancy` (uint): The occupancy count to set (number of vehicles currently in the zone)

**Trigger violation enforcement:**
```http
POST /action?q=TriggerEnforceViolationAction({parking-zone-guid},{session-id1}@{session-id2})
```
Triggers violation enforcement actions for the specified parking sessions. Use `@` to separate multiple session IDs.

**Parameters:**
- `parkingZoneId` (Guid): The parking zone entity GUID
- `sessionIds` (List<Guid>): List of parking session IDs in violation (use `@` separator for multiple sessions, e.g., `{id1}@{id2}`). All sessions must be part of the same parking zone

> [!NOTE]
> `sessionIds` must contain at least one session ID.

---

## Video management actions

### Video unit operations

**Reconnect video unit:**
```http
POST /action?q=ReconnectVideoUnit({unit-guid})
```
Attempts to reconnect a disconnected video unit.

**Parameters:**
- `videoUnitGuid` (Guid): The video unit entity GUID to reconnect

**Reboot video unit:**
```http
POST /action?q=RebootVideoUnit({unit-guid})
```
Reboots the specified video unit.

**Parameters:**
- `videoUnitGuid` (Guid): The video unit entity GUID to reboot

**Refresh archiver statistics:**
```http
POST /action?q=RefreshArchiverStatistics({archiver-guid})
```
Refreshes the current statistics for the specified archiver role.

**Parameters:**
- `archiver` (Guid): The archiver role entity GUID to refresh

**Delete ghost camera:**
```http
POST /action?q=DeleteGhostCamera({camera-guid},true)
```
Deletes a ghost camera. Second parameter: `true` to delete related archives, `false` to keep archives.

**Parameters:**
- `ghostCameraId` (Guid): The ghost camera entity GUID to delete
- `deleteRelatedArchives` (bool): `true` to delete the related archives (default), `false` to keep archives (ghost camera will reappear if archives are kept)

**Change unit password:**
```http
POST /action?q=ChangeUnitPassword({unit-guid})
```
Changes the unit password using credentials from the unit configuration.

**Parameters:**
- `unitGuid` (Guid): The video unit entity GUID to change password for (uses password configured in the unit settings)

**Change unit password batch:**
```http
POST /action?q=ChangeUnitPasswordBatch({{unit1},{unit2},{unit3}})
```
Changes passwords for multiple units simultaneously.

**Parameters:**
- `unitsGuids` (IEnumerable<Guid>): List of video unit entity GUIDs to change passwords for (for multiple values, use `{{guid1},{guid2},{guid3}}`)

**Change camera password:**
```http
POST /action?q=ChangeCameraPassword({camera-unit-guid})
```
Changes the camera unit password using credentials from the unit configuration.

**Parameters:**
- `unitGuid` (Guid): The camera unit entity GUID to change password for

**Change camera password batch:**
```http
POST /action?q=ChangeCameraPasswordBatch({{camera-unit-1},{camera-unit-2}})
```
Changes passwords for multiple camera units simultaneously.

**Parameters:**
- `unitsGuids` (IEnumerable<Guid>): List of camera unit entity GUIDs to change passwords for

### Unit move actions

These actions move units from one role owner to another. They are the Web SDK equivalent of Config Tool move-unit workflows.

> [!NOTE]
> Move unit actions require administrator privileges.

**Move an access control unit:**
```http
POST /action?q=MoveAccessControlUnit({unit-guid},{access-manager-role-guid})
```

**Parameters:**
- `accessControlUnitToMove` (Guid): The access control unit entity GUID to move
- `accessManagerRoleDestination` (Guid): The destination Access Manager role GUID

**Move an intrusion unit:**
```http
POST /action?q=MoveIntrusionUnit({unit-guid},{intrusion-manager-role-guid})
```

**Parameters:**
- `intrusionUnitToMove` (Guid): The intrusion unit entity GUID to move
- `intrusionManagerRoleDestination` (Guid): The destination Intrusion Manager role GUID

**Move an LPR unit:**
```http
POST /action?q=MoveLprUnit({unit-guid},{lpr-manager-role-guid})
```

**Parameters:**
- `lprUnitToMove` (Guid): The LPR unit entity GUID to move
- `lprManagerRoleDestination` (Guid): The destination LPR Manager role GUID

**Move a patroller unit:**
```http
POST /action?q=MovePatrollerUnit({unit-guid},{lpr-manager-role-guid})
```

**Parameters:**
- `patrollerUnitToMove` (Guid): The patroller unit entity GUID to move
- `lprManagerRoleDestination` (Guid): The destination LPR Manager role GUID

**Move a video unit:**
```http
POST /action?q=MoveVideoUnit({unit-guid},{archiver-role-guid})
```

**Parameters:**
- `videoUnitToMove` (Guid): The video unit entity GUID to move
- `archiverDestination` (Guid): The destination Archiver role GUID

---

## Response format

> [!IMPORTANT]
> The `/action` endpoint returns HTTP 200 even for failures. Always check the `Rsp.Status` field in the JSON response to determine success or failure.

### Successful operation

The `/action` endpoint always returns `Rsp.Result` as an array, because a single request can execute multiple methods. Each method that returns data adds an entry to the array. Methods that do not return data add no entry, so a request containing only such methods returns `Result: []`.

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": []
  }
}
```

### Failed operation

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "UnableToRetrieveEntity",
      "Message": "The specified intrusion area guid could not be retrieved."
    }
  }
}
```

### Methods with return values

Some methods return data:

```http
POST /action?q=GetTile(1,5)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": ["tile content here"]
  }
}
```

## Data type formats

Action methods use the same data type formats as entity operations:

- **GUID**: `12345678-1234-1234-1234-123456789abc` or `{12345678-1234-1234-1234-123456789abc}`
- **DateTime**: ISO 8601 format `2025-01-15T10:30:00Z` (UTC recommended)
- **TimeSpan**: `days.hours:minutes:seconds` or `hours:minutes:seconds`
- **Boolean**: `true` or `false` (case-insensitive)
- **String**: Plain text (URL encode if contains special characters)
- **Integer**: Numeric value

**See also:** [Parameter Types and Formats](web-sdk-reference#parameter-types-and-formats) for complete data type documentation.

## Common error scenarios

**Method not found:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not call method InvalidMethod from InvalidMethod(). Error: No method matches the parameters."
    }
  }
}
```

**Missing query parameter:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Must supply method name and arguments."
    }
  }
}
```

**Entity not found:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "UnableToRetrieveEntity",
      "Message": "The specified intrusion area guid could not be retrieved."
    }
  }
}
```

> [!NOTE]
> Not all action methods return an error when the target entity is not found. Some methods, such as `UnlockDoor`, silently succeed with an empty result. Always verify the response `Status` field.

## See also

- **[Getting Started Guide](web-sdk-getting-started)** - Authentication and session basics
- **[Entity Operations Guide](web-sdk-entity-operations)** - Entity management and q= syntax
- **[Events and Alarms Guide](web-sdk-events-and-alarms)** - Event monitoring and alarm operations
- **[Entity Reference](web-sdk-reference)** - Data types and entity properties
- **[Under the Hood](web-sdk-under-the-hood)** - Technical architecture and method reflection
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Complete action examples
