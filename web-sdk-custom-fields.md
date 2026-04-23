# Working with custom fields

Custom fields allow you to extend Security Center entities with additional properties specific to your business needs. This guide covers creating custom fields, reading/writing values, filtering by custom fields, and important limitations.

## What are custom fields?

Custom fields are user-defined properties that can be added to Security Center entities. They allow you to store additional information beyond the standard entity properties.

### Common use cases
- Employee badge numbers
- Department codes
- Building access levels
- Training dates
- Equipment identifiers
- Custom business logic data

## Supported data types

Custom fields support these data types:

| Data Type | Description | Example Value | Notes |
|-----------|-------------|---------------|-------|
| `Text` | String value | "Engineering" | Defaults to empty string if omitted |
| `Numeric` | Integer value | 12345 | Signed 32-bit integer |
| `Boolean` | True/false value | true | None |
| `DateTime` | Date and time | "2025-01-15T10:30:00+08:00" | ISO 8601 format, supports timezone |
| `Date` | Date only | "2025-01-15T00:00:00Z" | Time is always midnight UTC |
| `Decimal` | Decimal number | 99.99 | Up to 15 significant digits |
| `Image` | Binary image data | Base64-encoded | Write not supported through the Web SDK |
| `Entity` | Reference to another entity | GUID | Links to Security Center entity |

## Creating custom fields

Use the custom-field creation route to add one field definition to a specific entity type.

### POST /customField/{entityType}/{customFieldName}/{dataType}/{defaultValue}

Creates a new custom field for the specified entity type.

#### Parameters
- `entityType` - Entity type (e.g., Cardholder, Credential, Door)
- `customFieldName` - Name of the custom field (spaces are accepted but limit `q=` access; see [Limitations](#limitations-and-important-notes))
- `dataType` - Data type (Text, Numeric, Boolean, DateTime, Date, Decimal, Image, Entity)
- `defaultValue` - Default value applied at creation. Required for `Numeric`, `Boolean`, `DateTime`, `Date`, and `Decimal`. Optional for `Text`, `Image`, and `Entity`; omit with a trailing slash, for example `POST /customField/Cardholder/MyField/Image/`.

#### Examples

```http
POST /customField/Cardholder/DepartmentCode/Text/IT
POST /customField/Cardholder/BadgeNumber/Numeric/0
POST /customField/Cardholder/IsContractor/Boolean/false
POST /customField/Cardholder/LastTrainingDate/DateTime/DateTime.Now
```

#### Special default values
- `DateTime.Now` - Current local time
- `DateTime.UtcNow` - Current UTC time

#### Response (success)
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

#### Response (error - field already exists)
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "Message": "The property Name is invalid. The property Name should be unique by EntityType, Owner and CustomEntityTypeId in case of CustomEntity EntityType."
    }
  }
}
```

## Reading custom field values

There are two methods to read custom field values: dedicated endpoints and entity query syntax.

### Method 1: Dedicated endpoint (recommended for single field)

Use this method when you want to read a single custom field through a dedicated endpoint.

#### GET /customField/{entityId}/{customFieldName}

Retrieves the value of a specific custom field for an entity.

##### Example
```http
GET /customField/{entity-guid}/DepartmentCode
```

##### Response
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Value": "Sales"
    }
  }
}
```

##### Data type preservation
- Text fields return strings: `"Value": "Engineering"`
- Numeric fields return numbers: `"Value": 12345`
- Boolean fields return booleans: `"Value": true`
- DateTime fields return ISO 8601 strings: `"Value": "2025-01-15T10:30:00+08:00"`

### Method 2: Entity query syntax (recommended for multiple fields)

Custom fields can be queried like standard entity properties using the `/entity` endpoint.

#### GET /entity?q=entity={guid},CustomFieldName

Use this query form when you need to read a custom field through the generic entity endpoint.

##### Examples

Read single custom field:
```http
GET /entity?q=entity={entity-guid},DepartmentCode
```

Read multiple custom fields:
```http
GET /entity?q=entity={entity-guid},DepartmentCode,BadgeNumber,IsContractor
```

Read custom fields and standard properties:
```http
GET /entity?q=entity={entity-guid},Name,FirstName,LastName,DepartmentCode,BadgeNumber
```

