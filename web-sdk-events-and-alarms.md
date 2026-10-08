# Monitoring events and alarms

Use the Web SDK to subscribe to events and receive real-time event and alarm notifications from Security Center.

## Event subscriptions

Use event subscriptions to control which live notifications the current session receives.

### Subscribe to events

To monitor events in real time, you must first subscribe to the events you want to receive. You can subscribe to events from specific entities or from all entities of a given type.

Subscribe to events from a specific entity:

```http
GET /events/subscribe?q=event({source},{eventType})
```

- `{source}`: Entity GUID or Logical ID of the specific entity
- `{eventType}`: The type of event to monitor

Subscribe to events from all entities of a type:

```http
GET /events/subscribe?q=event({entityType},{eventType})
```

- `{entityType}`: The entity type (for example, Camera, Door, Cardholder)
- `{eventType}`: The type of event to monitor

Subscribe to multiple events in a single request:

```http
GET /events/subscribe?q=event({source1},{eventType1}),event({source2},{eventType2}),event({source3},{eventType3})
```

### Example subscriptions

Monitor camera motion events for all cameras:
```http
GET /events/subscribe?q=event(Camera,CameraMotion)
```

Monitor access events for a specific door:
```http
GET /events/subscribe?q=event(LogicalId(Door,1),AccessGranted)
```

Monitor multiple event types:
```http
GET /events/subscribe?q=event(Camera,CameraMotion),event(Door,AccessGranted),event(User,UserLoggedOn)
```

### Unsubscribe from events

To stop receiving specific events:

```http
GET /events/unsubscribe?q=event({source},{eventType})
```

### View current subscriptions

To retrieve the list of all active event subscriptions:

```http
GET /events/subscribed
```

Response:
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

The response has these characteristics:

- Each item represents one event type subscription.
- `Entities` contains all entity GUIDs subscribed for that event type.
- The response is empty when no active subscriptions exist.

> [!NOTE]
> When subscribing by entity type (for example, `event(Door,AccessGranted)`), the `Entities` list is populated asynchronously while the server resolves matching entities. Subscriptions by specific GUID appear immediately. For type-scoped subscriptions, events are delivered only after the matching entity appears in `/events/subscribed`; events that occur before that resolution are not replayed. Before relying on the stream, poll `/events/subscribed` until the expected entities are listed.

## Real-time event streaming

After subscriptions are in place, open the event stream to receive those notifications as they occur.

### Opening the event stream

To receive real-time events, open an HTTP event stream:

```http
GET /events
```

The server will redirect this request to the streaming port (default: 4591) and establish a persistent connection for event delivery.

### Connection management

Close a specific connection:

```http
POST /events/closeconnection/{connectionId}
```

- `{connectionId}`: The ID of the connection to close

Always close connections when they are no longer needed to free up server resources.

### Reconnecting after a stream closes

If the streaming connection closes unexpectedly, open a new stream with `GET /events`. Event subscriptions are stored on the current Web SDK session, not on a single streaming connection.

Before relying on the new stream, call `GET /events/subscribed`. If the expected subscriptions are missing, subscribe again with `GET /events/subscribe?q=...`, then reopen the stream.

### How HTTP event streaming works

```mermaid
sequenceDiagram
    participant App as Client application
    participant Api as Web SDK API port 4590
    participant Stream as Web SDK streaming port 4591
    participant SC as Security Center

    App->>Api: GET /events/subscribe?q=...
    Api-->>App: 200 OK
    App->>Api: GET /events
    Api-->>App: 301 Location: /streaming/events/sessionid=...
    App->>Stream: GET redirected streaming URL
    Stream-->>App: 200 OK + ConnectionId
    SC-->>Stream: Matching event occurs
    Stream-->>App: Multipart JSON event
    App->>Api: POST /events/closeconnection/{connectionId}
    Api-->>Stream: Close connection
```

Prerequisites:
- Must be authenticated with valid credentials
- Subscribe to desired events before or after opening the stream (events are only sent for active subscriptions)

