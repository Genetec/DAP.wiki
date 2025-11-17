# Monitoring Events and Alarms

The Web SDK provides comprehensive real-time event monitoring capabilities, allowing applications to subscribe to and receive notifications about events and alarms as they occur in Security Center.

## Event Subscriptions

### Subscribe to Events

To monitor events in real-time, you must first subscribe to the events you want to receive. You can subscribe to events from specific entities or from all entities of a given type.

**Subscribe to events from a specific entity:**

```http
GET /events/subscribe?q=event({source},{eventType})
```

- `{source}`: Entity GUID or Logical ID of the specific entity
- `{eventType}`: The type of event to monitor

**Subscribe to events from all entities of a type:**

```http
GET /events/subscribe?q=event({entityType},{eventType})
```

- `{entityType}`: The entity type (e.g., Camera, Door, Cardholder)
- `{eventType}`: The type of event to monitor

**Subscribe to multiple events in a single request:**

```http
GET /events/subscribe?q=event({source1},{eventType1}),event({source2},{eventType2}),event({source3},{eventType3})
```

### Example Subscriptions

**Monitor camera motion events for all cameras:**
```http
GET /events/subscribe?q=event(Camera,CameraMotion)
```

**Monitor access events for a specific door:**
```http
GET /events/subscribe?q=event(LogicalID(Door,1),AccessGranted)
```

**Monitor multiple event types:**
```http
GET /events/subscribe?q=event(Camera,CameraMotion),event(Door,AccessGranted),event(User,UserLoggedOn)
```

### Unsubscribe from Events

To stop receiving specific events:

```http
GET /events/unsubscribe?q=event({source},{eventType})
```

### View Current Subscriptions

To retrieve the list of all active event subscriptions:

```http
GET /events/subscribed
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "EventType": "AccessGranted",
        "Entities": [
          "78c5aaf7-3b1f-4cca-bbbf-73e3695c55ad",
          "aa25fab7-7f4e-4ae5-9c3c-4ddae5388e86"
        ]
      },
      {
        "EventType": "CameraMotion",
        "Entities": [
          "00000001-0000-babe-0000-2b2fbe79920b",
          "00000001-0000-babe-0000-df7434997b3b"
        ]
      }
    ]
  }
}
```

**Notes:**
- Each item represents one event type subscription
- `Entities` contains all entity GUIDs subscribed for that event type
- Returns empty result if no active subscriptions

## Real-Time Event Streaming

### Opening the Event Stream

To receive real-time events, open an HTTP event stream:

```http
GET /events/
```

The server will redirect this request to the streaming port (default: 4591) and establish a persistent connection for event delivery.

### Connection Management

**Close a specific connection:**

```http
POST /events/closeconnection/{connectionId}
```

- `{connectionId}`: The ID of the connection to close

**Always close connections when they are no longer needed to free up server resources.**

### How HTTP Event Streaming Works

**Prerequisites:**
- Must be authenticated with valid credentials
- Subscribe to desired events BEFORE opening the stream (events are only sent for active subscriptions)

**Connection Flow:**

1. **Subscribe to Events** (optional but recommended):
   ```http
   GET /events/subscribe?q=event(Camera,CameraMotion)
   ```
   Subscribe to the events you want to receive. Without subscriptions, the stream will be empty.

2. **Client Initiates Connection**:
   ```http
   GET /events
   ```
   Client sends GET request to `/events` on the Web SDK port (default: 4590)

3. **Server Redirect** (HTTP 301):
   ```
   Location: http://localhost:4591/WebSdk/streaming/events/sessionid={base64-session-id}
   ```
   Server responds with `301 Moved Permanently`, redirecting to the streaming port (default: 4591) with an encoded session ID

4. **Client Follows Redirect**:
   Client follows the redirect to the streaming port.

5. **Stream Established**:
   Server responds with:
   ```http
   HTTP/1.0 200
   ConnectionId: {guid}
   Content-Type: multipart/mixed; boundary=--GENETECBOUNDARY
   ```
   The connection remains open for continuous event delivery.

6. **Event Delivery**:
   Events are delivered in real-time as JSON within multipart boundaries:
   ```
   --GENETECBOUNDARY
   Content-type: */*
   {event JSON}
   --GENETECBOUNDARY
   ```

7. **Connection Cleanup**:
   When finished, close the connection using the ConnectionId from step 5:
   ```http
   POST /events/closeconnection/{connectionId}
   ```

**Important Notes:**
- The stream is persistent - it stays open until explicitly closed or the session expires
- Events are only sent for subscriptions made BEFORE opening the stream
- The ConnectionId in the response header is used to close the connection
- Client must support HTTP redirects and persistent connections
- Session keep-alive is automatic while the stream is open (1 minute intervals)

### Event Stream Format

When you open the stream with `GET /events`, the server returns:

**Initial Response Headers:**
```http
HTTP/1.0 200
Expires: Thu, 1 Jan 1998 00:00:00 GMT
ConnectionId: f810a565-16cc-493c-8749-41ee8b999539
Content-type: multipart/mixed; boundary=--GENETECBOUNDARY
--GENETECBOUNDARY
```

The `ConnectionId` header contains the unique identifier for this connection, which can be used to close it later.

**Event Format:**

Events are delivered as JSON within multipart boundaries:

