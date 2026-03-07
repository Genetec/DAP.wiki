# The /incident Endpoint

The `/incident` endpoint provides programmatic control over Security Center incidents. Incidents are records used to document and track events, investigations, and operational activities within your security environment.

## Overview

The incident endpoint provides operations for creating, reading, and updating incidents.

**Key characteristics:**
- Create new incidents with field initialization
- Read existing incident data
- Update existing incident properties
- Support for batch incident creation
- Link incidents to alarms, events, and entities
- Attach data and recordings to incidents
- Geographic location support
- Category management via SystemConfiguration entity
- Uses `q=` parameter for all operations

**Important limitations:**
- Incidents **cannot be deleted** via the Web SDK
- Updating incidents requires the `ModifyIncidents` privilege
- Category management uses the SystemConfiguration entity, not the `/incident` endpoint

## HTTP Methods

| HTTP Method | Purpose | When to Use |
|------------|---------|-------------|
| **PUT** | Create or update incidents | Creating new incidents or modifying existing ones |
| **GET** | Read incidents | Retrieving incident data |

> [!NOTE]
> DELETE and POST methods are not supported on the `/incident` endpoint.

## Creating Incidents

### Basic Incident Creation

Create a new incident and retrieve its GUID:

```http
PUT /incident?q=Title=Security Breach,Notes=Unauthorized access detected,Guid
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Guid": "68f12d82-4831-4944-b894-375599c5e596"
    }
  }
}
```

> [!IMPORTANT]
> Always request the `Guid` field to get the newly created incident's identifier.

### Setting Incident Properties During Creation

**All writable incident properties:**
```http
PUT /incident?q=Title=Perimeter Breach,Notes=Motion detected in restricted area,Category=Security,FormattedText=<p>Detailed notes</p>,Source={camera-guid},Timestamp=2025-01-15T10:30:00Z,References@{entity-guid1}@{entity-guid2},Guid
```

**Key properties:**
- `Title` (string) - Incident title
- `Notes` (string) - Investigation notes and details
- `Category` (string) - Incident category (must exist in system)
- `FormattedText` (string) - Rich text formatted content
- `Source` (GUID) - Source entity GUID
- `Timestamp` (DateTime) - When incident occurred (defaults to 0001-01-01T00:00:00)
- `References` (Collection<GUID>) - Related entity GUIDs
- `Template` (GUID) - Incident template GUID
- `Event` (EventType) - Trigger event type (enum name or numeric value)
- `EventEntities` (Collection<GUID>) - Entities involved in the event
- `AlarmInstance` (int) - Linked alarm instance ID
- `Location` (GeoCoordinate) - Geographic location

### Creating Incident with Category

> [!IMPORTANT]
> Categories must exist in the system before assignment.

```http
PUT /incident?q=Title=Door Forced Open,Notes=Maintenance required,Category=Security,Guid
```

**If category doesn't exist:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not save incident: Unknown category"
    }
  }
}
```

**Solution:** Add the category first using SystemConfiguration entity (see [Incident Category Management](#incident-category-management)).

### Creating Incident from Alarm

Link incident to a triggered alarm:

```http
PUT /incident?q=Title=Alarm Investigation,AlarmInstance=42,Source={alarm-guid},References@{alarm-guid}@{source-entity-guid},Guid
```

**Parameters:**
- `AlarmInstance` - Instance ID returned from `TriggerAlarm()`
- `Source` - Alarm entity GUID
- `References` - Related entities

### Creating Incident from Event

Associate incident with a specific event type:

```http
PUT /incident?q=Title=Access Denied Event,Event=10,Source={door-guid},EventEntities@{cardholder-guid}@{credential-guid},References@{door-guid},Guid
```

**Parameters:**
- `Event` - EventType value (numeric or enum name, e.g., `10` or `None`)
- `EventEntities` - Collection of entities involved in the event
- `Source` - Entity that raised the event

> [!NOTE]
> `Event` accepts valid EventType enum names and numeric values. See [Events and Alarms Guide](web-sdk-events-and-alarms#event-reference-table) for common EventType values.

## Reading Incidents

### Read Specific Fields

Retrieve specific incident properties:

```http
GET /incident?q=GetIncident({incident-guid}),Title,Notes,Category,CreatedBy,CreationTime
```

Use `GetIncident({guid})` as the existing-incident selector. `incident({guid})` is not a valid selector on `/incident`.

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Title": "Security Breach",
      "Notes": "Unauthorized access detected",
      "Category": "Security",
      "CreatedBy": "00000000-0000-0000-0000-000000000003",
      "CreationTime": "2025-11-15T08:05:50.38Z"
    }
  }
}
```

