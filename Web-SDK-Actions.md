# Web SDK Actions

The `/action` endpoint provides programmatic control over Security Center operations through method calls. Actions allow you to perform real-time operations like unlocking doors, starting recordings, sending notifications, controlling PTZ cameras, and managing intrusion areas.

## Overview

The `/action` endpoint uses the `q=` query syntax to call methods.

**HTTP Method:** POST

**Endpoint format:**
```http
POST /action?q=MethodName(arg1,arg2,...)
```

**Key characteristics:**
- All operations use POST (not GET)
- Uses `q=` parameter for method calls
- Most methods return void (success indicated by `Status: "Ok"`)
- Multiple methods can be executed in a single request
- Method names are case-insensitive

### Multiple Method Calls

Execute multiple actions in a single request by separating methods with commas:

```http
POST /action?q=UnlockDoor({door-guid}),StartRecording({camera-guid},00:05:00)
```

**Response with multiple results:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [null, null]
  }
}
```

**Benefits:**
- Reduced network overhead (one HTTP request instead of multiple)
- Actions execute sequentially in the order specified
- All methods execute independently (no transaction rollback)

**Note:** If one method fails, subsequent methods still execute. Check individual results if methods return values.

## Access Control Actions

### Door Control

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

**Monitoring action results:** To monitor door state changes and access events in real-time after executing door actions, see the [Events and Alarms Guide](Web-SDK-Events-and-Alarms) for event subscription details.

### Emergency Door Operations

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

### Area and People Count Management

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

### Output Control

**Trigger output:**
```http
POST /action?q=TriggerOutput({output-guid},{behavior-guid})
```
Activates the specified output using the defined behavior.

**Parameters:**
- `output` (Guid): The output device entity GUID
- `outputBehavior` (Guid): The output behavior entity GUID to apply

---

## Video Actions

### Recording Control

**Start recording:**
```http
POST /action?q=StartRecording({camera-guid},00:10:00,false)
```
Starts manual recording on the camera for the specified duration (TimeSpan format: hours:minutes:seconds). Third parameter: `true` to lock the recording (prevents automatic deletion), `false` for normal recording.

**Parameters:**
- `camera` (Guid): The camera entity GUID to start recording on
- `recordingLength` (TimeSpan): The desired recording duration (format: hours:minutes:seconds, e.g., 00:10:00 for 10 minutes)
- `locked` (bool): `true` to lock the recording (prevents automatic deletion, sets recording state to LockedOn), `false` for normal recording (sets recording state to On)

**Stop recording:**
```http
POST /action?q=StopRecording({camera-guid})
```
Immediately stops manual recording on the camera.

**Parameters:**
- `camera` (Guid): The camera entity GUID to stop recording on

### Camera Bookmarks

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

### PTZ Camera Control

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

### Video Protection

**Add video protection:**
```http
# Protect single camera
POST /action?q=AddVideoProtection({camera-guid},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)

# Protect multiple cameras at once
POST /action?q=AddVideoProtection({camera1}@{camera2}@{camera3},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)
```
Protects video footage from automatic deletion. Parameters: camera GUID(s) (use `@` to separate multiple), start time (UTC), end time (UTC), protection duration (TimeSpan: days.hours:minutes:seconds).

**Parameters:**
- `cameraGuids` (IEnumerable<Guid>): List of camera entity GUIDs to protect (use `@` separator for multiple cameras, e.g., `{guid1}@{guid2}@{guid3}`)
- `startTime` (DateTime): The start time of the video sequence to protect (UTC, DateTimeKind.Utc or DateTimeKind.Local)
- `endTime` (DateTime): The end time of the video sequence to protect (UTC, DateTimeKind.Utc or DateTimeKind.Local)
- `duration` (TimeSpan): The duration for which the video should be protected (format: days.hours:minutes:seconds, e.g., 365.00:00:00 for 1 year). Minimum duration is 1 day. Use TimeSpan.MaxValue to protect indefinitely

**Remove video protection:**
```http
# Remove protection from single camera
POST /action?q=RemoveVideoProtection({camera-guid},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)

# Remove protection from multiple cameras
POST /action?q=RemoveVideoProtection({camera1}@{camera2},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)
```
Removes video protection from the specified time range. Accepts single or multiple camera GUIDs.

**Parameters:**
- `cameraGuids` (IEnumerable<Guid>): List of camera entity GUIDs to unprotect (use `@` separator for multiple cameras)
- `startTime` (DateTime): The start time of the video sequence to unprotect (UTC)
- `endTime` (DateTime): The end time of the video sequence to unprotect (UTC)
- `duration` (TimeSpan): The protection duration to remove (format: days.hours:minutes:seconds)

---

## Intrusion Actions

### Area Control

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

### Alarm Management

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

### Input Device Management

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

### Zone Control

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

## Security Desk Actions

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

**Send email:**
```http
POST /action?q=SendEmail({user-guid},Subject: Alert,Message body here)
```
Sends an email to the specified user with subject and message body.

**Parameters:**
- `recipient` (Guid): The user, user group, cardholder, cardholder group, or visitor entity GUID to send email to
- `message` (string): The email message content (can include subject)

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

### Display Control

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
POST /action?q=DisplayEntityInSecurityDesk({user1}@{user2},{camera1}@{camera2},true)
```
Displays multiple entities to multiple users simultaneously. Use `@` to separate multiple GUIDs.

**Parameters:**
- `recipients` (IEnumerable<Guid>): List of user or user group entity GUIDs to send the action to (use `@` separator, e.g., `{guid1}@{guid2}`)
- `entities` (IEnumerable<Guid>): List of entity GUIDs to be displayed (use `@` separator)
- `forceDisplay` (bool): `true` to force display in tiles, `false` to display only in free tiles