```http
--GENETECBOUNDARY
Content-type: */*

{"event": {
"Event": {
"Condition":"",
"VideoEncoderDevice":"00000000000000000000000000000000",
"SourceTimeZone":"Singapore Standard Time",
"EventName":"2535",
"Coordinates":"",
"SourceEntity":"000000010000babe00002b2fbe79920b",
"GroupId":"00000000000000000000000000000000",
"SourceEntityTypes": {
"item":
[
{
"EntityType":"Camera"
}
]
},
"Timestamp":"2025-11-15T11:37:04.5497844Z",
"OfflinePeriod":"None",
"Type":"CameraMotion",
"RelatedEntities": {
"item":
[
{
"Guid":"000000010000babe00002b2fbe79920b"
}
]
}
},
"EventType":"CameraMotion",
"SourceGuid":"000000010000babe00002b2fbe79920b",
"Timestamp":"2025-11-15T11:37:04.5497844Z",
"GroupId":"00000000000000000000000000000000"
}}
--GENETECBOUNDARY
```

**Key Fields:**
- `EventType` - Type of event (e.g., CameraMotion, AccessGranted)
- `SourceGuid` - Entity that triggered the event
- `Timestamp` - When the event occurred (UTC)
- `Event` - Detailed event information including entity types and related entities

## Alarm Monitoring

### Enable Alarm Monitoring

When alarm monitoring is enabled, triggered alarms are included in the event stream alongside regular events.

**Enable alarm monitoring:**
```http
POST /events/alarmMonitoring/on
```

**Disable alarm monitoring:**
```http
POST /events/alarmMonitoring/off
```

### Alarm Stream Format

When alarm monitoring is enabled, alarm notifications are delivered in this format:

```http
--GENETECBOUNDARY
Content-type: */*
{"alarmtriggered": {
  "AlarmGuid": "016d83f88b38490289d2d36411fa968a",
  "CreationTimestamp": "2023-05-02T08:38:16.1747110Z",
  "InstanceId": "27",
  "SourceGuid": "f578a324a7b748e48b6a21932207cf85",
  "SourceName": "Front Door",
  "TriggerEvent": "AccessGranted",
  "TriggerTimestamp": "2023-05-02T08:38:16.1827165Z"
}}
--GENETECBOUNDARY
```

**Important:** Monitoring specific individual alarms is not supported. When alarm monitoring is enabled, all triggered alarms are sent to the stream.

## Alarm Operations

The `/alarm` endpoint provides operations for triggering, acknowledging, investigating, and forwarding alarm instances.

**HTTP Method:** GET (uses `q=` parameter for operations)

**Endpoint format:**
```http
GET /alarm?q=MethodName(arg1,arg2,...)
```

### Triggering Alarms

Create new alarm instances. All `TriggerAlarm()` variants return an alarm instance ID for follow-up operations.

#### Basic Alarm Trigger

**Minimal trigger (alarm only):**
```http
GET /alarm?q=TriggerAlarm({alarm-guid})
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "alarminstanceid": 20
    }
  }
}
```

**With source entity:**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-entity-guid})
```

#### Triggering with Context

**With context string:**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent("Door forced open"))
```

**With priority and attached entities:**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent("Server room breach"){Priority=100,AttachedEntities@{entity-guid1}@{entity-guid2}})
```

**Parameters:**
- `alarm` (GUID or LogicalID) - Alarm entity to trigger
- `sourceEntity` (GUID or LogicalID) - Originating entity (use `00000000-0000-0000-0000-000000000000` if none)
- `DynamicAlarmContent("text")` - Context wrapper with optional attributes

**DynamicAlarmContent attributes (all optional):**
- `Priority` (int 1-255) - Override alarm priority
- `AttachedEntities@{guid1}@{guid2}` - Link entities to alarm instance
- `ForwardedRecipients@{user-guid1}@{user-guid2}` - Users/groups to receive alarm
- `Urls@https://example.com/ticket` - Additional context links

**Note:** All attributes must be inside the `DynamicAlarmContent(...){...}` block.

#### Advanced Triggering Options

**With acknowledgement settings:**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},1,true)
```

**Parameters:**
- Third parameter: Acknowledgement condition ID (integer)
- Fourth parameter: User acknowledgement required (boolean)

**With geographic coordinates:**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent("Perimeter alarm"),GeoCoordinate(-73.5680,45.5020))
```

**GeoCoordinate format:** `GeoCoordinate(longitude,latitude)` in decimal degrees

**With forwarded recipients:**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent("Critical alert"){ForwardedRecipients@{user-guid1}@{user-guid2}})
```

**With URLs for additional context:**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent("Incident logged"){Urls@https://tickets.example.com/INC-42})
```

**Combined example with all attributes:**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent("Server room breach"){Priority=200,AttachedEntities@{camera-guid}@{door-guid},ForwardedRecipients@{supervisor-guid},Urls@https://tickets.example.com/INC-100})
```

### Acknowledging Alarms

Acknowledge triggered alarm instances to mark them as reviewed.

#### AcknowledgeAlarm

Acknowledge alarm with acknowledgement type.

**Acknowledge with instance ID and type:**
```http
GET /alarm?q=AcknowledgeAlarm({instance-id},{ack-type})
```

**Parameters:**
- `instance-id` (int) - Instance ID returned from TriggerAlarm
- `ack-type` - Acknowledgement type: `Ack` or `Nack`

**Example:**
```http
GET /alarm?q=AcknowledgeAlarm(42,Ack)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Acknowledged": true
    }
  }
}
```

**Acknowledge with instance ID, alarm GUID, and type:**
```http
GET /alarm?q=AcknowledgeAlarm({instance-id},{alarm-guid},{ack-type})
```

**Parameters:**
- `instance-id` (int) - Alarm instance ID
- `alarm-guid` (GUID) - Alarm entity GUID
- `ack-type` - Acknowledgement type: `Ack` or `Nack`

**Example:**
```http
GET /alarm?q=AcknowledgeAlarm(42,{c319de11-3fb9-4c42-b4ee-1745c7287799},Ack)
```

**Acknowledgement Types:**
- `Ack` - Standard acknowledgement
- `Nack` - Alternative acknowledgement

#### ForceAcknowledgeAlarm

Force acknowledge alarm, bypassing acknowledgement conditions and requirements.

**Force acknowledge alarm:**
```http
GET /alarm?q=ForceAcknowledgeAlarm({instance-id},{alarm-guid})
```

**Parameters:**
- `instance-id` (int) - Instance ID returned from TriggerAlarm
- `alarm-guid` (GUID) - Alarm entity GUID

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Investigating Alarms

Mark alarms as under investigation.

**Investigate alarm:**
```http
GET /alarm?q=InvestigateAlarm({instance-id},{alarm-guid})
```

**Parameters:**
- `instance-id` (int) - Alarm instance ID
- `alarm-guid` (GUID) - Alarm entity GUID

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Forwarding Alarms

Forward alarm instances to additional recipients.

**Forward alarm:**
```http
GET /alarm?q=ForwardAlarm({instance-id},{recipient-guid})
```

**Parameters:**
- `instance-id` (int) - Alarm instance ID
- `recipient-guid` (GUID) - User or user group GUID (wrapped in curly braces)

**Example:**
```http
GET /alarm?q=ForwardAlarm(42,{00000000-0000-0000-0000-000000000003})
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Getting Active Alarms

