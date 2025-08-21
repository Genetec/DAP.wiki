The Security Center web SDK is a web API that allows interaction with Security Center.

# Web SDK role

Before using the web SDK, you need to create an instance of the Web-based SDK role.
The Web SDK role is the web API server.
The default port is 4590.

## Procedure

1. From the Config Tool home page, open the System task and click the Roles view.
    
2. Click **Add an entity** and select **Web-based SDK**.
    
3. On the Properties page, specify the role information:
    
    1. Enter the **Entity name**.
        
    2. Enter the **Entity description**.
        
    3. If you use partitions, select a **Partition** for the role. Partitions are logical groupings used to control the visibility of entities. Only users of the specified partition can view or modify the role.
        
    4. Click **Next**.
        
4. On the Creation summary page, review the information, and then click Create or Back to make changes. The following message is displayed after creating the plugin role: _The operation was successful._
    
5. Click **Close**.
    

## Configuration tabs

You configure the settings of the Web-based SDK role from the **Roles** view of the System task in Security Center Config Tool.

### Properties tab

Click the **Properties** tab to configure what the external developers need to know to use the web services.

- **Port + Base URI:** These two parameters are used to determine the address of the web service.
    
- **Streaming port:** Port used to stream the events. You can configure which events to listen to.
    
- **Use SSL connection:** Turn this option on (default=off) to use SSL encryption for communications with the web service. If you use SSL encryption, the web service address uses HTTPS instead of HTTP.
    

### Resources tab

Click the **Resources** tab to configure the servers assigned to this role. The Web-based SDK role does not require a database.

- **Servers:** Servers hosting this role.
    

# Authentication

The web SDK uses Basic Authentication. To authenticate, each request must include the Authorization header.
The username for authentication is a Security Center user's username followed by a semicolon and the ApplicationId of an SDK certificate.
The password is the Security Center user's password.

The Security Center user must have the Log on using the SDK privilege.
Active directory users cannot log on to the Web SDK.

An SDK certificate is required by client applications to connect to Security Center. The certificate must be included in the Security Center license.

Basic authentication does not provide confidentiality protection for transmitted credentials, as they are only encoded with Base64 in transit and not encrypted or hashed. Hence, it's highly recommended that you use HTTPS for confidentiality.

Note: The Web SDK server supports TLS 1.0, 1.1, 1.2, and 1.3

# Accept header

The HTTP Accept header is a request header field clients use to specify the types of media content they can handle or accept in the server's response. It allows the client to communicate its preferences and capabilities to the server, enabling effective content negotiation between the two parties.

The Accept header consists of a list of media types, each with a specific format or structure. The server examines this header and tries to send a response that matches the client's preferences.

If the web SDK server cannot respond to the client's specified media types, it will send the default representation (application/jsonrequest).

The web SDK supports the following MIME

| MIME | Format | Note |
| --- | --- | --- |
| \*/\* | XML | Default and deprecated |
| text/json | JSON | Recommended |
| application/json | JSON | Deprecated, use text/json instead |
| text/xml | XML |  |
| application/xml | XML | Deprecated, use text/xml instead |

**NOTE:** application/json and application/xml should only be used when using Security Center version 5.7 and lower, or for backward compatibility. For faster response time, using text/json is highly recommended.

# Status Codes

| Status code | Description |
| --- | --- |
| 200 (OK) | Successful call to an API method. Even if the method itself experiences an error and returns a message, the HTTP status is still "200 OK". The HTTP transaction between the client and server was completed. |
| 206 (Partial Content) | A report query generated too many records. |
| 401 Unauthorized          | The request lacks valid authentication credentials. The client must authenticate to access the resource. |
| 403 Forbidden             | The client is authenticated but does not have permission to access the requested resource. |
| 500 Internal Server Error | The server encountered an unexpected condition that prevented it from fulfilling the request. |

# Rate limit

The web-SDK is not rate-limiting.

# General Information

### **Referencing Entities**

Entities in Security Center are the foundational components that represent physical devices, users, credentials, or abstract concepts like alarms and schedules. The Web SDK provides two primary methods to reference an entity: by its **Entity GUID** or its **Logical ID**.