Connection flow:

1. Subscribe to events (optional but recommended):
   ```http
   GET /events/subscribe?q=event(Camera,CameraMotion)
   ```
   Subscribe to the events you want to receive. Without subscriptions, the stream will be empty.

2. The application initiates the connection:
   ```http
   GET /events
   ```
   The application sends a `GET` request to `/events` on the Web SDK port (default: 4590).

3. The server returns HTTP 301:
   ```http
   Location: http://localhost:4591/WebSdk/streaming/events/sessionid={base64-session-id}
   ```
   Server responds with `301 Moved Permanently`, redirecting to the streaming port (default: 4591) with an encoded session ID.

4. The application follows the redirect to the streaming port.

5. The stream is established. Server responds with:
   ```http
   HTTP/1.0 200
   ConnectionId: {guid}
   Content-Type: multipart/mixed; boundary=--GENETECBOUNDARY
   ```
   The connection remains open for continuous event delivery.

6. Events are delivered in real time as JSON within multipart boundaries:
   ```http
   --GENETECBOUNDARY
   Content-type: text/json

   {event JSON}
   --GENETECBOUNDARY
   ```

7. When finished, close the connection using the ConnectionId from step 5:
   ```http
   POST /events/closeconnection/{connectionId}
   ```

The stream has these characteristics:

- The stream remains open until you close it or the session expires.
- The server sends events only for active subscriptions in the current session.
- Use the `ConnectionId` response header to close the connection.
- The application must support HTTP redirects and persistent connections.
- The session remains active automatically when an active subscription and an open stream are present. The server sends keep-alive messages at one-minute intervals.

### Event stream format

When you open the stream with `GET /events`, the server returns:

Initial response headers:
```http
HTTP/1.0 200
Expires: Thu, 1 Jan 1998 00:00:00 GMT
ConnectionId: f810a565-16cc-493c-8749-41ee8b999539
Content-type: multipart/mixed; boundary=--GENETECBOUNDARY
--GENETECBOUNDARY
```

The `ConnectionId` header contains the unique identifier for this connection, which can be used to close it later.

Event format:

Events are delivered as JSON within multipart boundaries. Each response contains an `Rsp` object:

```http
--GENETECBOUNDARY
Content-type: text/json

{"Rsp":{"Status":"Ok","Result":{"Event":{"Condition":"","VideoEncoderDevice":"00000000-0000-0000-0000-000000000000","SourceTimeZone":{"Id":"Singapore Standard Time","DisplayName":"(UTC+08:00) Kuala Lumpur, Singapore","StandardName":"Malay Peninsula Standard Time","DaylightName":"Malay Peninsula Daylight Time","BaseUtcOffset":"08:00:00","AdjustmentRules":null,"SupportsDaylightSavingTime":false},"EventName":2535,"Coordinates":null,"SourceEntity":"00000001-0000-babe-0000-2bddb61cced4","GroupId":"00000000-0000-0000-0000-000000000000","SourceEntityTypes":["Camera"],"Timestamp":"2026-03-15T11:05:44Z","OfflinePeriod":"None","Type":"CameraMotion","RelatedEntities":["00000001-0000-babe-0000-2bddb61cced4"]},"EventType":"CameraMotion","SourceGuid":"00000001-0000-babe-0000-2bddb61cced4","Timestamp":"2026-03-15T11:05:44.3322672Z","GroupId":"00000000-0000-0000-0000-000000000000"}}}
--GENETECBOUNDARY
```

Key fields:
- `EventType` - Type of event (for example, CameraMotion, AccessGranted).
- `SourceGuid` - Entity that triggered the event.
- `Timestamp` - When the event occurred (UTC).
- `Event` - Detailed event information including source entity types and related entities.

## Alarm monitoring

Alarm monitoring adds alarm notifications to the same live stream used for regular events.

### Enable alarm monitoring

When alarm monitoring is enabled, triggered alarms are included in the event stream alongside regular events.