Retrieve all currently active alarms in the system. Two endpoints are available:

#### `/activealarms` endpoint (Recommended)

Modern endpoint that returns comprehensive alarm data with additional fields.

**Get active alarms:**
```http
GET /activealarms
```

**Response (JSON with `Accept: text/json`):**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "InstanceID": 42,
        "Guid": "c319de11-3fb9-4c42-b4ee-1745c7287799",
        "TriggerTime": "2025-11-15T11:04:36.000Z",
        "TriggerEntity": "00000000-0000-0000-0000-000000000003",
        "TriggerEvent": 1,
        "TriggerEventSubType": 0,
        "CreationTime": "2025-11-15T11:04:35.000Z",
        "AckTime": null,
        "AckBy": "00000000-0000-0000-0000-000000000000",
        "AckByString": null,
        "AckReason": 28673,
        "ExternalInstanceID": -1,
        "OfflinePeriod": 0,
        "State": 1,
        "InvestigatedBy": "00000000-0000-0000-0000-000000000000",
        "InvestigatedTime": null,
        "HasSourceCondition": false,
        "DynamicContent": "Server breach",
        "Priority": 1,
        "Latitude": null,
        "Longitude": null,
        "DynamicContextBy": "00000000-0000-0000-0000-000000000000",
        "DynamicContextByString": null,
        "SourceDynamicContextBy": "00000000-0000-0000-0000-000000000000",
        "SourceDynamicContextByString": null,
        "SourceAckBy": "00000000-0000-0000-0000-000000000000",
        "SourceAckByString": null,
        "ForwardInformation": null
      }
    ]
  }
}
```

**Key fields:**

**Core alarm information:**
- `InstanceID` (int) - Unique alarm instance ID
- `Guid` (GUID) - Alarm entity GUID
- `TriggerEntity` (GUID) - Source entity that triggered the alarm
- `TriggerEvent` (int) - Event type that triggered the alarm
- `TriggerEventSubType` (int) - Event subtype
- `TriggerTime` (DateTime) - When alarm was triggered
- `CreationTime` (DateTime) - When alarm instance was created

**State and priority:**
- `State` (byte) - Alarm state (1 = Active, 2 = Acknowledged, etc.)
- `Priority` (byte) - Alarm priority (1-255, lower = higher priority)
- `HasSourceCondition` (bool) - Whether alarm has a source condition

**Acknowledgment information:**
- `AckTime` (DateTime) - When alarm was acknowledged (null if not acknowledged)
- `AckBy` (GUID) - User who acknowledged the alarm
- `AckByString` (string) - Username of acknowledging user
- `AckReason` (int) - Acknowledgment reason code
- `SourceAckBy` (GUID) - Original acknowledging user (for federated alarms)
- `SourceAckByString` (string) - Original acknowledging username

**Investigation:**
- `InvestigatedBy` (GUID) - User who investigated the alarm
- `InvestigatedTime` (DateTime) - When alarm was investigated

**Context and location:**
- `DynamicContent` (string) - Context message from DynamicAlarmContent
- `DynamicContextBy` (GUID) - User who set dynamic context
- `DynamicContextByString` (string) - Username who set context
- `SourceDynamicContextBy` (GUID) - Original context setter (federated)
- `SourceDynamicContextByString` (string) - Original context setter username
- `Latitude` (double) - Geographic latitude (if available)
- `Longitude` (double) - Geographic longitude (if available)

**Forwarding information:**
- `ForwardInformation` (object) - Alarm forwarding details with `ForwardCount` and `Forwards` array containing:
  - `ForwardedBy` (GUID) - User who forwarded
  - `ForwardedByString` (string) - Forwarding username
  - `ForwardedTo` (GUID array) - Recipients
  - `ForwardedToString` (string array) - Recipient usernames
  - `ForwardedTime` (DateTime) - When forwarded

**Other fields:**
- `ExternalInstanceID` (int) - External system instance ID
- `OfflinePeriod` (int) - Offline period type

#### `GetActiveAlarms()` method (Legacy)

Legacy endpoint for backward compatibility. Returns fewer fields than `/activealarms`.

**Get active alarms:**
```http
GET /alarm?q=GetActiveAlarms()
```

**Response (JSON with `Accept: text/json`):**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "InstanceID": 42,
        "Alarm": "c319de11-3fb9-4c42-b4ee-1745c7287799",
        "TriggerEntity": "00000000-0000-0000-0000-000000000003",
        "TriggerEvent": 1,
        "TriggerTime": "2025-11-15T11:04:36.000Z",
        "AckedTime": "0001-01-01T00:00:00Z",
        "AckedBy": "00000000-0000-0000-0000-000000000000",
        "CreationTime": "2025-11-15T11:04:35.000Z",
        "OfflinePeriod": 0,
        "AckReason": 28673,
        "ExternalInstanceID": -1,
        "InvestigatedBy": "00000000-0000-0000-0000-000000000000",
        "InvestigatedTime": "0001-01-01T00:00:00Z",
        "State": 1,
        "HasSourceCondition": false,
        "Priority": 1,
        "DynamicContext": "Server breach"
      }
    ]
  }
}
```

