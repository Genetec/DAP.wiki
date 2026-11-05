# Referencing entities

Entities in Security Center represent physical devices, users, credentials, and concepts such as alarms and schedules. The two main ways to reference an entity through the Web SDK are by its **Entity GUID** or **Logical ID**.

> [!NOTE]
> Once you have an entity GUID or logical ID, see [The /entity endpoint](web-sdk-entity-operations) for retrieving fields, updating values, executing methods, or creating and deleting entities.

## Entity GUID (globally unique identifier)

The **Entity GUID** is a universally unique identifier assigned to every entity in Security Center. Security Center assigns the GUID when it creates the entity. You cannot change the GUID while the entity exists.

> [!NOTE]
> A GUID identifies the Security Center entity, not the physical hardware. Removing a video unit without deleting its video archives keeps its cameras as ghost cameras. Re-enrolling the same video unit restores those cameras and retains their GUIDs. Do not assume that a GUID will be retained if you delete and recreate an entity or replace the unit with different hardware.

-   **Format**: A GUID is a 128-bit value represented as a string.
    Example: `4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4`

-   **Usage**: Use the GUID when you need to ensure absolute accuracy in referencing an entity, regardless of its type.


### Example API query using a GUID

```http
GET /entity/4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4
```

This query retrieves the entity with the GUID `4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4`.

## Logical ID

A **Logical ID** is an optional integer identifier that is unique within a group of related entity types, as listed on the Logical ID page in Config Tool (System task, General settings view). Most access control entity types, including doors and cardholders, share one group, so a door and a cardholder cannot hold the same value, while a camera and a door can. Logical IDs provide a simpler alternative to GUIDs when working with entities of the same type. Unlike GUIDs, Logical IDs **can be modified** using the **Config Tool application** or the **Web SDK**, allowing administrators to assign more meaningful or structured IDs to entities.

-   **Format**:

    ```plaintext
    LogicalId({entityType},{ID})
    ```

    -   `{entityType}`: The type of the entity, for example, `Cardholder`, `Credential`, or `Area`.
    -   `{ID}`: The integer-based identifier for that entity type.

### Example API query using a logical ID

```http
GET /entity?q=entity=LogicalId(Cardholder,42),Name,FirstName,LastName
```

This query retrieves the cardholder with Logical ID `42`, including the fields `Name`, `FirstName`, and `LastName`.

### Practical workflow

If you already know the entity GUID, the simplest way to discover its logical ID is to read it directly from the entity:

```http
GET /entity?q=entity={entity-guid},Name,LogicalId
```

## How to retrieve entity GUIDs using the Web SDK

The `/report/EntityConfiguration` endpoint in the Web SDK retrieves entity GUIDs for specific entity types. GUIDs (Globally Unique Identifiers) uniquely and immutably identify entities in Security Center and are one common way to reference entities in API operations. Where entity references are supported, logical IDs can also be used with the `LogicalId({entityType},{ID})` syntax.

### Endpoint overview

Endpoint:
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Page=1,PageSize=2
```

Parameters:
- **`EntityTypes@Cardholder`**: Specifies the type of entities to retrieve (see [EntityType Enumeration](web-sdk-enumerations#entitytype-enumeration) for all available types). You can specify multiple types with `@`, such as `EntityTypes@Cardholder@Credential`.
- **`Page=1`** *(optional)*: Specifies the page number to retrieve. Set this explicitly when paginating.
- **`PageSize=2`** *(optional)*: Specifies the number of results per page. Set a positive `PageSize` when paginating. If you omit `PageSize` or set `PageSize=0`, the Web SDK returns all matching results without pagination. Avoid unpaged queries on large systems because the response can be very large.

### Pagination behavior

- **Page Size + 1 Rule**: If additional pages exist, the response will include one extra result (`PageSize + 1`). The last result on the current page also appears as the first result on the next page.
- **Status field**:
  - `"TooManyResults"`: Indicates that more pages are available.
  - `"Ok"`: Indicates that the current page is the last page.
- **Last page**: The response will contain up to `PageSize` results without an extra entry when no additional pages exist.

### Example request

This example uses `PageSize=2` to keep the sample responses short. Retrieve the first page of cardholder GUIDs:
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Page=1,PageSize=2
```

This request retrieves the first two GUIDs for entities of type `Cardholder`. If more results exist beyond the page size, the `"TooManyResults"` status will indicate this in the response.

### Example responses

These three response cases illustrate the pagination behavior described above.

#### Case 1: More pages available

```json
{
    "Rsp": {
        "Status": "TooManyResults",
        "Result": [
            { "Guid": "11111111-1111-1111-1111-111111111111" },
            { "Guid": "22222222-2222-2222-2222-222222222222" },
            { "Guid": "33333333-3333-3333-3333-333333333333" }
        ]
    }
}
```

This response shows that the page size limit (`2`) was exceeded, and an additional result (`33333333-3333-3333-3333-333333333333`) is included. This extra result will appear as the first result on the next page.

#### Case 2: Next page

```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Page=2,PageSize=2
```

Response:
```json
{
    "Rsp": {
        "Status": "TooManyResults",
        "Result": [
            { "Guid": "33333333-3333-3333-3333-333333333333" },
            { "Guid": "44444444-4444-4444-4444-444444444444" },
            { "Guid": "55555555-5555-5555-5555-555555555555" }
        ]
    }
}
```

This query retrieves the second page of results. The first result (`33333333-3333-3333-3333-333333333333`) matches the extra result from the previous page.

#### Case 3: Last page

```json
{
    "Rsp": {
        "Status": "Ok",
        "Result": [
            { "Guid": "55555555-5555-5555-5555-555555555555" },
            { "Guid": "66666666-6666-6666-6666-666666666666" }
        ]
    }
}
```

