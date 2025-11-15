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

## Common Action Categories

### Door Control

**Unlock a door:**
```http
POST /action?q=UnlockDoor({door-guid})
```

**Open a door (momentary unlock):**
```http
POST /action?q=Open({door-guid})
```

**Set door maintenance mode:**
```http
POST /action?q=SetMaintenanceModeOnDoor({door-guid},true)
```

**Control door buzzer:**
```http
POST /action?q=SetBuzzerState({door-guid},true)
```

**Override locking schedule (time-based):**
```http
POST /action?q=OverrideLockingScheduleOnDoor({door-guid},true,2025-01-15T08:00:00Z,2025-01-15T18:00:00Z)
```

**Parameters:**
- `{door-guid}` - Door entity GUID
- `true` - Unlock (false = lock)
- Start/end DateTime in ISO 8601 format

### Video Recording Control

**Start recording:**
```http
POST /action?q=StartRecording({camera-guid},00:10:00)
```

**Parameters:**
- `{camera-guid}` - Camera entity GUID
- `00:10:00` - Recording duration (TimeSpan format: hours:minutes:seconds)

**Start locked recording:**
```http
POST /action?q=StartRecording({camera-guid},00:10:00,true)
```

**Stop recording:**
```http
POST /action?q=StopRecording({camera-guid})
```

**Stop with lead time:**
```http
POST /action?q=StopRecording({camera-guid},00:01:00)
```

Keeps recording for 1 more minute before stopping.

### Camera Bookmarks

**Add camera bookmark:**
```http
POST /action?q=AddCameraBookmark({camera-guid},2025-01-15T10:30:00Z,Incident at front door)
```

**Parameters:**
- `{camera-guid}` - Camera entity GUID
- Timestamp (DateTime in UTC)
- Description (string)

**Edit bookmark:**
```http
POST /action?q=EditCameraBookmark({camera-guid},2025-01-15T10:30:00Z,Updated description)
```

**Delete bookmark:**
```http
POST /action?q=DeleteCameraBookmark({camera-guid},2025-01-15T10:30:00Z)
```

### PTZ Camera Control

**Send PTZ command:**
```http
POST /action?q=SendPtzCommand({camera-guid},PanLeft,50,0)
```

**Common PTZ commands:**
- `PanLeft`, `PanRight` - Horizontal movement
- `TiltUp`, `TiltDown` - Vertical movement
- `ZoomIn`, `ZoomOut` - Zoom control
- `FocusNear`, `FocusFar` - Focus adjustment
- `IrisOpen`, `IrisClose` - Iris control
- `Home` - Return to home position
- `GotoPreset` - Move to preset position

**Parameters:**
- `{camera-guid}` - PTZ camera entity GUID
- Command type
- `parameter1` - Speed or preset number (0-100)
- `parameter2` - Reserved (usually 0)

### Intrusion Area Control

**Arm intrusion area:**
```http
POST /action?q=ArmIntrusionArea({area-guid},true)
```

**Parameters:**
- `{area-guid}` - Intrusion area entity GUID
- `true` - Master arm (false = perimeter arm)

**Disarm intrusion area:**
```http
POST /action?q=DisarmIntrusionArea({area-guid})
```

**Arm specific zone:**
```http
POST /action?q=ArmZone({zone-guid})
```

**Disarm specific zone:**
```http
POST /action?q=DisarmZone({zone-guid})
```

**Postpone arming:**
```http
POST /action?q=PostponeIntrusionAreaArming({area-guid},00:05:00)
```

Postpones arming for 5 minutes.

### Notification Actions

**Send message to Security Desk user:**
```http
POST /action?q=SendMessage({user-guid},Alert: Door left open)
```

**With timeout:**
```http
POST /action?q=SendMessage({user-guid},Alert: Door left open,30)
```

Displays message for 30 seconds.

**Send email:**
```http
POST /action?q=SendEmail({user-guid},Subject: Alert,Message body here)
```

**Send to email address directly:**
```http
POST /action?q=SendEmail(admin@example.com,Alert notification)
```

**Play sound on Security Desk:**
```http
POST /action?q=PlaySound({user-guid},{sound-file-guid})
```

### Display Actions

**Display entity in Security Desk:**
```http
POST /action?q=DisplayEntityInSecurityDesk({user-guid},{entity-guid},true)
```

**Parameters:**
- `{user-guid}` - Security Desk user GUID
- `{entity-guid}` - Entity to display (camera, door, etc.)
- `true` - Force display (override current tile content)

**Display with audio:**
```http
POST /action?q=DisplayEntityInSecurityDesk({user-guid},{entity-guid},true,true)
```

**Display to multiple users:**
```http
POST /action?q=DisplayEntityInSecurityDesk({user1}@{user2},{camera1}@{camera2},true)
```

### Macro Control

**Start macro:**
```http
POST /action?q=StartMacro({macro-guid})
```

**Stop running macro:**
```http
POST /action?q=StopMacro({execution-id})
```

### Output Control

**Trigger output:**
```http
POST /action?q=TriggerOutput({output-guid},{behavior-guid})
```

### Area and People Count Management

**Reset people count:**
```http
POST /action?q=ResetPeopleCount({area-guid})
```

**Modify people count:**
```http
POST /action?q=ModifyPeopleCount({area-guid},{cardholder-guid},true)
```

**Parameters:**
- `{area-guid}` - Area entity GUID
- `{cardholder-guid}` - Cardholder entity GUID
- `true` - In access (false = out access)

**Forgive antipassback violation:**
```http
POST /action?q=ForgiveAntipassback({cardholder-guid})
```

### Video Protection

**Add video protection:**
```http
POST /action?q=AddVideoProtection({camera-guid},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)
```

**Parameters:**
- Camera GUID
- Start time (DateTime)
- End time (DateTime)
- Protection duration (TimeSpan: days.hours:minutes:seconds)

**Remove video protection:**
```http
POST /action?q=RemoveVideoProtection({camera-guid},2025-01-15T08:00:00Z,2025-01-15T18:00:00Z,365.00:00:00)
```

### Custom Events

**Raise custom event:**
```http
POST /action?q=RaiseCustomEvent({event-id},{source-entity-guid},Custom message here)
```

**Note:** For standard system events, use `/events/RaiseEvent` endpoint instead.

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

**Action method categories:**
- Door control and access management
- Video recording and playback
- PTZ camera control
- Intrusion area management
- Notifications (messages, emails, sounds)
- Display control in Security Desk
- Macro execution
- Output triggering
- People counting and area management
- Video protection
- Bookmarks and annotations
- Custom events
- Unit management
- Report generation and distribution

## Additional Resources

- **[Getting Started Guide](Web-SDK-Getting-Started.md)** - Authentication and session basics
- **[Entity Operations Guide](Web-SDK-Entity-Operations.md)** - Entity management and q= syntax
- **[Events and Alarms Guide](Web-SDK-Events-and-Alarms.md)** - Event monitoring and alarm operations
- **[Entity Reference](Web-SDK-Entity-Reference.md)** - Data types and entity properties
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Complete action examples
