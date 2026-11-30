# The /entity endpoint

The `/entity` endpoint supports retrieving, updating, creating, deleting, and executing actions on entities.

`GET /entity` and `POST /entity` use the `q=` query parameter to describe which entities and what operations are involved. `DELETE /entity/{id}` deletes a single entity by GUID or logical ID passed as a path variable.

> [!NOTE]
> The `/entity` endpoint operates on entities you already have a GUID or logical ID for. To search for entities by name, type, or other criteria, see [Referencing entities](web-sdk-referencing-entities), which covers entity discovery through `/report/EntityConfiguration`.

## Supported operations

-   Retrieving specific fields (for example, `Name`, `Description`, `BuildingCode`)
-   Updating field values (for example, `Name=Front Lobby`, `IsEnabled=true`)
-   Modifying multi-value fields (for example, `UnlockSchedules@{guid}`)
-   Executing methods (for example, `SetBuzzerState(true)`)
-   Creating new entities (for example, `NewEntity(Credential)`)
-   Deleting entities using `DELETE /entity/{guid}`
-   Combining multiple operations (create, read, update) across multiple entities in a single `POST` request

## HTTP method usage

-   Use `GET` to retrieve field values.
-   Use `POST` for property writes.
-   Use `POST` for collection mutations.
-   Use `POST` for entity creation.
-   When combining multiple operations in a single `q=` request, use `POST` if the request includes any property write, collection mutation, or entity creation.
-   Use `DELETE` to delete an entity.
-   The operations are encoded in the `q=` parameter (no JSON body).

## Retrieving properties

Use these patterns when you want to read entity data without changing it.

### Retrieve a specific entity by GUID or logical ID

```http
GET /entity?q=entity={entityGuid},Name,Description
```

or using a logical identifier:

```http
GET /entity?q=entity=LogicalId(Cardholder,1),Name
```

> [!NOTE]
> GUIDs are universal. Logical IDs may be unset, so do not assume every entity can be addressed by logical ID.

-   Retrieves entities by GUID or `LogicalId(...)`.
-   The `LogicalId` syntax takes two parameters: the entity type and the logical number.

### Field projection syntax

A projection defines which fields to return in the response. Specify the fields explicitly; otherwise, the response contains no data.

```http
GET /entity?q=entity={entityGuid},EntityType,ModifiedOn,CustomField1
```

-   Fields must be listed explicitly after the `entity=...` portion.
-   Property names are case-insensitive. Custom field names are case-sensitive.
-   If you omit projection fields, the request succeeds but returns no data.

### Multiple entities in single request

Multiple `entity=` segments must be combined under a single `q=` parameter. Each `entity=` entry must be followed by one or more fields to retrieve.

```http
GET /entity?q=entity={guid1},Name,entity={guid2},Name,Description
```

```http
GET /entity?q=entity=LogicalId(Cardholder,12),Name,MobilePhoneNumber
```

```http
GET /entity?q=entity={guid1},Name,entity={guid2},Name
```

-   Each `entity=` entry must specify at least one projected field.
-   Responses include one result per entity.
-   You must include at least one field to retrieve.

### Access custom fields

```http
GET /entity?q=entity={guid},BuildingCode
```

-   Custom fields must be referenced using their exact configured name.
-   Wrap the name in braces when it contains spaces or punctuation, for example `{Employee Badge Number}`.

For custom field documentation including creation, deletion, filtering, and data types, see [Working with Custom Fields](web-sdk-custom-fields).

## Update operations

Use `POST` when the request changes one or more properties on an existing entity.

### Update fields (requires `POST`)

```http
POST /entity?q=entity={guid},Name=New Name,Description=Updated description
```

-   Updates must use the `POST` method.
-   Encode all changes in the `q=` query string.
-   This example sends the name and description in the query string and has no request body.

## Modifying multi-value fields

Multi-value fields use special syntax because the same request can add, remove, clear, or read multiple values.

### What are multi-value fields?