**Differences from `/activealarms`:**
- Uses `Alarm` instead of `Guid`
- Uses `AckedTime` instead of `AckTime`
- Uses `AckedBy` instead of `AckBy`
- Missing fields: TriggerEventSubType, Latitude, Longitude, all *String fields, ForwardInformation

**Recommendation:** Use `/activealarms` for new integrations as it provides more comprehensive alarm data.

### Editing Alarm Context

Modify the context message of an existing alarm instance.

**Edit alarm context:**
```http
GET /alarm?q=EditAlarmContext({instance-id},{alarm-guid},Updated context message)
```

**Parameters:**
- `instance-id` (int) - Alarm instance ID
- `alarm-guid` (GUID) - Alarm entity GUID
- Context message (string) - New context text

**Example:**
```http
GET /alarm?q=EditAlarmContext(42,{c319de11-3fb9-4c42-b4ee-1745c7287799},Investigation complete)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Force Acknowledging All Alarms

Acknowledge all active alarms at once.

**Force acknowledge all alarms:**
```http
GET /alarm?q=ForceAcknowledgeAllAlarms()
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Checking Alarm Status

Check if a specific alarm is currently active.

**Check if alarm is active:**
```http
GET /alarm?q=IsActive({alarm-guid})
```

**Parameters:**
- `alarm-guid` (GUID) - Alarm entity GUID

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "IsActive": true
    }
  }
}
```

Returns `True` if alarm has active instances, `False` otherwise.

### Clearing Source Conditions

Clear acknowledgement source conditions for alarms triggered with acknowledgement condition requirements.

**Clear source condition:**
```http
GET /alarm?q=ClearSourceCondition({source-entity-guid},{acknowledgement-condition-id})
```

**Parameters:**
- `source-entity-guid` (GUID) - Source entity GUID
- `acknowledgement-condition-id` (int) - Acknowledgement condition ID

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

**Note:** Required for alarms triggered with acknowledgement conditions before they can be acknowledged.

### Alarm Operation Examples

**Complete alarm workflow:**
```http
# 1. Trigger alarm
GET /alarm?q=TriggerAlarm({alarm-guid},{door-guid},DynamicAlarmContent("Door forced open"){Priority=150})
# Returns: <alarminstanceid>42</alarminstanceid>

# 2. Forward to security team
GET /alarm?q=ForwardAlarm(42,{security-group-guid})

# 3. Mark as under investigation
GET /alarm?q=InvestigateAlarm(42,{alarm-guid})

# 4. Acknowledge when resolved
GET /alarm?q=AcknowledgeAlarm(42,{alarm-guid},Ack)
```

## Raising System Events

### Raise a System Event

Raise system events:

```http
POST /events/RaiseEvent/{eventType}/{entityId}
```

**Parameters:**
- `{eventType}` - Event type name (e.g., CameraMotion, AccessGranted)
- `{entityId}` - GUID or Logical ID of the source entity

**Example:**
```http
POST /events/RaiseEvent/CameraMotion/LogicalID(Camera,5)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

**Note:** Custom event timestamps cannot be specified when raising events.

## Event Reference Table

The following table lists all available system events with their IDs and descriptions:

| Event Name | ID | Description |
|------------|----|-----------|
| ManualAction | 1 | Event is a manual action |
| AlarmTriggered | 2 | Event is an alarm triggered event |
| AlarmAcknowledged | 3 | Event is an Alarm acknowledgment |
| ApplicationConnected | 4 | Event is an application connected |
| ApplicationDisconnected | 5 | Event is an application disconnected |
| CameraLiveBookmarkAdded | 6 | Event is a live camera bookmark added |
| CameraPlaybackBookmarkAdded | 7 | Event is a playbook camera bookmark added |
| CameraMotionOn | 8 | Event signals a camera motion on |
| CameraMotionOff | 9 | Event signals a camera motion off |
| CardholderAccessGranted | 10 | Event is a cardholder access granted |
| CardholderAccessRefused | 11 | Event is a Cardholder Access Refused |
| CardholderInactive | 13 | Event is a Cardholder Inactive |
| CardholderAntipassback | 14 | Cardholder antipassback event |
| CustomEvent | 15 | Custom Event |
| UnitConnected | 16 | Unit Connected Event |
| UnitDisconnected | 17 | Unit Disconnected Event |
| UnitACFail | 18 | Unit AC Fail event |
| UnitBatFail | 19 | Unit Battery Fail event |
| UserLoggedOn | 20 | User Logged on Event |
| UserLoggedOff | 21 | User logged off event |
| DoorRexOn | 22 | Door Request to Exit On Event |
| DoorRexOff | 23 | Door Request to Exit Off Event |
| DoorOpenedForTooLong | 24 | Door Opened for too Long event |
| DoorPullStationActivated | 25 | Door Pull Station Activated Event |
| DoorPullStationNormal | 26 | Door Pull Station set to Normal Event |
| DoorOpen | 27 | Door Open Event |
| DoorClose | 28 | Door Close Event |
| DoorLock | 30 | Door Locked Event |
| DoorUnlock | 31 | Door Unlock Event |
| DoorOpenWhileLockSecure | 32 | Door Open While Lock was secured event |
| AccessUnknownCredential | 33 | Access Unknown Credential event |
| AccessUnassignedCredential | 34 | Access Unassigned Credential Event |
| AccessGranted | 35 | Access Granted Event |
| AccessRefused | 36 | Access Refused Event |
| AccessExpiredCredential | 37 | Access for an Expired Credential Event |
| AccessStolenCredential | 38 | Access for a stolen Credential event |
| AccessLostCredential | 39 | Access for a lost credential event |
| AccessInactiveCredential | 40 | Access for an Inactive Credential event |
| AccessInactivePerson | 41 | Access for Inactive Person Event |
| DoorTamper | 42 | Door Tamper Event |
| InputTroubleShort | 43 | Input has occurred a short event |
| InputTroubleOpen | 44 | Input had trouble to open event |
| AreaFirstManIn | 45 | First man to enter in an area event |
| AreaLastManOut | 46 | Last man to leave an area event |
| AreaAntipassbackDetected | 47 | An area Antipassback detected event |
| AreaAntipassbackForgiven | 48 | An area antipassback is forgiven event |
| CredentialUnassigned | 49 | Credential Unassigned Event |
| CredentialExpired | 50 | Credential has expired event |
| CredentialStolen | 51 | Credential has been stolen event |
| CredentialLost | 52 | Credential has been lost event |
| CredentialInactive | 53 | Credential is inactive event |
| ZoneGlassBreak | 54 | Glass has been broken in a zone event |
| ZoneWindowOpened | 55 | Window opened in a zone event |
| ZoneWindowClosed | 56 | Window closed in a zone event |
| ZoneDeadBoltLocked | 57 | Dead bolt locked in a zone event |
| ZoneDeadBoltUnlocked | 58 | Dead bolt unlocked event |
| ZoneKnobInplace | 59 | Zone knob in place event |
| ZoneKnobRotated | 60 | Zone knob rotated event |
| ZoneLockSecured | 61 | Zone lock secured event |
| ZoneLockReleased | 62 | Lock released in a zone event |
| MacroStarted | 63 | Macro started event |
| MacroCompleted | 64 | Macro completed event |
| MacroAborted | 65 | Macro was aborted event |
| PeopleCountReset | 66 | People count in an area is reset event |
| AreaCardholderRemoved | 68 | Cardholder removed from area event |
| AreaMaxOccupancyReached | 69 | Maximum occupancy reached |
| AreaMaxOccupancyExceeded | 70 | Maximum occupancy exceeded |
| AreaBelowMaxOccupancy | 71 | Below maximum occupancy |
| AreaDuressPinEntered | 72 | Duress pin entered |
| CardholderDuressPinEntered | 73 | Cardholder duress pin entered event |
| AreaEvacuationStarted | 74 | Area evacuation started event |
| AreaEvacuationEnded | 75 | Area evacuation ended event |
| AreaMusteringStarted | 76 | Area mustering started event |
| AreaMusteringEnded | 77 | Area evacuation ended event |
| AreaCardholderAdded | 80 | Cardholder added to area event |
| AlarmAcknowledgedAlternate | 81 | Event is an Alarm acknowledgment (alternate) |
| AlarmConditionCleared | 82 | Event is an Alarm Condition Cleared |
| AlarmContextChanged | 83 | Event is an Alarm Context Changed |
| LprRead | 256 | License plate recognition read event |
| LprHit | 257 | License plate recognition hit event |
| ProcessMlpiResultsResultEvent | 258 | Process Mlpi Results Result Event |
| LprOffloadSucceeded | 259 | Patroller successfully offloaded data in LPR role's root folder |
| LprOffloadFailed | 260 | Patroller failed to offload data in LPR role's root folder |
| LprNoMatch | 261 | Patroller failed to offload data in LPR role's root folder |
| LprHotlistChanged | 262 | Hotlist has been modified |
| IntrusionAreaDuress | 512 | Intrusion Area Duress Event |
| IntrusionAreaEntryDelay | 513 | Intrusion Area Entry Delay Event |
| IntrusionAreaAlarmActivated | 514 | Intrusion Area Alarm Activated Event |
| IntrusionAreaArming | 515 | Intrusion Area is Arming Event |
| IntrusionAreaArmingPostponed | 516 | Intrusion Area Arming has been postponed event |
| IntrusionAreaMasterArmed | 517 | Intrusion Area Master Armed Event |
| IntrusionAreaPerimeterArmed | 518 | Intrusion Area Perimeter has been armed event |
| IntrusionAreaDisarmed | 519 | Intrusion area has been disarmed event |
| IntrusionAreaInputTrouble | 520 | Intrusion area has input trouble event |
| IntrusionAreaInputBypassActivated | 521 | Intrusion area input bypass activated event |
| IntrusionAreaInputBypassDeactivated | 522 | Intrusion area input bypass deactivated event |
| IntrusionAreaForcedArming | 523 | Intrusion area forced arming event |
| IntrusionAreaCanceledAlarm | 524 | Intrusion Area canceled alarm event |
| IntrusionAreaAlarmSilenced | 530 | Intrusion area silenced alarm request event |
| ZoneArmed | 768 | Zone has been armed event |
| ZoneDisarmed | 769 | Zone has been disarmed event |
| ZoneMaintenanceOn | 770 | Zone Maintenance On event |
| ZoneMaintenanceOff | 771 | Zone Maintenance Off event |
| ZoneWarningUnitOffline | 772 | The master unit controlling the zone is offline event |
| DoorMaintenanceOff | 848 | Door Maintenance Off event |
| DoorMaintenanceOn | 849 | Door Maintenance On Event |
| DoorScheduledLock | 850 | Door is scheduled to be locked event |
| DoorScheduledUnlock | 851 | Door is scheduled to be unlocked event |
| DoorWarningUnitOffline | 852 | Door warning unit is offline event |
| DoorManuallyUnlocked | 853 | A Door is Manually Unlocked |
| DoorDoubleBadgeOn | 854 | Double Swipe Unlock |
| DoorDoubleBadgeOff | 855 | Double Swipe Lock |
| CardholderDoubleBadgeOn | 856 | Cardholder Double Swipe Unlock |
| CardholderDoubleBadgeOff | 857 | Cardholder Double Swipe Lock |
| CredentialDoubleBadgeOn | 864 | Credential Double Swipe Unlock |
| CredentialDoubleBadgeOff | 865 | Credential Double Swipe Lock |
| SupervisorInAccessRuleActivated | 866 | Supervisor in access rule activated |
| SupervisorInUnlockingScheduleActivated | 867 | Supervisor in unlocking schedule activated |
| DoorOnline | 868 | Door's hardware is online |
| InterfaceOnline | 869 | Interface Online Event |
| InterfaceOffline | 870 | Interface Offline Event |
| DoorUnsecured | 871 | Door Unsecured Event |
| DoorSecured | 872 | Door Secured Event |
| EmergencyDoorRex | 873 | Emergency door request to exit event |
| EmergencyDoorUnlockPostponed | 874 | Emergency door unlock postponed event |
| EmergencyDoorUnlocked | 875 | Emergency door unlocked event |
| EmergencyDoorUnlockedOperatorUnlock | 876 | Emergency door unlocked: Remote operator event |
| EmergencyDoorUnlockedReleaseDelayTimeExpired | 877 | Emergency door unlocked: Release delay expired event |
| EmergencyDoorUnlockedExtensionGuardLockingExpired | 878 | Emergency door unlocked: Extension guard locking expired event |
| EmergencyDoorUnlockedMaximumLockingTimeExpired | 879 | Emergency door unlocked: Maximum locking time expired event |
| EmergencyDoorUnlockedHostConnectionTimeout | 880 | Emergency door unlocked: Host connection timeout event |
| EmergencyDoorReset | 881 | Emergency door reset event |
| EmergencyDoorResetRemoteOperator | 882 | Emergency door reset: Remote operator event |
| EmergencyDoorResetPhysicalButton | 883 | Emergency door reset: Hardware input event |
| EmergencyDoorResetAuto | 884 | Emergency door reset: Automatic event |
| AccessControlUnitWarningActivated | 885 | Unit Warning activated |
| AccessControlUnitWarningDeactivated | 886 | Unit Warning deactivated |
| EmergencyDoorTestStarted | 887 | Door test started |
| EmergencyDoorTestSucceeded | 888 | Door test succeeded |
| EmergencyDoorTestFailed | 889 | Door test failed |
| EmergencyDoorTestFailedAborted | 891 | Door test failed |
| EmergencyDoorTestFailedReaderShunted | 892 | Emergency door test failed |
| EmergencyDoorTestFailedDoorNotSecured | 893 | Emergency door test failed |
| EmergencyDoorTestFailedError | 894 | Emergency door test failed |
| EmergencyDoorTestFailedUnlockFailed | 895 | Emergency door test failed |
| EmergencyDoorTestFailedRelockFailed | 896 | Emergency door test failed |
| VideoAnalyticsAudioAlarm | 1024 | Video Analytics Audio Alarm event |
| VideoAnalyticsLicensePlateInSight | 1025 | Video Analytics license plate in sight event |
| VideoAnalyticsLicensePlateOutofSight | 1026 | Video analytics license plate no longer in sight event |
| VideoAnalyticsLicensePlateReading | 1027 | Video analytics licence plate is being read event |
| VideoAnalyticsObjectConditionChange | 1028 | Video analytics object's condition has changed event |
| VideoAnalyticsObjectCrossedLine | 1029 | Video Analytics object has crossed a set line event |
| VideoAnalyticsObjectEntered | 1030 | Video analytics object has entered an area of interest event |
| VideoAnalyticsObjectExited | 1031 | Video analytics object has exited an area of interest event |
| VideoAnalyticsObjectFall | 1032 | Video analytics object has fallen event |
| VideoAnalyticsObjectFollowingRoute | 1033 | Video analytics object following a route event |
| VideoAnalyticsObjectInField | 1034 | Video Analytics object is in field of view event |
| VideoAnalyticsObjectLeft | 1035 | Video analytics object has left the area of interest event |
| VideoAnalyticsObjectLoitering | 1036 | Video analytics object has remained in the area of interest for too long event |
| VideoAnalyticsObjectMerged | 1037 | Video analytics object has merged with another object becoming on identifiable object event |
| VideoAnalyticsObjectRemoved | 1038 | Video analytics object has been removed from an area of interest event |
| VideoAnalyticsObjectRun | 1039 | Video analytics object is running event |
| VideoAnalyticsObjectSlide | 1040 | Video analytics object is sliding event |
| VideoAnalyticsObjectSplit | 1041 | Video analytics object have split into more than one identifiable object event |
| VideoAnalyticsObjectStopped | 1042 | Video analytics object stopped moving event |
| VideoAnalyticsTailgating | 1043 | Video analytics tailgating discovered event |
| VideoAnalyticsTampering | 1044 | Video analytics tampering has been detected event |
| VideoAnalyticsUndefined | 1045 | Video analytics undefined event |
| VideoAnalyticsFaceDetected | 1046 | Video analytics face detected event |
| VideoAnalyticsDirectionAlarm | 1047 | Video Analytics Direction Alarm event |
| VideoAnalyticsAdaptiveMotion | 1048 | Video Analytics Adaptive motion event |
| VideoAnalyticsObjectCountReached | 1049 | Video Analytics Object count reached event |
| VideoAnalyticsCrowdDetected | 1051 | Video Analytics Crowd detected event |
| VideoAnalyticsFaceRecognized | 1052 | Video analytics face recognized event |
| VideoAnalyticsObjectDetected | 1053 | Video analytics object detected event |
| VideoAnalyticsHeatMapChanged | 1054 | Video analytics heat map changed event |
| VideoAnalyticsObjectVelocityChanged | 1055 | Video analytics object velocity changed event |
| VideoAnalyticsObjectDirectionChanged | 1056 | Video analytics object direction changed event |
| VideoAnalyticsObjectCountChanged | 1057 | Video analytics object count changed event |
| VideoAnalyticsPeopleCounting | 1058 | Video analytics people counting event |
| VideoAnalyticsPeopleCountingAlarm | 1059 | Video analytics people counting alarm event |
| VideoAnalyticsTamperingOff | 1060 | Video analytics tampering is off |
| VideoAnalyticsTemperatureDetectionOn | 1061 | Video analytics temperature detection is on |
| VideoAnalyticsTemperatureDetectionOff | 1062 | Video analytics temperature detection is off |
| VideoAnalyticsTemperatureDetectionAlarm | 1063 | Video analytics temperature detection alarm |
| VideoAnalyticsCrowdSize | 1064 | Video analytics crowd size event |
| FloorAccess | 1104 | Floor access granted event |
| AccessPointAccessGrantConfirmationRequested | 1105 | Identity validation requested |
| IdentityValidationSucceeded | 1106 | Identity validation succeeded |
| IdentityValidationSucceededBiometric | 1107 | Identity validation succeeded: Biometric match |
| IdentityValidationSucceededManual | 1108 | Identity validation succeeded: Operator confirmation |
| IdentityValidationFailed | 1109 | Identity validation failed |
| IdentityValidationFailedBiometricMismatch | 1110 | Identity validation failed: Biometric mismatch |
| IdentityValidationFailedBiometricMissing | 1111 | Identity validation failed: Biometric profile missing |
| IdentityValidationFailedManual | 1112 | Identity validation failed: Operator confirmation |
| IdentityValidationFailedTimeout | 1113 | Identity validation failed: Timeout |
| AssetMoved | 1280 | Asset Moved Event |
| AssetLowBattery | 1281 | Asset Low battery |
| AssetOffline | 1282 | Asset Offline Event |
| AssetOnline | 1283 | Asset Online Event |
| ArchivingStartedAutomatically | 1360 | Video archiving started automatically (due to archiving schedule) |
| ArchivingStoppedAutomatically | 1361 | Video archiving stopped automatically (due to archiving schedule) |
| ArchivingStartedManually | 1362 | Video archiving was started manually (due to start recording action in Security Desk) |
| ArchivingStoppedManually | 1363 | Video archiving was stopped manually (due to stop recording action in Security Desk) |
| ArchivingStartedOnMotionEvent | 1364 | Video archiving was started due to a motion threshold being exceeded |
| ArchivingStoppedOnMotionEvent | 1365 | Video archiving was stopped after being started due to a motion threshold being exceeded |
| ArchivingStartedByExternalSource | 1366 | Video archiving was started by an external source |
| ArchivingStoppedByExternalSource | 1367 | Video archiving was stopped by an external source |
| ArchivingStartedByAlarm | 1368 | Video archiving was started due to an alarm being activated |
| ArchivingStoppedByAlarm | 1369 | Video archiving was stopped after being started due to an alarm being activated |
| ArchiveFileDeleted | 1370 | A video archive file was deleted by the Archiver |
| CameraSignalLost | 1371 | The video signal for a camera was lost |
| CameraSignalRecovered | 1372 | The video signal for a camera was recovered |
| ArchivingQueueFull | 1373 | The archiving queue of an Archiver is full indicating a problem with the Archiver |
| CameraNotArchiving | 1374 | The camera is not archiving |
| CameraTransmissionLost | 1375 | Transmission between the camera and the archiver was lost |
| CameraRtpPacketsLost | 1376 | The camera stream lost RTP packets indicating a possible problem with video transmission |
| CameraMultipleSourceDetected | 1377 | Multiple video sources were detected for the specified camera indicating a possible network conflict |
| CameraStartBlock | 1378 | Camera blocking has started |
| CameraStopBlock | 1379 | Camera blocking has ended |
| CameraTransmissionRecovered | 1380 | Transmission between the camera and the archiver has been recovered |
| CameraEdgeRecordingCommandTimeout | 1381 | The unit did not respond to an edge playback command |
| CameraEdgestorageFailure | 1382 | The unit's edge storage medium failed or is corrupt |
| CameraMotion | 1383 | Event that indicates the motion level |
| CameraEdgestorageEnabled | 1384 | The unit's edge storage state |
| UnitDiskActionError | 1393 | An error occurred while performing a disk action |
| UnitDiskFormatted | 1394 | Disk formatted |
| UnitDiskLocked | 1395 | Disk locked |
| UnitDiskMounted | 1396 | Disk mounted |
| UnitDiskUnlocked | 1397 | Disk unlocked |
| UnitDiskUnmounted | 1398 | Disk unmounted |
| CameraArchiveTransferSequenceImported | 1399 | An archive transfer operation imported video sequences on a camera |
| CameraStartLiveStreaming | 1400 | A device started live streaming |
| CameraStopLiveStreaming | 1401 | A device stopped live streaming |
| CameraFilesDeletedBeforeUploadBecauseDiskFull | 1402 | Some files are deleted before upload to the cloud because of disk full |
| CameraFilesDeletedBeforeUploadBecauseRetention | 1403 | Some files are deleted before upload to the cloud because of retention |
| PtzActivated | 1536 | The PTZ of a camera was activated |
| PtzStopped | 1537 | The PTZ of a camera stopped moving |
| PtzZoomByUserStarted | 1538 | The zoom of a PTZ was activated by a user |
| PtzZoomByUserStopped | 1539 | The zoom of a PTZ activated by a user stopped |
| PtzLocked | 1540 | Ptz locked |
| HealthMonitoringEvent | 1792 | Health monitoring event |
| HealthMonitoringEventActiveAlarms | 1793 | Health monitoring event ActiveAlarms |
| HealthMonitoringEventActiveAlarmsRecovered | 1794 | Health monitoring event ActiveAlarmsRecovered |
| HealthMonitoringEventAgentStarted | 1795 | Health monitoring event AgentStarted |
| HealthMonitoringEventAgentStopped | 1796 | Health monitoring event AgentStopped |
| HealthMonitoringEventAgentStoppedUnexpectedly | 1797 | Health monitoring event AgentStoppedUnexpectedly |
| HealthMonitoringEventAllArchivingRestarted | 1798 | Health monitoring event AllArchivingRestarted |
| HealthMonitoringEventAllArchivingStopped | 1799 | Health monitoring event AllArchivingStopped |
| HealthMonitoringEventApplicationConnected | 1800 | Health monitoring event ApplicationConnected |
| HealthMonitoringEventVideoSignalLoss | 1801 | Health monitoring event VideoSignalLoss |
| HealthMonitoringEventApplicationDisconnectedByUser | 1802 | Health monitoring event ApplicationDisconnectedByUser |
| HealthMonitoringEventApplicationDisconnectedUnexpectedly | 1803 | Health monitoring event ApplicationDisconnectedUnexpectedly |

