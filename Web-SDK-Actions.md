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

**Open a door (momentary unlock):**
```http
POST /action?q=Open({door-guid})
```
Momentarily unlocks the door, allowing one-time access.

**Set door maintenance mode:**
```http
POST /action?q=SetMaintenanceModeOnDoor({door-guid},true)
```
Enables (`true`) or disables (`false`) maintenance mode on the door.

**Control door buzzer:**
```http
POST /action?q=SetBuzzerState({door-guid},true)
```
Activates (`true`) or deactivates (`false`) the door buzzer.

**Override locking schedule:**
```http
POST /action?q=OverrideLockingScheduleOnDoor({door-guid},true,2025-01-15T08:00:00Z,2025-01-15T18:00:00Z)
```
Temporarily unlocks (`true`) or locks (`false`) a door during the specified time period (start/end DateTime in UTC).

### Emergency Door Operations

**Emergency grant REX:**
```http
POST /action?q=EmergencyDoorGrantRex({door-guid},{unit-guid})
```
Grants emergency REX (Request to Exit) for the specified door on the unit.

**Emergency unlock postpone:**
```http
POST /action?q=EmergencyDoorUnlockPostpone({door-guid},{unit-guid})
```
Postpones emergency unlock for the specified door.

**Emergency door reset:**
```http
POST /action?q=EmergencyDoorReset({door-guid},{unit-guid})
```
Resets the emergency state for the specified door.

**Emergency keep alive:**
```http
POST /action?q=EmergencyDoorKeepAlive({door-guid},{unit-guid})
```
Sends a keep-alive signal to maintain the emergency door state.

### Area and People Count Management

**Reset people count:**
```http
POST /action?q=ResetPeopleCount({area-guid})
```
Resets the people count for the specified area to zero.

**Modify people count:**
```http
POST /action?q=ModifyPeopleCount({area-guid},{cardholder-guid},true)
```
Adjusts area occupancy count based on cardholder access: `true` for entry, `false` for exit.

**Forgive antipassback violation:**
```http
POST /action?q=ForgiveAntipassback({cardholder-guid})
```
Clears antipassback violation for the specified cardholder.

### Output Control

**Trigger output:**
```http
POST /action?q=TriggerOutput({output-guid},{behavior-guid})
```
Activates the specified output using the defined behavior.

---

## Video Actions

### Recording Control

**Start recording:**
```http
POST /action?q=StartRecording({camera-guid},00:10:00)
```
Starts manual recording on the camera for the specified duration (TimeSpan format: hours:minutes:seconds).

**Start locked recording:**
```http
POST /action?q=StartRecording({camera-guid},00:10:00,true)
```
Starts locked recording that cannot be automatically deleted. Third parameter: `true` locks the recording, `false` for normal recording.

**Stop recording:**
```http
POST /action?q=StopRecording({camera-guid})
```
Immediately stops manual recording on the camera.

**Stop with lead time:**
```http
POST /action?q=StopRecording({camera-guid},00:01:00)
```
Stops recording after the specified lead time (keeps recording for 1 more minute before stopping).

### Camera Bookmarks

**Add camera bookmark:**
```http
POST /action?q=AddCameraBookmark({camera-guid},2025-01-15T10:30:00Z,Incident at front door)
```
Creates a bookmark at the specified timestamp with a description. **Important:** DateTime MUST be UTC (throws exception if not UTC).

**Edit bookmark:**
```http
POST /action?q=EditCameraBookmark({camera-guid},2025-01-15T10:30:00Z,Updated description)
```
Updates the description of an existing bookmark at the specified timestamp.

**Delete bookmark:**
```http
POST /action?q=DeleteCameraBookmark({camera-guid},2025-01-15T10:30:00Z)
```
Removes the bookmark at the specified timestamp.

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
- `{camera-guid}` - PTZ camera entity GUID
- Command type (PtzCommandType enum value, case-insensitive)
- `parameter1` - Speed, direction, or preset/pattern number (range depends on command)
- `parameter2` - Secondary parameter (for StartPanTilt: vertical speed)