This response shows that there are no additional pages. The status "Ok" indicates that this is the last page of results.

### Iterating through all pages

To retrieve all results, iterate through pages until the status changes from `"TooManyResults"` to `"Ok"`.

Pagination has these characteristics:

- When `Status` is `"TooManyResults"`, the last result is duplicated on the next page.
- Remove the last result when processing each page except the final page.
- The maximum recommended `PageSize` is 1000 for performance.
- The default `PageSize` is 0, which returns all matching results, when you omit the parameter.

### Property projection with ReturnFields

Available in: Security Center 5.13.3 and later

By default, entity configuration queries return only entity GUIDs. You can use the `ReturnFields` parameter to include specific entity properties in the response.

Syntax:
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,PageSize=3,ReturnFields@Name@FirstName@LastName
```

Parameters:
- `ReturnFields@Property1@Property2@...` - List of property names separated by `@`
- Works with both standard properties and custom fields
- Property names are case-insensitive

`ReturnFields` accepts direct property names and custom field names only. Nested paths such as `Status.State` are not supported.

Example request:
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,PageSize=2,ReturnFields@Name@FirstName@LastName@EmailAddress
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Guid": "11111111-1111-1111-1111-111111111111",
        "Name": "John Doe",
        "FirstName": "John",
        "LastName": "Doe",
        "EmailAddress": "john.doe@example.com"
      },
      {
        "Guid": "22222222-2222-2222-2222-222222222222",
        "Name": "Jane Smith",
        "FirstName": "Jane",
        "LastName": "Smith",
        "EmailAddress": "jane.smith@example.com"
      }
    ]
  }
}
```

Retrieving custom fields:

You can include custom field values in the response by specifying the custom field name:

```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,PageSize=3,ReturnFields@Name@DepartmentCode@BadgeNumber
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Guid": "11111111-1111-1111-1111-111111111111",
        "Name": "John Doe",
        "DepartmentCode": "IT",
        "BadgeNumber": 12345
      }
    ]
  }
}
```

Supported report types:

ReturnFields works with all configuration report types:
- `EntityConfiguration` - General entity queries
- `CardholderConfiguration` - Cardholder-specific queries
- `CredentialConfiguration` - Credential-specific queries
- `UserReport` - User-specific queries
- `UserGroupReport` - User group-specific queries
- `AccessRuleConfiguration` - Access rule-specific queries
- `CustomEntityConfiguration` - Custom entity queries
- And other entity-specific configuration report types

Example with CardholderConfiguration:
```http
GET /report/CardholderConfiguration?q=FirstName=John,PageSize=3,ReturnFields@Name@EmailAddress@MobilePhoneNumber
```

The response has these characteristics:

- The `Guid` field is always included automatically.
- Property names are case-insensitive.
- Custom field names must match exactly and are case-sensitive.
- If a requested property does not exist on an entity type, the request returns an error.
- When you query multiple entity types, every requested property must exist on every entity type in the results.

Mixed entity type queries:

When using `EntityConfiguration` with multiple entity types, ensure all requested properties exist on all entity types:

This will fail:
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder@Camera,ReturnFields@Name@FirstName
```

The query above will fail because `Camera` entities don't have a `FirstName` property. Only request properties that are common to all entity types in the query:

This will succeed:
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder@Camera,ReturnFields@Name@Description
```

Both `Cardholder` and `Camera` entities have `Name` and `Description` properties, so this query will work correctly.

#### Custom field names with spaces or punctuation

Write the name exactly as configured and URL-encode it. A name containing spaces, `-`, `.`, `(`, `)`, `=`, `&`, `'`, `+`, `:`, or non-ASCII characters projects correctly:

```http
GET /report/CardholderConfiguration?q=PageSize=3,ReturnFields@Name@Employee%20Badge%20Number
```

That request returns `TooManyResults` on a system holding more cardholders than the page size allows. The status reflects paging and does not affect the projection.

> [!IMPORTANT]
> Do not wrap a `ReturnFields` name in braces. Unlike the `/entity` query syntax, `ReturnFields` reads braces as part of the name, so `ReturnFields@{Employee Badge Number}` fails with `Could not find property to read from filter: '{Employee Badge Number}'`.

Two characters cannot be used in a projected name, because they separate the query itself:

- `,` separates top-level filters, so a field named `Risk,Level` fails with `Could not find property to read from filter: 'Level'`.
- `@` separates the entries in `ReturnFields`, so a field named `Site@Code` fails with `Could not find property to read from filter: 'Site'`.

Backslash escaping does not resolve either case. To read a field whose name contains `,` or `@`, use `GET /customField/{entityId}/{customFieldName}` for a known entity instead of projecting it in a report.

## Filter entities by subtype

Use `EntityTypeFilter.Add` to restrict an entity configuration search to a subtype. For example, `EntityTypes@Device` selects every device type, including inputs, outputs, and readers. To select only alarm panel inputs, use:

```http
GET /report/EntityConfiguration?q=EntityTypeFilter.Add(Device,Bw==),Page=1,PageSize=5
```

`Device` identifies the entity type. `Bw==` is the Base64 encoding of the single byte `7`, which identifies the `AlarmPanelInput` device subtype. Encode the numeric byte value, not the text character `"7"`. The query returns matching device GUIDs and uses the same paging behavior as other entity configuration searches.