> [!IMPORTANT]
> If a custom field name matches a standard entity property name on the same entity type, the custom field is returned first in `/entity?q=...`. For example, if an entity has a custom field named `Name`, `GET /entity?q=entity={guid},Name` returns the custom field value, not the built-in `Name` property. Use the `/customField/...` endpoint when you need unambiguous custom-field access.

##### Response
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Name": "New_Cardholder_6225b1afcdf44f2798ccd531fd2d0320",
      "FirstName": "Test",
      "LastName": "User",
      "DepartmentCode": "Sales",
      "BadgeNumber": 12345
    }
  }
}
```

## Writing custom field values

There are two methods to set custom field values: dedicated endpoints and entity update syntax.

### Method 1: Dedicated endpoint (recommended for single update)

Use this method when you want to update a single custom field through a dedicated endpoint.

#### PUT /customField/{entityId}/{customFieldName}/{value}

Sets the value of a specific custom field.

##### Examples

```http
PUT /customField/{entity-guid}/DepartmentCode/Engineering
PUT /customField/{entity-guid}/BadgeNumber/12345
PUT /customField/{entity-guid}/IsContractor/true
PUT /customField/{entity-guid}/LastTrainingDate/2025-01-15T10:30:00
```

##### Value conversion
- Text: Any string value
- Numeric: Integer string (e.g., "12345")
- Boolean: "true" or "false" (case-insensitive)
- DateTime: ISO 8601 string, or "DateTime.Now", or "DateTime.UtcNow"
- Decimal: Decimal string (e.g., "99.99")

##### Response
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

### Method 2: Entity update syntax (recommended for multiple updates)

Custom fields can be updated like standard entity properties using the `/entity` endpoint.

#### POST /entity?q=entity={guid},CustomFieldName=value

Use this query form when you need to update a custom field through the generic entity endpoint.

##### Examples

Update single custom field:
```http
POST /entity?q=entity={entity-guid},DepartmentCode=Sales
```

Update multiple custom fields:
```http
POST /entity?q=entity={entity-guid},DepartmentCode=Engineering,BadgeNumber=54321,IsContractor=false
```

Update custom fields and standard properties:
```http
POST /entity?q=entity={entity-guid},FirstName=Jane,DepartmentCode=Marketing,BadgeNumber=99999
```

##### Response
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

## Deleting custom fields

Delete the field definition only after confirming it is no longer needed on any entity of that type.

### DELETE /customField/{entityType}/{customFieldName}

Deletes a custom field definition. This removes the custom field from all entities of the specified type.

#### Example
```http
DELETE /customField/Cardholder/OldFieldName
```

#### Response
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

> [!IMPORTANT]
> Deleting a custom field removes it from all entities. This operation cannot be undone.

## Filtering by custom fields

Custom fields can be used as filters in EntityConfiguration reports.

> [!NOTE]
> Filtering by a `DateTime` custom field is not supported. A `CustomField(...)` expression that targets a `DateTime`-typed field fails with `SdkErrorCode: InvalidOperation` and a message that names the rejected field.

### Syntax

```http
GET /report/{EntityType}Configuration?q=CustomFields@CustomField(customFieldGuid,value)
```

#### Parameters
- `customFieldGuid` - GUID of the custom field (not the field name)
- `value` - Value to filter by

> [!IMPORTANT]
> You must use the custom field's GUID, not its name. Custom field GUIDs can be obtained by querying an entity with the custom field set (see example below).

### Examples

Use these examples to adapt the pattern in this section to your scenario.

#### Filter cardholders by single custom field
```http
GET /report/CardholderConfiguration?q=CustomFields@CustomField({custom-field-guid},IT)
```

#### Filter by multiple custom fields (logical AND)
```http
GET /report/CardholderConfiguration?q=CustomFields@CustomField({custom-field-guid},IT)@CustomField({custom-field-guid-2},true)
```

Returns only entities where DepartmentCode = "IT" AND IsContractor = true.

#### Combine with entity type filter
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,CustomFields@CustomField({custom-field-guid},Sales)
```