#### **1. Entity GUID (Globally Unique Identifier)**

The **Entity GUID** is a universally unique identifier assigned to every entity in Security Center. GUIDs are automatically generated by the system when the entity is created and are **permanent**; they cannot be changed or modified.

-   **Format**: A GUID is a 128-bit value represented as a string.  
    Example: `4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4`
    
-   **Usage**: Use the GUID when you need to ensure absolute accuracy in referencing an entity, regardless of its type.
    

**Example API Query Using GUID**:

```http
GET /entity/4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4
```

This query retrieves the entity with the GUID `4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4`.

#### **2. Logical ID**

A **Logical ID** is an optional integer-based identifier that is unique within the scope of a specific entity type. Logical IDs provide a simpler alternative to GUIDs when working with entities of the same type. Unlike GUIDs, Logical IDs **can be modified** using the **Config Tool application** or the **Web SDK**, allowing administrators to assign more meaningful or structured IDs to entities.

-   **Format**:
    
    ```plaintext
    LogicalID({entityType},{ID}) 
    ```
    
    -   `{entityType}`: The type of the entity (e.g., `Cardholder`, `Credential`, `Area`).
    -   `{ID}`: The integer that represents the Logical ID.
-   **Entity-Type Specific**: Logical IDs are not globally unique but are unique within the context of a specific entity type. For example:
    
    -   `LogicalID(Cardholder,1)` references the cardholder with Logical ID `1`.
    -   `LogicalID(Credential,1)` references a credential, even if the Logical ID `1` is used by a cardholder.
-   **Optional**: Not all entities have a Logical ID assigned. If an entity lacks a Logical ID, it must be referenced by its GUID.
    
-   **Modifiable**: Logical IDs can be updated, added, or removed using tools like the Config Tool application or through the Web SDK.
    

**Example API Query Using Logical ID**:

```http
GET /entity/LogicalID(Cardholder,1)
```

This query retrieves the cardholder entity with Logical ID `1`.


## How to retrieve entity GUIDs using the Web SDK

The `/report/EntityConfiguration` endpoint in the Web SDK retrieves entity GUIDs for specific entity types. GUIDs (Globally Unique Identifiers) uniquely and immutably identify entities in Security Center and are required for referencing them in API operations.

### Endpoint overview