## Discovering Entity Events

### Get Supported Events for an Entity

To determine which system events an entity can generate:

```http
GET /entity?q=entity={entityId},SupportedEvents
```

**Example response:**
```json
{
    "Rsp": {
        "Status": "Ok",
        "Result": {
            "SupportedEvents": [
                "CardholderAccessGranted",
                "CardholderAccessRefused",
                "CardholderInactive",
                "CardholderCredentialExpired",
                "CardholderDuressPinEntered",
                "CardholderDoubleBadgeOn",
                "CardholderDoubleBadgeOff"
            ]
        }
    }
}
```

## Custom Events

Custom events are user-defined events that can be created, managed, and raised through the Web SDK. Unlike system events, custom events can be renamed and deleted.

### Create a Custom Event

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add({eventId},{name},{entityType})
```

- `{eventId}`: Unique numeric ID for the custom event
- `{name}`: Name of the custom event (**URL encode if it contains spaces or special characters**)
- `{entityType}`: Entity type that can raise this custom event (e.g., Camera, Door, Cardholder)

**Important:** Both `eventId` and `name` must be unique across all custom events.

**Example (simple name):**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add(12345,TemperatureAlert,Camera)
```

**Example (name with spaces - URL encoded):**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add(12346,Temperature%20Alert%20High,Camera)
```
*Note: "Temperature Alert High" is URL encoded as "Temperature%20Alert%20High"*

### Delete a Custom Event

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents-{eventId}
```