Enable alarm monitoring:
```http
POST /events/alarmMonitoring/on
```

Disable alarm monitoring:
```http
POST /events/alarmMonitoring/off
```

### Alarm stream format

When alarm monitoring is enabled, alarm notifications are delivered in this format:

```http
--GENETECBOUNDARY
Content-type: text/json

{"Rsp":{"Status":"Ok","Result":{"AlarmTriggered":{"AlarmGuid":"8f1f727f-38d9-41e9-ac4d-fe1d41a4a6da","CreationTimestamp":"2026-03-15T11:17:23.7152364Z","InstanceId":18,"OfflinePeriod":"None","PropagationLevel":0,"HasSourceCondition":false,"SourceGuid":"00000001-0000-babe-0000-2bddb61cced4","SourceName":"Main Entrance - Camera - 01","TriggerEvent":"ManualAction","TriggerTimestamp":"2026-03-15T11:17:23.7381299Z","DynamicAlarmContent":{"AttachedEntities":[],"Context":"Alarm with recipient","ForwardedRecipients":[],"Priority":0,"Urls":[]}}}}}
--GENETECBOUNDARY
```

> [!IMPORTANT]
> Alarm monitoring is user-scoped, not per-alarm. When enabled, the Web SDK forwards alarm-triggered and alarm-acknowledged notifications to the active stream listeners for the logged-in user. The alarm entity must have the current user as a recipient for alarm events to appear in the stream.

### Managing alarm recipients

Alarm events are only sent to users who are configured as recipients on the alarm entity. Use the `Recipients` collection on the alarm entity to manage recipients.

Add a recipient:
```http
POST /entity?q=entity={alarm-guid},Recipients.Add({user-or-group-guid},00:00:00)
```

Parameters:
- First parameter (GUID): The user or user group entity GUID to add as a recipient
- Second parameter (duration): The forward delay before the alarm is escalated to this recipient (use `00:00:00` for immediate delivery)

Remove a recipient:
```http
POST /entity?q=entity={alarm-guid},Recipients.Remove({user-or-group-guid})
```

Clear all recipients:
```http
POST /entity?q=entity={alarm-guid},Recipients.Clear()
```

Check whether a user or user group is a recipient:
```http
GET /entity?q=entity={alarm-guid},IsRecipient({user-or-group-guid})
GET /entity?q=entity={alarm-guid},Recipients.Contains({user-or-group-guid})
```

Use `IsRecipient(...)` to check whether a user will receive the alarm or whether a user group is configured as a direct recipient. Use `Recipients.Contains(...)` only when you need to check whether a user is covered by the recipient collection.

| Argument | `IsRecipient(...)` | `Recipients.Contains(...)` |
| --- | --- | --- |
| Direct user recipient | `true` | `true` |
| User who belongs to a recipient user group | `true` | `true` |
| Recipient user group itself | `true` | `false` |

## Alarm operations

The `/alarm` endpoint provides operations for triggering, acknowledging, investigating, and forwarding alarm instances.

HTTP method: GET (uses `q=` parameter for operations)

Endpoint format:
```http
GET /alarm?q=MethodName(arg1,arg2,...)
```

> [!IMPORTANT]
> If you include more than one `/alarm` method call in the same request, the calls run in order and are not rolled back as a group. If a later call fails, earlier successful alarm operations remain applied.

### Triggering alarms

Create new alarm instances. All `TriggerAlarm()` variants return an alarm instance ID for follow-up operations.

#### Basic alarm trigger

Minimal trigger (alarm only):
```http
GET /alarm?q=TriggerAlarm({alarm-guid})
```

Response:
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

> [!IMPORTANT]
> Treat `alarminstanceid` as the authoritative success check. A value of `-1` means the trigger did not create an alarm instance. Missing recipients are one common cause, but they are not the only one. Do not pass `-1` into follow-up methods such as `InvestigateAlarm`, `EditAlarmContext`, `ForwardAlarm`, or `AcknowledgeAlarm`.

