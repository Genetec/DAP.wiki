# Optimizing Web SDK performance

This guide provides strategies for optimizing your Web SDK integration. Following these recommendations will improve response times, reduce server load, and create a more efficient application.

## Response format optimization

### Use JSON format

**Always use `text/json` for optimal performance.**

The Web SDK supports both JSON and XML, but JSON provides significantly better performance:

| Format | Accept Header | Performance Impact |
|--------|--------------|-------------------|
| **JSON** | `text/json` | ✅ **Fastest** - Recommended |
| JSON (legacy) | `application/json` | Slower - For SC 5.7 compatibility |
| XML | `text/xml` | Slower - Only when required |
| XML (legacy) | `application/xml` | Slower - For SC 5.7 compatibility |
| Default | `*/*` | Slowest - Uses XML |

**Example:**

```http
GET /entity?q=entity={guid},Name,Description
Accept: text/json
```

**Performance gain:** JSON responses are typically 30-40% smaller and parse faster than XML.

## Field projection

### Request only what you need

**Problem:** Retrieving all entity properties wastes bandwidth and processing time.

**Solution:** Use field projection to specify exactly which properties you need.

### Comparison

**Inefficient (retrieves all properties):**
```http
GET /entity/{cardholder-guid}
```

**Efficient (retrieves only needed properties):**
```http
GET /entity?q=entity={cardholder-guid},FirstName,LastName,EmailAddress,MobilePhoneNumber
```

**Response:**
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

**Performance gain:** Reduces response size by 70-90% in typical scenarios.

### When to use full entity retrieval

Use `/entity/{guid}` only when:
- You need all properties
- Exploring entity structure during development
- Creating complete backups

## Batch operations

### Read multiple entities in one request

**Problem:** Making separate requests for each entity causes network overhead.

**Solution:** Batch multiple entity queries into a single request.

### Reading multiple entities

**Inefficient (3 separate requests):**
```http
GET /entity?q=entity={cardholder1},FirstName,LastName
GET /entity?q=entity={cardholder2},FirstName,LastName
GET /entity?q=entity={cardholder3},FirstName,LastName
```

**Efficient (1 batched request):**
```http
GET /entity?q=entity={cardholder1},FirstName,LastName,entity={cardholder2},FirstName,LastName,entity={cardholder3},FirstName,LastName
```

**Response:**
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

**Performance gain:** Reduces network round-trips by 66% (1 request vs 3).

### Batch different entity types

You can query different entity types in the same request:

```http
GET /entity?q=entity={cardholder},FirstName,LastName,EmailAddress,entity={credential},Name,ActivationDate,State
```

**Response:**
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

**Efficient batch update:**
```http
POST /entity?q=entity={cardholder1},EmailAddress=new1@example.com,entity={cardholder2},EmailAddress=new2@example.com,entity={cardholder3},EmailAddress=new3@example.com
```

**Benefits:**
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

Both produce the same result. The first form is shorter because it chains method calls on the same entity without repeating `entity=`. Calls are processed in order, which matters when operations depend on each other.

**Limitation:** Query string length limits.

## Session management