### Get Complete Incident Data

Retrieve all properties of an incident:

```http
GET /incident/{incident-guid}
```

`GET /incident/{incident-guid}` does not support field projection. It always returns the full incident object.

**Response includes all incident properties:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Guid": "68f12d82-4831-4944-b894-375599c5e596",
      "Title": "Test Incident",
      "Notes": "",
      "Category": "",
      "FormattedText": null,
      "Source": "00000000-0000-0000-0000-000000000000",
      "Template": "00000000-0000-0000-0000-000000000000",
      "Timestamp": "0001-01-01T00:00:00",
      "Event": "None",
      "EventEntities": [],
      "References": [],
      "AlarmInstance": -1,
      "Location": null,
      "CreatedBy": "00000000-0000-0000-0000-000000000003",
      "CreationTime": "2025-11-15T08:05:50.38Z",
      "LastModifiedBy": "00000000-0000-0000-0000-000000000003",
      "LastModificationTime": "2025-11-15T08:05:50.38Z"
    }
  }
}
```

### Read Multiple Incidents

Query multiple incidents in one request:

```http
GET /incident?q=GetIncident({guid1}),Title,Category,GetIncident({guid2}),Title,Category,GetIncident({guid3}),Title,Category
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Title": "Incident 1",
        "Category": "Security"
      },
      {
        "Title": "Incident 2",
        "Category": "Safety"
      },
      {
        "Title": "Incident 3",
        "Category": "Operational"
      }
    ]
  }
}
```

### Read Incident Metadata

Retrieve creation and modification metadata:

```http
GET /incident?q=GetIncident({incident-guid}),CreatedBy,CreationTime,LastModifiedBy,LastModificationTime
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "CreatedBy": "00000000-0000-0000-0000-000000000003",
      "CreationTime": "2025-11-15T08:05:50.38Z",
      "LastModifiedBy": "00000000-0000-0000-0000-000000000003",
      "LastModificationTime": "2025-11-15T08:05:50.38Z"
    }
  }
}
```

## Incident Properties Reference

### Complete Property List

| Property | Type | Read/Write | Default Value | Description |
|----------|------|------------|---------------|-------------|
| **Guid** | GUID | Read-only | Auto-generated | Unique incident identifier |
| **Title** | String | Read/Write | "" (empty) | Incident title |
| **Notes** | String | Read/Write | "" (empty) | Investigation notes |
| **Category** | String | Read/Write | "" (empty) | Incident category (must exist) |
| **FormattedText** | String | Read/Write | null | Rich text formatted content |
| **Source** | GUID | Read/Write | 00000000-0000-0000-0000-000000000000 | Source entity GUID |
| **Template** | GUID | Read/Write | 00000000-0000-0000-0000-000000000000 | Incident template GUID |
| **Timestamp** | DateTime | Read/Write | 0001-01-01T00:00:00 | When incident occurred |
| **Event** | EventType | Read/Write | "None" | Trigger event type (enum name or numeric value on input) |
| **EventEntities** | Collection<GUID> | Read/Write | [] (empty array) | Entities involved in event |
| **References** | Collection<GUID> | Read/Write | [] (empty array) | Related entities |
| **AlarmInstance** | Integer | Read/Write | -1 | Linked alarm instance ID |
| **Location** | GeoCoordinate | Read/Write | null | Geographic coordinates |
| **CreatedBy** | GUID | Read-only | Authenticated user | User who created incident |
| **CreationTime** | DateTime | Read-only | Current time | Creation timestamp |
| **LastModifiedBy** | GUID | Read-only | Authenticated user | User who last modified |
| **LastModificationTime** | DateTime | Read-only | Current time | Last modification timestamp |

### Read-Only vs Writable Properties

**Read-only properties** (automatically managed):
- `Guid` - Assigned at creation
- `CreatedBy` - Authenticated user at creation
- `CreationTime` - Timestamp when incident created
- `LastModifiedBy` - Authenticated user on last update
- `LastModificationTime` - Timestamp of last update

**Writable properties** (can be set during creation or updated later):
- All others listed in table above

> [!IMPORTANT]
> Updating existing incidents requires the `ModifyIncidents` privilege.

## Updating Incidents

Update properties on an existing incident using `GetIncident({guid})` with PUT:

```http
PUT /incident?q=GetIncident({incident-guid}),Notes=Updated investigation notes
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