With source entity:
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-entity-guid})
```

#### Triggering with context

With context string:
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent(Door forced open))
```

With priority and attached entities:
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent(Server room breach){Priority=100,AttachedEntities@{entity-guid1}@{entity-guid2}})
```

Parameters:
- `alarm` (GUID or LogicalID) - Alarm entity to trigger
- `sourceEntity` (GUID or LogicalID) - Originating entity (use `00000000-0000-0000-0000-000000000000` if none)
- `DynamicAlarmContent(text)` - Alarm context text with optional attributes

DynamicAlarmContent attributes (all optional):
- `Priority` (int 1-255) - Override alarm priority
- `AttachedEntities@{guid1}@{guid2}` - Link entities to alarm instance
- `ForwardedRecipients@{user-guid1}@{user-guid2}` - Users/groups to receive alarm
- `Urls@https://example.com/ticket` - Additional context links

> [!IMPORTANT]
> Keep all attributes inside the `DynamicAlarmContent(...){...}` block, and do not wrap the context string in quotes. Quote characters inside `DynamicAlarmContent(...)` are preserved literally in the stored content. If the context text contains a comma or parentheses, backslash-escape those characters as described in [Character escaping](web-sdk-entity-operations#character-escaping), for example `DynamicAlarmContent(Context with comma\, and parens \(nested\))`. These trigger variants can still return `alarminstanceid: -1`, so verify the returned instance ID before assuming the call created an alarm instance.

#### Advanced triggering options

With acknowledgement settings:
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},1,true)
```

Parameters:
- Third parameter: Acknowledgement condition ID (integer)
- Fourth parameter: User acknowledgement required (boolean)

> [!NOTE]
> This request form can create an alarm instance with `HasSourceCondition: true` in `/activealarms`. If `AcknowledgeAlarm(...)` reports success but the alarm remains active, clear the source condition with `ClearSourceCondition({source-entity-guid},{acknowledgement-condition-id})` and then acknowledge the instance again.

With geographic coordinates:
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent(Perimeter alarm),GeoCoordinate(45.5020,-73.5680))
```

GeoCoordinate format: `GeoCoordinate(latitude,longitude)` in decimal degrees

> [!NOTE]
> This request form can still return `alarminstanceid: -1`, so verify the returned instance ID before assuming the location was stored on the alarm instance.

With forwarded recipients:
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent(Critical alert){ForwardedRecipients@{user-guid1}@{user-guid2}})
```

With URLs for additional context:
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent(Incident logged){Urls@https://tickets.example.com/INC-42})
```

