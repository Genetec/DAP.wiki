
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

# API Endpoint Reference

The Web SDK provides a comprehensive set of endpoints for interacting with Security Center. Below is a reference of all available endpoints organized by category.

## Endpoint Reference

| Endpoint | Method | Description | Category |
|----------|---------|-------------|-----------|
| `/` | GET | Use for ping and keep alive | General |
| `/GetWebTokenDecoded` | GET | Get decoded authentication web token | Authentication |
| `/GetWebTokenEncoded` | GET | Get encoded authentication web token | Authentication |
| `/ignoreremoteexception/{state}` | POST | Toggle remote exception handling on/off | Configuration |
| `/action` | POST | Execute parameterized actions | Actions |
| `/alarm` | GET | Handle alarm operations | Alarms |
| `/activealarms` | GET | Get currently active alarms | Alarms |
| `/activemacros` | GET | Get currently active macros | Macros |
| `/activemacrosdetails` | GET | Get currently active macros including all information | Macros |
| `/entity/{entityId}` | DELETE | Delete an entity by ID | Entity Management |
| `/entity/?q={query}` | GET/POST | Entity management operations | Entity Management |
| `/entity/{entityId}` | GET | Get all entity information | Entity Management |
| `/entity/basic/{entityId}` | GET | Get basic entity information | Entity Management |
| `/entity/exists/{entityId}` | GET | Check if entity exists | Entity Management |
| `/events` | GET | Event streaming endpoint | Events |
| `/events/subscribe` | GET | Subscribe to event stream | Events |
| `/events/subscribed` | GET | Get current event subscriptions | Events |
| `/events/unsubscribe` | GET | Unsubscribe from event stream | Events |
| `/events/closeconnection/{connectionId}` | POST | Close event stream connection | Events |
| `/events/alarmMonitoring/{onOrOff}` | POST | Enable/disable alarm monitoring events | Events |
| `/events/RaiseCustomEvent/{customEventId}/{entityId}/{message}` | POST | Raise custom event with message | Events |
| `/events/RaiseEvent/{eventType}/{entityId}` | POST | Raise system event | Events |
| `/incident` | GET/PUT | Incident management | Incidents |
| `/incident/{incidentId}` | GET | Get specific incident details | Incidents |
| `/tasks/public` | GET | Get list of all public saved tasks | Saved Tasks |
| `/tasks/private` | GET | Get list of all private saved tasks | Saved Tasks |
| `/tasks/execute/{guid}` | POST | Execute saved task by GUID | Saved Tasks |
| `/tasks/public/execute/{taskType}/{taskName}` | POST | Execute public saved task | Saved Tasks |
| `/tasks/private/execute/{taskType}/{taskName}` | POST | Execute private saved task | Saved Tasks |
| `/customField/{entityId}/{customFieldName}` | GET | Get custom field value for entity | Custom Fields |
| `/customField/{entityId}/{customFieldName}/{value}` | PUT | Set custom field value for entity | Custom Fields |
| `/customField/{entityType}/{customFieldName}/{dataType}/{defaultValue}` | POST | Create new custom field | Custom Fields |
| `/customField/{entityType}/{customFieldName}/Encrypt/{dataType}/{defaultValue}` | POST | Create new encrypted custom field | Custom Fields |
| `/customField/{entityType}/{customFieldName}` | DELETE | Delete custom field | Custom Fields |
| `/customEntityType/all` | GET | Get all custom entity types | Custom Entities |
| `/customEntityType/{customEntityTypeDescriptorId}` | GET | Get specific custom entity type | Custom Entities |
| `/customEntityType/{customEntityTypeDescriptorId}` | DELETE | Delete custom entity type | Custom Entities |
| `/customCardFormats/all` | GET | Get all custom card formats | Custom Card Formats |
| `/customCardFormats/getByName/{name}` | GET | Get custom card format by name | Custom Card Formats |
| `/customCardFormats/getByFormatId/{formatId}` | GET | Get custom card format by format ID | Custom Card Formats |
| `/customCardFormats/getById/{id}` | GET | Get custom card format by ID | Custom Card Formats |
| `/customCardFormats/add` | POST | Create new custom card format | Custom Card Formats |
| `/customCardFormats/updateByName/{name}` | PUT | Update custom card format by name | Custom Card Formats |
| `/customCardFormats/updateByFormatId/{formatId}` | PUT | Update custom card format by format ID | Custom Card Formats |
| `/customCardFormats/updateById/{id}` | PUT | Update custom card format by ID | Custom Card Formats |
| `/customCardFormats/deleteByName/{name}` | DELETE | Delete custom card format by name | Custom Card Formats |
| `/customCardFormats/deleteByFormatId/{formatId}` | DELETE | Delete custom card format by format ID | Custom Card Formats |
| `/customCardFormats/deleteById/{id}` | DELETE | Delete custom card format by ID | Custom Card Formats |
| `/customCardFormats/exportByName/{name}` | POST | Export custom card format XML by name | Custom Card Formats |
| `/customCardFormats/exportByFormatId/{formatId}` | POST | Export custom card format XML by format ID | Custom Card Formats |
| `/customCardFormats/exportById/{id}` | POST | Export custom card format XML by ID | Custom Card Formats |
| `/creationpartition/{partitionIds}` | POST | Set default creation partitions | Partitions |
| `/licenseItemUsage` | GET | Get all license usage information | System |
| `/licenseItemUsage/{name}` | GET | Get specific license item usage | System |
| `/report/{reportType}` | GET | Generate various reports (50+ report types) | Reports |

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