The second argument is a Base64-encoded byte array. A decimal value such as `7` or a collection literal such as `{7}` does not work for this argument. See [Base64-encoded byte array](#base64-encoded-byte-array) for the encoding rule.

These filters select specific subtypes:

| Entity type | Subtype | Byte value | Base64 argument |
|---|---|---|---|
| `Device` | `Input` | `2` | `Ag==` |
| `Device` | `Output` | `3` | `Aw==` |
| `Device` | `AlarmPanelInput` | `7` | `Bw==` |
| `Role` | `Archiver` | `5` | `BQ==` |
| `Camera` | `PTZCamera` | `1` | `AQ==` |
| `Stream` | `Video` | `1` | `AQ==` |

The value depends on the entity type. The same Base64 argument can select different subtypes for different entity types.

To select more than one subtype, encode the subtype bytes together as one Base64 value. For example, the bytes `2` and `3` produce `AgM=`. This query selects input and output devices:

```http
GET /report/EntityConfiguration?q=EntityTypeFilter.Add(Device,AgM=),Page=1,PageSize=10
```

Use the subtype filter without adding `EntityTypes@Device` for the same entity type. Adding the unrestricted entity type includes all its subtypes and removes the restriction.

Subtype filters are available for `AccessPoint`, `Application`, `Camera`, `Device`, `File`, `InterfaceModule`, `LprUnit`, `OvertimeRule`, `Patroller`, `Role`, and `Stream`. Use a subtype value defined for the selected entity type. A request can return `Ok` with an empty result when no matching entities exist.

### Application subtype filters

For `Application`, use the filter codes in this table. These codes differ from the numeric values of the `ApplicationType` enumeration. The `ApplicationType` name in each response identifies the matching application type.

| `ApplicationType` name | Filter byte | Base64 argument |
|---|---|---|
| `ConfigTool` | `2` | `Ag==` |
| `AccessManager` | `3` | `Aw==` |
| `AccessDatastore` | `0` | `AA==` |
| `Sdk` | `8` | `CA==` |
| `SecurityDesk` | `4` | `BA==` |
| `IntegrationService` | `13` | `DQ==` |
| `MobileServer` | `23` | `Fw==` |
| `MobileServerSlave` | `24` | `GA==` |
| `WebClient` | `14` | `Dg==` |
| `MobileClient` | `27` | `Gw==` |
| `Federation` | `15` | `Dw==` |
| `RoamingFederation` | `16` | `EA==` |
| `AccessDatastoreMacroManager` | `9` | `CQ==` |
| `GcsRemote` | `30` | `Hg==` |
| `SaasOperation` | `32` | `IA==` |
| `SaasConfiguration` | `33` | `IQ==` |
| `WebConfiguration` | `34` | `Ig==` |

For example, retrieve Config Tool application entities with filter byte `2`:

```http
GET /report/EntityConfiguration?q=EntityTypeFilter.Add(Application,Ag==),ReturnFields@Name@ApplicationType,Page=1,PageSize=10
```

This query returns application GUIDs, names, and `ApplicationType=ConfigTool`.

### Role searches that require filtering the response

The subtype filters for Unit Assistant, Web App Server, and Reverse Tunnel Client can return more than one role type. Include `ReturnFields@Name@Type`, and then keep only rows with the required `Type` value.

For example, this query retrieves candidates for Unit Assistant roles:

```http
GET /report/EntityConfiguration?q=EntityTypeFilter.Add(Role,GQ==),ReturnFields@Name@Type,Page=1,PageSize=10
```

Keep rows whose `Type` is `UnitAssistant`. For Web App Server, use `Hw==` and keep `Type=WebAppServer`. For Reverse Tunnel Client, use `IA==` and keep `Type=ReverseTunnelClient`. Apply this check to every page. These queries do not restrict the response to the named role type by themselves.

## Choosing the right report endpoint

Use `/report/EntityConfiguration` when you need a general-purpose entity search.

Use a specialized query when you need filters that only make sense for a specific access-control entity type.

| When you need to find | Use | Why |
|-----------------------|-----|-----|
| Doors, areas, schedules, elevators, cardholder groups, or mixed entity types | `/report/EntityConfiguration` | General entity lookup by type, name, description, and custom fields |
| Cardholders with person-specific filters | `/report/CardholderConfiguration` | Adds filters such as `FirstName`, `LastName`, `Email`, `CardholderGroupIds`, `AccessStatus`, and `VisitorsOnly` |
| Credentials by card number, PIN, plate, format, or assignment state | `/report/CredentialConfiguration` | Adds filters such as `UniqueIds`, `FormatType`, `UnassignedOnly`, and `MobileCredentialOnly` |
| Access rules by rule-specific criteria | `/report/AccessRuleConfiguration` | Adds `AccessRuleType` and keeps the common entity filters such as `Name` |
| Custom entities by custom entity type or owner | `/report/CustomEntityConfiguration` | Adds `CustomEntityTypes` and `Owner` while keeping the normal configuration-query paging and `ReturnFields` behavior |
| Visitors by active or archived state, checkout history, or visitor-specific fields | `/report/Visitor` | Adds `VisitorStates`, visitor-specific string filters, time-range filters, and `MaximumResultCount` |

Use these pagination controls:

- The configuration queries use `Page` and `PageSize`.
- `/report/Visitor` uses `MaximumResultCount` instead of `Page` and `PageSize`.

## How to search for entities

Use `/report/EntityConfiguration` to search for entities by name, description, or custom field values. When multiple filters are specified in a single query, they are combined using a logical **AND**, meaning all conditions must be met for an entity to match.

### Supported filters

1. **Name filter**
   - Search for entities by their name using `Name`. The `NameSearchMode` parameter is optional and defaults to `StartsWith` if not specified.
   - Available search modes are `StartsWith`, `Contains`, `EndsWith`, `Is`, `DoesNotStartWith`, `DoesNotEndWith`, `DoesNotContain`, and `IsNot`.
   - `NameSearchMode` is not case-sensitive in standard Security Center installations, but accents are significant. For example, `Name=é,NameSearchMode=Contains` matches names that contain `é` or `É`, but `Name=e,NameSearchMode=Contains` does not match `é`. Use the exact accented or non-Latin characters stored in Security Center when those characters matter.
   - **Example queries:**
     ```http
     GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Name=John
     GET /report/EntityConfiguration?q=Name=John,NameSearchMode=Contains
     ```
   - The first query searches for `Cardholder` entities whose names start with "John" (default behavior). The second query searches across all entity types for names containing "John".

2. **Description filter**
   - Search for entities by their description using `Description`. The `DescriptionSearchMode` parameter is optional and defaults to `StartsWith` if not specified.
   - Available search modes are `StartsWith`, `Contains`, `EndsWith`, `Is`, `DoesNotStartWith`, `DoesNotEndWith`, `DoesNotContain`, and `IsNot`.
   - **Example queries:**
     ```http
     GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Description=Access
     GET /report/EntityConfiguration?q=Description=Access,DescriptionSearchMode=EndsWith
     ```
   - The first query retrieves `Cardholder` entities with descriptions starting with "Access" (default behavior). The second query retrieves entities of any type with descriptions ending with "Access".

3. **Custom fields filter**
   - Search for entities using custom fields by providing the custom field GUID and the corresponding value. Multiple custom field values can be specified, separated by `@`. When multiple values are specified, all conditions must be met (logical AND).
   - **Example queries:**
     ```http
     GET /report/EntityConfiguration?q=CustomFields@CustomField(12345678-1234-1234-1234-1234567890ab,Active)
     GET /report/EntityConfiguration?q=EntityTypes@Cardholder,CustomFields@CustomField(12345678-1234-1234-1234-1234567890ab,Active)@CustomField(87654321-4321-4321-4321-0987654321ab,Enabled)
     ```
   - The first query retrieves entities with the custom field `12345678-1234-1234-1234-1234567890ab` set to "Active." The second query retrieves `Cardholder` entities where both custom field conditions are met (logical AND).

### Combining filters

You can combine multiple filters in a single query to narrow down the results. All filters are combined using a logical **AND**, meaning an entity must satisfy every condition to be included in the results. For example:

```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Name=John,NameSearchMode=StartsWith,Description=Manager,DescriptionSearchMode=Contains,CustomFields@CustomField(12345678-1234-1234-1234-1234567890ab,Active)@CustomField(87654321-4321-4321-4321-0987654321ab,Enabled)
```

This query retrieves `Cardholder` entities with the name `John` (starting with "John"), descriptions containing "Manager," and custom fields with the GUIDs `12345678-1234-1234-1234-1234567890ab` set to `Active` and `87654321-4321-4321-4321-0987654321ab` set to `Enabled`.

### Understanding AND and OR logic

The Web SDK uses different logical operators depending on the context.

#### Between different filter types (AND logic)

When you specify multiple different filters, they are combined with AND logic; all conditions must be met:

```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Name=John,Description=Manager
```

This returns entities that are Cardholders **AND** have Name starting with "John" **AND** have Description starting with "Manager".

#### Within a single multi-value filter (OR logic)

When you specify multiple values for the same filter using `@`, they are combined with OR logic. Any condition can be met:

```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder@Camera
```

This returns entities that are **EITHER** Cardholder **OR** Camera.

`CustomFields` is the exception. When you specify multiple `@CustomField(...)` values, they are combined with AND logic because each value adds another custom field condition that must be met.

#### Examples of OR logic within filters

- **EntityTypes** - Multiple entity types:
  ```http
  GET /report/EntityConfiguration?q=EntityTypes@Cardholder@Camera@Door
  ```
  Returns entities that are Cardholder OR Camera OR Door.

- **CardholderGroupIds** - Multiple cardholder groups:
  ```http
  GET /report/CardholderConfiguration?q=CardholderGroupIds@{group1}@{group2}
  ```
  Returns cardholders who are members of group1 OR group2.

- **AccessStatus** - Multiple status values:
  ```http
  GET /report/CardholderConfiguration?q=AccessStatus@Active@Expired
  ```
  Returns cardholders with status Active OR Expired.

- **FormatType** - Multiple credential formats:
  ```http
  GET /report/CredentialConfiguration?q=FormatType@{format1}@{format2}
  ```
  Returns credentials with format1 OR format2.

#### Combining AND and OR logic

You can combine both types of logic in a single query:

```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder@Visitor,Name=John,CustomFields@CustomField(guid1,IT)
```

This query returns cardholders or visitors that meet both conditions:

- Their name starts with `John`.
- The custom field identified by `guid1` equals `IT`.

> [!IMPORTANT]
> There is no way to create OR logic between different filter types. You cannot express "Name=John OR Description=Manager" in a single query.

## Specific endpoints

Use the specialized report endpoints below when you need filters that are not available on the generic entity-configuration query.

### CardholderConfiguration

This endpoint allows searching for cardholders with specific filters.

#### Available filters

**1. FirstName**

```http
GET /report/CardholderConfiguration?q=FirstName={value},FirstNameSearchMode={mode}
```

- Filters cardholders by first name.
- `FirstNameSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**2. LastName**

```http
GET /report/CardholderConfiguration?q=LastName={value},LastNameSearchMode={mode}
```

- Filters by last name.
- `LastNameSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**3. Email**

```http
GET /report/CardholderConfiguration?q=Email={value},EmailSearchMode={mode}
```

- Filters by email address.
- `EmailSearchMode` values:
  - `StartsWith`
  - `Contains`
  - `EndsWith`
  - `Is` (default)
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`
- Without `EmailSearchMode`, the filter returns only cardholders whose email address equals the value. To match part of an address, set `EmailSearchMode` to `StartsWith`, `Contains`, or `EndsWith`.

**4. MobilePhoneNumber**

```http
GET /report/CardholderConfiguration?q=MobilePhoneNumber={value},MobilePhoneNumberSearchMode={mode}
```

- Filters by mobile phone number.
- `MobilePhoneNumberSearchMode` values:
  - `StartsWith`
  - `Contains`
  - `EndsWith`
  - `Is` (default)
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`
- Without `MobilePhoneNumberSearchMode`, the filter returns only cardholders whose mobile phone number equals the value. To match part of a number, set `MobilePhoneNumberSearchMode` to `StartsWith`, `Contains`, or `EndsWith`.

**5. CardholderGroupIds**

```http
GET /report/CardholderConfiguration?q=CardholderGroupIds@{group1}@{group2}
```

- Filters by membership in specified cardholder groups.
- Accepts multiple GUIDs separated by `@`.
- Supports both GUIDs and logical IDs.

**6. AccessStatus**

```http
GET /report/CardholderConfiguration?q=AccessStatus@Active
```

- Filters by access status.
- Accepted values:
  - `Active`
  - `Inactive`
  - `Expired`

**7. FullName**

```http
GET /report/CardholderConfiguration?q=FullName={value},FullNameSearchMode={mode}
```

- Filters by combined first and last name.
- `FullNameSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**8. ActivationTimeRange**

```http
GET /report/CardholderConfiguration?q=ActivationTimeRange.SetTimeRange({iso8601Start},{iso8601End})
```

- Filters by activation date.
- Both start and end must be specified in ISO 8601 format.
- Example:

```http
GET /report/CardholderConfiguration?q=ActivationTimeRange.SetTimeRange(2023-01-01T00:00:00Z,2023-12-31T23:59:59Z)
```

**9. ExpirationTimeRange**

```http
GET /report/CardholderConfiguration?q=ExpirationTimeRange.SetTimeRange({iso8601Start},{iso8601End})
```

- Filters by expiration date.
- Both start and end must be specified in ISO 8601 format.
- Example:

```http
GET /report/CardholderConfiguration?q=ExpirationTimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-06-30T23:59:59Z)
```

**10. VisitorsOnly**

```http
GET /report/CardholderConfiguration?q=VisitorsOnly=true
```

- If `true`, returns visitors only.
- If `false`, returns cardholders only.
- If omitted, returns cardholders only.

**11. FirstNameOrder / LastNameOrder**

```http
GET /report/CardholderConfiguration?q=FirstNameOrder=Ascending,LastNameOrder=Descending
```

- Sorts results by name.
- Accepted values:
  - `Ascending`
  - `Descending`

#### Common examples

Find cardholders by email address:

```http
GET /report/CardholderConfiguration?q=Email={email},EmailSearchMode=Is,PageSize=10,ReturnFields@Name@EmailAddress
```

Find cardholders in one or more cardholder groups:

```http
GET /report/CardholderConfiguration?q=CardholderGroupIds@{group-guid-1}@{group-guid-2},PageSize=10,ReturnFields@Name
```

Find visitors through the cardholder configuration query:

```http
GET /report/CardholderConfiguration?q=VisitorsOnly=true,PageSize=10,ReturnFields@Name@FirstName@LastName
```

Use `CardholderConfiguration` with `VisitorsOnly=true` when you want visitor entities as people records. Use `/report/Visitor` when you need active or archived visitor lifecycle records.

### CredentialConfiguration

This endpoint allows searching for credentials with specific filters.

#### Available filters

**1. FormatType**

```http
GET /report/CredentialConfiguration?q=FormatType@{guid1}@{guid2}
```

- Filters credentials by credential format type.
- Accepts one or more GUIDs separated by `@`.

**2. UnassignedOnly**

```http
GET /report/CredentialConfiguration?q=UnassignedOnly=true
```

- If `true`, returns credentials not assigned to any cardholder.
- If `false`, returns credentials assigned to a cardholder.
- If omitted, returns both assigned and unassigned credentials.

**3. UniqueIds**

```http
GET /report/CredentialConfiguration?q=UniqueIds@CredentialFormat(...)
```

Filters credentials by formatted or encoded identifier. Use this to search for credentials by card number, facility code, or other credential identifiers.

Accepted formats:

- `WiegandStandardCredentialFormat({facility},{cardId})`: Standard 26-bit Wiegand
  ```http
  GET /report/CredentialConfiguration?q=UniqueIds@WiegandStandardCredentialFormat(100,12345)
  ```
  Searches for credential with facility code 100 and card number 12345.

- `WiegandH10306CredentialFormat({facility},{cardId})`: HID H10306 format
  ```http
  GET /report/CredentialConfiguration?q=UniqueIds@WiegandH10306CredentialFormat(255,65535)
  ```

- `WiegandCorporate1000CredentialFormat({companyId},{cardId})`: Corporate 1000 35-bit
  ```http
  GET /report/CredentialConfiguration?q=UniqueIds@WiegandCorporate1000CredentialFormat(4095,524287)
  ```

- `WiegandH10302CredentialFormat({cardId})`: HID H10302 (card number only)
  ```http
  GET /report/CredentialConfiguration?q=UniqueIds@WiegandH10302CredentialFormat(12345)
  ```

- `WiegandH10304CredentialFormat({facility},{cardId})`: HID H10304 37-bit
- `Wiegand48BitCorporate1000CredentialFormat({companyId},{cardId})`: 48-bit Corporate 1000
- `WiegandCsn32CredentialFormat({cardId})`: 32-bit CSN
- `LicensePlateCredentialFormat({plate})`: License plate number
  ```http
  GET /report/CredentialConfiguration?q=UniqueIds@LicensePlateCredentialFormat(ABC123)
  ```

- `KeypadCredentialFormat({credentialCode})`: PIN/keypad code
  ```http
  GET /report/CredentialConfiguration?q=UniqueIds@KeypadCredentialFormat(1234)
  ```

The request has these requirements:

- Values are **decimal numbers**, not hexadecimal.
- Specify all parameters for the format.
- Use `ReturnFields` to get additional credential details in the response.

**4. MobileCredentialOnly**

```http
GET /report/CredentialConfiguration?q=MobileCredentialOnly=true
```

- If `true`, only mobile credentials are returned.
- If `false`, excludes mobile credentials.
- If omitted, all types are included.

#### Common examples

Find credentials by a standard 26-bit card number:

```http
GET /report/CredentialConfiguration?q=UniqueIds@WiegandStandardCredentialFormat({facility},{card-id}),PageSize=10,ReturnFields@Name
```

Find credentials by PIN:

```http
GET /report/CredentialConfiguration?q=UniqueIds@KeypadCredentialFormat({pin}),PageSize=10,ReturnFields@Name
```

Find unassigned credentials:

```http
GET /report/CredentialConfiguration?q=UnassignedOnly=true,PageSize=10,ReturnFields@Name
```

### AccessRuleConfiguration

This endpoint allows searching for access rules with specific filters.

#### Available filters

**1. Name**

```http
GET /report/AccessRuleConfiguration?q=Name={value},NameSearchMode={mode}
```

- Filters access rules by name.
- `NameSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