Combined example with all attributes:
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},DynamicAlarmContent(Server room breach){Priority=200,AttachedEntities@{camera-guid}@{door-guid},ForwardedRecipients@{supervisor-guid},Urls@https://tickets.example.com/INC-100})
```

### Acknowledging alarms

Acknowledge triggered alarm instances to mark them as reviewed.

#### AcknowledgeAlarm

Acknowledge with instance ID and type:
```http
GET /alarm?q=AcknowledgeAlarm({instance-id},{ack-type})
```

Use this form when you already have the alarm instance ID and do not need to repeat the alarm GUID.

> [!NOTE]
> The two-argument form is deprecated. Prefer the three-argument form in new integrations because it includes both the alarm instance ID and the alarm GUID.

Acknowledge with instance ID, alarm GUID, and type:
```http
GET /alarm?q=AcknowledgeAlarm({instance-id},{alarm-guid},{ack-type})
```

Parameters:
- `instance-id` (int) - Alarm instance ID
- `alarm-guid` (GUID) - Alarm entity GUID
- `ack-type` - Acknowledgement type: `Ack` or `Nack`

Example:
```http
GET /alarm?q=AcknowledgeAlarm(42,{c319de11-3fb9-4c42-b4ee-1745c7287799},Ack)
```

Acknowledgement Types:
- `Ack` - Standard acknowledgement
- `Nack` - Alternative acknowledgement

Acknowledge multiple alarm instances in one request:
```http
GET /alarm?q=AcknowledgeAlarm({{instance-id-1,alarm-guid-1},{instance-id-2,alarm-guid-2}},{ack-type})
```

Each pair contains an instance ID and its alarm GUID. For instances of the same alarm, repeat that alarm GUID in each pair.

#### ForceAcknowledgeAlarm

Force acknowledge alarm, bypassing acknowledgement conditions and requirements.

Force acknowledge alarm:
```http
GET /alarm?q=ForceAcknowledgeAlarm({instance-id},{alarm-guid})
```

Parameters:
- `instance-id` (int) - Instance ID returned from TriggerAlarm
- `alarm-guid` (GUID) - Alarm entity GUID

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {}
  }
}
```

### Investigating alarms

Mark alarms as under investigation.

Investigate alarm:
```http
GET /alarm?q=InvestigateAlarm({instance-id},{alarm-guid})
```

Parameters:
- `instance-id` (int) - Alarm instance ID
- `alarm-guid` (GUID) - Alarm entity GUID

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {}
  }
}
```

Investigate multiple alarms in one request:
```http
GET /alarm?q=InvestigateAlarm({{instance-id-1,alarm-guid-1},{instance-id-2,alarm-guid-2}})
```

Each inner pair identifies one alarm instance to mark as under investigation.

### Forwarding alarms

Forward alarm instances to additional recipients.

Forward alarm:
```http
GET /alarm?q=ForwardAlarm({instance-id},{recipient-guid})
```

Parameters:
- `instance-id` (int) - Alarm instance ID
- `recipient-guid` (GUID list) - User or user group GUID list. Even one recipient uses GUID-list syntax: `{user-guid}`

Example:
```http
GET /alarm?q=ForwardAlarm(42,{00000000-0000-0000-0000-000000000003})
```

> [!NOTE]
> The second argument is still a GUID list when you forward to one recipient. `ForwardAlarm(42,user-guid)` does not match the method. Use `ForwardAlarm(42,{user-guid})` instead.

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {}
  }
}
```

Forward alarm to multiple recipients:
```http
GET /alarm?q=ForwardAlarm({instance-id},{recipient-guid-1,recipient-guid-2})
```

In this form, the second argument is a GUID list. Use it when the same alarm instance should be forwarded to multiple users or groups in one request.

### Getting active alarms

Retrieve all currently active alarms in the system. Two endpoints are available:

#### `/activealarms` endpoint

Use `/activealarms` when you need geographic coordinates or forwarding information.

Get active alarms:
```http
GET /activealarms
```

Response (JSON with `Accept: text/json`):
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
        "DynamicContent": "<DynamicContent xmlns:i=\"http://www.w3.org/2001/XMLSchema-instance\"><AttachedEntities xmlns:a=\"http://schemas.microsoft.com/2003/10/Serialization/Arrays\" /><Context>Server breach</Context><ForwardedRecipients xmlns:a=\"http://schemas.microsoft.com/2003/10/Serialization/Arrays\" /><Priority>0</Priority><Urls xmlns:a=\"http://schemas.microsoft.com/2003/10/Serialization/Arrays\" /></DynamicContent>",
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

Key fields:

Core alarm information:
- `InstanceID` (int) - Unique alarm instance ID
- `Guid` (GUID) - Alarm entity GUID
- `TriggerEntity` (GUID) - Source entity that triggered the alarm
- `TriggerEvent` (int) - Event type that triggered the alarm
- `TriggerEventSubType` (int) - Event subtype
- `TriggerTime` (timestamp) - When alarm was triggered
- `CreationTime` (timestamp) - When alarm instance was created

State and priority:
- `State` (byte) - Alarm state: 0 = None, 1 = Active, 2 = Acknowledged, 3 = Source condition under investigation, or 4 = Acknowledgement required.
- `Priority` (byte) - Alarm priority (1-255, lower = higher priority)
- `HasSourceCondition` (bool) - Whether alarm has a source condition

