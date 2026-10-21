# Optimizing Web SDK performance

Use these recommendations to improve Web SDK response times, reduce server load, and make your application more efficient.

## Response format optimization

Choose the response format first. It affects payload size and parse cost for every request.

### Use JSON format

Always use `text/json` for optimal performance.

The Web SDK supports both JSON and XML, but JSON provides significantly better performance:

| Format | Accept header | Performance impact |
|--------|--------------|-------------------|
| `JSON` | `text/json` | Fastest. Recommended. |
| `JSON` (legacy) | `application/jsonrequest` | Slower. For Security Center 5.7 compatibility. |
| `XML` | `text/xml` | Slower. Use only when required. |
| `XML` (legacy) | `application/xml` | Slower. For Security Center 5.7 compatibility. |
| Default | `*/*` | Slowest. Falls back to XML. |

Example:

```http
GET /entity?q=entity={guid},Name,Description
Accept: text/json
```

Performance gain: JSON responses are typically 30-40% smaller and parse faster than XML.

## Field projection

Field projection reduces payload size when you only need a few properties.

### Request only what you need

When you need only some entity properties, use field projection to request those properties.

### Comparison

Inefficient (retrieves all properties):
```http
GET /entity/{cardholder-guid}
```

Efficient (retrieves only needed properties):
```http
GET /entity?q=entity={cardholder-guid},FirstName,LastName,EmailAddress,MobilePhoneNumber
```

Response:
```json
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

### When to use full entity retrieval

Use `/entity/{guid}` when you need a broad representation of one entity, such as when exploring its properties during development.

### Field projection in entity configuration searches

In Security Center 5.13.3 and later, use `ReturnFields` in `/report/EntityConfiguration` requests to retrieve the properties you need with the search results. This avoids separate `/entity` requests for those values.

```http
GET /report/EntityConfiguration?q=EntityTypes@Cardholder,PageSize=3,ReturnFields@Name@FirstName@LastName
```

The response includes `Guid` automatically, along with `Name`, `FirstName`, and `LastName`. For supported fields and restrictions, see [Property projection with ReturnFields](web-sdk-referencing-entities#property-projection-with-returnfields).

## Batch operations

Batching reduces round trips and request overhead when you work with many entities.

### Read multiple entities in one request

Making separate requests for each entity adds network overhead. Batch multiple entity queries into a single request.

### Reading multiple entities

Three separate requests:
```http
GET /entity?q=entity={cardholder1},FirstName,LastName
GET /entity?q=entity={cardholder2},FirstName,LastName
GET /entity?q=entity={cardholder3},FirstName,LastName
```

One batched request:
```http
GET /entity?q=entity={cardholder1},FirstName,LastName,entity={cardholder2},FirstName,LastName,entity={cardholder3},FirstName,LastName
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "FirstName": "Patricia",
        "LastName": "Lynch"
      },
      {
        "FirstName": "Carson",
        "LastName": "Jones"
      },
      {
        "FirstName": "Philip",
        "LastName": "Weissnat"
      }
    ]
  }
}
```

This reduces the number of HTTP requests from three to one.

### Batch different entity types

You can query different entity types in the same request:

```http
GET /entity?q=entity={cardholder},FirstName,LastName,EmailAddress,entity={credential},Name,ActivationDate,State
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "FirstName": "Adrienne",
        "LastName": "Rowe",
        "EmailAddress": "adrienne.rowe@yahoo.com"
      },
      {
        "Name": "Adrienne Rowe Credential",
        "ActivationDate": "2023-07-15T04:31:00.307Z",
        "State": "Active"
      }
    ]
  }
}
```

### Updating multiple entities

Efficient batch update:
```http
POST /entity?q=entity={cardholder1},EmailAddress=new1@example.com,entity={cardholder2},EmailAddress=new2@example.com,entity={cardholder3},EmailAddress=new3@example.com
```

Benefits:
- Reduces network overhead
- Minimizes latency
- Improves server resource utilization
- Reduces serialization overhead
- Increases throughput

### Calling the same method multiple times

You can call the same method multiple times on one entity in a single request. These two forms are equivalent:

```http
POST /entity?q=entity={partition-guid},AddMember({entity-guid-1}),AddMember({entity-guid-2}),AddMember({entity-guid-3})
```

```http
POST /entity?q=entity={partition-guid},AddMember({entity-guid-1}),entity={partition-guid},AddMember({entity-guid-2}),entity={partition-guid},AddMember({entity-guid-3})
```

Both produce the same result. The first form is shorter because it includes multiple method calls separated by commas without repeating `entity=`. Calls are processed in order, so later calls can depend on earlier ones.

Query strings are subject to length limits. Split very large batched requests into smaller chunks before the URL approaches client or server limits.

## Session management

Session management affects Web SDK performance. For detailed session architecture and authentication, see [Sessions explained](web-sdk-overview#sessions-explained).

### How sessions work

When you make your first authenticated request, the Web SDK creates a session that:
- Establishes a connection to Security Center.
- Caches queried entities in memory.
- Stores session-specific settings, such as `/creationpartition`.
- Tracks event subscriptions.

### Session lifecycle

| Event | Behavior |
|-------|----------|
| First authenticated request | Session is created |
| Any API call | Resets the inactivity timer |
| 5 minutes of inactivity | Session expires |
| Event subscription with an active streaming connection | Keeps the session active |

### Session behavior at runtime

Account for session expiration and reconnection in your application:

- If a session expires, the next authenticated request creates a new session.
- Session-scoped settings, such as `/creationpartition`, do not carry over to a new session.
- Event subscriptions must be recreated after session expiration or reconnect.
- For short-lived scripts, creating a new session per run is normal.

### Keeping the session alive

To prevent session expiration during idle periods, send the keep-alive request to the base URL at an interval shorter than the 5-minute timeout:

```http
GET /
```

`GET /` resets the inactivity timer. Any other authenticated request also resets the timer.

If your application uses event subscriptions, the open connection already keeps the session active. No additional keep-alive is needed while a subscription is open.

### Session isolation

Use one Security Center user account per application. Sessions are shared when the same credentials and application ID are used, which avoids duplicate caches.

Example architecture:
```text
Application A → user_app_a@example.com → Session A → Cache A
Application B → user_app_b@example.com → Session B → Cache B
Application C → user_app_c@example.com → Session C → Cache C
```

### Session-specific settings

> [!IMPORTANT]
> Some settings are session-scoped and are lost when sessions expire:
>
> - `/creationpartition/{partitionIds}` - Default partition for entity creation
> - Entity cache contents
> - Event subscriptions

To handle session-scoped state correctly:

- Call `/creationpartition` before creating entities. Do not assume it persists.
- Re-subscribe to events if the session was recreated.
- Implement session detection in your application.

## Cache strategies

The Web SDK maintains an in-memory entity cache per session. Use this cache to improve performance.

### How the cache works

First request for an entity:
1. Web SDK receives request
2. Queries Security Center Directory
3. Loads entity data
4. Stores in cache
5. Returns to client

Subsequent requests for same entity (cache hit):
1. Web SDK receives request
2. Returns from cache
3. No Directory query needed

### Using DownloadAllRelatedData

Use `DownloadAllRelatedData=true` when you want the report to load the full data for the entities it returns:

```http
GET /report/CardholderConfiguration?q=DownloadAllRelatedData=true,Page=1,PageSize=1000
```

This applies to the entities returned by the report. Related entities linked to those results can also be loaded, depending on the entity type, but the level of detail can differ. If you need data from a related entity, query that entity directly.

If you need the returned GUIDs to match the filter exactly, also use `StrictResults=true`.

Example workflow:

```http
# Step 1: Run the report and load the full data for the returned cardholders
GET /report/CardholderConfiguration?q=DownloadAllRelatedData=true,Page=1,PageSize=1000

