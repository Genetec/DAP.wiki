# The /entity endpoint

The `/entity` endpoint supports retrieving, updating, creating, deleting, and executing actions on entities.

`GET /entity` and `POST /entity` use the `q=` query parameter to describe which entities and what operations are involved. `DELETE /entity/{id}` deletes a single entity by GUID or logical ID passed as a path variable.

## Supported operations

-   Retrieving specific fields (e.g., `Name`, `Description`, `BuildingCode`)
-   Updating field values (e.g., `Name=Front Lobby`, `IsEnabled=true`)
-   Modifying multi-value fields (e.g., `UnlockSchedules@{guid}`)
-   Executing methods (e.g., `SetBuzzerState(true)`)
-   Creating new entities (e.g., `NewEntity(Credential)`)
-   Deleting entities using `DELETE /entity/{guid}`)
-   Combining multiple operations (create, read, update) across multiple entities in a single `POST` request

## HTTP method usage

-   Use `GET` to retrieve field values
-   Use `POST` for property writes
-   Use `POST` for collection mutations
-   Use `POST` for entity creation
-   When combining multiple operations in a single `q=` request, use `POST` if the request includes any property write, collection mutation, or entity creation
-   Use `DELETE` to delete an entity
-   The operations are encoded in the `q=` parameter (no JSON body)

> [!IMPORTANT]
> When using curl for POST requests, include the `Content-Length: 0` header since there is no request body. Without this header, curl will fail with HTTP 411 "Length Required" error. Other HTTP clients handle this automatically.

## Retrieving properties

### Retrieve a specific entity by GUID or logical ID

```http
GET /entity?q=entity={entityGuid},Name,Description
```

or using a logical identifier:

```http
GET /entity?q=entity=LogicalID(Cardholder,1),Name
```

-   Retrieves entities by GUID or LogicalID
-   The `LogicalID` syntax takes two parameters: the entity type and the logical number

### Field projection syntax

A projection defines which fields to return in the response. You must specify them explicitly otherwise, no data will be returned.

```http
GET /entity?q=entity={entityGuid},EntityType,ModifiedOn,CustomField1
```

-   Fields must be listed explicitly after the `entity=...` portion
-   Property names are case-insensitive. Custom field names are case-sensitive.
-   You must specify at least one field to retrieve

### Multiple entities in single request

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

### Access custom fields

```http
GET /entity?q=entity={guid},BuildingCode
```

-   Custom fields must be referenced using their exact configured name
-   Custom field names containing spaces or special characters are not supported in the `q=` syntax. The `/customField/` endpoints support these names.

For comprehensive custom field documentation including creation, deletion, filtering, and data types, see [Working with Custom Fields](web-sdk-custom-fields).

## Update operations

### Update fields (requires `POST`)

```http
POST /entity?q=entity={guid},Name=New Name,Description=Updated description
```

-   Updates must use the `POST` method
-   All changes are encoded in the `q=` query string
-   No request body is used

## Modifying multi-value fields

### What are multi-value fields?

Multi-value fields are lists, collections, one-to-many relations, etc. They can contain any data type and represent fields that can hold multiple values rather than a single value.

**Examples of multi-value fields:**

-   `UnlockSchedules` - list of schedule GUIDs
-   Collections of strings, numbers, or other data types
-   One-to-many entity relationships

### Field behavior and limitations

-   **Not all multi-value fields support set operations** - some only support add/remove
-   **Some multi-value fields are read-only** - just as some single-value fields are read-only
-   **Read-only multi-value fields may provide specific methods** for modifications

**Example of method-based modification for read-only multi-value field:**

```http
POST /entity?q=entity={elevator},AddCamera({camera})
POST /entity?q=entity={elevator},RemoveCamera({camera})
GET /entity?q=entity={elevator},Cameras
```

### Alternative syntax for multi-value operations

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

### Modify multi-value fields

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

## Method execution

### Execute a method on an entity

```http
POST /entity?q=entity={doorGuid},SetBuzzerState(true)
```

-   Method name is followed by arguments in parentheses
-   Only entity-supported methods are allowed

## Create operations

### Create a new entity

```http
POST /entity?q=entity=NewEntity(Cardholder),Name=John Smith,FirstName=John,LastName=Smith,Guid
```

-   Use `NewEntity(EntityType)` to create a new entity
-   Additional attributes can be initialized inline
-   If no `Name` is specified, an auto-generated name will be assigned

**Creatable entity types:** AccessRule, Alarm, AnalogMonitor, AnalogMonitorGroup, Area, Asset, Camera, Cardholder, CardholderGroup, CashRegister, Credential, CustomEntity, Door, DoorTemplate, Elevator, HotlistRule, IntrusionUnit, LprUnit, Macro, Partition, ParkingRule, ParkingZone, Patroller, Permit, Role, Schedule, ScheduledTask, ThreatLevel, TileLayout, TilePlugin, TransferGroup, Unit, User, UserGroup, Visitor, Zone