**Endpoint:**  
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Page=1,PageSize=2
```

**Parameters:**
- **`EntityTypes@Cardholder`**: Specifies the type of entities to retrieve, such as `Cardholder` and optionally others like `Credential`.
- **`Page=1`** *(optional)*: Specifies the page number to retrieve. Defaults to `1` if not specified.  
- **`PageSize=2`** *(optional)*: Specifies the number of results to include per page. Defaults to `0` if not provided. A value of `0` means no results will be returned.

### Pagination behavior

- **Page Size + 1 Rule**: If additional pages exist, the response will include one extra result (`PageSize + 1`). The last result in the current page will also appear as the first result of the next page, ensuring continuity.
- **Status field**:  
  - `"TooManyResults"`: Indicates that more pages are available.  
  - `"Ok"`: Indicates that the current page is the last page.
- **Last page**: The response will contain up to `PageSize` results without an extra entry when no additional pages exist.

### Example request

To retrieve GUIDs for `Cardholder` entities, querying the first page with a page size of `2`:
```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Page=1,PageSize=2
```

This request retrieves the first two GUIDs for entities of type `Cardholder`. If more results exist beyond the page size, the `"TooManyResults"` status will indicate this in the response.

### Example responses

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

**Response:**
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

This query retrieves the second page of results. The first result (`33333333-3333-3333-3333-333333333333`) matches the last extra result from the previous page, ensuring continuity.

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

## How to search for entities

The `/report/EntityConfiguration` endpoint supports advanced querying capabilities, allowing you to search for entities using various filters. When multiple filters are specified in a single query, they are combined using a logical **AND**, meaning all conditions must be met for an entity to match.

### Supported filters

1. **Name filter**
   - Search for entities by their name using `Name`. The `NameSearchMode` parameter is optional and defaults to `StartsWith` if not specified.
   - The following search modes are available: `StartsWith`, `Contains`, `EndsWith`, `Is`, `DoesNotStartWith`, `DoesNotEndWith`, `DoesNotContain`, `IsNot`.
   - **Example queries:**
     ```http
     GET /report/EntityConfiguration?q=EntityTypes@Cardholder,Name=John
     GET /report/EntityConfiguration?q=Name=John,NameSearchMode=Contains
     ```
   - The first query searches for `Cardholder` entities whose names start with "John" (default behavior). The second query searches across all entity types for names containing "John".

2. **Description filter**
   - Search for entities by their description using `Description`. The `DescriptionSearchMode` parameter is optional and defaults to `StartsWith` if not specified.
   - The following search modes are available: `StartsWith`, `Contains`, `EndsWith`, `Is`, `DoesNotStartWith`, `DoesNotEndWith`, `DoesNotContain`, `IsNot`.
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

This query retrieves `Cardholder` entities with the name `John` (starting with "John"), descriptions containing "Manager," and custom fields with the GUIDs `12345678-1234-1234-1234-1234567890ab` set to `Active` and `87654321-4321-4321-4321-0987654321ab` set to `Enabled`. By combining filters, you can create highly specific searches to target relevant entities.

## Specific endpoints

### CardholderConfiguration

This endpoint allows searching for cardholders with specific filters.

#### Available Filters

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
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

**4. MobilePhoneNumber**

```http
GET /report/CardholderConfiguration?q=MobilePhoneNumber={value},MobilePhoneNumberSearchMode={mode}
```

- Filters by mobile phone number.
- `MobilePhoneNumberSearchMode` values:
  - `StartsWith` (default)
  - `Contains`
  - `EndsWith`
  - `Is`
  - `DoesNotStartWith`
  - `DoesNotContain`
  - `DoesNotEndWith`
  - `IsNot`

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
GET /report/CardholderConfiguration?q=ActivationStart={iso8601Start},ActivationEnd={iso8601End}
```

- Filters by activation date.
- Both `ActivationStart` and `ActivationEnd` must be specified in ISO 8601 format.
- Example:

```http
GET /report/CardholderConfiguration?q=ActivationStart=2023-01-01T00:00:00Z,ActivationEnd=2023-12-31T23:59:59Z
```

**9. ExpirationTimeRange**

```http
GET /report/CardholderConfiguration?q=ExpirationStart={iso8601Start},ExpirationEnd={iso8601End}
```

- Filters by expiration date.
- Both `ExpirationStart` and `ExpirationEnd` must be specified in ISO 8601 format.
- Example:

```http
GET /report/CardholderConfiguration?q=ExpirationStart=2025-01-01T00:00:00Z,ExpirationEnd=2025-06-30T23:59:59Z
```

**10. VisitorsOnly**

```http
GET /report/CardholderConfiguration?q=VisitorsOnly=true
```

- If true, returns visitors only.
- If false, returns cardholders only.
- If omitted, returns both.

**11. FirstNameOrder / LastNameOrder**

```http
GET /report/CardholderConfiguration?q=FirstNameOrder=Ascending,LastNameOrder=Descending
```

- Sorts results by name.
- Accepted values:
  - `Ascending`
  - `Descending`

---

### CredentialConfiguration

This endpoint allows searching for credentials with specific filters.

#### Available Filters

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

- If `true`, only returns credentials not assigned to any cardholder.
- If `false` or omitted, all credentials are included.

**3. UniqueIds**

```http
GET /report/CredentialConfiguration?q=UniqueIds@CredentialFormat(...)
```

- Filters credentials by formatted or encoded identifier.
- Accepted formats:
  - `WiegandStandardCredentialFormat({facility},{cardId})`
  - `WiegandH10306CredentialFormat({facility},{cardId})`
  - `WiegandCorporate1000CredentialFormat({facility},{number})`
  - `WiegandH10302CredentialFormat({cardId})`
  - `WiegandH10304CredentialFormat({companyId},{cardId})`
  - `Wiegand48BitCorporate1000CredentialFormat({companyId},{cardId})`
  - `WiegandCsn32CredentialFormat({cardId})`
  - `LicensePlateCredentialFormat({plate})`
  - `KeypadCredentialFormat({credentialCode})`

