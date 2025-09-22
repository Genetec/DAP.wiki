# Triggering Alarms

The Web SDK exposes an `/alarm` endpoint that lets you create new alarm instances. All variants of the `TriggerAlarm(...)` call return a response with `Rsp.Result.alarminstanceid`. This identifier uniquely represents the raised instance and can be used for follow-up actions such as acknowledgement.

## Parameters overview

| Parameter | Required | Description |
|-----------|----------|-------------|
| **alarm** | Yes | Alarm entity to trigger. Accepts a GUID or a Logical ID. |
| **sourceEntity** | No | Originating entity. Accepts a GUID or a Logical ID. Use `00000000-0000-0000-0000-000000000000` if not applicable. |
| **DynamicAlarmContent("text")** | No | Wrapper for context and attributes. The string can be empty (`""`) if you only need attributes. |
| **Priority** | No | Integer 1–255. Must be placed inside `DynamicAlarmContent{...}`. |
| **AttachedEntities@...** | No | One or more entity GUIDs or Logical IDs linked to the alarm instance. Must be inside `DynamicAlarmContent{...}`. |
| **ForwardedRecipients@...** | No | One or more user or group GUIDs or Logical IDs to receive the forwarded alarm. Must be inside `DynamicAlarmContent{...}`. |
| **Urls@...** | No | One or more links providing additional context. Must be inside `DynamicAlarmContent{...}`. |
| **acknowledgementConditionId** | No | Integer ID of an acknowledgement condition configured on the alarm. |
| **userAcknowledgementRequired** | No | Boolean (`true` or `false`) that enforces manual acknowledgement. |
| **GeoCoordinate(longitude,latitude)** | No | Map location for the alarm instance, in decimal degrees. |

**Note.** Attributes such as Priority, AttachedEntities, ForwardedRecipients, and Urls only work inside a `DynamicAlarmContent(...) { ... }` block.

## Minimal trigger

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4)
```

**Sample response:**

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "alarminstanceid": "c9f32a43-4b5a-4b38-8d91-f7aa7b7a7e99"
    }
  }
}
```

## With a source entity

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,1f4b4d4c-6f29-4d54-a61e-489c28b77685)
```

## With context string

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Door forced open"))
```

## With extended content

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Server room breach"){Priority=100,AttachedEntities@0aaabbbb-cccc-dddd-eeee-ffffffffffff,ForwardedRecipients@11111111-2222-3333-4444-555555555555,Urls@https://tickets.example/INC-42})
```

## With attached entities only

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent(""){AttachedEntities@0aaabbbb-cccc-dddd-eeee-ffffffffffff@11111111-2222-3333-4444-555555555555})
```

## With acknowledgement settings

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,1,true)
```

## With geographic coordinates

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Perimeter alarm"),GeoCoordinate(46.506335,6.496329))
```