# Monitoring Events and Alarms

The Web SDK provides comprehensive real-time event monitoring capabilities, allowing applications to subscribe to and receive notifications about events and alarms as they occur in Security Center.

## Event Subscriptions

### Subscribe to Events

To monitor events in real-time, you must first subscribe to the events you want to receive. You can subscribe to events from specific entities or from all entities of a given type.

**Subscribe to events from a specific entity:**

```http
GET /events/subscribe?q=event({source},{eventType})
```

- `{source}`: Entity GUID or Logical ID of the specific entity
- `{eventType}`: The type of event to monitor

**Subscribe to events from all entities of a type:**

```http
GET /events/subscribe?q=event({entityType},{eventType})
```

- `{entityType}`: The entity type (e.g., Camera, Door, Cardholder)
- `{eventType}`: The type of event to monitor

**Subscribe to multiple events in a single request:**

```http
GET /events/subscribe?q=event({source1},{eventType1}),event({source2},{eventType2}),event({source3},{eventType3})
```

### Example Subscriptions

**Monitor camera motion events for all cameras:**
```http
GET /events/subscribe?q=event(Camera,CameraMotion)
```

**Monitor access events for a specific door:**
```http
GET /events/subscribe?q=event(LogicalID(Door,1),AccessGranted)
```

**Monitor multiple event types:**
```http
GET /events/subscribe?q=event(Camera,CameraMotion),event(Door,AccessGranted),event(User,UserLoggedOn)
```

### Unsubscribe from Events

To stop receiving specific events:

```http
GET /events/unsubscribe?q=event({source},{eventType})
```

### View Current Subscriptions

To retrieve the list of all active event subscriptions:

```http
GET /events/subscribed
```

**Example response:**
```json
{
    "Rsp": {
        "Status": "Ok",
        "Result": [
            {
                "EventType": "CameraMotion",
                "Entities": [
                    "00000001-0000-babe-0000-7a825fe95e6d",
                    "00000001-0000-babe-0000-07f70b10c103"
                ]
            },
            {
                "EventType": "AccessGranted",
                "Entities": [
                    "bb29039d-aa1a-4c35-aa1e-4f89c6006b6d"
                ]
            }
        ]
    }
}
```

## Real-Time Event Streaming

### Opening the Event Stream

To receive real-time events, open an HTTP event stream:

```http
GET /events/
```

The server will redirect this request to the streaming port (default: 4591) and establish a persistent connection for event delivery.

### Connection Management

**Close a specific connection:**

```http
POST /events/closeconnection/{connectionId}
```

- `{connectionId}`: The ID of the connection to close

**Always close connections when they are no longer needed to free up server resources.**

### How HTTP Event Streaming Works

1. **Client Connection**: The client initiates an HTTP GET request to `/events/`, the default port is port 4590
2. **Server Redirect**: The server redirects to the streaming port with a session ID, the default port is 4591
3. **Stream Establishment**: The server responds with `Content-Type: multipart/mixed; boundary=--GENETECBOUNDARY`
4. **Event Delivery**: Events are sent as separate parts of the multipart response
5. **Real-Time Processing**: Each event is delivered immediately as it occurs
6. **Connection Cleanup**: Use `/events/closeconnection/{connectionId}` to properly close connections

### Event Stream Format

Events are delivered in the following multipart format:

```http
--GENETECBOUNDARY
Content-type: */*
{"event": {
  "EventType": "AccessGranted",
  "SourceGuid": "e8fb5f4cfc21496d9c23ba355542685a",
  "Timestamp": "2023-05-02T08:38:16.1747110Z",
  "CardholderGuid": "872625a5a21e4897ba1006519021d960",
  "AccessPointGuid": "f578a324a7b748e48b6a21932207cf85",
  "CredentialGuid": "97e182ca481443dea87fdd9283f24ff5"
}}
--GENETECBOUNDARY
```

## Alarm Monitoring

### Enable Alarm Monitoring

When alarm monitoring is enabled, triggered alarms are included in the event stream alongside regular events.

**Enable alarm monitoring:**
```http
POST /events/alarmMonitoring/on
```

**Disable alarm monitoring:**
```http
POST /events/alarmMonitoring/off
```

### Alarm Stream Format

When alarm monitoring is enabled, alarm notifications are delivered in this format:

```http
--GENETECBOUNDARY
Content-type: */*
{"alarmtriggered": {
  "AlarmGuid": "016d83f88b38490289d2d36411fa968a",
  "CreationTimestamp": "2023-05-02T08:38:16.1747110Z",
  "InstanceId": "27",
  "SourceGuid": "f578a324a7b748e48b6a21932207cf85",
  "SourceName": "Front Door",
  "TriggerEvent": "AccessGranted",
  "TriggerTimestamp": "2023-05-02T08:38:16.1827165Z"
}}
--GENETECBOUNDARY
```

**Important:** Monitoring specific individual alarms is not supported. When alarm monitoring is enabled, all triggered alarms are sent to the stream.


## Raising System Events Programmatically

### Raise a System Event

You can programmatically raise system events:

```http
POST /events/RaiseEvent/{eventType}/{entityId}
```

- `{eventType}`: The type of event to raise
- `{entityId}`: GUID or Logical ID of the source entity

**Example:**
```http
POST /events/RaiseEvent/CameraMotion/LogicalID(Camera,5)
```

**Note:** Specifying a custom event timestamp is not currently supported.

## Event Reference Table

The following table lists all available system events with their IDs and descriptions:

| Event Name | ID | Description |
|------------|----|-----------| 
| ManualAction | 1 | Event is a manual action |
| AlarmTriggered | 2 | Event is an alarm triggered event |
| AlarmAcknowledged | 3 | Event is an Alarm acknowledgment |
| ApplicationConnected | 4 | Event is an application connected |
| ApplicationDisconnected | 5 | Event is an application disconnected |
| CameraLiveBookmarkAdded | 6 | Event is a live camera bookmark added |
| CameraPlaybackBookmarkAdded | 7 | Event is a playbook camera bookmark added |
| CameraMotionOn | 8 | Event signals a camera motion on |
| CameraMotionOff | 9 | Event signals a camera motion off |
| CardholderAccessGranted | 10 | Event is a cardholder access granted |
| CardholderAccessRefused | 11 | Event is a Cardholder Access Refused |
| CardholderInactive | 13 | Event is a Cardholder Inactive |
| CardholderAntipassback | 14 | Cardholder antipassback event |
| CustomEvent | 15 | Custom Event |
| UnitConnected | 16 | Unit Connected Event |
| UnitDisconnected | 17 | Unit Disconnected Event |
| UnitACFail | 18 | Unit AC Fail event |
| UnitBatFail | 19 | Unit Battery Fail event |
| UserLoggedOn | 20 | User Logged on Event |
| UserLoggedOff | 21 | User logged off event |
| DoorRexOn | 22 | Door Request to Exit On Event |
| DoorRexOff | 23 | Door Request to Exit Off Event |
| DoorOpenedForTooLong | 24 | Door Opened for too Long event |
| DoorPullStationActivated | 25 | Door Pull Station Activated Event |
| DoorPullStationNormal | 26 | Door Pull Station set to Normal Event |
| DoorOpen | 27 | Door Open Event |
| DoorClose | 28 | Door Close Event |
| DoorLock | 30 | Door Locked Event |
| DoorUnlock | 31 | Door Unlock Event |
| DoorOpenWhileLockSecure | 32 | Door Open While Lock was secured event |
| AccessUnknownCredential | 33 | Access Unknown Credential event |
| AccessUnassignedCredential | 34 | Access Unassigned Credential Event |
| AccessGranted | 35 | Access Granted Event |
| AccessRefused | 36 | Access Refused Event |
| AccessExpiredCredential | 37 | Access for an Expired Credential Event |
| AccessStolenCredential | 38 | Access for a stolen Credential event |
| AccessLostCredential | 39 | Access for a lost credential event |
| AccessInactiveCredential | 40 | Access for an Inactive Credential event |
| AccessInactivePerson | 41 | Access for Inactive Person Event |
| DoorTamper | 42 | Door Tamper Event |
| InputTroubleShort | 43 | Input has occurred a short event |
| InputTroubleOpen | 44 | Input had trouble to open event |
| AreaFirstManIn | 45 | First man to enter in an area event |
| AreaLastManOut | 46 | Last man to leave an area event |
| AreaAntipassbackDetected | 47 | An area Antipassback detected event |
| AreaAntipassbackForgiven | 48 | An area antipassback is forgiven event |
| CredentialUnassigned | 49 | Credential Unassigned Event |
| CredentialExpired | 50 | Credential has expired event |
| CredentialStolen | 51 | Credential has been stolen event |
| CredentialLost | 52 | Credential has been lost event |
| CredentialInactive | 53 | Credential is inactive event |
| ZoneGlassBreak | 54 | Glass has been broken in a zone event |
| ZoneWindowOpened | 55 | Window opened in a zone event |
| ZoneWindowClosed | 56 | Window closed in a zone event |
| ZoneDeadBoltLocked | 57 | Dead bolt locked in a zone event |
| ZoneDeadBoltUnlocked | 58 | Dead bolt unlocked event |
| ZoneKnobInplace | 59 | Zone knob in place event |
| ZoneKnobRotated | 60 | Zone knob rotated event |
| ZoneLockSecured | 61 | Zone lock secured event |
| ZoneLockReleased | 62 | Lock released in a zone event |
| MacroStarted | 63 | Macro started event |
| MacroCompleted | 64 | Macro completed event |
| MacroAborted | 65 | Macro was aborted event |
| PeopleCountReset | 66 | People count in an area is reset event |
| AreaCardholderRemoved | 68 | Cardholder removed from area event |
| AreaMaxOccupancyReached | 69 | Maximum occupancy reached |
| AreaMaxOccupancyExceeded | 70 | Maximum occupancy exceeded |
| AreaBelowMaxOccupancy | 71 | Below maximum occupancy |
| AreaDuressPinEntered | 72 | Duress pin entered |
| CardholderDuressPinEntered | 73 | Cardholder duress pin entered event |
| AreaEvacuationStarted | 74 | Area evacuation started event |
| AreaEvacuationEnded | 75 | Area evacuation ended event |
| AreaMusteringStarted | 76 | Area mustering started event |
| AreaMusteringEnded | 77 | Area evacuation ended event |
| AreaCardholderAdded | 80 | Cardholder added to area event |
| AlarmAcknowledgedAlternate | 81 | Event is an Alarm acknowledgment (alternate) |
| AlarmConditionCleared | 82 | Event is an Alarm Condition Cleared |
| AlarmContextChanged | 83 | Event is an Alarm Context Changed |
| LprRead | 256 | License plate recognition read event |
| LprHit | 257 | License plate recognition hit event |
| ProcessMlpiResultsResultEvent | 258 | Process Mlpi Results Result Event |
| LprOffloadSucceeded | 259 | Patroller successfully offloaded data in LPR role's root folder |
| LprOffloadFailed | 260 | Patroller failed to offload data in LPR role's root folder |
| LprNoMatch | 261 | Patroller failed to offload data in LPR role's root folder |
| LprHotlistChanged | 262 | Hotlist has been modified |
| IntrusionAreaDuress | 512 | Intrusion Area Duress Event |
| IntrusionAreaEntryDelay | 513 | Intrusion Area Entry Delay Event |
| IntrusionAreaAlarmActivated | 514 | Intrusion Area Alarm Activated Event |
| IntrusionAreaArming | 515 | Intrusion Area is Arming Event |
| IntrusionAreaArmingPostponed | 516 | Intrusion Area Arming has been postponed event |
| IntrusionAreaMasterArmed | 517 | Intrusion Area Master Armed Event |
| IntrusionAreaPerimeterArmed | 518 | Intrusion Area Perimeter has been armed event |
| IntrusionAreaDisarmed | 519 | Intrusion area has been disarmed event |
| IntrusionAreaInputTrouble | 520 | Intrusion area has input trouble event |
| IntrusionAreaInputBypassActivated | 521 | Intrusion area input bypass activated event |
| IntrusionAreaInputBypassDeactivated | 522 | Intrusion area input bypass deactivated event |
| IntrusionAreaForcedArming | 523 | Intrusion area forced arming event |
| IntrusionAreaCanceledAlarm | 524 | Intrusion Area canceled alarm event |
| IntrusionAreaAlarmSilenced | 530 | Intrusion area silenced alarm request event |
| ZoneArmed | 768 | Zone has been armed event |
| ZoneDisarmed | 769 | Zone has been disarmed event |
| ZoneMaintenanceOn | 770 | Zone Maintenance On event |
| ZoneMaintenanceOff | 771 | Zone Maintenance Off event |
| ZoneWarningUnitOffline | 772 | The master unit controlling the zone is offline event |
| DoorMaintenanceOff | 848 | Door Maintenance Off event |
| DoorMaintenanceOn | 849 | Door Maintenance On Event |
| DoorScheduledLock | 850 | Door is scheduled to be locked event |
| DoorScheduledUnlock | 851 | Door is scheduled to be unlocked event |
| DoorWarningUnitOffline | 852 | Door warning unit is offline event |
| DoorManuallyUnlocked | 853 | A Door is Manually Unlocked |
| DoorDoubleBadgeOn | 854 | Double Swipe Unlock |
| DoorDoubleBadgeOff | 855 | Double Swipe Lock |
| CardholderDoubleBadgeOn | 856 | Cardholder Double Swipe Unlock |
| CardholderDoubleBadgeOff | 857 | Cardholder Double Swipe Lock |
| CredentialDoubleBadgeOn | 864 | Credential Double Swipe Unlock |
| CredentialDoubleBadgeOff | 865 | Credential Double Swipe Lock |
| SupervisorInAccessRuleActivated | 866 | Supervisor in access rule activated |
| SupervisorInUnlockingScheduleActivated | 867 | Supervisor in unlocking schedule activated |
| DoorOnline | 868 | Door's hardware is online |
| InterfaceOnline | 869 | Interface Online Event |
| InterfaceOffline | 870 | Interface Offline Event |
| DoorUnsecured | 871 | Door Unsecured Event |
| DoorSecured | 872 | Door Secured Event |
| EmergencyDoorRex | 873 | Emergency door request to exit event |
| EmergencyDoorUnlockPostponed | 874 | Emergency door unlock postponed event |
| EmergencyDoorUnlocked | 875 | Emergency door unlocked event |
| EmergencyDoorUnlockedOperatorUnlock | 876 | Emergency door unlocked: Remote operator event |
| EmergencyDoorUnlockedReleaseDelayTimeExpired | 877 | Emergency door unlocked: Release delay expired event |
| EmergencyDoorUnlockedExtensionGuardLockingExpired | 878 | Emergency door unlocked: Extension guard locking expired event |
| EmergencyDoorUnlockedMaximumLockingTimeExpired | 879 | Emergency door unlocked: Maximum locking time expired event |
| EmergencyDoorUnlockedHostConnectionTimeout | 880 | Emergency door unlocked: Host connection timeout event |
| EmergencyDoorReset | 881 | Emergency door reset event |
| EmergencyDoorResetRemoteOperator | 882 | Emergency door reset: Remote operator event |
| EmergencyDoorResetPhysicalButton | 883 | Emergency door reset: Hardware input event |
| EmergencyDoorResetAuto | 884 | Emergency door reset: Automatic event |
| AccessControlUnitWarningActivated | 885 | Unit Warning activated |
| AccessControlUnitWarningDeactivated | 886 | Unit Warning deactivated |
| EmergencyDoorTestStarted | 887 | Door test started |
| EmergencyDoorTestSucceeded | 888 | Door test succeeded |
| EmergencyDoorTestFailed | 889 | Door test failed |
| EmergencyDoorTestFailedAborted | 891 | Door test failed |
| EmergencyDoorTestFailedReaderShunted | 892 | Emergency door test failed |
| EmergencyDoorTestFailedDoorNotSecured | 893 | Emergency door test failed |
| EmergencyDoorTestFailedError | 894 | Emergency door test failed |
| EmergencyDoorTestFailedUnlockFailed | 895 | Emergency door test failed |
| EmergencyDoorTestFailedRelockFailed | 896 | Emergency door test failed |
| VideoAnalyticsAudioAlarm | 1024 | Video Analytics Audio Alarm event |
| VideoAnalyticsLicensePlateInSight | 1025 | Video Analytics license plate in sight event |
| VideoAnalyticsLicensePlateOutofSight | 1026 | Video analytics license plate no longer in sight event |
| VideoAnalyticsLicensePlateReading | 1027 | Video analytics licence plate is being read event |
| VideoAnalyticsObjectConditionChange | 1028 | Video analytics object's condition has changed event |
| VideoAnalyticsObjectCrossedLine | 1029 | Video Analytics object has crossed a set line event |
| VideoAnalyticsObjectEntered | 1030 | Video analytics object has entered an area of interest event |
| VideoAnalyticsObjectExited | 1031 | Video analytics object has exited an area of interest event |
| VideoAnalyticsObjectFall | 1032 | Video analytics object has fallen event |
| VideoAnalyticsObjectFollowingRoute | 1033 | Video analytics object following a route event |
| VideoAnalyticsObjectInField | 1034 | Video Analytics object is in field of view event |
| VideoAnalyticsObjectLeft | 1035 | Video analytics object has left the area of interest event |
| VideoAnalyticsObjectLoitering | 1036 | Video analytics object has remained in the area of interest for too long event |
| VideoAnalyticsObjectMerged | 1037 | Video analytics object has merged with another object becoming on identifiable object event |
| VideoAnalyticsObjectRemoved | 1038 | Video analytics object has been removed from an area of interest event |
| VideoAnalyticsObjectRun | 1039 | Video analytics object is running event |
| VideoAnalyticsObjectSlide | 1040 | Video analytics object is sliding event |
| VideoAnalyticsObjectSplit | 1041 | Video analytics object have split into more than one identifiable object event |
| VideoAnalyticsObjectStopped | 1042 | Video analytics object stopped moving event |
| VideoAnalyticsTailgating | 1043 | Video analytics tailgating discovered event |
| VideoAnalyticsTampering | 1044 | Video analytics tampering has been detected event |
| VideoAnalyticsUndefined | 1045 | Video analytics undefined event |
| VideoAnalyticsFaceDetected | 1046 | Video analytics face detected event |
| VideoAnalyticsDirectionAlarm | 1047 | Video Analytics Direction Alarm event |
| VideoAnalyticsAdaptiveMotion | 1048 | Video Analytics Adaptive motion event |
| VideoAnalyticsObjectCountReached | 1049 | Video Analytics Object count reached event |
| VideoAnalyticsCrowdDetected | 1051 | Video Analytics Crowd detected event |
| VideoAnalyticsFaceRecognized | 1052 | Video analytics face recognized event |
| VideoAnalyticsObjectDetected | 1053 | Video analytics object detected event |
| VideoAnalyticsHeatMapChanged | 1054 | Video analytics heat map changed event |
| VideoAnalyticsObjectVelocityChanged | 1055 | Video analytics object velocity changed event |
| VideoAnalyticsObjectDirectionChanged | 1056 | Video analytics object direction changed event |
| VideoAnalyticsObjectCountChanged | 1057 | Video analytics object count changed event |
| VideoAnalyticsPeopleCounting | 1058 | Video analytics people counting event |
| VideoAnalyticsPeopleCountingAlarm | 1059 | Video analytics people counting alarm event |
| VideoAnalyticsTamperingOff | 1060 | Video analytics tampering is off |
| VideoAnalyticsTemperatureDetectionOn | 1061 | Video analytics temperature detection is on |
| VideoAnalyticsTemperatureDetectionOff | 1062 | Video analytics temperature detection is off |
| VideoAnalyticsTemperatureDetectionAlarm | 1063 | Video analytics temperature detection alarm |
| VideoAnalyticsCrowdSize | 1064 | Video analytics crowd size event |
| FloorAccess | 1104 | Floor access granted event |
| AccessPointAccessGrantConfirmationRequested | 1105 | Identity validation requested |
| IdentityValidationSucceeded | 1106 | Identity validation succeeded |
| IdentityValidationSucceededBiometric | 1107 | Identity validation succeeded: Biometric match |
| IdentityValidationSucceededManual | 1108 | Identity validation succeeded: Operator confirmation |
| IdentityValidationFailed | 1109 | Identity validation failed |
| IdentityValidationFailedBiometricMismatch | 1110 | Identity validation failed: Biometric mismatch |
| IdentityValidationFailedBiometricMissing | 1111 | Identity validation failed: Biometric profile missing |
| IdentityValidationFailedManual | 1112 | Identity validation failed: Operator confirmation |
| IdentityValidationFailedTimeout | 1113 | Identity validation failed: Timeout |
| AssetMoved | 1280 | Asset Moved Event |
| AssetLowBattery | 1281 | Asset Low battery |
| AssetOffline | 1282 | Asset Offline Event |
| AssetOnline | 1283 | Asset Online Event |
| ArchivingStartedAutomatically | 1360 | Video archiving started automatically (due to archiving schedule) |
| ArchivingStoppedAutomatically | 1361 | Video archiving stopped automatically (due to archiving schedule) |
| ArchivingStartedManually | 1362 | Video archiving was started manually (due to start recording action in Security Desk) |
| ArchivingStoppedManually | 1363 | Video archiving was stopped manually (due to stop recording action in Security Desk) |
| ArchivingStartedOnMotionEvent | 1364 | Video archiving was started due to a motion threshold being exceeded |
| ArchivingStoppedOnMotionEvent | 1365 | Video archiving was stopped after being started due to a motion threshold being exceeded |
| ArchivingStartedByExternalSource | 1366 | Video archiving was started by an external source |
| ArchivingStoppedByExternalSource | 1367 | Video archiving was stopped by an external source |
| ArchivingStartedByAlarm | 1368 | Video archiving was started due to an alarm being activated |
| ArchivingStoppedByAlarm | 1369 | Video archiving was stopped after being started due to an alarm being activated |
| ArchiveFileDeleted | 1370 | A video archive file was deleted by the Archiver |
| CameraSignalLost | 1371 | The video signal for a camera was lost |
| CameraSignalRecovered | 1372 | The video signal for a camera was recovered |
| ArchivingQueueFull | 1373 | The archiving queue of an Archiver is full indicating a problem with the Archiver |
| CameraNotArchiving | 1374 | The camera is not archiving |
| CameraTransmissionLost | 1375 | Transmission between the camera and the archiver was lost |
| CameraRtpPacketsLost | 1376 | The camera stream lost RTP packets indicating a possible problem with video transmission |
| CameraMultipleSourceDetected | 1377 | Multiple video sources were detected for the specified camera indicating a possible network conflict |
| CameraStartBlock | 1378 | Camera blocking has started |
| CameraStopBlock | 1379 | Camera blocking has ended |
| CameraTransmissionRecovered | 1380 | Transmission between the camera and the archiver has been recovered |
| CameraEdgeRecordingCommandTimeout | 1381 | The unit did not respond to an edge playback command |
| CameraEdgestorageFailure | 1382 | The unit's edge storage medium failed or is corrupt |
| CameraMotion | 1383 | Event that indicates the motion level |
| CameraEdgestorageEnabled | 1384 | The unit's edge storage state |
| UnitDiskActionError | 1393 | An error occurred while performing a disk action |
| UnitDiskFormatted | 1394 | Disk formatted |
| UnitDiskLocked | 1395 | Disk locked |
| UnitDiskMounted | 1396 | Disk mounted |
| UnitDiskUnlocked | 1397 | Disk unlocked |
| UnitDiskUnmounted | 1398 | Disk unmounted |
| CameraArchiveTransferSequenceImported | 1399 | An archive transfer operation imported video sequences on a camera |
| CameraStartLiveStreaming | 1400 | A device started live streaming |
| CameraStopLiveStreaming | 1401 | A device stopped live streaming |
| CameraFilesDeletedBeforeUploadBecauseDiskFull | 1402 | Some files are deleted before upload to the cloud because of disk full |
| CameraFilesDeletedBeforeUploadBecauseRetention | 1403 | Some files are deleted before upload to the cloud because of retention |
| PtzActivated | 1536 | The PTZ of a camera was activated |
| PtzStopped | 1537 | The PTZ of a camera stopped moving |
| PtzZoomByUserStarted | 1538 | The zoom of a PTZ was activated by a user |
| PtzZoomByUserStopped | 1539 | The zoom of a PTZ activated by a user stopped |
| PtzLocked | 1540 | Ptz locked |
| HealthMonitoringEvent | 1792 | Health monitoring event |
| HealthMonitoringEventActiveAlarms | 1793 | Health monitoring event ActiveAlarms |
| HealthMonitoringEventActiveAlarmsRecovered | 1794 | Health monitoring event ActiveAlarmsRecovered |
| HealthMonitoringEventAgentStarted | 1795 | Health monitoring event AgentStarted |
| HealthMonitoringEventAgentStopped | 1796 | Health monitoring event AgentStopped |
| HealthMonitoringEventAgentStoppedUnexpectedly | 1797 | Health monitoring event AgentStoppedUnexpectedly |
| HealthMonitoringEventAllArchivingRestarted | 1798 | Health monitoring event AllArchivingRestarted |
| HealthMonitoringEventAllArchivingStopped | 1799 | Health monitoring event AllArchivingStopped |
| HealthMonitoringEventApplicationConnected | 1800 | Health monitoring event ApplicationConnected |
| HealthMonitoringEventVideoSignalLoss | 1801 | Health monitoring event VideoSignalLoss |
| HealthMonitoringEventApplicationDisconnectedByUser | 1802 | Health monitoring event ApplicationDisconnectedByUser |
| HealthMonitoringEventApplicationDisconnectedUnexpectedly | 1803 | Health monitoring event ApplicationDisconnectedUnexpectedly |