### Video Protection

**Add video protection:**
```http
# Protect single camera
POST /action?q=AddVideoProtection({camera-guid},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)

# Protect multiple cameras at once
POST /action?q=AddVideoProtection({camera1}@{camera2}@{camera3},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)
```
Protects video footage from automatic deletion. Parameters: camera GUID(s) (use `@` to separate multiple), start time (UTC), end time (UTC), protection duration (TimeSpan: days.hours:minutes:seconds).

**Remove video protection:**
```http
# Remove protection from single camera
POST /action?q=RemoveVideoProtection({camera-guid},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)

# Remove protection from multiple cameras
POST /action?q=RemoveVideoProtection({camera1}@{camera2},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)
```
Removes video protection from the specified time range. Accepts single or multiple camera GUIDs.

---

## Intrusion Actions

### Area Control

**Arm intrusion area:**
```http
POST /action?q=ArmIntrusionArea({area-guid},true)
```
Arms the intrusion area. Second parameter: `true` for master arm, `false` for perimeter arm.

**Disarm intrusion area:**
```http
POST /action?q=DisarmIntrusionArea({area-guid})
```
Disarms the specified intrusion area.

**Postpone arming:**
```http
POST /action?q=PostponeIntrusionAreaArming({area-guid},00:05:00)
```
Postpones arming for the specified duration (5 minutes in this example).

**Cancel postpone arming:**
```http
POST /action?q=CancelPostponeIntrusionAreaArming({area-guid},00:05:00)
```
Cancels a previously scheduled postponed arming.

### Alarm Management

**Trigger intrusion alarm:**
```http
POST /action?q=TriggerIntrusionAreaAlarm({area-guid})
```
Manually triggers an intrusion alarm for the specified area.

**Silence intrusion alarm:**
```http
POST /action?q=SilenceIntrusionAreaAlarm({area-guid})
```
Silences the audible alarm while keeping the alarm active in the system.

**Acknowledge intrusion alarm:**
```http
POST /action?q=AcknowledgeIntrusionAreaAlarm({area-guid})
```
Acknowledges and clears the intrusion alarm.

### Input Device Management

**Bypass intrusion input:**
```http
POST /action?q=BypassIntrusionInputDevice({input-guid})
```
Bypasses an intrusion input device (sensor/contact), allowing the area to be armed while the device is offline or malfunctioning.

**Clear input bypass:**
```http
POST /action?q=ClearIntrusionInputDeviceBypass({input-guid})
```
Removes the bypass from an intrusion input device, returning it to normal operation.

### Zone Control

**Arm zone:**
```http
POST /action?q=ArmZone({zone-guid})
```
Arms a specific intrusion zone.

**Disarm zone:**
```http
POST /action?q=DisarmZone({zone-guid})
```
Disarms a specific intrusion zone.

**Arm all area zones:**
```http
POST /action?q=ArmAreaZones({area-guid})
```
Arms all zones within the specified intrusion area.

**Disarm all area zones:**
```http
POST /action?q=DisarmAreaZones({area-guid})
```
Disarms all zones within the specified intrusion area.

---

## Security Desk Actions

### Notifications

**Send message to Security Desk user:**
```http
POST /action?q=SendMessage({user-guid},Alert: Door left open)
```
Displays a message to the Security Desk user for 10 seconds (default timeout).

**Send message with custom timeout:**
```http
POST /action?q=SendMessage({user-guid},Alert: Door left open,30)
```
Displays message for the specified duration in seconds (30 seconds in this example).

**Send email:**
```http
POST /action?q=SendEmail({user-guid},Subject: Alert,Message body here)
```
Sends an email to the specified user with subject and message body.

**Send email to address directly:**
```http
POST /action?q=SendEmail(admin@example.com,Alert notification)
```
Sends email directly to an email address (bypasses user lookup).

**Play sound:**
```http
POST /action?q=PlaySound({user-guid},{sound-file-guid})
```
Plays the specified sound file on the user's Security Desk instance.