Acknowledgment information:
- `AckTime` (timestamp) - When alarm was acknowledged (null if not acknowledged)
- `AckBy` (GUID) - User who acknowledged the alarm
- `AckByString` (string) - Username of acknowledging user
- `AckReason` (int) - Acknowledgment reason code
- `SourceAckBy` (GUID) - Original acknowledging user (for federated alarms)
- `SourceAckByString` (string) - Original acknowledging username

Investigation:
- `InvestigatedBy` (GUID) - User who investigated the alarm
- `InvestigatedTime` (timestamp) - When alarm was investigated

Context and location:
- `DynamicContent` (string) - Serialized XML containing the context message and alarm attributes. Parse the `<Context>` element to extract the plain-text context string. Use `GetActiveAlarms()` instead if you need the context as a plain string (returned in the `DynamicContext` field).
- `DynamicContextBy` (GUID) - User who set dynamic context.
- `DynamicContextByString` (string) - Username who set context.
- `SourceDynamicContextBy` (GUID) - Original context setter (federated).
- `SourceDynamicContextByString` (string) - Original context setter username.
- `Latitude` (double) - Geographic latitude (if available).
- `Longitude` (double) - Geographic longitude (if available).

Forwarding information:
- `ForwardInformation` (string) - JSON-encoded string containing forwarding details. Parse the string to access `ForwardCount` and `Forwards` array containing:
  - `ForwardedBy` (GUID) - User who forwarded
  - `ForwardedByString` (string) - Forwarding username
  - `ForwardedTo` (GUID array) - Recipients
  - `ForwardedToString` (string array) - Recipient usernames
  - `ForwardedTime` (timestamp) - When forwarded

Other fields:
- `ExternalInstanceID` (int) - External system instance ID
- `OfflinePeriod` (int) - Offline period type

#### `GetActiveAlarms()` method

It does not return the same underlying data as `/activealarms`, so some values can differ in addition to the missing fields.

Get active alarms:
```http
GET /alarm?q=GetActiveAlarms()
```

Response (JSON with `Accept: text/json`):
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

Differences from `/activealarms`:
- Uses `Alarm` instead of `Guid`
- Uses `AckedTime` instead of `AckTime`
- Uses `AckedBy` instead of `AckBy`
- Missing fields: TriggerEventSubType, Latitude, Longitude, all *String fields, ForwardInformation

`GetActiveAlarms()` is not just a trimmed projection of `/activealarms`; some values can differ because the two endpoints expose different underlying data tables.

### Editing alarm context

Modify the context message of an existing alarm instance.

Edit alarm context:
```http
GET /alarm?q=EditAlarmContext({instance-id},{alarm-guid},Updated context message)
```

Parameters:
- `instance-id` (int) - Alarm instance ID
- `alarm-guid` (GUID) - Alarm entity GUID
- Context message (string) - New context text

Example:
```http
GET /alarm?q=EditAlarmContext(42,{c319de11-3fb9-4c42-b4ee-1745c7287799},Investigation complete)
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {}
  }
}
```

### Force acknowledging all alarms

Acknowledge all active alarms at once.

Force acknowledge all alarms:
```http
GET /alarm?q=ForceAcknowledgeAllAlarms()
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {}
  }
}
```

### Checking alarm status

Check if a specific alarm is currently active.

Check if alarm is active:
```http
GET /alarm?q=IsActive({alarm-guid})
```

Parameters:
- `alarm-guid` (GUID) - Alarm entity GUID

Response:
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

### Clearing source conditions

Clear acknowledgement source conditions for alarms triggered with acknowledgement condition requirements.

Clear source condition:
```http
GET /alarm?q=ClearSourceCondition({source-entity-guid},{acknowledgement-condition-id})
```