#### Response
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {"Guid": "984c7ac2-6c76-44c0-be2d-1de009b2a259"},
      {"Guid": "631d3540-e293-469f-8a64-22b282cd7fd0"}
    ]
  }
}
```

### Obtaining custom field GUIDs

To get a custom field's GUID, read the `CustomFields` property of any entity that has the custom field defined:

```http
GET /entity?q=entity={entity-guid},CustomFields
```

The response contains an array of custom field entries. Each entry has a nested `CustomField` object with the field definition, including the GUID:

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "CustomFields": [
        {
          "CustomField": {
            "DefaultValue": "",
            "CustomEntityTypeId": "00000000-0000-0000-0000-000000000000",
            "EntityType": "Cardholder",
            "GroupName": "",
            "GroupPriority": 1,
            "Guid": "{custom-field-guid}",
            "Mandatory": false,
            "IsEncrypted": false,
            "Name": "DepartmentCode",
            "Owner": "00000000-0000-0000-0000-000000000000",
            "ShowInReports": true,
            "Unique": false,
            "ValueType": "Text",
            "CustomDataType": null
          },
          "Name": "DepartmentCode",
          "ValueType": "Text",
          "Value": "Sales"
        }
      ]
    }
  }
}
```

Use the `Guid` value from the `CustomField` object in report filter queries.

## Custom field properties

When retrieving entity data, each custom field includes these properties:

### Core properties
- `Name` (string) - Custom field name
- `Guid` (GUID) - Unique identifier for the custom field
- `EntityType` (enum) - Entity type this field applies to
- `ValueType` (enum) - Data type (Text, Numeric, Boolean, etc.)
- `Value` (varies) - Current value for this entity
- `DefaultValue` (varies) - Default value when not set

### Configuration properties
- `Mandatory` (boolean) - Whether field is required
- `Unique` (boolean) - Whether values must be unique
- `IsEncrypted` (boolean) - Whether values are encrypted
- `ShowInReports` (boolean) - Whether field appears in reports
- `GroupName` (string) - UI grouping name
- `GroupPriority` (int) - Display order in UI
- `Owner` (GUID) - Owner entity GUID
- `CustomEntityTypeId` (GUID) - For custom entity types

## Limitations and important notes

1. **Image custom fields can be read through `/entity?q=` but not written through the Web SDK.**
   - Use `GET /entity?q=entity={guid},FieldName` to read the value; it is returned as Base64.
   - The dedicated `GET /customField/{entityId}/{customFieldName}` route rejects Image reads.
   - No documented Web SDK path accepts writes to Image values. Populate them through another mechanism.

2. **Field names with spaces or special characters have limitations**
   - Custom fields CAN be created with spaces in names via `/customField` endpoints (URL-encode the name in the path, e.g., `Audit%20Field`)
  - However, they CANNOT be accessed using the `q=` query syntax. Even if you URL-encode the spaces (for example, `/entity?q=entity={guid},Audit%20Field`), the request fails.
   - Recommendation: Use camelCase or underscore naming for maximum compatibility
   - Examples: `DepartmentCode`, `Badge_Number`, `EmployeeID`

3. **Custom field names are case-sensitive**
   - The name must match the exact casing used when the field was created
   - This applies to both the `/customField/` endpoints and the `q=` query syntax

4. **Default values are applied at creation time**
   - When you create a custom field with a default value, existing entities receive that value
   - New entities created after the custom field exists will also receive the default value

5. **Use report endpoints for custom-field filtering**
  - The `/entity` endpoint reads or updates entities that you already identified. It does not perform cross-entity filtering.
  - To filter entities by a custom field value, use a configuration report such as `/report/EntityConfiguration` or `/report/CardholderConfiguration`.

6. **Custom field GUIDs required for filtering**
   - Report filters require the custom field GUID, not the name
   - Custom field names cannot be used in CustomField() filter syntax

7. **Value type enforcement**
   - Setting an invalid value for a data type returns an error
   - Example: Setting "abc" for a Numeric field returns: `"Could not convert abc based on Numeric."`

8. **Custom entity types do not support custom field creation**
   - Creating custom fields for `CustomEntity` is not supported

## See also

- [Entity Operations](web-sdk-entity-operations): General entity CRUD operations
- [Referencing entities](web-sdk-referencing-entities): Entity queries and filtering