### Display Control

**Display entity in Security Desk:**
```http
POST /action?q=DisplayEntityInSecurityDesk({user-guid},{entity-guid},true)
```
Displays an entity (camera, door, etc.) in the user's Security Desk. Third parameter: `true` to force display (overrides current tile), `false` to display only if tile is available.

**Display with audio:**
```http
POST /action?q=DisplayEntityInSecurityDesk({user-guid},{entity-guid},true,true)
```
Displays entity with audio enabled. Fourth parameter: `true` enables audio, `false` disables audio.

**Display to multiple users:**
```http
POST /action?q=DisplayEntityInSecurityDesk({user1}@{user2},{camera1}@{camera2},true)
```
Displays multiple entities to multiple users simultaneously. Use `@` to separate multiple GUIDs.

### Tile and Monitor Management

**Get tile content:**
```http
POST /action?q=GetTile(1,5)
```
Retrieves the content of tile 5 on monitor 1. Returns the tile's XML content.

**Display XML in tile:**
```http
POST /action?q=DisplayInTile(1,5,<xmlContent>,true)
```
Displays custom XML content in tile 5 on monitor 1. Fourth parameter: `true` to force display.

**Clear tile:**
```http
POST /action?q=ClearTile(1,5)
```
Clears the content of tile 5 on monitor 1.

**Clear all tasks on monitor:**
```http
POST /action?q=ClearTasksOnMonitor(1)
```
Clears all active tasks from monitor 1.

**Send user task to monitor:**
```http
POST /action?q=SendUserTaskToMonitor(1,{task-guid})
```
Sends a user task to monitor 1 for display.

### Stream Control

**Show original streams:**
```http
POST /action?q=ShowOriginalStreamsForAllTiles({user-guid})
```
Switches all tiles to display original (non-protected) video streams for the specified user.

**Show original streams to multiple users:**
```http
POST /action?q=ShowOriginalStreamsForAllTiles({user1}@{user2})
```
Switches multiple users to original streams. Use `@` to separate user GUIDs.

**Show protected streams:**
```http
POST /action?q=ShowProtectedStreamsForAllTiles({user-guid})
```
Switches all tiles to display protected video streams for the specified user.

**Show protected streams to multiple users:**
```http
POST /action?q=ShowProtectedStreamsForAllTiles({user1}@{user2})
```
Switches multiple users to protected streams.

### Analog Monitor Control

**Display on analog monitor:**
```http
POST /action?q=DisplayOnAnalogMonitor({monitor-guid},{entity-guid})
```
Displays an entity on the specified analog monitor.

**Remove from analog monitor:**
```http
POST /action?q=RemoveFromAnalogMonitor({monitor-guid})
```
Clears the content from the specified analog monitor.

---

## System Actions

### Macro Control

**Start macro:**
```http
POST /action?q=StartMacro({macro-guid})
```
Starts execution of the specified macro.

**Stop macro:**
```http
POST /action?q=StopMacro({execution-id})
```
Stops a currently running macro using its execution ID.

### Action Plan Execution

**Execute action plan:**
```http
POST /action?q=ExecuteActionPlan({action-plan-guid})
```
Executes the specified action plan, triggering all configured actions in sequence.

### Custom Events

**Raise custom event:**
```http
POST /action?q=RaiseCustomEvent({event-id},{source-entity-guid},Custom message here)
```
Raises a custom event with the specified ID, source entity, and message. For standard system events, use the `/events/RaiseEvent` endpoint instead.

### Report Distribution

**Email report:**
```http
POST /action?q=EmailReport({user-guid},{task-guid},Pdf)
```
Emails a report to the specified user. Third parameter: export type (`Pdf`, `Excel`, `Csv`, `Html`, `Xml`).

**Email report to multiple users:**
```http
POST /action?q=EmailReport({user1}@{user2},{task-guid},Pdf)
```
Emails a report to multiple users. Use `@` to separate user GUIDs.

---

## LPR Actions

### LPR Protection