Understanding and optimizing session management is critical for Web SDK performance. For detailed session architecture and authentication, see the [Getting Started Guide](web-sdk-getting-started#session-management).

### How sessions work

When you make your first authenticated request, the Web SDK creates a session that:
- Establishes a connection to Security Center
- Caches queried entities in memory
- Stores session-specific settings (like `/creationpartition`)
- Tracks event subscriptions

### Session lifecycle

| Event | Behavior | Impact |
|-------|----------|--------|
| First request | Session created | Initial overhead (~200-500ms) |
| Subsequent requests | Session reused | Fast (~10-50ms) |
| 5 minutes of inactivity | Session expires | Next request recreates session |
| Any API call | Resets 5-minute timer | Keeps session alive |
| Event subscription active | Auto keep-alive every 1 minute | Session never expires |

### Session timeout impact

**Scenario:** Session expires between requests

**Cost of session recreation:**
- Reconnect to Security Center (~100-200ms)
- Re-authenticate user (~50-100ms)
- Rebuild entity cache (~50-200ms)
- **Total overhead:** ~200-500ms per recreated session

**Solution:** Keep sessions alive.

### Keep-alive strategies

#### Strategy 1: Periodic ping (simple applications)

Send a lightweight request every 4 minutes to keep the session alive:

```http
GET /
Accept: text/json
```

**Pros:**
- Simple to implement
- Works for any application
- Low overhead

**Cons:**
- Background thread/timer required
- Small network overhead every 4 minutes

#### Strategy 2: Event subscription (real-time applications)

Subscribe to events to enable automatic keep-alive (every 1 minute):

```http
GET /events/subscribe?q=event({entity-type},{event-type})
```

**Benefits:**
- Automatic keep-alive built-in
- No manual timer needed
- Session never expires while subscribed
- Also provides real-time event stream

**Best for:** Applications that need real-time updates or run continuously.

#### Strategy 3: On-demand (short-lived applications)

For scripts or short-lived applications, accept session recreation overhead:

**Best for:**
- Cron jobs
- One-time scripts
- Applications that run < 5 minutes

**Cost:** ~200-500ms initial connection time per execution.

### Session isolation

**Recommendation:** Use one Security Center user account per application.

**Why:**
- Sessions are shared by username + application ID
- Separate users = separate sessions = separate caches
- Prevents cache duplication
- Easier to manage

**Example architecture:**
```
Application A → user_app_a@example.com → Session A → Cache A
Application B → user_app_b@example.com → Session B → Cache B
Application C → user_app_c@example.com → Session C → Cache C
```

### Session-specific settings

**Critical:** Some settings are session-scoped and lost when sessions expire:

- `/creationpartition/{partitionIds}` - Default partition for entity creation
- Entity cache contents
- Event subscriptions

**Best practice:**
- Call `/creationpartition` before creating entities (don't assume it persists)
- Re-subscribe to events if session was recreated
- Implement session detection in your application

## Cache strategies

The Web SDK maintains an in-memory entity cache per session. Understanding and leveraging this cache is crucial for performance.

### How the cache works

**First request for an entity:**
1. Web SDK receives request
2. Queries Security Center Directory
3. Loads entity data
4. Stores in cache
5. Returns to client
**Time:** ~50-200ms

**Subsequent requests for same entity (cache hit):**
1. Web SDK receives request
2. Returns from cache
3. No Directory query needed
**Time:** ~5-20ms

**Performance gain:** 10-40x faster for cached entities.

### Cache warming with DownloadAllRelatedData

For operations that will access many entities, pre-load the cache:

```http
GET /report/CardholderConfiguration?q=DownloadAllRelatedData=true,Page=1,PageSize=1000
```

**What happens:**
- Retrieves cardholder GUIDs
- **Loads complete entity data for all cardholders into cache**
- Subsequent `/entity` requests for those cardholders are fast (cache hits)

**Example workflow:**

```http
# Step 1: Warm cache (loads 1000 cardholders)
GET /report/CardholderConfiguration?q=DownloadAllRelatedData=true,Page=1,PageSize=1000

# Step 2: Query specific cardholders (served from cache - FAST)
GET /entity?q=entity={cardholder1},FirstName,LastName,entity={cardholder2},FirstName,LastName
```

**Performance gain:** Steps 2+ are 10-40x faster.

### When to use DownloadAllRelatedData

**Use when:**
- Bulk operations on many entities
- Exporting data
- Generating reports
- Processing large batches

**Don't use when:**
- Querying single entities
- Only need GUID list (not full entity data)
- Memory constrained environments
- Session likely to expire before using cached data

### Cache scope

**What's cached per session:**
- Entity data loaded via `/entity` queries
- Entities loaded via `DownloadAllRelatedData=true`
- Related entities automatically loaded with main entity

**What's NOT cached:**
- Report results (`/report` endpoints)
- Event stream data

### Basic entity properties

If you only need basic entity information, **don't use** `DownloadAllRelatedData=true`:

**Basic properties available without full entity load:**
- Guid
- Name
- Description
- EntityType
- LogicalId
- CreatedOn
- IsOnline
- CustomFields (metadata only)

**Example (efficient for basic info):**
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

- `Page` - Page number (starts at 1)
- `PageSize` - Results per page

### Pagination detection

The Web SDK uses a **PageSize + 1** pattern to indicate more results:

**More pages available:**
```json
{
  "Rsp": {
    "Status": "TooManyResults",
    "Result": [
      /* PageSize + 1 entities */
    ]
  }
}
```

**Last page:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      /* PageSize or fewer entities */
    ]
  }
}
```

### Optimal page size

**Recommended page sizes:**
- Small entities (basic properties): 1000-5000
- Medium entities (typical cardholders): 500-1000
- Large entities (with many relationships): 100-500

**Factors affecting page size:**
- Network bandwidth
- Memory constraints
- Processing time requirements
- Cache warming needs

### Pagination with cache warming

Combine pagination with `DownloadAllRelatedData` for optimal bulk processing:

```http
GET /report/CardholderConfiguration?q=Page=1,PageSize=1000,DownloadAllRelatedData=true
```

**Result:**
- Returns 1000 cardholder GUIDs (or PageSize + 1 if more exist)
- Loads complete data for all 1000 cardholders into cache
- Subsequent entity queries are served from cache

**Endpoints supporting pagination:**
- `/report/EntityConfiguration`
- `/report/CardholderConfiguration`
- `/report/CredentialConfiguration`
- `/report/UserReport`
- `/report/UserGroupReport`
- `/report/AccessRuleConfiguration`

## Connection pooling

### HTTP connection management

**Problem:** Creating new HTTP connections for each request adds overhead.

**Solution:** Use HTTP connection pooling in your client. Most HTTP client libraries support connection pooling and keep-alive connections.

**Key configuration options:**
- Enable keep-alive connections
- Set appropriate pool size (10-20 connections typical)
- Configure retry logic for transient failures
- Set reasonable timeouts

**Performance gain:** Reduces request overhead by 20-50ms per request.

## Query optimization

### Use specific filters

**Inefficient (retrieves all, filters client-side):**
```http
GET /report/CardholderConfiguration?q=Page=1,PageSize=10000
# Client filters for "John" locally
```

**Efficient (filters server-side):**
```http
GET /report/CardholderConfiguration?q=FirstName=John,FirstNameSearchMode=Contains,Page=1,PageSize=100
```

**Performance gain:** Reduces data transfer by 99% (100 vs 10000 results).

### Combine filters

Filters use AND logic - combine them for precise queries:

```http
GET /report/CardholderConfiguration?q=FirstName=John,FirstNameSearchMode=Contains,AccessStatus@Active,Page=1,PageSize=100
```

**Result:** Only active cardholders with "John" in first name.

## See also

- **[Getting Started Guide](web-sdk-getting-started)** - Session lifecycle details
- **[Entity Operations Guide](web-sdk-entity-operations)** - Batch operation syntax
- **[Troubleshooting Guide](web-sdk-troubleshooting)** - Performance issue diagnosis
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Example requests