Parameters:
- `source-entity-guid` (GUID) - Source entity GUID
- `acknowledgement-condition-id` (int) - Acknowledgement condition ID

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {}
  }
}
```

> [!NOTE]
> Use the same `source-entity-guid` and `acknowledgement-condition-id` that were passed to `TriggerAlarm(...)`. If the alarm instance still shows a source condition and remains active after acknowledgement, clear the source condition and then acknowledge the instance again.

### Alarm operation examples

Standard alarm workflow:

1. Trigger the alarm and capture `alarminstanceid` from the response.

    ```http
    GET /alarm?q=TriggerAlarm({alarm-guid})
    ```

    Example response:

    ```json
    {
      "Rsp": {
        "Status": "Ok",
        "Result": {
          "alarminstanceid": 42
        }
      }
    }
    ```

    If `alarminstanceid` is `-1`, stop and resolve the trigger failure before you continue.

2. Forward the alarm to another recipient.

    ```http
    GET /alarm?q=ForwardAlarm(42,{security-group-guid})
    ```

3. Mark the alarm as under investigation.

    ```http
    GET /alarm?q=InvestigateAlarm(42,{alarm-guid})
    ```

4. Acknowledge the alarm when it is resolved.

    ```http
    GET /alarm?q=AcknowledgeAlarm(42,{alarm-guid},Ack)
    ```

Workflow with acknowledgement conditions:

1. Trigger the alarm with an acknowledgement condition.

    ```http
    GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid},1,true)
    ```

2. Try to acknowledge the instance.

    ```http
    GET /alarm?q=AcknowledgeAlarm({instance-id},{alarm-guid},Ack)
    ```

3. If the alarm remains active and still shows a source condition, clear that source condition.

    ```http
    GET /alarm?q=ClearSourceCondition({source-guid},1)
    ```

4. Acknowledge the instance again.

    ```http
    GET /alarm?q=AcknowledgeAlarm({instance-id},{alarm-guid},Ack)
    ```

## Raising system events

Use the event-raising endpoint when you need to generate a supported system event from an integration.

### Raise a system event

Raise system events:

```http
POST /events/RaiseEvent/{eventType}/{entityId}
```

Parameters:
- `{eventType}` - Event type name (for example, CameraMotion, AccessGranted)
- `{entityId}` - GUID or `LogicalId(...)` of the source entity

Example:
```http
POST /events/RaiseEvent/CameraMotion/{camera-guid}
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

> [!NOTE]
> Not every `EventType` value can be raised through this endpoint. Unsupported event types return `Rsp.Status: "Fail"` with `SdkErrorCode: "InvalidOperation"`. You cannot override the event timestamp when you raise a system or custom event through these endpoints.