`AccessRuleConfiguration` keeps the common entity filters such as `Name`, `Description`, and `ReturnFields`, and also adds access-rule-specific filters.

**2. AccessRuleType**

```http
GET /report/AccessRuleConfiguration?q=AccessRuleType={value}
```

- Filters access rules by type.
- Accepted values:
  - `Permanent`
  - `Temporary`

#### Common examples

Find an access rule by its exact name:

```http
GET /report/AccessRuleConfiguration?q=Name={rule-name},NameSearchMode=Is,ReturnFields@Name@AccessRuleType
```

Find all temporary access rules:

```http
GET /report/AccessRuleConfiguration?q=AccessRuleType=Temporary,PageSize=10,ReturnFields@Name
```

### CustomEntityConfiguration

This endpoint allows listing and searching custom entities.

Use it when you need the entities created from custom entity types, not the custom entity type descriptors themselves. Type descriptors are covered in [Managing custom entity types](web-sdk-custom-entity-types).

#### Available filters

**1. CustomEntityTypes**

```http
GET /report/CustomEntityConfiguration?q=CustomEntityTypes@{custom-entity-type-guid},Page=1,PageSize=10
```

- Filters the results to one or more custom entity types.
- Accepts one or more custom entity type GUIDs separated by `@`.

**2. Owner**

