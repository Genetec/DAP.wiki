# The /entity Endpoint

The `/entity` endpoint supports retrieving, updating, creating, deleting, and executing actions on entities.

The request must use the `q=` query parameter to describe which entities and what actions are involved.

## Supported Operations

-   Retrieving specific fields (e.g., `Name`, `Description`, `BuildingCode`)
-   Updating field values (e.g., `Name=Front Lobby`, `IsEnabled=true`)
-   Modifying multi-value fields (e.g., `UnlockSchedules@{guid}`)
-   Executing methods (e.g., `SetBuzzerState(true)`)
-   Creating new entities (e.g., `NewEntity(Credential)`)
-   Deleting entities using `DELETE /entity/{guid}`)
-   Combining multiple operations (create, read, update) across multiple entities in a single `POST` request

## HTTP Method Usage

-   Use `GET` to retrieve field values
-   Use `POST` for updating, creating and excuting actions
-   Use `DELETE` to delete an entity
-   The operations are encoded in the `q=` parameter (no JSON body)

## Retrieving properties

### Retrieve a Specific Entity by GUID or Logical ID

```http
GET /entity?q=entity={entityGuid},Name,Description
```

or using a logical identifier:

```http
GET /entity?q=entity=LogicalID(Cardholder,1),Name
```

-   Retrieves entities by GUID or LogicalID
-   The `LogicalID` syntax takes two parameters: the entity type and the logical number

### Field Projection Syntax

A projection defines which fields to return in the response. You must specify them explicitly otherwise, no data will be returned.

```http
GET /entity?q=entity={entityGuid},EntityType,ModifiedOn,CustomField1
```

-   Fields must be listed explicitly after the `entity=...` portion
-   Field names are case-sensitive and must match exactly
-   You must specify at least one field to retrieve

### Multiple Entities in Single Request

Multiple `entity=` segments must be combined under a single `q=` parameter. Each `entity=` entry must be followed by one or more fields to retrieve.

```http
GET /entity?q=entity={guid1},Name,entity={guid2},Name,Description
```

```http
GET /entity?q=entity=LogicalID(Cardholder,12),Name,MobilePhoneNumber
```

```http
GET /entity?q=entity={guid1},Name,entity={guid2},Name
```

-   Each `entity=` entry must specify at least one projected field
-   Responses include one result per entity
-   You must include at least one field to retrieve

### Access Custom Fields

```http
GET /entity?q=entity={guid},BuildingCode
```

-   Custom fields must be referenced using their exact configured name
-   Custom field names containing spaces or special characters are not supported

## Update Operations

### Update Fields (requires `POST`)

```http
POST /entity?q=entity={guid},Name=New Name,Description=Updated description
```

-   Updates must use the `POST` method
-   All changes are encoded in the `q=` query string
-   No request body is used

## Modifying Multi-Value Fields

### What are Multi-Value Fields?

Multi-value fields are lists, collections, one-to-many relations, etc. They can contain any data type and represent fields that can hold multiple values rather than a single value.

**Examples of multi-value fields:**

-   `UnlockSchedules` - list of schedule GUIDs
-   Collections of strings, numbers, or other data types
-   One-to-many entity relationships

### Field Behavior and Limitations

-   **Not all multi-value fields support set operations** - some only support add/remove
-   **Some multi-value fields are read-only** - just as some single-value fields are read-only
-   **Read-only multi-value fields may provide specific methods** for modifications

**Example of method-based modification for read-only multi-value field:**

```http
POST /entity?q=entity={elevator},AddCamera({camera})
POST /entity?q=entity={elevator},RemoveCamera({camera})
GET /entity?q=entity={elevator},Cameras
```

### Alternative Syntax for Multi-Value Operations

Some multi-value field operations support both symbolic syntax and method-based syntax:

**Add operations:**

```http
POST /entity?q=entity={door},UnlockSchedules@{scheduleId}
POST /entity?q=entity={door},UnlockSchedules.Add({scheduleId})
```