**4. MobileCredentialOnly**

```http
GET /report/CredentialConfiguration?q=MobileCredentialOnly=true
```

- If `true`, only mobile credentials are returned.
- If `false`, excludes mobile credentials.
- If omitted, all types are included.

---
### AccessRuleConfiguration

This endpoint allows searching for access rules with specific filters.

#### Available Filters

**1. AccessRuleType**

```http
GET /report/AccessRuleConfiguration?q=AccessRuleType={value}
```

- Filters access rules by type.
- Accepted values:
  - `Permanent`
  - `Temporary`

---
### UserConfiguration

This endpoint allows searching for users with specific filters.

#### Available Filters

**1. FirstName**

```http
GET /report/UserConfiguration?q=FirstName={value},FirstNameSearchMode={mode}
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
GET /report/UserConfiguration?q=LastName={value},LastNameSearchMode={mode}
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
GET /report/UserConfiguration?q=Email={value},EmailSearchMode={mode}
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
GET /report/UserConfiguration?q=UserGroupIds@{group1}@{group2}
```

- Filters by assigned user group(s).
- Accepts multiple GUIDs separated by `@`.

**5. Status**

```http
GET /report/UserConfiguration?q=Status@Activated@Deactivated
```

- Filters users by status.
- Accepted values:
  - `Activated`: User account is enabled.
  - `Deactivated`: User account is disabled.

**6. GroupRecursive**

```http
GET /report/UserConfiguration?q=GroupRecursive=true
```

- If true, includes users from subgroups recursively.

**7. FirstNameOrder / LastNameOrder**

```http
GET /report/UserConfiguration?q=FirstNameOrder=Ascending,LastNameOrder=Descending
```

- Sorts users by name.
- Accepted values:
  - `Ascending`
  - `Descending`

**8. SecurityLevelLowerBound / UpperBound**

```http
GET /report/UserConfiguration?q=SecurityLevelLowerBound=3,SecurityLevelLowerBoundOperator=Inclusive,SecurityLevelUpperBound=5,SecurityLevelUpperBoundOperator=Exclusive
```

- Filters users by security level range.
- `SecurityLevelLowerBoundOperator` and `UpperBoundOperator` accepted values:
  - `Inclusive`
  - `Exclusive`
- Values must be integer-based levels.
---
### UserGroupConfiguration

This endpoint allows searching for user groups with specific filters.

#### Available Filters

**1. Status**

```http
GET /report/UserGroupConfiguration?q=Status@Activated@Deactivated
```
 - Filters user groups based on their current status.
 - Accepted values:
	 - `Activated`: The group is enabled and available for use.
	 - `Deactivated`: The group is inactive and not assignable.

**2. UserGroupIds**
```http
GET /report/UserGroupConfiguration?q=UserGroupIds@{group1}@{group2}
```
- Filters by group GUIDs.
- Accepts multiple IDs separated by `@`.

**3. Email**
```http
GET /report/UserGroupConfiguration?q=Email={value},EmailSearchMode={mode}
```
- Filters groups by associated email.
- `EmailSearchMode` values:
	-  `StartsWith` (default)
	-  `Contains`
	-  `EndsWith`
	-  `Is`
	-  `DoesNotStartWith`
	-  `DoesNotContain`
	-  `DoesNotEndWith`
	-  `IsNot`

**4. GroupRecursive**
```http
GET /report/UserGroupConfiguration?q=GroupRecursive=true
```
- If true, includes members of nested subgroups.

**5. SecurityLevelLowerBound / UpperBound**
```http
GET /report/UserGroupConfiguration?q=SecurityLevelLowerBound=2,SecurityLevelLowerBoundOperator=Inclusive,SecurityLevelUpperBound=4,SecurityLevelUpperBoundOperator=Exclusive
```
- Filters by minimum and maximum security level.
-  `SecurityLevelLowerBoundOperator` and `UpperBoundOperator` accepted values:
	-  `Inclusive`: includes boundary value.
	-  `Exclusive`: excludes boundary value.
	- All values must be integers.