To check whether a specific event type can be raised, see the `Can Raise` column in [EventType enumeration](web-sdk-enumerations#eventtype-enumeration) in the Web SDK reference.

## Discovering entity events

Before you subscribe to or raise an event, confirm which event types are associated with the target entity.

### Get supported events for an entity

To determine which system events an entity can generate:

```http
GET /entity?q=entity={entityId},SupportedEvents
```

Example response:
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

> [!NOTE]
> `SupportedEvents` shows the system events that the entity normally generates. `RaiseEvent(...)` does not simply mirror this list, but it also does not accept every `EventType` value. Whether a manual raise succeeds depends on the event type and what the current application supports.

## Custom events

Custom events are user-defined events that you can create, retrieve, delete, and raise through the Web SDK.

### Create a custom event

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add({eventId},{name},{entityType})
```

- `{eventId}`: Unique integer ID for the custom event
- `{name}`: Name of the custom event (URL encode if it contains spaces or special characters)
- `{entityType}`: Entity type that can raise this custom event (for example, Camera, Door, Cardholder)

> [!IMPORTANT]
> The `eventId` must be unique across all custom events. Duplicate names are allowed.

Example (simple name):
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add(12345,TemperatureAlert,Camera)
```

Example (name with spaces, URL encoded as `Temperature%20Alert%20High`):
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add(12346,Temperature%20Alert%20High,Camera)
```

### Delete a custom event

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents-{eventId}
```

Example:
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents-12345
```

### Retrieve all custom events

```http
GET /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents
```

Example response:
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

### Get custom events supported by an entity

```http
GET /entity?q=entity={entityId},SupportedCustomEvents
```

Example response:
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

### Raise a custom event

Without message:
```http
POST /events/RaiseCustomEvent/{customEventId}/{entityId}/
```

> [!NOTE]
> When raising a custom event without a message, a trailing slash is required after the entity ID. Without the trailing slash, the server returns HTTP 307 instead of processing the request.

With custom message:
```http
POST /events/RaiseCustomEvent/{customEventId}/{entityId}/{message}
```

With hidden payload:

To attach additional data to a custom event, include a field named `payload` in the multipart request body:

```http
POST /events/RaiseCustomEvent/{customEventId}/{entityId}/{message}
Content-Type: multipart/form-data; boundary=----FormBoundary

------FormBoundary
Content-Disposition: form-data; name="payload"; filename="payload"
Content-Type: application/json

{"orderId": "12345", "customerId": "67890"}
------FormBoundary--
```

The `filename` attribute is optional. The form part must be named `payload`; include a part `Content-Type`, such as `application/json`, when sending raw multipart content.

Parameters:
- `{customEventId}` - Custom event ID
- `{entityId}` - GUID or Logical ID of the source entity
- `{message}` - Visible message displayed in the Monitoring task (URL encode if it contains spaces)

Example:
```http
POST /events/RaiseCustomEvent/12345/LogicalId(Camera,1)/Test%20message
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Report custom events raised on access control entities

An Access Manager role records custom events raised on supported access control entities that it manages. By default, the role excludes events raised on source entities owned by a plugin. This restriction concerns the source entity, not the owner of the custom event definition.

To retrieve a recorded event, use the activity report that matches the source entity type:

| Source entity | Web SDK report | Entity filter |
|---------------|----------------|---------------|
| Access-control area | `AreaActivity` | `Areas@{area-guid}` |
| Cardholder | `CardholderActivity` | `Cardholders@{cardholder-guid}` |
| Credential | `CredentialActivity` | `Credentials@{credential-guid}` |
| Door | `DoorActivity` | `Doors@{door-guid}` |

To query only specific custom events, clear the default standard and custom event filters with `Events*` and `CustomEvents*`, and then add the required positive IDs.

This request template retrieves custom event `12345` for a door. Replace `{door-guid}` with the source door's GUID and adjust the UTC time range to include the event.

```http
GET /report/DoorActivity?q=Doors@{door-guid},Events*,CustomEvents*,CustomEvents@12345,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z),MaximumResultCount=100
```

The returned activity row exposes the custom event ID as a negative `EventType` value. For example, custom event ID `12345` appears as `-12345`. The visible message that you passed to `RaiseCustomEvent` is returned in `CustomEventMessage`.

`AccessControlRawEvent` can confirm that the Access Manager recorded the event in its raw stream, but it does not return `CustomEventMessage`. Use the native activity reports when you need the event message or the entity-specific report columns.

For area events, use an access control area that participates in the access control topology. Use the activity reports listed above to retrieve recorded custom events.

A camera associated with a door-side access point or an area remains the source of any custom event raised on that camera. These associations do not cause the Access Manager role to record camera-sourced custom events. To create a door activity record, pass the door's GUID as `{entityId}` when calling `RaiseCustomEvent`.

## Limitations

- Custom event subscriptions: You can filter by source entity, but not by custom-event ID.
- Event timestamps: Custom timestamps cannot be specified when raising events.
- Alarm filtering: Individual alarm monitoring is not supported. All alarms are sent when monitoring is enabled.
- Custom event uniqueness: Custom event IDs must be unique across the system. Duplicate names are allowed.

## See also

- [Reference](web-sdk-reference): Well-known GUIDs, card format identifiers, and enumerations.
- [The /entity endpoint](web-sdk-entity-operations): The `/entity` endpoint and shared `q=` query syntax.
- [The /action endpoint](web-sdk-actions): The `/action` endpoint and operational commands.
- [Reports](web-sdk-reports): Report query syntax and response formats.