```http
GET /report/CustomEntityConfiguration?q=Owner={owner-guid},Page=1,PageSize=10
```

- Filters by the owner GUID of the custom entity.

`CustomEntityConfiguration` also supports the same paging and projection patterns as the other configuration queries:

- `Page`
- `PageSize`
- `ReturnFields`

#### Common examples

List custom entities:

```http
GET /report/CustomEntityConfiguration?q=Page=1,PageSize=10
```

List custom entities with projected fields:

```http
GET /report/CustomEntityConfiguration?q=Page=1,PageSize=10,ReturnFields@Name@Description
```

List custom entities of a specific custom entity type:

```http
GET /report/CustomEntityConfiguration?q=CustomEntityTypes@{custom-entity-type-guid},Page=1,PageSize=10,ReturnFields@Name@Description
```

### Visitor

This endpoint allows searching for visitor lifecycle records.

Unlike the configuration queries, `/report/Visitor` uses `MaximumResultCount` instead of `Page` and `PageSize`.

By default, the visitor report returns full visitor records. For active-visitor queries, `ReturnFields` can be used to project a smaller set of fields when that is more convenient.

#### Available filters

**1. VisitorStates**

```http
GET /report/Visitor?q=VisitorStates@Active
```

- Filters visitor records by state.
- Accepted values:
  - `Active`
  - `Archived`