---
## Parameter Types and Formats

When providing parameter values, use the `Property=Value` format. Below are the supported types and their proper formats:

### 1. **String**
- Format: A standard string of text.
- Example: `Name=JohnDoe`

### 2. **GUID**
- Format: A globally unique identifier (e.g., `123e4567-e89b-12d3-a456-426614174000`).
- Example: `EntityId=123e4567-e89b-12d3-a456-426614174000`

### 3. **Logical ID**
- Format: `LogicalId(EntityType,ID)`
- Example: `EntityId=LogicalId(Area,1)`

### 4. **DateTime**
- **Format**: Must follow one of these standard formats:
  - `yyyy-MM-dd HH:mm:ss.fff` (assumed to be in UTC if no time zone is specified).
  - `yyyy-MM-ddTHH:mm:ss` (assumed to be in UTC if no time zone is specified).
  - `yyyy-MM-ddTHH:mm:ss±hh:mm` (explicit time zone, converted to UTC during processing).
- **Time Zone Handling**:
  - If no time zone is included in the `DateTime` string, the value is treated as **UTC**.
  - If a time zone is included, the value is converted to UTC during processing.
- **Best Practice**: Always provide `DateTime` values in **UTC** or include a time zone offset to ensure consistency.
- **Examples**:
  - `2023-01-15 12:00:00.000` (assumed UTC).
  - `2023-01-15T12:00:00+01:00` (interpreted as 11:00 UTC).
  - `2023-01-15T12:00:00Z` (explicit UTC with the `Z` suffix).

### 5. **TimeSpan**
- Format: `hh:mm:ss`
- Example: `Duration=01:30:00` (1 hour and 30 minutes)

### 6. **Color**
- Format: `A;R;G;B`, where:
  - `A`: Alpha (transparency)
  - `R`: Red
  - `G`: Green
  - `B`: Blue
- Example: `Color=255;128;0;0` (opaque red)

### 7. **IPAddress**
- Format: Standard IPv4 or IPv6 address.
- Example: `IPAddress=192.168.1.1`

### 8. **PhysicalAddress (MAC Address)**
- Format: A MAC address as a hexadecimal string.
- Example: `MACAddress=00-14-22-01-23-45`

### 9. **Boolean**
- Format: `true` or `false`.
- Example: `IsActive=true`

### 10. **Base64-Encoded Byte Array**
- Format: A Base64-encoded string.
- Example: `Image=SGVsbG8sIHdvcmxkIQ==`

### 11. **XElement (XML)**
- Format: An XML string.
- Example: `Configuration=<Root><Element>Value</Element></Root>`

### 12. **List or Collection**
- Format: `{Item1,Item2,Item3}`
- Example: `Roles={Admin,Editor,Viewer}`

### 13. **Dictionary**
- Format: `{Key1:Value1,Key2:Value2}`
- Example: `Settings={Mode:Auto,Level:High}`

### 14. **TimeZoneInfo**
- Format: Serialized time zone information.
- Example: `TimeZone=Pacific Standard Time`

### 15. **Image**
- Format: A Base64-encoded image string.
- Example: `Image=Base64EncodedImageString`

---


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

----------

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

----------

## Update Operations

### Update Fields (requires `POST`)

```http
POST /entity?q=entity={guid},Name=New Name,Description=Updated description
```

-   Updates must use the `POST` method
-   All changes are encoded in the `q=` query string
-   No request body is used

----------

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

----------

## Method Execution

### Execute a Method on an Entity

```http
POST /entity?q=entity={doorGuid},SetBuzzerState(true)
```

-   Must use the `POST` method
-   Method name is followed by arguments in parentheses
-   Only entity-supported methods are allowed

----------

## Create Operations

### Create a New Entity

```http
POST /entity?q=entity=NewEntity(Credential),Name=Test Card,Guid
```