**Example:**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents-12345
```

### Retrieve All Custom Events

```http
GET /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents
```

**Example response:**
```json
{
    "Rsp": {
        "Status": "Ok",
        "Result": {
            "CustomEvents": [
                {
                    "Id": 12345,
                    "LocalCustomEvent": true,
                    "Name": "Temperature Alert",
                    "SourceEntityType": "Camera",
                    "Owner": "4e8bb3f7-0d41-4f4c-a430-0b6ee7478cbe"
                }
            ]
        }
    }
}
```

### Get Custom Events Supported by an Entity

```http
GET /entity?q=entity={entityId},SupportedCustomEvents
```

**Example response:**
```json
{
    "Rsp": {
        "Status": "Ok",
        "Result": {
            "SupportedCustomEvents": [
                {
                    "Id": 12345,
                    "LocalCustomEvent": true,
                    "Name": "Temperature Alert",
                    "SourceEntityType": "Camera",
                    "Owner": "00000000-0000-0000-0000-000000000000"
                }
            ]
        }
    }
}
```

### Raise a Custom Event

**Without message:**
```http
POST /events/RaiseCustomEvent/{customEventId}/{entityId}
```

**With custom message:**
```http
POST /events/RaiseCustomEvent/{customEventId}/{entityId}/{message}
```

**Parameters:**
- `{customEventId}` - Custom event ID
- `{entityId}` - GUID or Logical ID of the source entity
- `{message}` - Custom message (URL encode if it contains spaces or special characters)

**Example:**
```http
POST /events/RaiseCustomEvent/12345/LogicalID(Camera,1)/Test%20message
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

**Note:** "Test message" is URL encoded as "Test%20message"

## Best Practices

 **Connection Management**: Always use `/events/closeconnection/{connectionId}` to properly close streaming connections
 **Event Filtering**: Subscribe only to the events you need to reduce network traffic and processing overhead

## Limitations

- **Custom Event Subscriptions**: Subscribing to specific custom events only is not supported
- **Event Timestamps**: Custom timestamps cannot be specified when raising events
- **Alarm Filtering**: Individual alarm monitoring is not supported; all alarms are sent when monitoring is enabled
- **Custom Event Uniqueness**: Both custom event IDs and names must be unique across the system