## Discovering Entity Events

### Get Supported Events for an Entity

To determine which system events an entity can generate:

```http
GET /entity?q=entity={entityId},SupportedEvents
```

**Example response:**
```json
{
    "Rsp": {
        "Status": "Ok",
        "Result": {
            "SupportedEvents": [
                "CardholderAccessGranted",
                "CardholderAccessRefused",
                "CardholderInactive",
                "CardholderCredentialExpired",
                "CardholderDuressPinEntered",
                "CardholderDoubleBadgeOn",
                "CardholderDoubleBadgeOff"
            ]
        }
    }
}
```

## Custom Events

Custom events are user-defined events that can be created, managed, and raised through the Web SDK. Unlike system events, custom events can be renamed and deleted.

### Create a Custom Event

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add({eventId},{name},{entityType})
```

- `{eventId}`: Unique numeric ID for the custom event
- `{name}`: Name of the custom event (**URL encode if it contains spaces or special characters**)
- `{entityType}`: Entity type that can raise this custom event (e.g., Camera, Door, Cardholder)

**Important:** Both `eventId` and `name` must be unique across all custom events.

**Example (simple name):**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add(12345,TemperatureAlert,Camera)
```

**Example (name with spaces - URL encoded):**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add(12346,Temperature%20Alert%20High,Camera)
```
*Note: "Temperature Alert High" is URL encoded as "Temperature%20Alert%20High"*

### Delete a Custom Event

```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents-{eventId}
```

**Example:**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents-12345
```