-   Use `NewEntity(EntityType)` to create a new entity
-   Additional attributes can be initialized inline

----------

## Delete Operations

### Delete an Entity

```http
DELETE /entity/{guid}
```

-   Deletes the entity identified by GUID or LogicalID

----------

## Combined Operations

### Mixed Request: Create, Update, and Retrieve Multiple Entities

```http
POST /entity?q=entity=NewEntity(Cardholder),Name=Alice Smith,FirstName=Alice,LastName=Smith,Guid,entity=LogicalID(Credential,42),Name=My Credential,entity=ba98dc20-dc61-48ec-b70f-71c987777401,Name,Description
```

-   This request creates a cardholder, updates a credential, and retrieves fields from another entity
-   You can combine creation, updates, and field projections for multiple entities, including different entity types in a single `POST` request
-   It is valid to create one entity, update another, and retrieve fields from others, all in the same request

----------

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

----------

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

----------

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

All endpoints return the same JSON or XML structure for retrieved data.
---

# Triggering alarms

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

---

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

---

### With a source entity

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,1f4b4d4c-6f29-4d54-a61e-489c28b77685)
```
---

### With context string

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Door forced open"))
```

---

### With extended content

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Server room breach"){Priority=100,AttachedEntities@0aaabbbb-cccc-dddd-eeee-ffffffffffff,ForwardedRecipients@11111111-2222-3333-4444-555555555555,Urls@https://tickets.example/INC-42})
```

---

### With attached entities only

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent(""){AttachedEntities@0aaabbbb-cccc-dddd-eeee-ffffffffffff@11111111-2222-3333-4444-555555555555})
```

---

### With acknowledgement settings


```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,1,true)
```

---

### With geographic coordinates

```http
GET /alarm?q=TriggerAlarm(4eaf92b8-2f3c-4d9b-a6d5-3a5b6eebf6a4,00000000-0000-0000-0000-000000000000,DynamicAlarmContent("Perimeter alarm"),GeoCoordinate(46.506335,6.496329))
```
---

# Performance Optimization Tips

## Use JSON format.

Use JSON content type for smaller response size and shorter response time.  
To do so, specify the "Accept" header in your request as "text/json."

Example:

``` http
Accept: text/json
 ```

## Specify only the necessary properties when retrieving an entity's details.

To improve the efficiency when retrieving the details of an entity, use the **`/entity?q=entity={entity}`** endpoint instead of the `/entity/:entityId` or `/entity/basic/:entityId` endpoints.

Specifying only the necessary members will minimize the response size.  
A shorter payload size will speed up data transfer, reduce processing time, and lower latency, leading to faster and more efficient interactions with the web SDK.

For instance, if you only need to retrieve the following properties of a cardholder.

- FirstName
- LastName
- EmailAddress,
- MobilePhoneNumber
    

Send the following request.

```
GET /entity?q=entity={cardholder},FirstName,LastName,EmailAddress,MobilePhoneNumber
 ```

The response will be similar to the following:

``` json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "FirstName": "Patricia",
      "LastName": "Lynch",
      "EmailAddress": "Lea66@hotmail.com",
      "MobilePhoneNumber": "995-870-2733"
    }
  }
}
```

## Read and update multiple entities using a single request.

You can concatenate multiple entities in one request to read or update them.

### Reading multiple entities

The request below shows how to read multiple cardholders.

``` http
GET /entity?q=entity={cardholder1},FirstName,LastName,EmailAddress,MobilePhoneNumber,entity={cardholder2},FirstName,LastName,EmailAddress,MobilePhoneNumber,entity={cardholder3},FirstName,LastName,EmailAddress,MobilePhoneNumber
 ```

The response will be similar to the following:

``` json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "FirstName": "Patricia",
        "LastName": "Lynch",
        "EmailAddress": "Lea66@hotmail.com",
        "MobilePhoneNumber": "995-870-2733"
      },
      {
        "FirstName": "Carson",
        "LastName": "Jones",
        "EmailAddress": "Dandre52@hotmail.com",
        "MobilePhoneNumber": "682-979-5915"
      },
      {
        "FirstName": "Philip",
        "LastName": "Weissnat",
        "EmailAddress": "Lottie.Yost38@yahoo.com",
        "MobilePhoneNumber": "795-950-0829"
      }
    ]
  }
}
 ```

