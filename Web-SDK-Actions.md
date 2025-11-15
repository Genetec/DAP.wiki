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

### Custom Events

**Raise custom event:**
```http
POST /action?q=RaiseCustomEvent({event-id},{source-entity-guid},Custom message here)
```
Raises a custom event with the specified ID, source entity, and message. For standard system events, use the `/events/RaiseEvent` endpoint instead.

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

The `/action` endpoint supports many methods beyond those documented here. For a complete list of available action methods with examples, see the [Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN).

**Documented action categories:**
- **Access Control** - Door control, area/people counting, output triggering, antipassback management
- **Video** - Recording control, camera bookmarks, PTZ commands, video protection
- **Intrusion** - Area/zone arming and disarming
- **Security Desk** - Notifications (messages, emails, sounds), display control
- **System** - Macro execution, custom events

**Additional ActionManager methods** (not documented in detail):
- Unit management (video, access control, intrusion, LPR units)
- LPR protection (protect/unprotect hits and reads)
- Parking management (zone inventory, occupancy, violation enforcement)
- Report distribution (email reports)
- Emergency door operations
- Action plan execution
- Alarm management
- System configuration

## Additional Resources

- **[Getting Started Guide](Web-SDK-Getting-Started.md)** - Authentication and session basics
- **[Entity Operations Guide](Web-SDK-Entity-Operations.md)** - Entity management and q= syntax
- **[Events and Alarms Guide](Web-SDK-Events-and-Alarms.md)** - Event monitoring and alarm operations
- **[Entity Reference](Web-SDK-Entity-Reference.md)** - Data types and entity properties
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Complete action examples