**Remove operations:**

```http
POST /entity?q=entity={door},UnlockSchedules-{scheduleId}
POST /entity?q=entity={door},UnlockSchedules.Remove({scheduleId})
```

**Clear operations:**

```http
POST /entity?q=entity={door},UnlockSchedules*
POST /entity?q=entity={door},UnlockSchedules.Clear()
```

**Important limitation:** The symbolic syntax supports multiple values in one operation, but the method syntax does NOT support chaining:

**Supported (symbolic syntax):**

```http
POST /entity?q=entity={door},UnlockSchedules@{scheduleId1}@{scheduleId2}@{scheduleId3}
```

**NOT supported (method chaining):**

```http
POST /entity?q=entity={door},UnlockSchedules.Add({scheduleId1}).Add({scheduleId2})
```

**Therefore:**

-   For single operations: Choose either syntax based on preference
-   For multiple values: Must use symbolic syntax (`@{id1}@{id2}@{id3}`)

### Modify Multi-Value Fields

**Add:**

```http
POST /entity?q=entity={doorGuid},UnlockSchedules@{scheduleGuid}
```

**Remove:**

```http
POST /entity?q=entity={doorGuid},UnlockSchedules-{scheduleGuid}
```

**Clear All:**

```http
POST /entity?q=entity={doorGuid},UnlockSchedules*
```

**Clear and Add:**

```http
POST /entity?q=entity={doorGuid},UnlockSchedules*@{scheduleGuid}
```

**Add Multiple:**

```http
POST /entity?q=entity=201c7625-97b6-4ea6-a4d6-ff5cf279cdb4,UnlockSchedules@fdc60e2e-5c02-41fc-9ea2-5aa57f30cfb1@a8a69df6-2ba5-4434-bf7f-4a4d911d56b2
```

**Remove Multiple:**

```http
POST /entity?q=entity=201c7625-97b6-4ea6-a4d6-ff5cf279cdb4,UnlockSchedules-fdc60e2e-5c02-41fc-9ea2-5aa57f30cfb1
```

**Set single (when supported):**

```http
POST /entity?q=entity={doorGuid},UnlockSchedules={guid1}@{guid2}
```

**Set  multiple (when supported):**

```http
POST /entity?q=entity=201c7625-97b6-4ea6-a4d6-ff5cf279cdb4,UnlockSchedules={guid1}@{guid2}@{guid3}
```

-   Multiple values are separated by the '@' character for adding
-   Multiple values are separated by the '-' character for removing
-   The '*' character clears all values
-   You can combine clear with add: `*@{value}` clears all then adds specified values
-   The '=' character sets all values (when supported by the field)
-   This syntax applies to any supported multi-value field

## Method Execution

### Execute a Method on an Entity

```http
POST /entity?q=entity={doorGuid},SetBuzzerState(true)
```

-   Must use the `POST` method
-   Method name is followed by arguments in parentheses
-   Only entity-supported methods are allowed

## Create Operations

### Create a New Entity

```http
POST /entity?q=entity=NewEntity(Credential),Name=Test Card,Guid
```

-   Use `NewEntity(EntityType)` to create a new entity
-   Additional attributes can be initialized inline

## Delete Operations

### Delete an Entity

```http
DELETE /entity/{guid}
```

-   Deletes the entity identified by GUID or LogicalID

## Combined Operations

### Mixed Request: Create, Update, and Retrieve Multiple Entities

```http
POST /entity?q=entity=NewEntity(Cardholder),Name=Alice Smith,FirstName=Alice,LastName=Smith,Guid,entity=LogicalID(Credential,42),Name=My Credential,entity=ba98dc20-dc61-48ec-b70f-71c987777401,Name,Description
```

-   This request creates a cardholder, updates a credential, and retrieves fields from another entity
-   You can combine creation, updates, and field projections for multiple entities, including different entity types in a single `POST` request
-   It is valid to create one entity, update another, and retrieve fields from others, all in the same request