### Tile and Monitor Management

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

### Stream Control

**Show original streams:**
```http
POST /action?q=ShowOriginalStreamsForAllTiles({user-guid})
```
Switches all tiles to display original (non-protected) video streams for the specified user.

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID to send the action to

**Show original streams to multiple users:**
```http
POST /action?q=ShowOriginalStreamsForAllTiles({user1}@{user2})
```
Switches multiple users to original streams. Use `@` to separate user GUIDs.

**Parameters:**
- `recipients` (IEnumerable<Guid>): List of user or user group entity GUIDs to send the action to (use `@` separator)

**Show protected streams:**
```http
POST /action?q=ShowProtectedStreamsForAllTiles({user-guid})
```
Switches all tiles to display protected video streams for the specified user.

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID to send the action to

**Show protected streams to multiple users:**
```http
POST /action?q=ShowProtectedStreamsForAllTiles({user1}@{user2})
```
Switches multiple users to protected streams.

**Parameters:**
- `recipients` (IEnumerable<Guid>): List of user or user group entity GUIDs to send the action to (use `@` separator)

### Analog Monitor Control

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

## System Actions

### Macro Control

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

### Action Plan Execution

**Execute action plan:**
```http
POST /action?q=ExecuteActionPlan({action-plan-guid})
```
Executes the specified action plan, triggering all configured actions in sequence.

**Parameters:**
- `actionPlan` (Guid): The action plan entity GUID to execute

### Report Distribution

**Email report:**
```http
POST /action?q=EmailReport({user-guid},{task-guid},Pdf)
```
Emails a report to the specified user. Third parameter: export type (`Pdf`, `Excel`, `Csv`, `Html`, `Xml`).

**Parameters:**
- `recipient` (Guid): The user or user group entity GUID to email the report to
- `userTask` (Guid): The report task entity GUID
- `exportType` (ReportExportType enum): The export format. Possible values: `Pdf`, `Excel` (case-insensitive)

**Email report to multiple users:**
```http
POST /action?q=EmailReport({user1}@{user2},{task-guid},Pdf)
```
Emails a report to multiple users. Use `@` to separate user GUIDs.

**Parameters:**
- `recipients` (IEnumerable<Guid>): List of user or user group entity GUIDs to email the report to (use `@` separator)
- `userTask` (Guid): The report task entity GUID
- `exportType` (ReportExportType enum): The export format. Possible values: `Pdf`, `Excel`

---

## LPR Actions

### LPR Protection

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

## Parking Actions

### Parking Management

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

---

## Video Management Actions

### Video Unit Operations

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
POST /action?q=ChangeUnitPasswordBatch({unit1}@{unit2}@{unit3})
```
Changes passwords for multiple units simultaneously. Use `@` to separate unit GUIDs.

**Parameters:**
- `unitsGuids` (IEnumerable<Guid>): List of video unit entity GUIDs to change passwords for (use `@` separator, e.g., `{guid1}@{guid2}@{guid3}`)

---

## Response Format

### Successful Operation

Most action methods return void. Success is indicated by response status:

```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Failed Operation

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "UnableToRetrieveEntity",
      "Message": "Door not found or access denied"
    }
  }
}
```

### Methods with Return Values

Some methods return data:

```http
POST /action?q=GetTile(1,5)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": "tile content here"
  }
}
```

## Data Type Formats

Action methods use the same data type formats as entity operations:

- **GUID**: `12345678-1234-1234-1234-123456789abc` or `{12345678-1234-1234-1234-123456789abc}`
- **DateTime**: ISO 8601 format `2025-01-15T10:30:00Z` (UTC recommended)
- **TimeSpan**: `days.hours:minutes:seconds` or `hours:minutes:seconds`
- **Boolean**: `true` or `false` (case-insensitive)
- **String**: Plain text (URL encode if contains special characters)
- **Integer**: Numeric value

**See also:** [Parameter Types and Formats](Web-SDK-Entity-Reference.md#parameter-types-and-formats) for complete data type documentation.

## Common Error Scenarios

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
      "Message": "Could not get the entity, does it exists? Guid: 12345678-1234-1234-1234-123456789999"
    }
  }
}
```

## Best Practices

**Check JSON Status, not HTTP status:** The `/action` endpoint returns HTTP 200 even for failures. Always check the `Rsp.Status` field in the JSON response to determine success or failure.

**Use appropriate data types:** Ensure DateTime values are in ISO 8601 format, TimeSpan values follow the correct pattern.

**Handle errors gracefully:** Always check `Rsp.Status` before assuming success.

**Method names are case-insensitive:** `UnlockDoor()`, `unlockdoor()`, and `UNLOCKDOOR()` all work identically.

**URL encode strings:** If action parameters contain spaces or special characters, URL encode them.

**Time zone awareness:** Use UTC for all DateTime values to avoid time zone confusion.

**Permissions:** Ensure the authenticated user has privileges to perform the requested actions.

## Additional Resources

- **[Getting Started Guide](Web-SDK-Getting-Started.md)** - Authentication and session basics
- **[Entity Operations Guide](Web-SDK-Entity-Operations.md)** - Entity management and q= syntax
- **[Events and Alarms Guide](Web-SDK-Events-and-Alarms.md)** - Event monitoring and alarm operations
- **[Entity Reference](Web-SDK-Entity-Reference.md)** - Data types and entity properties
- **[Under the Hood](Web-SDK-Under-the-Hood)** - Technical architecture and method reflection
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Complete action examples