Note that you can specify different entity types and properties for each query.  
For example, you could retrieve details about a cardholder and his credentials using a single request.

``` html
GET /entity?q=entity={cardholder},FirstName,LastName,EmailAddress,MobilePhoneNumber,entity={credential},Name,ActivationDate,ExpirationDate,State
 ```

The response will be similar to the following:

``` json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "FirstName": "Adrienne",
        "LastName": "Rowe",
        "EmailAddress": "adrienne.rowe@yahoo.com",
        "MobilePhoneNumber": "834-599-5070"
      },
      {
        "Name": "Adrienne Rowe",
        "ActivationDate": "2023-07-15T04:31:00.307Z",
        "ExpirationDate": "0001-01-01T00:00:00",
        "State": "Active"
      }
    ]
  }
}
 ```

### Updating multiple entities

The request below shows how to update multiple cardholders.

``` http
POST /entity?q=entity={cardholder1},FirstName=Janie,LastName=Ankunding,EmailAddress=Alisa58@hotmail.com,MobilePhoneNumber=330-336-6990,entity={cardholder2},FirstName=Waylon,LastName=Crona,EmailAddress=waylon.crona@hotmail.com,MobilePhoneNumber=452-578-6431,entity={cardholder3},FirstName=Ophelia,LastName=Hodkiewicz,EmailAddress=Otha_Conn91@hotmail.com,MobilePhoneNumber=754-644-9484
 ```

The only limitation is the query string length.  
In other words, the number of entities depends on the maximum length of the query string.

Reading and updating multiple entities with a single request reduces network overhead and minimizes latency by consolidating requests and decreasing round trips.  
It also improves server resource utilization, reduces data serialization, streamlines server-side processing, and increases throughput.

## Maximize the efficiency of entity query by setting "DownloadAllRelatedData" to true.

The following endpoint allows specifying the DownloadAllRelatedData parameter.

- /report/EntityConfiguration
- /report/CardholderConfiguration
- /report/CredentialConfiguration
    

When the DownloadAllRelatedData parameter is true, the query will load all entity details into the web SDK cache.

Therefore, subsequent calls to retrieve the entity detail will be faster.

For example, when retrieving the list of cardholders, send the following request.

``` http
GET /report/CardholderConfiguration?q=DownloadAllRelatedData=true
 ```

Please note that if you only need the basic information of an entity, it is not advisable to set the DownloadAllRelated parameter to true.

The basic details of an entity consist of the following properties.

- Application
- Behaviors
- CreatedOn
- CustomFields
- Description
- EntitySubType
- EntityType
- EventToActions
- Guid
- HiddenFromUI
- HierarchicalChildren
- HierarchicalParents
- IsInMaintenance
- IsMaintenanceSupported
- IsOnline
- LinkedMaps
- LogicalId
- MaintenanceEndTime
- MaintenanceReason
- Name
- OwnerRole
- OwnerRoleType
- RunningState
- SupportedCustomEvents
- SupportedEvents
- Synchronised
    

## Consider using paging when retrieving large amounts of entities.

The web SDK supports paging by specifying the "Page" and "PageSize" parameters.

``` http
GET /report/CardholderConfiguration?q=Page={page},PageSize={pageSize}
 ```

These parameters help control the number of entities retrieved in each request.

For example, this request will return the first 1000 cardholders.

``` http
GET /report/CardholderConfiguration?q=Page=1,PageSize=1000
 ```
If there are additional pages of results:
- The `Status` field in the response will be `"TooManyResults"`.
- The `Result` array will contain **`PageSize + 1`** entities. The extra entity signals that more pages are available.

If no additional pages exist:
- The `Status` field will be `"Ok"`.
- The `Result` array will contain fewer than **`PageSize + 1`** entities.

The following endpoints support paging.

- /report/EntityConfiguration
- /report/CardholderConfiguration
- /report/CredentialConfiguration
    