**Protect LPR hit:**
```http
POST /action?q=ProtectHit({hit-guid},{source-guid},2025-01-15T10:30:00Z)
```
Protects an LPR hit from automatic deletion forever.

**Protect hit with duration:**
```http
POST /action?q=ProtectHit({hit-guid},{source-guid},2025-01-15T10:30:00Z,365)
```
Protects an LPR hit for the specified number of days (365 days in this example).

**Protect hit with detailed duration:**
```http
POST /action?q=ProtectHit({hit-guid},{source-guid},2025-01-15T10:30:00Z,30,6,1)
```
Protects an LPR hit for 1 year, 6 months, and 30 days.

**Unprotect LPR hit:**
```http
POST /action?q=UnprotectHit({hit-guid},{source-guid},2025-01-15T10:30:00Z)
```
Removes protection from an LPR hit, allowing automatic deletion.

**Protect LPR read:**
```http
POST /action?q=ProtectRead({read-guid},{source-guid},2025-01-15T10:30:00Z)
```
Protects an LPR read from automatic deletion forever.

**Protect read with duration:**
```http
POST /action?q=ProtectRead({read-guid},{source-guid},2025-01-15T10:30:00Z,365)
```
Protects an LPR read for the specified number of days.

**Unprotect LPR read:**
```http
POST /action?q=UnprotectRead({read-guid},{source-guid},2025-01-15T10:30:00Z)
```
Removes protection from an LPR read.

**Trigger read on LPR unit:**
```http
POST /action?q=TriggerReadOnLprUnit({device-guid})
```
Manually triggers a read operation on the specified LPR unit/camera.

**Trigger past read matching:**
```http
POST /action?q=TriggerPastReadMatching({role-guid})
```
Triggers past-read matching for the specified LPR Manager role.

---

## Parking Actions

### Parking Management

**Reset parking zone inventory:**
```http
POST /action?q=ResetParkingZoneInventory({parking-lot-guid})
```
Resets the vehicle inventory count for the specified parking zone to zero.

**Set parking zone occupancy:**
```http
POST /action?q=SetParkingZoneOccupancy({parking-lot-guid},50)
```
Sets the current occupancy count for the parking zone (50 vehicles in this example).

**Trigger violation enforcement:**
```http
POST /action?q=TriggerEnforceViolationAction({parking-zone-guid},{session-id1}@{session-id2})
```
Triggers violation enforcement actions for the specified parking sessions. Use `@` to separate multiple session IDs.

---

## Video Management Actions

### Video Unit Operations

**Reconnect video unit:**
```http
POST /action?q=ReconnectVideoUnit({unit-guid})
```
Attempts to reconnect a disconnected video unit.

**Reboot video unit:**
```http
POST /action?q=RebootVideoUnit({unit-guid})
```
Reboots the specified video unit.

**Delete ghost camera:**
```http
POST /action?q=DeleteGhostCamera({camera-guid},true)
```
Deletes a ghost camera. Second parameter: `true` to delete related archives, `false` to keep archives.

**Change camera password:**
```http
POST /action?q=ChangeCameraPassword({unit-guid})
```
Changes the camera password using credentials from the unit configuration.

**Change camera password batch:**
```http
POST /action?q=ChangeCameraPasswordBatch({unit1}@{unit2}@{unit3})
```
Changes passwords for multiple camera units simultaneously. Use `@` to separate unit GUIDs.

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

**Optional parameters:** Methods with default parameter values can be called without providing all arguments. The system will use the method's default values for omitted parameters.

## Complete Method Reference

**Documented methods: 66 out of 96 ActionManager methods (69% coverage)**

This documentation covers the most commonly used and important action methods organized by Security Center module.

**Documented action categories:**

- **Access Control Actions** (14 methods)
  - Door control (UnlockDoor, Open, SetMaintenanceModeOnDoor, SetBuzzerState, OverrideLockingScheduleOnDoor)
  - Emergency door operations (EmergencyDoorGrantRex, EmergencyDoorUnlockPostpone, EmergencyDoorReset, EmergencyDoorKeepAlive)
  - Area and people count (ResetPeopleCount, ModifyPeopleCount, ForgiveAntipassback)
  - Output control (TriggerOutput)