Update multiple properties at once:

```http
PUT /incident?q=GetIncident({incident-guid}),Notes=Case reassigned,Category=Security
```

## Linking Incidents to Alarms and Events

### Linking to Alarm Instance

When an alarm triggers and you want to create a follow-up incident:

**Step 1: Trigger alarm and capture instance ID**
```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-guid})
```

**Response:**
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

**Step 2: Create incident linked to alarm instance**
```http
PUT /incident?q=Title=Alarm Follow-up,AlarmInstance=42,Source={alarm-guid},References@{alarm-guid}@{source-guid},Guid
```

### Linking to Event

Associate incident with specific event occurrence:

```http
PUT /incident?q=Title=Access Violation,Event=11,Source={door-guid},EventEntities@{cardholder-guid}@{credential-guid}@{door-guid},References@{door-guid}@{cardholder-guid},Timestamp=2025-01-15T10:30:15Z,Guid
```

**Fields explained:**
- `Event` - Numeric EventType value (11 = AccessRefused)
- `Source` - Entity that raised the event
- `EventEntities` - All entities involved (cardholder, credential, door, etc.)
- `References` - Primary entities for incident context
- `Timestamp` - Exact time event occurred

**Common EventType numeric values:**
- 10 = AccessGranted
- 11 = AccessRefused
- 27 = DoorOpen
- 28 = DoorClose
- 1031 = DoorForceOpen
- 3 = AlarmTriggered
- 4 = AlarmAcknowledged

See [Events and Alarms Guide](web-sdk-events-and-alarms#event-reference-table) for complete list.

### Complete Alarm-to-Incident Workflow

**Automated workflow example:**

```http
# 1. Trigger alarm
GET /alarm?q=TriggerAlarm({alarm-guid},{door-guid})

# Response: { "alarminstanceid": 42 }

# 2. Create incident linked to alarm
PUT /incident?q=Title=Door Breach Investigation,Notes=Forced door entry detected,AlarmInstance=42,Event=29,Source={door-guid},EventEntities@{door-guid},References@{alarm-guid}@{door-guid},Timestamp=2025-01-15T10:30:00Z,Category=Security,Guid

# 3. Optionally acknowledge alarm
GET /alarm?q=ForceAcknowledgeAlarm(42,{alarm-guid})
```

## Geographic Location Support

Incidents support geographic coordinates for mapping incident locations.

### Setting Location During Creation

```http
PUT /incident?q=Title=Outdoor Incident,Notes=Perimeter breach,References@{camera-guid},Location=GeoCoordinate(45.5017,-73.5673),Guid
```

**GeoCoordinate format:**
```
GeoCoordinate(latitude,longitude)
```

**Parameters:**
- `latitude` - Decimal degrees (e.g., 45.5017 for Montreal)
- `longitude` - Decimal degrees (e.g., -73.5673 for Montreal)

### Reading Location

```http
GET /incident?q=GetIncident({incident-guid}),Location
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Location": {
        "IsUnknown": false,
        "Altitude": null,
        "Latitude": 45.5017,
        "Longitude": -73.5673
      }
    }
  }
}
```

### Use Cases for Location

**Mobile incidents:**
- Patroller incidents with GPS coordinates
- Mobile asset tracking incidents
- Outdoor perimeter breaches

**Integration with maps:**
- Display incidents on facility maps
- Geographic clustering analysis
- Proximity-based incident correlation

## Incident Attachments

The endpoint exposes read methods for incident attached data and tile recording metadata.

### Attached Data

Retrieve custom key-value data attached to incidents, organized by "attachment kind".

#### Get Attached Data

```http
PUT /incident?q=GetIncident({incident-guid}),GetAttachedData(investigation)
```

This call must use `PUT`. `GET /incident?q=...GetAttachedData(...)` is rejected because method calls are not allowed in the GET query endpoint.

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetAttachedData": [
        {
          "Identifier": "witness",
          "Data": "John Doe"
        }
      ]
    }
  }
}
```

### Attached Recordings

Retrieve tile recordings linked to incidents.

#### Get Tile Recording

```http
PUT /incident?q=GetIncident({incident-guid}),GetTileRecording()
```

This call must use `PUT`. `GET /incident?q=...GetTileRecording()` is rejected because method calls are not allowed in the GET query endpoint.

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetTileRecording": {}
    }
  }
}
```