By using paging, you can retrieve large amounts of entities in a more manageable and efficient manner.

## Keep the session alive.

The web SDK server will initiate a session for each user and application ID combination upon receiving its first request.

Creating the session involves:

- Connecting to the Directory server.
- Authenticating the user.
- Validating the user privilege and application ID.
    

This session reduces subsequent request response times by eliminating the need to establish a new connection to the Directory server and re-validate the user and application ID.  
It also maintains an internal entity cache that stores queried entities for faster retrieval.

Each session will remain active as long as it receives a request every five minutes or less.  
Therefore, it is recommended to keep sessions active by sending a request to the base URL.

``` http
GET //{server}:{port}/{baseUrl}
```

Also, note that using a single user per application is advisable to prevent multiple entity caches from loading the same entities.

# How to Resolve Common Web SDK Errors

---

## How to Fix Connection Refused Errors

If you cannot connect to the Web SDK server, verify these points in order:

1. **Verify the Web-based SDK role is running**

   * Open Config Tool → System → Roles
   * Confirm the Web-based SDK role is active and the server is reachable

2. **Confirm the server address and port**

   * The default port is **4590**
   * Check both the server address and port configuration

3. **Check firewall and network settings**

   * Ensure ports **4590** and **4591** are open
   * Confirm no firewall or network rule is blocking access

4. **Test DNS resolution**

   * If using a domain name, confirm it resolves correctly
   * If needed, connect directly using the server’s IP address

---

## How to Fix HTTP 401 Unauthorized Errors

A 401 error means the server rejected your credentials. This usually happens when they are missing, invalid, or not formatted correctly.

**Problem**: Invalid or missing credentials

* Username or password is wrong
* Authorization header format is incorrect
* Base64 encoding not applied properly
* User must be a local Security Center account, not Active Directory

**Solution**:

1. Verify the username and password are correct
2. Ensure the account is a **Security Center local user** (not Active Directory)
3. Check the Authorization header format:

   ```
   Authorization: Basic [Base64(username;applicationID:password)]
   ```

**Authentication format details:**

The Web SDK uses HTTP Basic Authentication with the Application ID included.

**Requirements**:

* Security Center local user account
* “Log on using the SDK” privilege
* Valid SDK certificate with matching Application ID
* Certificate type must match the system environment

**Example**:

* Username: `apiuser`
* Application ID: `12345678-1234-1234-1234-123456789abc`
* Password: `mypassword`
* Combined: `apiuser;12345678-1234-1234-1234-123456789abc:mypassword`
* Base64 encode the combined string and use it in the Authorization header

---

## How to Fix HTTP 403 Forbidden Errors

A 403 error means authentication succeeded but access was denied. The two most common causes are missing privileges or a certificate mismatch.

### Check user privileges

**Problem**: The account does not have the **Log on using the SDK** privilege.

**Solution**:

1. Open Config Tool and edit the user account
2. Grant **Log on using the SDK** privilege
3. Save the changes
4. Restart the Web-based SDK role

**How to restart the Web-based SDK role:**

* In Config Tool → System → Roles
* Right-click the Web-based SDK role
* Select **Maintenance → Deactivate**
* Wait a few seconds
* Right-click again and select **Maintenance → Activate**

Privilege changes will not take effect until the role has been restarted.

---

### Confirm the certificate type matches the system

**Problem**: The SDK certificate does not match the system environment.

* Development certificates work only with development systems
* Production certificates are required for demo and production systems

**Solution**: Verify that your certificate type matches your environment.

| System Type | Required Certificate         | Common Mistake                |
| ----------- | ---------------------------- | ----------------------------- |
| Development | Development certificate only | Using production certificate  |
| Demo        | Production certificate only  | Using development certificate |
| Production  | Production certificate only  | Using development certificate |

**Development Application ID**:

```
KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv
```

This Application ID works only with development systems. If used on demo or production, you will always get a 403 error.

To obtain a production certificate, request one through the Development Acceleration Program DAP.
[https://www.genetec.com/partners/sdk-dap](https://www.genetec.com/partners/sdk-dap)

---