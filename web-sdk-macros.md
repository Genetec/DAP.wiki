# Monitoring running macros

The Web SDK provides endpoints to monitor macros that are currently executing in Security Center. These endpoints return information about running macro instances, including which macro entity is running, who started it, and when it started.

To start or stop macros, use the `/action` endpoint. For more information, see [The /action Endpoint](web-sdk-actions#macro-control).

## Listing running macro GUIDs

Retrieve a list of entity GUIDs for all currently running macros.

```http
GET /activemacros
```

**Response:**

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
    ]
  }
}
```

The result is an empty array when no macros are running.

## Listing running macro details

Retrieve detailed information about all currently running macros, including the execution ID, instigator, and start time.

```http
GET /activemacrosdetails
```

**Response:**

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Entity": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "ExecutionId": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
        "Instigator": "00000000-0000-0000-0000-000000000003",
        "StartTime": "2026-02-27T15:30:00Z"
      }
    ]
  }
}
```

**Response fields:**

* **Entity**: The GUID of the macro entity that is running
* **ExecutionId**: The unique identifier for this specific execution instance. Use this GUID with the `StopMacro` action to stop the macro.
* **Instigator**: The GUID of the user who started the macro
* **StartTime**: The UTC timestamp of when the macro started executing

The result is an empty array when no macros are running.