## Examples

**Retrieve fields from a single entity:**

```http
GET /entity?q=entity=ba98dc20-dc61-48ec-b70f-71c987777401,Name,Description
```

**Retrieve fields from multiple entities:**

```http
GET /entity?q=entity=ba98dc20-dc61-48ec-b70f-71c987777401,Name,entity=fcbbe59a-7036-4dc7-ae5a-2e4a23011e0c,Name,ModifiedOn
```

**Retrieve a custom field:**

```http
GET /entity?q=entity=1c9ae058-d65e-44b6-8a03-8ae663e15963,BuildingCode
```

BuildingCode is the custom field name.

**Update multiple fields:**

```http
POST /entity?q=entity=1c9ae058-d65e-44b6-8a03-8ae663e15963,Name=South Door,Description=Exit near loading dock
```

**Call a method:**

```http
POST /entity?q=entity=cb7cd9c5-44ef-447e-b35e-bb2cd8cdee41,SetBuzzerState(true)
```

**Create a cardholder:**

```http
POST /entity?q=entity=NewEntity(Cardholder),FirstName=John,LastName=Doe
```

**Delete an entity:**

```http
DELETE /entity/63e17dc2-0c51-4667-b8e3-1894d652558f
```

**Set multiple value field**

```http
POST /entity?q=entity=201c7625-97b6-4ea6-a4d6-ff5cf279cdb4,UnlockSchedules={guid1}@{guid2}@{guid3}
```

## Limitations

-   Field names must be exact and case-sensitive
-   Custom field names with spaces or special characters are not supported
-   You must specify at least one field to retrieve
-   The endpoint supports **GET** for reading field values and **POST** for applying updates
-   Use **GET** when retrieving entity data only
-   Use **POST** when modifying one or more fields or multi-value fields
-   A single POST can include both queries and updates
-   Multiple entity types may be included in the same request
-   GET requests are limited by maximum URL length. If the request exceeds this limit, the server will return HTTP status code **414 URI Too Long**

## Alternative Entity Endpoints

The `?q=` syntax is the **primary operational interface** for entity management. It's the only way to create, update, execute methods, and modify multi-value fields.

The following endpoints provide **read-only** convenience access:

**GET /entity/{id}**

-   Returns ALL properties (base + type-specific) of a single entity
-   Base properties: Name, Description, LogicalID, Guid, EntityType, CreatedOn, etc.
-   Type-specific properties: FirstName, LastName (Cardholder), IsLocked (Door), etc.
-   Supports both GUID and LogicalID format: `LogicalID(EntityType,ID)`

**GET /entity/basic/{id}**

-   Returns only base class properties (Name, Description, LogicalID, Guid, EntityType, CreatedOn, etc.)
-   No type-specific properties included

**GET /entity/exists/{id}**

-   Validates that an entity exists

## Triggering alarms

The Web SDK exposes an `/alarm` endpoint that lets you create new alarm instances. All variants of the `TriggerAlarm(...)` call return a response with `Rsp.Result.alarminstanceid`. This identifier uniquely represents the raised instance and can be used for follow-up actions such as acknowledgement.

### Parameters overview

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

### Minimal trigger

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

### With a source entity

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,1f4b4d4c-6f29-4d54-a61e-489c28b77685)
```

### With context string

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Door forced open"))
```

### With extended content

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Server room breach"){Priority=100,AttachedEntities@0aaabbbb-cccc-dddd-eeee-ffffffffffff,ForwardedRecipients@11111111-2222-3333-4444-555555555555,Urls@https://tickets.example/INC-42})
```

### With attached entities only

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent(""){AttachedEntities@0aaabbbb-cccc-dddd-eeee-ffffffffffff@11111111-2222-3333-4444-555555555555})
```

### With acknowledgement settings

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,1,true)
```

### With geographic coordinates

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Perimeter alarm"),GeoCoordinate(46.506335,6.496329))
```