`SetAttachedData(...)` and `SetAttachedRecordingData(...)` are not callable through the `/incident` query string parser.

## Incident Category Management

Incident categories must exist in the system before they can be assigned to incidents. Category management is performed through the **SystemConfiguration entity** (see [Well-Known Entity GUIDs](web-sdk-reference#well-known-entity-guids)), not the `/incident` endpoint.

**SystemConfiguration GUID:** `00000000-0000-0000-0000-000000000007`

### Get All Categories

```http
GET /entity?q=entity=00000000-0000-0000-0000-000000000007,GetIncidentCategories()
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetIncidentCategories": [
        "Security",
        "Safety Incidents",
        "Operational",
        "Maintenance"
      ]
    }
  }
}
```

### Add New Category

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,AddIncidentCategory(Emergency Response)
```

**URL encoding note:** If category name contains spaces or special characters, URL encode it:
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,AddIncidentCategory(Emergency%20Response)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "AddIncidentCategory": true
    }
  }
}
```

**Result values:**
- `true` - Category added successfully
- `false` - Category already exists

### Edit Category

Rename an existing category:

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,EditIncidentCategory(Security,Security Incidents)
```

**Parameters:**
- First parameter: Original category name
- Second parameter: New category name

**URL encoding example:**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,EditIncidentCategory(Security,Security%20Incidents)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "EditIncidentCategory": true
    }
  }
}
```

**Result values:**
- `true` - Category renamed successfully
- `false` - Original category not found or new name already exists

> [!IMPORTANT]
> Renaming a category updates all incidents using that category to the new name.

### Remove Category

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,RemoveIncidentCategory(Maintenance)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "RemoveIncidentCategory": true
    }
  }
}
```

**Result values:**
- `true` - Category removed successfully
- `false` - Category not found

> [!IMPORTANT]
> - Removing a category does **not** delete incidents using that category
- Incidents with removed category will retain the category value
- Removed category will not appear in category dropdown/autocomplete

### Category Validation on Incident Creation

When creating an incident with a category:

**Valid category (exists in system):**
```http
PUT /incident?q=Title=Test,Category=Security,Guid
```
✅ Success

**Invalid category (does not exist):**
```http
PUT /incident?q=Title=Test,Category=NonExistent,Guid
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not save incident: Unknown category"
    }
  }
}
```

**Solution:** Add category before creating incident:
```http
# Step 1: Add category
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,AddIncidentCategory(NonExistent)