Multi-value fields hold multiple values, such as a list of schedule GUIDs, a collection of strings or numbers, or references to related entities.

Examples of multi-value fields:

-   `UnlockSchedules` - list of schedule GUIDs
-   Collections of strings, numbers, or other data types
-   One-to-many entity relationships

### Field behavior and limitations

-   Not all multi-value fields support set operations: some only support add/remove.
-   Some multi-value fields are read-only, just as some single-value fields are read-only.
-   Read-only multi-value fields may provide specific methods for modifications.

Example of method-based modification for read-only multi-value field:

```http
POST /entity?q=entity={elevator},AddCamera({camera})
POST /entity?q=entity={elevator},RemoveCamera({camera})
GET /entity?q=entity={elevator},Cameras
```

### Alternative syntax for multi-value operations

Some multi-value field operations support both symbolic syntax and method-based syntax:

Add operations:

```http
POST /entity?q=entity={door},UnlockSchedules@{scheduleId}
POST /entity?q=entity={door},UnlockSchedules.Add({scheduleId})
```

Remove operations:

```http
POST /entity?q=entity={door},UnlockSchedules-{scheduleId}
POST /entity?q=entity={door},UnlockSchedules.Remove({scheduleId})
```

Clear operations:

```http
POST /entity?q=entity={door},UnlockSchedules*
POST /entity?q=entity={door},UnlockSchedules.Clear()
```

Important limitation: The symbolic syntax supports multiple values in one operation, but the method syntax does NOT support chaining:

Supported (symbolic syntax):

```http
POST /entity?q=entity={door},UnlockSchedules@{scheduleId1}@{scheduleId2}@{scheduleId3}
```

NOT supported (method chaining):

```http
POST /entity?q=entity={door},UnlockSchedules.Add({scheduleId1}).Add({scheduleId2})
```

Therefore:

-   For single operations: Choose either syntax based on preference
-   For multiple values, use symbolic syntax or separate method calls with commas, such as `UnlockSchedules.Add({id1}),UnlockSchedules.Add({id2})`.

### Modify multi-value fields

Add:

```http
POST /entity?q=entity={doorGuid},UnlockSchedules@{scheduleGuid}
```

Remove:

```http
POST /entity?q=entity={doorGuid},UnlockSchedules-{scheduleGuid}
```

Clear all:

```http
POST /entity?q=entity={doorGuid},UnlockSchedules*
```

Add multiple:

```http
POST /entity?q=entity={doorGuid},UnlockSchedules@{scheduleGuid1}@{scheduleGuid2}
```

Remove multiple:

```http
POST /entity?q=entity={doorGuid},UnlockSchedules-{scheduleGuid1}-{scheduleGuid2}
```

-   Use `@` to separate multiple values when adding.
-   Use `-` to separate multiple values when removing.
-   Use `*` to clear all values.
-   This syntax applies to any supported multi-value field.

## Method execution

Use method calls when the entity exposes behavior that is not expressed as a simple property write.

### Execute a method on an entity

```http
POST /entity?q=entity={doorGuid},SetBuzzerState(true)
```

-   Method name is followed by arguments in parentheses.
-   Only entity-supported methods are allowed.

## Create operations

Creation requests start with `NewEntity(...)` and can initialize properties in the same query.

### Create a new entity

```http
POST /entity?q=entity=NewEntity(Cardholder),Name=John Smith,FirstName=John,LastName=Smith,Guid
```

-   Use `NewEntity(EntityType)` to create a new entity.
-   Additional attributes can be initialized inline.
-   If no `Name` is specified, an auto-generated name will be assigned.

Creatable entity types: AccessRule, Alarm, AnalogMonitor, AnalogMonitorGroup, Area, Asset, Camera, Cardholder, CardholderGroup, CashRegister, Credential, CustomEntity, Door, DoorTemplate, Elevator, HotlistRule, IntrusionUnit, LprUnit, Macro, Partition, ParkingRule, ParkingZone, Patroller, Permit, Role, Schedule, ScheduledTask, ThreatLevel, TileLayout, TilePlugin, TransferGroup, Unit, User, UserGroup, Visitor, Zone

