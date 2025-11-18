The `/incident` endpoint provides programmatic control over Security Center incidents. Incidents are records used to document and track events, investigations, and operational activities within your security environment.

## Table of Contents

1. [Overview](#overview)
2. [HTTP Methods](#http-methods)
3. [Creating Incidents](#creating-incidents)
4. [Reading Incidents](#reading-incidents)
5. [Incident Properties Reference](#incident-properties-reference)
6. [Linking Incidents to Alarms and Events](#linking-incidents-to-alarms-and-events)
7. [Geographic Location Support](#geographic-location-support)
8. [Incident Attachments](#incident-attachments)
9. [Incident Category Management](#incident-category-management)
10. [Batch Operations](#batch-operations)
11. [Error Handling](#error-handling)
12. [Permissions](#permissions)

## Overview

The incident endpoint provides operations for creating and reading incidents.

**Key characteristics:**
- Create new incidents with field initialization
- Read existing incident data
- Support for batch incident creation
- Link incidents to alarms, events, and entities
- Attach data and recordings to incidents
- Geographic location support
- Category management via SystemConfiguration entity
- Uses `q=` parameter for all operations

**Important limitations:**
- Incidents **cannot be updated** after creation via the Web SDK
- Incidents **cannot be deleted** via the Web SDK
- Category management uses the SystemConfiguration entity, not the `/incident` endpoint

## HTTP Methods

| HTTP Method | Purpose | When to Use |
|------------|---------|-------------|
| **PUT** | Create incidents | Creating new incidents |
| **GET** | Read incidents | Retrieving incident data |

**Note:** DELETE and POST methods are not supported on the `/incident` endpoint.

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

**Important:** Always request the `Guid` field to get the newly created incident's identifier.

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
- `Event` (EventType) - Trigger event type (numeric value)
- `EventEntities` (Collection<GUID>) - Entities involved in the event
- `AlarmInstance` (int) - Linked alarm instance ID
- `Location` (GeoCoordinate) - Geographic location

### Creating Incident with Category

**Important:** Categories must exist in the system before assignment.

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
- `Event` - EventType **numeric value** (e.g., 10 for AccessGranted, 11 for AccessRefused)
- `EventEntities` - Collection of entities involved in the event
- `Source` - Entity that raised the event

**Note:** Event values must be numeric. See [Events and Alarms Guide](Web-SDK-Events-and-Alarms.md#event-reference-table) for EventType values.

## Reading Incidents

### Read Specific Fields

Retrieve specific incident properties:

```http
GET /incident?q=incident({incident-guid}),Title,Notes,Category,CreatedBy,CreationTime
```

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

**Note:** Using `incident({guid})` requires GET method for reading properties.

### Get Complete Incident Data

Retrieve all properties of an incident:

```http
GET /incident/{incident-guid}
```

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
GET /incident?q=incident({guid1}),Title,Category,incident({guid2}),Title,Category,incident({guid3}),Title,Category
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
GET /incident?q=incident({incident-guid}),CreatedBy,CreationTime,LastModifiedBy,LastModificationTime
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
| **Title** | String | Write-only* | N/A | Incident title |
| **Notes** | String | Read/Write | "" (empty) | Investigation notes |
| **Category** | String | Read/Write | "" (empty) | Incident category (must exist) |
| **FormattedText** | String | Read/Write | null | Rich text formatted content |
| **Source** | GUID | Read/Write | 00000000-0000-0000-0000-000000000000 | Source entity GUID |
| **Template** | GUID | Read/Write | 00000000-0000-0000-0000-000000000000 | Incident template GUID |
| **Timestamp** | DateTime | Read/Write | 0001-01-01T00:00:00 | When incident occurred |
| **Event** | EventType | Read/Write | "None" | Trigger event type (numeric input, string output) |
| **EventEntities** | Collection<GUID> | Read/Write | [] (empty array) | Entities involved in event |
| **References** | Collection<GUID> | Read/Write | [] (empty array) | Related entities |
| **AlarmInstance** | Integer | Read/Write | -1 | Linked alarm instance ID |
| **Location** | GeoCoordinate | Read/Write | null | Geographic coordinates |
| **CreatedBy** | GUID | Read-only | Authenticated user | User who created incident |
| **CreationTime** | DateTime | Read-only | Current time | Creation timestamp |
| **LastModifiedBy** | GUID | Read-only | Authenticated user | User who last modified |
| **LastModificationTime** | DateTime | Read-only | Current time | Last modification timestamp |

*Title can only be set during creation, not read back via query string (use GET /incident/{guid} instead)

### Read-Only vs Writable Properties

**Read-only properties** (automatically managed):
- `Guid` - Assigned at creation
- `CreatedBy` - Authenticated user at creation
- `CreationTime` - Timestamp when incident created
- `LastModifiedBy` - Authenticated user on last update
- `LastModificationTime` - Timestamp of last update

**Writable properties** (can be set during creation):
- All others listed in table above

**Important:** Incidents cannot be updated after creation via the Web SDK. All writable properties must be set during incident creation.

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
- 29 = DoorForced
- 3 = AlarmTriggered
- 4 = AlarmAcknowledged

See [Events and Alarms Guide](Web-SDK-Events-and-Alarms.md#event-reference-table) for complete list.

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
PUT /incident?q=Title=Outdoor Incident,Notes=Perimeter breach,References@{camera-guid},Location=GeoCoordinate(-73.5673,45.5017),Guid
```

**GeoCoordinate format:**
```
GeoCoordinate(longitude,latitude)
```

**Parameters:**
- `longitude` - Decimal degrees (e.g., -73.5673 for Montreal)
- `latitude` - Decimal degrees (e.g., 45.5017 for Montreal)

**Coordinate ranges:**
- Longitude: -180 to 180
- Latitude: -90 to 90

**Important:** The input order is `(longitude, latitude)`, but the response swaps them!

### Reading Location

```http
GET /incident?q=incident({incident-guid}),Location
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
        "Latitude": -73.5673,
        "Longitude": 45.5017
      }
    }
  }
}
```

**Note:** In the response, `Latitude` contains the longitude value and `Longitude` contains the latitude value. This is a known API behavior.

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

Incidents support attaching custom data and video recordings to provide additional context.

### Attached Data

Store custom key-value data with incidents organized by "attachment kind".

#### Set Attached Data

```http
PUT /incident?q=incident({incident-guid}),SetAttachedData(investigation,{{witness,John Doe},{location,Building A},{time,10:30 AM}})
```

**Parameters:**
- `attachmentKind` - Category/type of attached data (string)
- Data - Dictionary of key-value pairs `{{key1,value1},{key2,value2}}`

**Multiple attachment kinds:**
```http
# Set investigation data
PUT /incident?q=incident({incident-guid}),SetAttachedData(investigation,{{investigator,Jane Smith},{duration,2 hours}})

# Set evidence data
PUT /incident?q=incident({incident-guid}),SetAttachedData(evidence,{{type,Video},{location,Camera 5}})
```

#### Get Attached Data

```http
GET /incident?q=incident({incident-guid}),GetAttachedData(investigation)
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetAttachedData": [
        {
          "Key": "witness",
          "Value": "John Doe"
        },
        {
          "Key": "location",
          "Value": "Building A"
        },
        {
          "Key": "time",
          "Value": "10:30 AM"
        }
      ]
    }
  }
}
```

**Note:** `SetAttachedData` **replaces** all data for the specified attachment kind. To add items, retrieve existing data first, merge, then set all together.

### Attached Recordings

Link Security Desk tile recordings to incidents.

#### Set Tile Recording

```http
PUT /incident?q=incident({incident-guid}),SetAttachedRecordingData(TileIncidentRecording({camera-guid},2025-01-15T10:28:00Z,2025-01-15T10:32:00Z,true))
```

**TileIncidentRecording structure:**
```
TileIncidentRecording({cameraGuid},{startTime},{endTime},{isLocked})
```

**Parameters:**
- `cameraGuid` - Camera entity GUID
- `startTime` - Recording start time (DateTime UTC)
- `endTime` - Recording end time (DateTime UTC)
- `isLocked` - Protected from deletion (boolean)

#### Get Tile Recording

```http
GET /incident?q=incident({incident-guid}),GetTileRecording()
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetTileRecording": {
        "CameraGuid": "camera-guid-here",
        "StartTime": "2025-01-15T10:28:00Z",
        "EndTime": "2025-01-15T10:32:00Z",
        "IsLocked": true
      }
    }
  }
}
```

### Attachment Use Cases

**Investigation notes:**
```http
SetAttachedData(notes,{{entry1,Initial assessment completed},{entry2,Reviewed video footage},{entry3,Interviewed witness}})
```

**Evidence tracking:**
```http
SetAttachedData(evidence,{{item1,Badge #12345 collected},{item2,Access logs exported},{item3,Photos taken}})
```

**Video evidence:**
```http
SetAttachedRecordingData(TileIncidentRecording({camera-guid},2025-01-15T10:25:00Z,2025-01-15T10:35:00Z,true))
```

**Custom metadata:**
```http
SetAttachedData(metadata,{{department,Security},{shift,Night},{severity,High}})
```

## Incident Category Management

Incident categories must exist in the system before they can be assigned to incidents. Category management is performed through the **SystemConfiguration entity** (see [Well-Known Entity GUIDs](Web-SDK-Reference#well-known-entity-guids)), not the `/incident` endpoint.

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

**Important:** Renaming a category updates all incidents using that category to the new name.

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

**Important:**
- Removing a category does **not** delete incidents using that category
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
GET /incident?q=incident({guid1}),Title,Category,CreationTime,incident({guid2}),Title,Notes,incident({guid3}),AlarmInstance,Source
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
      "AddIncidentCategory": true,
      "AddIncidentCategory": true,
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
      "Message": "Could not parse to a GUID value 'invalid-guid' from request 'incident(invalid-guid)'"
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

**Invalid Event value (string instead of numeric):**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not parse value DoorForced for property Event from filter: 'Event=DoorForced'"
    }
  }
}
```

**Invalid GeoCoordinate:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidValue",
      "Message": "Invalid GeoCoordinate: Latitude must be between -90 and 90, Longitude must be between -180 and 180"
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

**Note:** There is no `ModifyIncidents` privilege for updating incidents via Web SDK because incident updates are not supported through this interface.

## Complete Examples Reference

For complete incident operation examples and integration patterns, see the [Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN).

## Additional Resources

- **[Getting Started Guide](Web-SDK-Getting-Started.md)** - Authentication and session basics
- **[Entity Operations Guide](Web-SDK-Entity-Operations.md)** - Understanding q= syntax and data types
- **[Events and Alarms Guide](Web-SDK-Events-and-Alarms.md)** - Event monitoring and alarm operations
- **[Actions Guide](Web-SDK-Actions.md)** - Action endpoint for operational commands
- **[Entity Reference](Web-SDK-Entity-Reference.md)** - Data types and formats
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Complete incident examples