# Step 2: Create incident
PUT /incident?q=Title=Test,Category=NonExistent,Guid
```

### Category Management Best Practices

**Establish categories early:**
- Define standard categories during system setup
- Use consistent naming conventions
- Avoid special characters in category names

**Common category schemes:**

**By type:**
- Security, Safety, Operational, Maintenance, Administrative

**By severity:**
- Critical, High, Medium, Low, Informational

**By department:**
- Physical Security, IT Security, Facilities, HR, Operations

**By workflow:**
- New, Investigating, Pending Review, Resolved, Closed

**Category naming:**
- Use clear, descriptive names
- Avoid abbreviations unless widely understood
- Be consistent with capitalization
- Keep names concise (under 30 characters)

## Batch Operations

### Batch Incident Creation

Create multiple incidents in a single request using the `NewIncident` keyword:

```http
PUT /incident?q=Title=Incident 1,Notes=First incident,Category=Security,NewIncident,Title=Incident 2,Notes=Second incident,Category=Security,NewIncident,Title=Incident 3,Notes=Third incident,Category=Security
```

**How it works:**
1. Properties before first `NewIncident` create the first incident
2. Each `NewIncident` keyword triggers creation of the previous incident and starts a new one
3. Properties after a `NewIncident` apply to that new incident
4. Final incident is created when request completes

> [!IMPORTANT]
> Batch incident creation is not all-or-nothing. Each incident is created before the request moves on to the next `NewIncident` block. If a later block fails, incidents that were already created remain created. If you need to track partial success, request `Guid` for each incident in the batch.

**Response (without Guid requested):**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

**To retrieve GUIDs of created incidents:**
```http
PUT /incident?q=Title=Incident 1,Category=Security,Guid,NewIncident,Title=Incident 2,Category=Security,Guid
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Guid": "2e6e5fc5-dc10-4094-acfd-a0b1f3bcb382"
      },
      {
        "Guid": "eeb169ed-98bb-4ddb-a46d-e6ea88d7db80"
      }
    ]
  }
}
```

### Batch Read Operations

Query multiple incidents with different fields:

```http
GET /incident?q=GetIncident({guid1}),Title,Category,CreationTime,GetIncident({guid2}),Title,Notes,GetIncident({guid3}),AlarmInstance,Source
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Title": "Incident 1",
        "Category": "Security",
        "CreationTime": "2025-11-15T08:00:00Z"
      },
      {
        "Title": "Incident 2",
        "Notes": "Investigation notes"
      },
      {
        "AlarmInstance": 42,
        "Source": "alarm-guid"
      }
    ]
  }
}
```

### Batch Category Operations

**Add multiple categories:**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,AddIncidentCategory(Security),AddIncidentCategory(Safety),AddIncidentCategory(Operational)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "AddIncidentCategory": true
    }
  }
}
```

## Error Handling

### Successful Operation

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Guid": "68f12d82-4831-4944-b894-375599c5e596"
    }
  }
}
```

### Failed Operation

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not find property 'InvalidProperty' from filter: 'InvalidProperty=test'"
    }
  }
}
```

### Common Errors

**Invalid category:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not save incident: Unknown category"
    }
  }
}
```

**Using GET method for incident creation:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Cannot create new incident with GET method: NewIncident"
    }
  }
}
```

**Invalid property name:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not find property 'Description' from filter: 'Description=test'"
    }
  }
}
```

**Invalid GUID format:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidValue",
      "Message": "Could not parse to a GUID value 'invalid-guid' from request 'GetIncident(invalid-guid)'"
    }
  }
}
```

**Incident not found:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "NotFound",
      "Message": "Incident with GUID '{guid}' not found"
    }
  }
}
```

**Permission denied (create incidents):**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Cannot create incidents without CreateIncidents privilege"
    }
  }
}
```

**Permission denied (modify incidents):**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Cannot execute following operation without ModifyIncidents privilege"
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
      "Message": "Must supply query."
    }
  }
}
```

**Invalid Event value (unrecognized enum name):**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not parse value InvalidEventName for property Event from filter: 'Event=InvalidEventName'"
    }
  }
}
```

**Unsupported attached-data setter call:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not call method SetAttachedData from SetAttachedData(...). Error: No method matches the parameters."
    }
  }
}
```

## Permissions

### Required Privileges

**Create incidents:**
- Privilege: `CreateIncidents`
- Operations: PUT with new incident

**View incidents:**
- Privilege: `ViewIncidents`
- Operations: GET operations

**Update incidents:**
- Privilege: `ModifyIncidents`
- Operations: PUT with `GetIncident({guid})` to modify existing incidents

**Manage categories:**
- Privilege: `ModifyIncidents` (required for category operations on SystemConfiguration entity)
- Operations: `AddIncidentCategory`, `EditIncidentCategory`, `RemoveIncidentCategory`

### Checking User Privileges

Configure privileges in **Config Tool**:
1. Navigate to User configuration
2. Select user or user group
3. Go to Privileges tab
4. Find "Incidents" section
5. Enable required privileges

## Complete Examples Reference

For complete incident operation examples and integration patterns, see the [Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN).

## See also

- **[Getting Started Guide](web-sdk-getting-started)** - Authentication and session basics
- **[Entity Operations Guide](web-sdk-entity-operations)** - Understanding q= syntax and data types
- **[Events and Alarms Guide](web-sdk-events-and-alarms)** - Event monitoring and alarm operations
- **[Actions Guide](web-sdk-actions)** - Action endpoint for operational commands
- **[Entity Reference](web-sdk-reference)** - Data types and formats
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Complete incident examples