**2. FirstName**

```http
GET /report/Visitor?q=VisitorStates@Archived,FirstName={value},FirstNameSearchMode={mode}
```

- Filters by first name.
- `FirstNameSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**3. LastName**

```http
GET /report/Visitor?q=VisitorStates@Archived,LastName={value},LastNameSearchMode={mode}
```

- Filters by last name.
- `LastNameSearchMode` uses the same values as `FirstNameSearchMode`.

**4. FullName**

```http
GET /report/Visitor?q=VisitorStates@Archived,FullName={value},FullNameSearchMode={mode}
```

- Filters by combined first and last name.
- `FullNameSearchMode` uses the same values as `FirstNameSearchMode`.

**5. Email**

```http
GET /report/Visitor?q=VisitorStates@Archived,Email={value},EmailSearchMode={mode}
```

- Filters by email address.
- `EmailSearchMode` uses the same values as `FirstNameSearchMode`. The default is `StartsWith`.

**6. MobilePhoneNumber**

```http
GET /report/Visitor?q=VisitorStates@Archived,MobilePhoneNumber={value},MobilePhoneNumberSearchMode={mode}
```

- Filters by mobile phone number.
- `MobilePhoneNumberSearchMode` uses the same values as `FirstNameSearchMode`. The default is `Is`, which returns only visitors whose mobile phone number equals the value.

**7. EntityGuids**

```http
GET /report/Visitor?q=EntityGuids@{visitor-guid}
```

- Filters by one or more specific visitor GUIDs.

**8. ActivationTimeRange**

```http
GET /report/Visitor?q=ActivationTimeRange.SetTimeRange({iso8601Start},{iso8601End})
```

- Filters by activation date and time.

**9. ArrivalTimeRange**

```http
GET /report/Visitor?q=ArrivalTimeRange.SetTimeRange({iso8601Start},{iso8601End})
```

- Filters by visitor arrival time.

**10. DepartureTimeRange**

```http
GET /report/Visitor?q=DepartureTimeRange.SetTimeRange({iso8601Start},{iso8601End})
```

- Filters by visitor departure time.

**11. ExpirationTimeRange**

```http
GET /report/Visitor?q=ExpirationTimeRange.SetTimeRange({iso8601Start},{iso8601End})
```

- Filters by expiration date and time.

**12. MaximumResultCount**

```http
GET /report/Visitor?q=VisitorStates@Archived,MaximumResultCount=25
```

- Limits the number of visitor report rows returned.

**13. LastConfiguration**

```http
GET /report/Visitor?q=VisitorStates@Archived,FullName={value},FullNameSearchMode=Is,LastConfiguration=true
```

- When `true`, returns only the last checkout record per cardholder (grouped by `CardholderId`).
- When `false`, returns every archived record.
- Defaults to `true` if omitted.

#### Common examples

Find active visitors:

```http
GET /report/Visitor?q=VisitorStates@Active
```

Find archived visitors by full name:

```http
GET /report/Visitor?q=VisitorStates@Archived,FullName={full-name},FullNameSearchMode=Is
```

Find a specific visitor record by GUID:

```http
GET /report/Visitor?q=EntityGuids@{visitor-guid}
```

Find visitor records in an arrival time range:

```http
GET /report/Visitor?q=ArrivalTimeRange.SetTimeRange({iso8601Start},{iso8601End}),MaximumResultCount=25
```

Project only the first name from active visitor records:

```http
GET /report/Visitor?q=VisitorStates@Active,ReturnFields@FirstName
```

### UserReport

This endpoint allows searching for users with specific filters.

Endpoint:
```http
GET /report/UserReport?q={filters}
```

#### Available filters

**1. FirstName**

```http
GET /report/UserReport?q=FirstName={value},FirstNameSearchMode={mode}
```

- Filters users by first name.
- `FirstNameSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**2. LastName**