- **Video Actions** (5 methods)
  - Recording control (StartRecording, StopRecording)
  - Camera bookmarks (AddCameraBookmark, EditCameraBookmark, DeleteCameraBookmark)
  - PTZ camera control (SendPtzCommand with 15+ PTZ command types)
  - Video protection (AddVideoProtection, RemoveVideoProtection)

- **Intrusion Actions** (12 methods)
  - Area control (ArmIntrusionArea, DisarmIntrusionArea, PostponeIntrusionAreaArming, CancelPostponeIntrusionAreaArming)
  - Alarm management (TriggerIntrusionAreaAlarm, SilenceIntrusionAreaAlarm, AcknowledgeIntrusionAreaAlarm)
  - Input device management (BypassIntrusionInputDevice, ClearIntrusionInputDeviceBypass)
  - Zone control (ArmZone, DisarmZone, ArmAreaZones, DisarmAreaZones)

- **Security Desk Actions** (19 methods)
  - Notifications (SendMessage, SendEmail, PlaySound)
  - Display control (DisplayEntityInSecurityDesk)
  - Tile and monitor management (GetTile, DisplayInTile, ClearTile, ClearTasksOnMonitor, SendUserTaskToMonitor)
  - Stream control (ShowOriginalStreamsForAllTiles, ShowProtectedStreamsForAllTiles)
  - Analog monitor control (DisplayOnAnalogMonitor, RemoveFromAnalogMonitor)

- **System Actions** (7 methods)
  - Macro control (StartMacro, StopMacro)
  - Action plan execution (ExecuteActionPlan)
  - Custom events (RaiseCustomEvent)
  - Report distribution (EmailReport)

- **LPR Actions** (6 methods)
  - LPR protection (ProtectHit, UnprotectHit, ProtectRead, UnprotectRead)
  - LPR operations (TriggerReadOnLprUnit, TriggerPastReadMatching)

- **Parking Actions** (3 methods)
  - Parking management (ResetParkingZoneInventory, SetParkingZoneOccupancy, TriggerEnforceViolationAction)

- **Video Management Actions** (5 methods)
  - Video unit operations (ReconnectVideoUnit, RebootVideoUnit, DeleteGhostCamera, ChangeCameraPassword, ChangeCameraPasswordBatch)

**Undocumented methods** (30 methods - specialized/administrative):
- Unit movement operations (MoveAccessControlUnit, MoveIntrusionUnit, MoveLprUnit, MovePatrollerUnit, MoveVideoUnit)
- Change unit password operations (ChangeUnitPassword, ChangeUnitPasswordBatch)
- Archiver management (RefreshArchiverStatistics)
- Access point management (ShuntAccessPointDevice, ShuntAccessPointGroupInputs, ManualIdentityConfirmationAccepted)
- Door testing (DoorStartTest)
- Alarm management (CustomAcknowledgeAlarm, ExecuteCustomAlarmPanel)
- System configuration (SetMaintenanceModeOnEntity, SetSystemLevelApplicationColor)
- Offline synchronization (StartOfflineSynchronization)
- Visitor management (DeleteArchivedVisitors)
- Activity trails (InsertActivityTrails)
- Elevator floor management (OverrideLockingScheduleOnFloor)
- Custom actions (SendCustomAction)

For a complete ActionManager API reference, see the [Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN).

## Additional Resources

- **[Getting Started Guide](Web-SDK-Getting-Started.md)** - Authentication and session basics
- **[Entity Operations Guide](Web-SDK-Entity-Operations.md)** - Entity management and q= syntax
- **[Events and Alarms Guide](Web-SDK-Events-and-Alarms.md)** - Event monitoring and alarm operations
- **[Entity Reference](Web-SDK-Entity-Reference.md)** - Data types and entity properties
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Complete action examples