### Retrieve All Custom Events

```http
GET /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents
```

**Example response:**
```json
{
    "Rsp": {
        "Status": "Ok",
        "Result": {
            "CustomEvents": [
                {
                    "Id": 12345,
                    "LocalCustomEvent": true,
                    "Name": "Temperature Alert",
                    "SourceEntityType": "Camera",
                    "Owner": "4e8bb3f7-0d41-4f4c-a430-0b6ee7478cbe"
                }
            ]
        }
    }
}
```

### Get Custom Events Supported by an Entity

```http
GET /entity?q=entity={entityId},SupportedCustomEvents
```

**Example response:**
```json
{
    "Rsp": {
        "Status": "Ok",
        "Result": {
            "SupportedCustomEvents": [
                {
                    "Id": 12345,
                    "LocalCustomEvent": true,
                    "Name": "Temperature Alert",
                    "SourceEntityType": "Camera",
                    "Owner": "00000000-0000-0000-0000-000000000000"
                }
            ]
        }
    }
}
```

### Raise a Custom Event

**Without message:**
```http
POST /events/RaiseCustomEvent/{customEventId}/{entityId}
```

**With custom message:**
```http
POST /events/RaiseCustomEvent/{customEventId}/{entityId}/{message}
```

- `{message}`: Custom message (**URL encode if it contains spaces or special characters**)

**Example (simple message):**
```http
POST /events/RaiseCustomEvent/12345/LogicalID(Camera,1)/HighTemperature
```

**Example (message with spaces and special characters - URL encoded):**
```http
POST /events/RaiseCustomEvent/12345/LogicalID(Camera,1)/High%20temperature%20detected%3A%2085%C2%B0C
```
*Note: "High temperature detected: 85°C" is URL encoded as "High%20temperature%20detected%3A%2085%C2%B0C"*

## Best Practices

 **Connection Management**: Always use `/events/closeconnection/{connectionId}` to properly close streaming connections
 **Event Filtering**: Subscribe only to the events you need to reduce network traffic and processing overhead

## Limitations

- **Custom Event Subscriptions**: Subscribing to specific custom events only is not supported
- **Event Timestamps**: Custom timestamps cannot be specified when raising events
- **Alarm Filtering**: Individual alarm monitoring is not supported; all alarms are sent when monitoring is enabled
- **Custom Event Uniqueness**: Both custom event IDs and names must be unique across the system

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
* Application ID: `KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv`
* Password: `mypassword`
* Combined: `apiuser;KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv:mypassword`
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