```http
GET /report/UserReport?q=LastName={value},LastNameSearchMode={mode}
```

- Filters users by last name.
- `LastNameSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**3. Email**

```http
GET /report/UserReport?q=Email={value},EmailSearchMode={mode}
```

- Filters users by email address.
- `EmailSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**4. UserGroupIds**

```http
GET /report/UserReport?q=UserGroupIds@{group1}@{group2}
```

- Filters by assigned user group(s).
- Accepts multiple GUIDs separated by `@`.

**5. Status**

```http
GET /report/UserReport?q=Status@Activated@Deactivated
```

- Filters users by status.
- Accepted values:
  - `Activated`: User account is enabled.
  - `Deactivated`: User account is disabled.

**6. GroupRecursive**

```http
GET /report/UserReport?q=GroupRecursive=true
```

- If true, includes users from subgroups recursively.

**7. FirstNameOrder / LastNameOrder**

```http
GET /report/UserReport?q=FirstNameOrder=Ascending,LastNameOrder=Descending
```

- Sorts users by name.
- Accepted values:
  - `Ascending`
  - `Descending`

**8. SecurityLevelLowerBound / UpperBound**

```http
GET /report/UserReport?q=SecurityLevelLowerBound=3,SecurityLevelLowerBoundOperator=Greaterequal,SecurityLevelUpperBound=5,SecurityLevelUpperBoundOperator=Lower
```

- Filters users by security level range.
- `SecurityLevelLowerBoundOperator` and `SecurityLevelUpperBoundOperator` accepted values:
  - `Equal`
  - `Lowerequal` (less than or equal)
  - `Greaterequal` (greater than or equal)
  - `Lower` (less than)
  - `Greater` (greater than)
  - `Different` (not equal)
- Values must be integer-based levels.

### UserGroupReport

This endpoint allows searching for user groups with specific filters.

Endpoint:
```http
GET /report/UserGroupReport?q={filters}
```

#### Available filters

**1. Status**

```http
GET /report/UserGroupReport?q=Status@Activated@Deactivated
```

- Filters user groups based on their current status.
- Accepted values:
  - `Activated`: The group is enabled and available for use.
  - `Deactivated`: The group is inactive and not assignable.

**2. UserGroupIds**

```http
GET /report/UserGroupReport?q=UserGroupIds@{group1}@{group2}
```

- Filters by group GUIDs.
- Accepts multiple IDs separated by `@`.

**3. Email**

```http
GET /report/UserGroupReport?q=Email={value},EmailSearchMode={mode}
```