Some types require additional parameters. See [Special Entity Creation](#special-entity-creation) below.

### Special entity creation

**Creating an AccessRule:**

```http
POST /entity?q=entity=NewEntity(AccessRule),Name=My Access Rule,Guid
POST /entity?q=entity=NewEntity(AccessRule,Temporary),Name=Temporary Rule,Guid
```

-   AccessRule supports an optional second parameter for `AccessRuleType`
-   Accepted values: `Permanent` (default), `Temporary`

**Creating a Role:**

```http
POST /entity?q=entity=NewEntity(Role),Name=My Archiver,Type=Archiver,Guid
```

-   Role requires the `Type` property to be set in the same request
-   See [RoleType Enumeration](web-sdk-reference#roletype-enumeration) for all accepted values

**Creating a CustomEntity:**

```http
POST /entity?q=entity=NewEntity(CustomEntity,{descriptorGuid}),Name=My Custom Entity,Guid
```

-   CustomEntity requires a descriptor GUID as the second parameter
-   The descriptor GUID defines the custom entity type

## Delete operations

### Delete an entity

```http
DELETE /entity/{guid}
```

-   Deletes the entity identified by GUID or LogicalID

> [!NOTE]
> Invalid identifiers return `InvalidValue`. Non-existent entities return `UnableToRetrieveEntity`.

## Combined operations

### Mixed request: create, update, and retrieve multiple entities

```http
POST /entity?q=entity=NewEntity(Cardholder),Name=Alice Smith,FirstName=Alice,LastName=Smith,Guid,entity=LogicalID(Credential,42),Name=My Credential,entity=ba98dc20-dc61-48ec-b70f-71c987777401,Name,Description
```

-   This request creates a cardholder, updates a credential, and retrieves fields from another entity
-   You can combine creation, updates, and field projections for multiple entities, including different entity types in a single `POST` request
-   It is valid to create one entity, update another, and retrieve fields from others, all in the same request

> [!IMPORTANT]
> One `/entity?q=...` request is all-or-nothing. If any operation in the request fails, the whole request fails and the earlier changes from that same request are rolled back. This also applies when the request switches targets with multiple `entity=` segments or creates a new entity and then initializes it.

**Performance tip:** For best practices on batch operations and optimizing multi-entity requests, see the [Performance Guide](web-sdk-performance-guide).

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

## Character escaping

Certain characters must be backslash-escaped when used in property values or method arguments to prevent interference with query parsing.

### Characters requiring escaping

**1. Commas (`,`)**

Commas must always be backslashed in values:

```http
POST /entity?q=entity={guid},Description=fun\,crazy\,cool\,wonderful
POST /entity?q=entity={guid},MethodName(param1,value with\, comma)
```

**2. Collection Operators (`@`, `-`, `*`)**

These characters must be backslashed when used in values:

```http
POST /entity?q=entity={guid},Emails@user\@example.com@admin\@example.com
POST /entity?q=entity={guid},Description=Price is 10\@50% off
```

**3. Parentheses (`(`, `)`)**

Opening and closing parentheses must be backslashed in values:

```http
POST /entity?q=entity={guid},Description=Check this smiley :\)
POST /entity?q=entity={guid},Note=Formula: \(a+b\)*c
```

### URL encoding for special characters

Non-ASCII characters should be percent-encoded using their UTF-8 byte sequence:

```http
POST /entity?q=entity={guid},Description=Temperature: 25%C2%B0C
```

-   `%C2%B0` represents the degree symbol (°)
-   Use standard URL encoding for characters like `+`, `&`, `#`
-   An unencoded `#` in a URL causes everything after it to be silently dropped. Always encode `#` as `%23`

### Images and byte arrays

Binary data must be Base64-encoded:

```http
POST /entity?q=entity={guid},Picture=iVBORw0KGgoAAAANSUhEUgAAAAUA...
```

## Limitations

-   Property names are case-insensitive, but custom field names are case-sensitive. Values preserve their original casing
-   Custom field names with spaces or special characters are not supported
-   You must specify at least one field to retrieve
-   The endpoint supports **GET** for reading field values and **POST** for applying updates
-   Use **GET** when retrieving entity data only
-   Use **POST** when modifying one or more fields or multi-value fields
-   A single POST can include both queries and updates
-   Multiple entity types may be included in the same request
-   GET requests are limited by maximum URL length. If the request exceeds this limit, the server will return HTTP status code **414 URI Too Long**

## Response formats

### Successful operations

**Single Entity Query:**

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Name": "cxvsdfg",
      "Description": "",
      "EntityType": "Door"
    }
  }
}
```

**Multiple Entity Query:**

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      { "Name": "Entity 1", "Description": "First entity" },
      { "Name": "Entity 2", "Description": "Second entity" }
    ]
  }
}
```

**Entity Creation:**

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Guid": "12345678-1234-1234-1234-123456789abc"
    }
  }
}
```

**Update or Method Call (No Return Value):**

```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Error responses

**Entity Not Found:**

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "UnableToRetrieveEntity",
      "Message": "Could not get the entity, does it exist? Guid: 12345678-1234-1234-1234-123456789999"
    }
  }
}
```

**Invalid Operation:**

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Must supply entity query."
    }
  }
}
```

**Transaction Failed:**

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not find property 'InvalidProperty' from filter: 'InvalidProperty=boom'"
    }
  }
}
```

## Alternative entity endpoints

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
-   Returns: `{"Rsp": {"Status": "Ok", "Result": {"Value": true}}}`

## See also

- [Referencing Entities](web-sdk-referencing-entities) - Entity discovery, search, and GUID formats
- [Custom Fields](web-sdk-custom-fields) - Working with custom entity properties
- [Performance Guide](web-sdk-performance-guide) - Optimization tips for entity operations
- [Under the Hood](web-sdk-under-the-hood) - Technical architecture and reflection-based endpoints