Some types require additional parameters. See [Special Entity Creation](#special-entity-creation) below.

### Special entity creation

Creating an AccessRule:

```http
POST /entity?q=entity=NewEntity(AccessRule),Name=My Access Rule,Guid
POST /entity?q=entity=NewEntity(AccessRule,Temporary),Name=Temporary Rule,Guid
```

-   AccessRule supports an optional second parameter for `AccessRuleType`.
-   Accepted values: `Permanent` (default), `Temporary`.

Creating a Role:

```http
POST /entity?q=entity=NewEntity(Role),Name=My Archiver,Type=Archiver,AddServer({server-guid}),Guid
```

* Set the `Type` property and call `AddServer` in the role creation request.
* The [`RoleType` enumeration](web-sdk-enumerations#roletype-enumeration) lists available enumeration values. It is not a list of role types that the Web SDK can create.
* Role creation also depends on the Security Center version, installed features, licenses, and role-specific requirements.

Creating a CustomEntity:

```http
POST /entity?q=entity=NewEntity(CustomEntity,{descriptorGuid}),Name=My Custom Entity,Guid
```

-   CustomEntity requires a descriptor GUID as the second parameter.
-   The descriptor GUID defines the custom entity type.

## Delete operations

Use the `DELETE` route when you want to remove a single entity by identifier.

### Delete an entity

```http
DELETE /entity/{guid}
```

-   Deletes the entity identified by GUID or `LogicalId(...)`.

To delete by logical ID, use the logical-ID expression as the path value:

```http
DELETE /entity/LogicalId(Cardholder,42)
```

> [!NOTE]
> Invalid identifiers return `InvalidValue`. Non-existent entities return `UnableToRetrieveEntity`.

## Combined operations

You can combine multiple targets and operations in one `POST` request when you need a single transaction.

### Mixed request: create, update, and retrieve multiple entities

```http
POST /entity?q=entity=NewEntity(Cardholder),Name=Alice Smith,FirstName=Alice,LastName=Smith,Guid,entity=LogicalId(Credential,42),Name=My Credential,entity={entityGuid},Name,Description
```

-   This request creates a cardholder, updates a credential, and retrieves fields from another entity.
-   You can combine creation, updates, and field projections for multiple entities, including different entity types in a single `POST` request.
-   It is valid to create one entity, update another, and retrieve fields from others, all in the same request.

> [!IMPORTANT]
> One `/entity?q=...` request is all-or-nothing. If any operation in the request fails, the whole request fails and the earlier changes from that same request are rolled back. This also applies when the request switches targets with multiple `entity=` segments or creates a new entity and then initializes it.

Performance tip: For optimization guidance on batch and multi-entity requests, see [Optimizing Web SDK performance](web-sdk-performance-guide).

## Examples

Retrieve fields from a single entity:

```http
GET /entity?q=entity={entityGuid},Name,Description
```

Retrieve fields from multiple entities:

```http
GET /entity?q=entity={entityGuid1},Name,entity={entityGuid2},Name,ModifiedOn
```

Retrieve a custom field:

```http
GET /entity?q=entity={entityGuid},BuildingCode
```

BuildingCode is the custom field name.

Update multiple fields:

```http
POST /entity?q=entity={entityGuid},Name=South Door,Description=Exit near loading dock
```

Call a method:

```http
POST /entity?q=entity={doorGuid},SetBuzzerState(true)
```

Create a cardholder:

```http
POST /entity?q=entity=NewEntity(Cardholder),FirstName=John,LastName=Doe
```

Delete an entity:

```http
DELETE /entity/{entityGuid}
```

## Character escaping

Escape a character only when its position would otherwise make it part of the query syntax.

### Characters requiring escaping

#### Commas

Commas must always be backslashed in values:

```http
POST /entity?q=entity={guid},Description=fun\,crazy\,cool\,wonderful
POST /entity?q=entity={guid},MethodName(param1,value with\, comma)
```

#### Collection operators

Immediately after a collection property name, `@`, `-`, and `*` represent collection operations. In a string assignment after `=`, these characters are part of the value and do not require backslash escaping:

```http
POST /entity?q=entity={guid},Description=Price is 10@50% off
```

#### Parentheses

When a value contains a matching pair of parentheses, use them without backslashes:

```http
POST /entity?q=entity={guid},Description=(a%2Bb)*c
```

If the value contains a single parenthesis and another operation follows, add a backslash before the parenthesis. This ensures that the comma starts the next operation:

```http
POST /entity?q=entity={guid},Description=alpha\),Name
```

### URL encoding for special characters

Percent-encode non-ASCII characters using their UTF-8 byte sequence:

```http
POST /entity?q=entity={guid},Description=Temperature: 25%C2%B0C
```

-   `%C2%B0` represents the degree symbol (°).
-   Use standard URL encoding for characters like `+`, `&`, `#`.
-   An unencoded `#` in a URL causes everything after it to be silently dropped. Always encode `#` as `%23`.

### Images and byte arrays

Encode binary data as Base64. The same rule applies to byte-array method arguments, including arrays of numeric subtype values. See [Base64-encoded byte arrays](web-sdk-referencing-entities#base64-encoded-byte-array) for the argument format and a subtype-filter example.

For image data:

```http
POST /entity?q=entity={guid},Picture=iVBORw0KGgoAAAANSUhEUgAAAAUA...
```

## Limitations

-   Property names are case-insensitive, but custom field names are case-sensitive. Values preserve their original casing.
-   Custom field names containing spaces or punctuation must be wrapped in braces, for example `{Employee Badge Number}`. A name containing `=` can be read but not written through `q=`.
-   The endpoint supports `GET` for reading field values and `POST` for applying updates.
-   Use `GET` when retrieving entity data only.
-   Use `POST` when modifying one or more fields or multi-value fields.
-   A single `POST` can include both queries and updates.
-   Multiple entity types may be included in the same request.
-   `GET` requests are limited by maximum URL length. If the request exceeds this limit, the server returns HTTP status code `414 URI Too Long`.

## Response formats

Web SDK responses contain `Status` and `Result` fields. The contents of `Result` depend on the operation and whether it succeeds or fails.

> [!NOTE]
> These examples assume `Accept: text/json`. If you request a different media type, the Web SDK can return a different response format such as XML.

### Successful operations

Single entity query:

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

Multiple entity query:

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

Entity creation:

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

Update or method call (no return value):

```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Error responses

Entity not found:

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

Invalid operation:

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

Invalid property:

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

The `?q=` syntax is the **primary operational interface** for entity management. It is the only way to create, update, execute methods, and modify multi-value fields.

These endpoints provide **read-only** convenience access.

### GET /entity/{id}

-   Returns ALL properties (base + type-specific) of a single entity.
-   Base properties include `Name`, `Description`, `LogicalId`, `Guid`, `EntityType`, and `CreatedOn`.
-   Type-specific properties include `FirstName` and `LastName` for cardholders, and `IsLocked` for doors.
-   Supports both GUID and `LogicalId` format: `LogicalId(EntityType,ID)`.
-   Returns the full entity payload; if you only need a few fields, prefer `GET /entity?q=entity={id},Field1,Field2` to reduce response size.

### GET /entity/basic/{id}

-   Returns only basic properties, such as `Name`, `Description`, `LogicalId`, `Guid`, `EntityType`, and `CreatedOn`.
-   No type-specific properties included.

### GET /entity/exists/{id}

-   Validates that an entity exists.
-   Returns: `{"Rsp": {"Status": "Ok", "Result": {"Value": true}}}`.

## See also

- [Referencing entities](web-sdk-referencing-entities): Entity discovery, search, and parameter formats.