- Filters groups by associated email.
- `EmailSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**4. GroupRecursive**

```http
GET /report/UserGroupReport?q=GroupRecursive=true
```

- If `true`, includes nested groups of the groups specified in `UserGroupIds`.

**5. SecurityLevelLowerBound / UpperBound**

```http
GET /report/UserGroupReport?q=SecurityLevelLowerBound=2,SecurityLevelLowerBoundOperator=Greaterequal,SecurityLevelUpperBound=4,SecurityLevelUpperBoundOperator=Lower
```

- Filters by minimum and maximum security level.
- `SecurityLevelLowerBoundOperator` and `SecurityLevelUpperBoundOperator` accepted values:
  - `Equal`
  - `Lowerequal` (less than or equal)
  - `Greaterequal` (greater than or equal)
  - `Lower` (less than)
  - `Greater` (greater than)
  - `Different` (not equal)
- All values must be integers.

## Parameter types and formats

When providing parameter values, use the `Property=Value` format. Below are the supported types and their proper formats:

### String

- Format: A standard string of text.
- Example: `Name=JohnDoe`

### GUID

- Format: Standard GUID with flexible formatting.
- Accepted formats:
  - With hyphens: `12345678-1234-1234-1234-123456789abc`
  - With braces: `{12345678-1234-1234-1234-123456789abc}`
  - Without hyphens: `123456781234123412341234567890ab`
- Example: `EntityId=12345678-1234-1234-1234-123456789abc`

### Logical ID

- Format: `LogicalId(EntityType,ID)`
- Example: `EntityId=LogicalId(Area,1)`

### Timestamps

- Recommended format: ISO 8601 with explicit UTC, for example `2023-01-15T12:00:00Z`.
- Accepted input: Date-time parameters accept ISO 8601 values, server-regional date-time formats, and date-only values, which default to midnight.
- Common examples:
  - `2023-01-15T12:00:00Z` (UTC with Z suffix)
  - `2023-01-15T12:00:00.123Z` (with milliseconds)
  - `2023-01-15T12:00:00+01:00` (Paris time, converted to UTC: 11:00)
  - `2023-01-15T12:00:00-05:00` (New York time, converted to UTC: 17:00)
  - `2023-01-15T12:00:00` (no timezone, treated as UTC)
  - `2023-01-15` (date-only, defaults to midnight UTC)
  - `MM/dd/yyyy HH:mm:ss` and other formats accepted by the server's current culture

> [!IMPORTANT]
> Time-only values such as `10:30:00` are rejected, so a time-only string is never confused with a duration argument.

- Time zone handling:
  - Values with explicit timezone (`Z` or `±hh:mm`) are converted to UTC.
  - Values without timezone are treated as UTC.
  - All stored values are UTC.
- Best practice: prefer ISO 8601 with the `Z` suffix for predictable cross-server behavior, since server-regional formats depend on the Web SDK host's current culture.

### Durations

- Format: `hh:mm:ss` or `d.hh:mm:ss` (days.hours:minutes:seconds)
- Examples:
  - `00:05:00` (5 minutes)
  - `02:30:00` (2 hours 30 minutes)
  - `1.00:00:00` (1 day)
  - `1.12:30:45` (1 day, 12 hours, 30 minutes, 45 seconds)

### Color

- Format: `A;R;G;B`, where:
  - `A`: Alpha (transparency)
  - `R`: Red
  - `G`: Green
  - `B`: Blue
- Example: `Color=255;128;0;0` (opaque red)

### IPAddress

- Format: Standard IPv4 or IPv6 address.
- Example: `IPAddress=192.168.1.1`

### PhysicalAddress (MAC address)

- Format: A MAC address as a hexadecimal string.
- Example: `MACAddress=00-14-22-01-23-45`

### Boolean

- Format: `true` or `false` (case-insensitive).
- Accepted values: `true`, `True`, `TRUE`, `false`, `False`, `FALSE`.
- Example: `IsActive=true`

> [!NOTE]
> Numeric values (`1`, `0`) or text values (`yes`, `no`) are not accepted.

### Base64-encoded byte array

Send byte-array property values and method arguments as Base64 strings. This rule also applies when the bytes represent numbers rather than image data.

For example, the single byte `7` encodes as `Bw==`. The bytes `2` and `3` encode together as `AgM=`. Preserve the `=` padding characters. Encode the byte values directly, not a string containing their decimal digits.

`EntityTypeFilter.Add(Device,Bw==)` uses this format to select alarm panel inputs. For the complete request, see [Filter entities by subtype](#filter-entities-by-subtype). Ordinary list and collection arguments use the syntax in [List or collection](#list-or-collection); the Base64 rule applies specifically to byte arrays.

### XElement (XML)

- Format: An XML string.
- Example: `Configuration=<Root><Element>Value</Element></Root>`

### List or collection

- Format: `{Item1,Item2,Item3}`
- Examples:
  - String list: `Tags={security,main,entrance}`
  - Integer list: `Ports={80,443,8080}`
  - GUID list: `Entities={guid1,guid2,guid3}`
  - Empty list: `Items={}`

### Dictionary

- Format: `{{Key1,Value1},{Key2,Value2}}`
- Examples:
  - String dictionary: `Metadata={{name,John},{city,Montreal}}`
  - Integer dictionary: `Counters={{key1,100},{key2,200}}`
  - Empty dictionary: `Data={}`

### TimeZoneInfo

- Format: The full Security Center time zone value, such as `Singapore Standard Time;480;(UTC+08:00) Kuala Lumpur, Singapore;Malay Peninsula Standard Time;Malay Peninsula Daylight Time;;`.
- Escape every comma in the value as `\,` before URL encoding so the comma is not treated as a filter separator in `q=`.
- IANA identifiers such as `America/New_York`, Windows time zone IDs such as `Singapore Standard Time`, and display names such as `(UTC+08:00) Kuala Lumpur, Singapore` are not valid `TimeZone` update values.
- Reading the `TimeZone` property returns only the time zone ID in XML responses and a time zone object in JSON responses. Neither returned value is valid for updating `TimeZone`.

### Image

- Format: Base64-encoded image data.
- Example: `ProfileImage=iVBORw0KGgoAAAANSUhEUgAAAAEAAAAB...`

## See also

- [The /entity endpoint](web-sdk-entity-operations): The `/entity` endpoint and shared `q=` query syntax.
- [The /report endpoint](web-sdk-reports): The `/report` endpoint and report query filters.
- [Working with custom fields](web-sdk-custom-fields): Custom entity properties.