# Step 2: Query specific cardholders
GET /entity?q=entity={cardholder1},FirstName,LastName,entity={cardholder2},FirstName,LastName
```

### Cache scope

What's cached per session:
- Entity data loaded via `/entity` queries
- Entities loaded via `DownloadAllRelatedData=true`
- Related entities automatically loaded with main entity

What's NOT cached:
- Report results (`/report` endpoints)
- Event stream data

### Basic entity properties

If you only need basic entity information, **don't use** `DownloadAllRelatedData=true`:

Basic properties available without loading the full entity data:

- `Guid`
- `Name`
- `Description`
- `EntityType`
- `LogicalId`
- `CreatedOn`
- `IsOnline`
- `CustomFields`: Metadata only

Example (efficient for basic info):
```http
GET /report/CardholderConfiguration?q=Page=1,PageSize=100
# Returns GUIDs only, no full entity data loaded
```

## Pagination best practices

Use pagination for queries that return large result sets.

### Pagination parameters

```http
GET /report/{reportType}?q=Page={page},PageSize={pageSize}
```

- `Page`: Page number, starting at 1
- `PageSize`: Results per page

### Pagination detection

The Web SDK uses a `PageSize + 1` pattern to indicate more results:

More pages available:
```text
{
  "Rsp": {
    "Status": "TooManyResults",
    "Result": [
      /* PageSize + 1 entities */
    ]
  }
}
```

Last page:
```text
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      /* PageSize or fewer entities */
    ]
  }
}
```

### Choosing a page size

There is no single recommended page size that fits every deployment.

Start with a conservative value, then increase it based on observed behavior in your environment.

Factors affecting page size:
- Network bandwidth
- Memory constraints
- Processing time requirements
- Entity payload complexity

### Pagination with cache warming

Combine pagination with `DownloadAllRelatedData` for optimal bulk processing:

```http
GET /report/CardholderConfiguration?q=Page=1,PageSize=1000,DownloadAllRelatedData=true
```

This returns 1000 cardholder GUIDs (or `PageSize + 1` if more exist), loads complete data for all 1000 cardholders into the cache, and serves subsequent entity queries from that cache.

Endpoints supporting pagination:
- `/report/EntityConfiguration`
- `/report/CardholderConfiguration`
- `/report/CredentialConfiguration`
- `/report/UserReport`
- `/report/UserGroupReport`
- `/report/AccessRuleConfiguration`

## Query optimization

Apply report filters in the request so the server returns only the data your application actually needs.

### Use specific filters

If a report exposes filters for the data you need, include them in the request instead of retrieving a broader result set and filtering it in your application.

You can combine multiple filters in the same request. Filters use AND logic.

Example:
```http
GET /report/CardholderConfiguration?q=FirstName=John,FirstNameSearchMode=Contains,AccessStatus@Active,Page=1,PageSize=100
```

This returns only active cardholders with `John` in the first name.

## See also

- [The /entity endpoint](web-sdk-entity-operations): The `/entity` endpoint and shared `q=` query syntax.
- [Resolving common Web SDK errors](web-sdk-troubleshooting): Diagnosing common Web SDK issues.
- [Postman collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN): Ready-to-use example requests for Web SDK endpoints.
