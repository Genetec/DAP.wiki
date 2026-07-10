# About the ReportManager

The `ReportManager` is the primary API for querying data from Security Center. Access it through the Engine:

```csharp
ReportManager reportManager = engine.ReportManager;
```

> [!TIP]
> Three query execution patterns are available: `Query()`, `BeginQuery`/`EndQuery`, and `QueryAsync`. They differ in supported query types, blocking behavior, and cancellation support. See [Choosing a query execution pattern](#choosing-a-query-execution-pattern) before writing query code.

## Creating queries with CreateReportQuery

Use `ReportManager.CreateReportQuery(ReportType)` to instantiate query objects. The method returns a specific query class based on the `ReportType` enum value you provide.

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
```

The method signature:

```csharp
ReportQuery CreateReportQuery(ReportType type)
ReportQuery CreateReportQuery(ReportType type, TimeZoneInfo sourceTimeZone)
```

The `sourceTimeZone` overload applies only to time-range queries. Use `null` to interpret your `TimeRange` as UTC, or provide a `TimeZoneInfo` to interpret it as device-local time. See [Time zone handling](#time-zone-handling) for details and examples.

### ReportType to query class mapping

Each `ReportType` enum value creates a specific query class. Cast the returned `ReportQuery` to the appropriate type to access query-specific properties and filters.

| Category | ReportType | Query Class | Description |
|----------|------------|-------------|-------------|
| Entity | `AccessRuleConfiguration` | `AccessRuleConfigurationQuery` | Searches for access rules |
| Entity | `CardholderConfiguration` | `CardholderConfigurationQuery` | Searches for cardholders |
| Entity | `CredentialConfiguration` | `CredentialConfigurationQuery` | Searches for credentials |
| Entity | `CustomEntityConfiguration` | `CustomEntityConfigurationQuery` | Searches for custom entities |
| Entity | `EntityConfiguration` | `EntityConfigurationQuery` | Searches for entities |
| Entity | `UserGroupReport` | `UserGroupConfigurationQuery` | Searches for user groups |
| Entity | `UserReport` | `UserConfigurationQuery` | Searches for users |
| Access control | `AccessControlRawEvent` | `AccessControlRawEventQuery` | Reads each Access Manager's recorded event stream, paged by position |
| Access control | `AccessControlUnitActivity` | `AccessControlUnitQuery` | Shows unit status changes (online, offline, errors) |
| Access control | `AreaActivity` | `AreaActivityQuery` | Shows entries and exits for areas |
| Access control | `CardholderActivity` | `CardholderActivityQuery` | Shows where and when cardholders accessed doors, elevators, and zones |
| Access control | `CredentialActivity` | `CredentialActivityQuery` | Shows where and when credentials were used |
| Access control | `DoorActivity` | `DoorActivityQuery` | Shows access attempts (granted, denied, forced open, held open) |
| Access control | `ElevatorActivity` | `ElevatorActivityQuery` | Shows elevator access attempts and floor requests |
| Access control | `VisitorActivity` | `VisitorActivityQuery` | Shows visitor access attempts and check-ins |
| Access control | `ZoneActivity` | `ZoneActivityQuery` | Shows zone state changes (armed, disarmed, violations) |
| Video | `ArchiveTransferReport` | `ArchiveTransferQuery` | Shows which transfers are scheduled, running, or completed |
| Video | `ArchiverEvent` | `ArchiverEventQuery` | Shows archiver status changes and errors |
| Video | `ArchiverStatisticsReport` | `ArchiverStatisticsQuery` | Shows storage usage, recording rates, and archiver performance |
| Video | `BlockingVideoEvent` | `BlockingVideoEventQuery` | Shows when cameras were blocked based on user security level |
| Video | `Bookmark` | `BookmarkEventQuery` | Shows user-created bookmarks with descriptions and timestamps |
| Video | `CameraConfiguration` | `CameraConfigurationQuery` | Searches for cameras |
| Video | `CameraEvent` | `CameraEventQuery` | Shows camera status changes (online, offline, motion detected) |
| Video | `CameraIntegrity` | `CameraIntegrityQuery` | Shows video tampering detection results |
| Video | `FileDeletionEvent` | `FileDeletionEventQuery` | Shows when video files were deleted |
| Video | `MotionEvent` | `MotionEventQuery` | Shows when motion was detected |
| Video | `RecordingEvent` | `RecordingEventQuery` | Shows when recording started or stopped |
| Video | `Thumbnail` | `VideoThumbnailQuery` | Provides snapshot images at specific times |
| Video | `TransferHistoryDetailsReport` | `TransferHistoryDetailsQuery` | Shows individual file transfers with success or failure details |
| Video | `TransferHistoryReport` | `TransferHistoryQuery` | Shows transfer job attempts and completion status |
| Video | `VideoFile` | `VideoFileQuery` | Lists recorded files with size and duration |
| Video | `VideoMotion` | `MotionQuery` | Lists time ranges with detected motion |
| Video | `VideoSequence` | `SequenceQuery` | Lists available recording time ranges |
| Parking/ALPR | `Inventory` | `InventoryQuery` | Shows current permit and vehicle inventory |
| Parking/ALPR | `LpmDailyUsage` | `LpmDailyUsageQuery` | Shows how many reads and hits each patroller recorded per day |
| Parking/ALPR | `LpmImage` | `LpmImageReportQuery` | Provides license plate images captured during reads and hits |
| Parking/ALPR | `LpmLoginRecorderPerPatroller` | `LpmLoginRecorderPerPatrollerQuery` | Shows when patrollers logged in and out |
| Parking/ALPR | `LpmReadsHitsStatsPerDay` | `LpmReadsHitsStatsPerDayQuery` | Shows daily totals of license plate reads and permit matches |
| Parking/ALPR | `LprHit` | `HitQuery` | Shows when license plates matched a hotlist or permit |
| Parking/ALPR | `LprHitById` | `HitByIdQuery` | Looks up details of a specific hotlist or permit match |
| Parking/ALPR | `LprRead` | `ReadQuery` | Shows all license plates captured by LPR cameras |
| Parking/ALPR | `LprReadById` | `ReadByIdQuery` | Looks up details of a specific license plate capture |
| Parking/ALPR | `ParkingSession` | `ParkingSessionQuery` | Shows vehicle entry and exit times in parking zones |
| Parking/ALPR | `ParkingSessionById` | `ParkingSessionByIdQuery` | Looks up a specific parking session with entry/exit details |
| Parking/ALPR | `ParkingZoneActivity` | `ParkingZoneActivityQuery` | Shows vehicles entering and leaving parking zones |
| Parking/ALPR | `ParkingZoneOccupancy` | `ParkingOccupancyQuery` | Shows how many vehicles were in each zone over time |
| Parking/ALPR | `PatrollerPositions` | `PatrollerPositionQuery` | Shows GPS locations of mobile patrollers |
| Intrusion | `IntrusionAreaActivity` | `IntrusionAreaActivityQuery` | Shows area armed/disarmed state and alarm triggers |
| Intrusion | `IntrusionUnitActivity` | `IntrusionUnitQuery` | Shows unit status changes and communication errors |
| Activity Trails | `ActivityTrailsReport` | `ActivityTrailsQuery` | Shows who performed actions in Config Tool (logins, entity modifications) |
| Audit trails | `AuditTrailsReport` | `AuditTrailQuery` | Shows who created, modified, or deleted entities with before/after values |
| Alarms | `AlarmActivity` | `AlarmActivityQuery` | Shows when alarms triggered, who acknowledged them, and investigation notes |
| Incidents | `Incident` | `IncidentSdkQuery` | Shows incident reports with titles, categories, and notes |
| Visitors | `Visitor` | `VisitorQuery` | Searches for visitors |
| Time attendance | `TimeAttendanceActivity` | `TimeAttendanceQuery` | Shows cardholder clock-ins and clock-outs |
| Unused entities | `UnusedCardholders` | `UnusedCardholderQuery` | Reports on inactive or unreferenced cardholders |
| Unused entities | `UnusedCredentials` | `UnusedCredentialQuery` | Reports on unassigned or unused credentials |
| Health monitoring | `HealthEvents` | `HealthEventQuery` | Shows system warnings and errors from roles and servers |
| Health monitoring | `HealthStatistics` | `HealthStatisticsQuery` | Shows CPU, memory, and disk usage across roles |
| Hardware | `HardwareInventoryReport` | `HardwareInventoryQuery` | Lists connected hardware with model numbers and firmware versions |
| Assets | `AssetAreaPresence` | `AssetAreaPresenceQuery` | Shows which assets are currently in each area |
| Assets | `AssetEvent` | `AssetEventQuery` | Shows asset movement and detection events |
| Custom | `Custom` | `CustomQuery` | Executes a custom server-defined query |
| Reports | `ExecuteSavedTask` | `ExecuteSavedTaskReportQuery` | Runs a saved report task configured in Config Tool |

> [!NOTE]
> Some query types are available only when a server feature is enabled. If the feature is not enabled on the connected system, `CreateReportQuery` does not return a usable query for that type; enable the feature on the server to make the type available.

### Entity configuration queries

Entity configuration queries locate entities in the Directory and load them into the engine's local cache. All entity configuration queries inherit from `EntityConfigurationQuery` and share common behavior and filter properties.

Returns a DataTable with a single "Guid" column containing entity identifiers. The query also loads those entities into the engine cache.

When you execute any entity configuration query, the SDK:
1. Searches the Directory based on your filters (entity type, name, custom fields, etc.)
2. Returns matching entity GUIDs in the query results
3. Loads the matching entities into the engine's local cache, so subsequent `engine.GetEntity(guid)` calls do not contact the Directory

> [!IMPORTANT]
> After the query completes, calling `engine.GetEntity()` or `engine.GetEntities()` returns the cached entities without additional Directory queries. This makes entity search queries ideal for bulk operations where you need to work with entity objects.
>
> `engine.GetEntities(type)` enumerates only entities already cached locally. `engine.GetEntity(guid)` returns a cache hit after an `EntityConfigurationQuery` prefetch; on a cache miss it queries the Directory and then caches that entity.

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Camera);
query.Name = "Lobby";
query.MaximumResultCount = 100;

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

// Results contain GUIDs
foreach (DataRow row in results.Data.Rows)
{
    Guid cameraGuid = row.Field<Guid>(nameof(Guid));
    
    // GetEntity retrieves from cache after prefetch
    Camera camera = engine.GetEntity<Camera>(cameraGuid);
    Console.WriteLine($"{camera.Name} - State: {camera.RunningState}");
}
```

#### When to use entity search queries
- Loading entities to read or modify properties
- Building entity pickers, dropdowns, or lists in UIs
- Bulk entity operations (iterate through cameras, cardholders, doors, etc.)
- Pre-loading entities before working with them

Entity configuration queries support pagination through the `Page` and `PageSize` properties, along with `MaximumResultCount` to limit total results. See [Pagination](#pagination) for details on handling the overlap pattern.

See the Query Reference for per-query filter properties. Entity configuration queries do not support time-based filtering.

Set `DownloadAllRelatedData = true` to cache entities and their relationships (slower query, more complete cache). Use `DownloadAllRelatedData = false` (default) to cache basic entity data only (faster query, but accessing some properties may trigger additional queries).

> [!NOTE]
> For details on cache behavior and management, see [About the entity cache](platform-sdk-entity-cache). For query examples and filter options, see [Searching and Querying Entities](platform-sdk-entities#searching-and-querying-entities).

### Pagination

Entity configuration queries support pagination through `Page` and `PageSize`.

#### Pagination pattern

The pagination mechanism uses an **overlap pattern** to detect additional pages:

1. Set `PageSize` to the number of results you want per page
2. Set `Page` starting at 1
3. Execute the query
4. Check `results.Data.Rows.Count` to determine if more pages exist
5. Increment `Page` and repeat until results are exhausted

> [!IMPORTANT]
> When more pages exist, the query returns `PageSize + 1` rows. The extra row signals more data is available and also appears as the first row of the next page.
> - Use `Take(query.PageSize)` to exclude the overlap row from your result set
> - Or collect all GUIDs into a `HashSet<Guid>` to automatically deduplicate across pages
> - When you receive `PageSize` or fewer rows, you've reached the last page

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Cardholder);
query.PageSize = 1000;  // Results per page
query.Page = 1;         // Start at page 1

var allGuids = new List<Guid>();
QueryCompletedEventArgs args;

do
{
    args = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
    
    var pageGuids = args.Data.Rows
                          .OfType<DataRow>()
                          .Take(query.PageSize) // Exclude the overlapping last row when present
                          .Select(r => (Guid)r["Guid"])
                          .ToList();
    allGuids.AddRange(pageGuids);

    query.Page++;
}
while (args.Data.Rows.Count > query.PageSize);
```

### Activity and event queries

Activity and event queries retrieve historical timestamped event data from a specified time range. These queries do not load entities into the cache.

Returns a DataTable with multiple columns including timestamps and event-specific data. Results are historical event records.

When you execute an activity query, the SDK returns event rows with detailed columns (timestamp, event type, source, device, etc.). Results are pure event data and do **not** populate the entity cache.

#### Time zone handling

The `sourceTimeZone` parameter on `CreateReportQuery(ReportType, TimeZoneInfo sourceTimeZone)` controls how your `TimeRange` is interpreted. **This applies only to queries that support `TimeRange` filtering.**

- `null`: Interpret your `TimeRange` as UTC. No timezone conversion is applied on the server. `null` is not the default: `CreateReportQuery(ReportType)` passes `TimeZoneInfo.Local` (the device-local path below), so pass `null` explicitly to the two-argument overload for this behavior.
- Any `TimeZoneInfo` (for example, `TimeZoneInfo.Local`): Interpret your `TimeRange` as a wall-clock range and query using each device's local timezone. The server converts from your source zone to each device's zone.

> [!NOTE]
> Use a non-null `sourceTimeZone` when you want "yesterday" or similar wall-clock ranges to align with each device's local day across timezones. With `null`, the server uses UTC directly.

##### Examples: UTC vs device-local time

UTC filtering (no device conversion):

```csharp
// No device conversion: pass null explicitly to the two-argument overload
var q = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity, null);
q.Doors.Add(doorGuid);
q.TimeRange.SetTimeRange(DateTime.UtcNow.AddHours(-24), TimeSpan.FromHours(24));

var results = await Task.Factory.FromAsync(q.BeginQuery, q.EndQuery, null);

foreach (DataRow row in results.Data.Rows)
{
    // Activity timestamps are returned in UTC
    var utc = row.Field<DateTime>(AccessControlReportQuery.TimestampColumnName);

    // If the DataTable stores Kind=Unspecified, tag it as UTC before converting
    var utcWithKind = DateTime.SpecifyKind(utc, DateTimeKind.Utc);
    var local = TimeZoneInfo.ConvertTimeFromUtc(utcWithKind, TimeZoneInfo.Local);
}
```

Device-local filtering (same wall-clock per device):

```csharp
// Provide a source zone to enable device-local querying
var sourceZone = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time");
var q = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity, sourceZone);

q.Doors.Add(doorGuid);
// Wall-clock range based on sourceZone; server converts per device timezone
q.TimeRange.SetTimeRange(DateTime.Today.AddDays(-1), TimeSpan.FromDays(1));

var results = await Task.Factory.FromAsync(q.BeginQuery, q.EndQuery, null);

foreach (DataRow row in results.Data.Rows)
{
    // Results are still UTC; convert for display as needed
    var utc = DateTime.SpecifyKind(
        row.Field<DateTime>(AccessControlReportQuery.TimestampColumnName),
        DateTimeKind.Utc);
    var local = TimeZoneInfo.ConvertTimeFromUtc(utc, TimeZoneInfo.Local);
}
```

> [!IMPORTANT]
> Result timestamps are provided in UTC. Queries that include additional local columns (for example, `ZoneActivityQuery` with `TimeStampUtc`/`TimeStampLocal`) will state so explicitly in their result schema.

##### Queries that do not support `sourceTimeZone`

These query types do not support the `sourceTimeZone` parameter because they either do not have `TimeRange` filters or use different time handling:

- Entity configuration queries: `EntityConfiguration`, `CardholderConfiguration`, `CredentialConfiguration`, `UserReport`, `UserGroupReport`, `AccessRuleConfiguration`, `CustomEntityConfiguration`
- Special queries: `AlarmActivity`, `Visitor`, `Incident`, `AuditTrailsReport`, `ActivityTrailsReport`, `LprReadById`, `LprHitById`, `ParkingSessionById`, `ArchiverStatisticsReport`, `ArchiveTransferReport`, `TransferHistoryReport`, `TransferHistoryDetailsReport`, `ExecuteSavedTask`

For these queries, the `sourceTimeZone` parameter is ignored even if provided.


```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.Doors.Add(doorGuid);
query.TimeRange.SetTimeRange(DateTime.UtcNow.AddHours(-24), TimeSpan.FromHours(24));
query.MaximumResultCount = 5000;

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

// Results contain event rows
foreach (DataRow row in results.Data.Rows)
{
    DateTime timestamp = row.Field<DateTime>(AccessControlReportQuery.TimestampColumnName);
    int eventType = row.Field<int>(AccessControlReportQuery.EventTypeColumnName);
    Guid cardholderGuid = row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName);
    
    Console.WriteLine($"{timestamp}: Event {eventType} by cardholder {cardholderGuid}");
}
```

> [!WARNING]
> Activity query results contain entity GUIDs (for example, "CardholderGuid", "DeviceGuid"), but they do not load those entities into the engine cache.
> - Calling `engine.GetEntity(guid)` for each row will fetch from the Directory and then cache per call. On large result sets this creates many network round-trips and hurts performance.
> - Prefer preloading the needed entities first with an `EntityConfigurationQuery` scoped to your target set (for example, doors or cardholders). After that, `GetEntity(guid)` is a cache hit. See [Entity configuration queries](#entity-configuration-queries).
> - If you only need identifiers or event fields, read the values directly from the result rows and avoid resolving entities.

#### Resolving entities from activity results

Activity results contain entity GUIDs but do not load entities into cache. To efficiently resolve entities from large activity result sets, use one of these patterns:

##### Inefficient pattern (avoid)

```csharp
// Inefficient: fetches from Directory per row
foreach (DataRow row in activityResults.Data.Rows)
{
    Guid cardholderGuid = row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName);
    Cardholder ch = engine.GetEntity<Cardholder>(cardholderGuid); // Directory query if not cached
    Console.WriteLine($"{ch.FirstName} {ch.LastName}");
}
```

##### Efficient pattern: Batch-load specific entities

Extract unique GUIDs from activity results and use `EntityConfigurationQuery` with `EntityGuids` to load only those entities into cache:

```csharp
// Step 1: Get activity results
var activityQuery = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
activityQuery.Doors.Add(doorGuid);
activityQuery.TimeRange.SetTimeRange(DateTime.UtcNow.AddHours(-24), TimeSpan.FromHours(24));
activityQuery.MaximumResultCount = 5000;

QueryCompletedEventArgs activityResults = await Task.Factory.FromAsync(
    activityQuery.BeginQuery, 
    activityQuery.EndQuery, 
    null);

// Step 2: Extract unique cardholder GUIDs
var uniqueCardholderGuids = activityResults.Data.Rows
    .OfType<DataRow>()
    .Select(r => r.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName))
    .Where(g => g != Guid.Empty)
    .Distinct()
    .ToList();

// Step 3: Batch-load entities into cache
var entityQuery = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
foreach (Guid guid in uniqueCardholderGuids)
{
    entityQuery.EntityGuids.Add(guid);
}

await Task.Factory.FromAsync(entityQuery.BeginQuery, entityQuery.EndQuery, null);

// Step 4: Now GetEntity is a cache hit
foreach (DataRow row in activityResults.Data.Rows)
{
    Guid cardholderGuid = row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName);
    if (cardholderGuid != Guid.Empty)
    {
        Cardholder ch = engine.GetEntity<Cardholder>(cardholderGuid); // From cache
        Console.WriteLine($"{ch.FirstName} {ch.LastName}");
    }
}
```

> [!IMPORTANT]
> When using `EntityGuids` with no other filters, the query uses a faster direct prefetch path instead of searching the Directory.
>
> This optimization is disabled when `DownloadAllRelatedData = true` and `StrictResults = false`, because related entities may be added to the results. It is also disabled when `GuidsOnly = true`.
>
> For very large GUID sets, consider batching into multiple queries to reduce client-side memory usage.

```csharp
// Fast path - optimization enabled
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
foreach (Guid guid in cameraGuids)
{
    query.EntityGuids.Add(guid);
}
query.DownloadAllRelatedData = false;

// Fast path - optimization enabled
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
foreach (Guid guid in cameraGuids)
{
    query.EntityGuids.Add(guid);
}
query.DownloadAllRelatedData = true;
query.StrictResults = true;

// Slow path - optimization disabled (related entities may be added to results)
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
foreach (Guid guid in cameraGuids)
{
    query.EntityGuids.Add(guid);
}
query.DownloadAllRelatedData = true;
query.StrictResults = false; // default
```

##### Batching large GUID sets

```csharp
const int batchSize = 1000;

for (int i = 0; i < uniqueCardholderGuids.Count; i += batchSize)
{
    var batch = uniqueCardholderGuids.Skip(i).Take(batchSize).ToList();
    
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    foreach (Guid guid in batch)
    {
        query.EntityGuids.Add(guid);
    }
    
    await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
}

// All entities now cached; process activity results
```

##### Using GuidsOnly for counting or GUID collection

Set `GuidsOnly = true` when you only need entity identifiers without loading entity data into cache:

```csharp
// Count active cardholders without loading entity data
var query = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);
query.AccessStatus.Add(CardholderState.Active);
query.GuidsOnly = true; // No cache load
query.MaximumResultCount = int.MaxValue;

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

int activeCount = results.Data.Rows.Count; // Fast count, no entities cached
Console.WriteLine($"Active cardholders: {activeCount}");

// Collect GUIDs for later targeted query
var cardholderGuids = results.Data.Rows
    .OfType<DataRow>()
    .Select(r => (Guid)r["Guid"])
    .ToList();
```

> [!NOTE]
> When `GuidsOnly = true`, no entities are loaded into cache. The query returns only the "Guid" column with minimal Directory load. Use this for counting entities, collecting GUIDs for later queries, or reducing load when entity properties aren't needed.
>
> `GuidsOnly` changes only what the query returns and whether entities are added to the cache. It does not disable entity update events. For example, a `CardholderConfigurationQuery` with `GuidsOnly = true` still receives `EntitiesAdded`, `EntitiesInvalidated`, and `EntitiesRemoved` updates for cardholders.

#### Available query types

| Category | Query Types |
|----------|-------------|
| **Access Control** | `DoorActivityQuery`, `AreaActivityQuery`, `ZoneActivityQuery`, `CardholderActivityQuery`, `CredentialActivityQuery`, `VisitorActivityQuery`, `ElevatorActivityQuery`, `AccessControlUnitQuery`, `AccessControlRawEventQuery` |
| **Intrusion** | `IntrusionAreaActivityQuery`, `IntrusionUnitQuery` |
| **Alarms** | `AlarmActivityQuery` |
| **Activity Trails** | `ActivityTrailsQuery` |
| **Audit Trails** | `AuditTrailQuery` |
| **Time Attendance** | `TimeAttendanceQuery` |
| **Video Events** | `BookmarkEventQuery`, `MotionEventQuery`, `RecordingEventQuery`, `CameraEventQuery`, `BlockingVideoEventQuery`, `FileDeletionEventQuery`, `ArchiverEventQuery` |
| **Video Transfer History** | `TransferHistoryQuery`, `TransferHistoryDetailsQuery` |
| **LPM (parking/ALPR)** | `ReadQuery`, `HitQuery`, `PatrollerPositionQuery`, `ParkingSessionQuery`, `ParkingZoneActivityQuery`, `LpmImageReportQuery`, `LpmLoginRecorderPerPatrollerQuery` |
| **Health Events** | `HealthEventQuery` |
| **Asset Events** | `AssetEventQuery` |

Activity and event queries use `MaximumResultCount` to limit results. The server returns a `TooManyResults` error if the data exceeds this limit. See [MaximumResultCount and TooManyResults](#maximumresultcount-and-toomanyresults) for handling incomplete result sets.

See the Query Reference for per-query filter properties. Use `IncludedExpansionEntities` to filter by area membership and traverse the entity hierarchy; see [About entity expansion](#about-entity-expansion).

### Access control raw events

`AccessControlRawEventQuery` (`ReportType.AccessControlRawEvent`) reads each Access Manager's recorded event stream incrementally, paging by position. It behaves differently from the other activity queries: it requires a configuration setting before it returns anything, it filters on insertion time rather than event time, and it is paged by a per-Access-Manager position cursor.

For the prerequisite setting, the event-time versus insertion-time distinction, position paging, multi-Access-Manager behavior, and a complete example, see [Access control raw events](platform-sdk-access-control-raw-events).

## Creating and executing queries

Always use the **asynchronous pattern** when executing queries:

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Door);
query.MaximumResultCount = 100;

// Execute asynchronously (recommended)
QueryCompletedEventArgs results = await Task.Factory.FromAsync(
    query.BeginQuery, 
    query.EndQuery, 
    null);

if (results.Success)
{
    foreach (DataRow row in results.Data.Rows)
    {
        Guid entityGuid = row.Field<Guid>(nameof(Guid));
        Entity entity = engine.GetEntity(entityGuid);
    }
}
```

> [!NOTE]
> While `query.Query()` (synchronous) exists, the asynchronous pattern using `BeginQuery`/`EndQuery` is recommended to avoid blocking the calling thread.

### Choosing a query execution pattern

The SDK provides three ways to execute queries. Choose based on your query type and requirements:

| Pattern | Supported Query Types | Blocking | Cancellation | Result Format |
|---------|----------------------|----------|--------------|---------------|
| `Query()` | All | Yes | No | Merged DataTable |
| `BeginQuery`/`EndQuery` | All | No | No | Merged DataTable |
| `QueryAsync` | Report + LPM workflows only | No | Yes (CancellationToken) | Separate chunks per role |

#### Use `QueryAsync` when
- You need `CancellationToken` support
- Your query type is supported (access control, LPM, health, audit trails, custom reports)
- You want to handle results from each role separately

#### Use `BeginQuery`/`EndQuery` when
- Your query type is not supported by `QueryAsync` (video, alarm, entity configuration, visitor, incident)
- You need streaming results via `callbackPerQuery`
- You want results merged into a single DataTable automatically

#### Use `Query()` only when
- You explicitly need synchronous execution
- You understand it blocks the calling thread

#### Understanding callbackPerQuery

The `BeginQuery` overload with `callbackPerQuery` enables streaming results:

```csharp
query.BeginQuery(
    callback: ar => { /* Called when query completes */ },
    callbackPerQuery: ar =>
    {
        // Called each time a result chunk arrives from any role
        var partialResult = query.EndPageQuery(ar);
        ProcessChunk(partialResult.Data);
    },
    state: null);
```

The `callbackPerQuery` is invoked each time a result chunk arrives, allowing you to process data as it streams in rather than waiting for all results. Each invocation receives that chunk's data, not a progress percentage.

> [!NOTE]
> Without `callbackPerQuery`, results accumulate silently and you receive everything merged when calling `EndQuery`. With `callbackPerQuery`, use `EndPageQuery` to retrieve each chunk as it arrives.

### Using QueryAsync

`ReportManager.QueryAsync()` provides modern async/await and cancellation support for executing report queries. This method waits for the query to complete and returns all results in a single `ReportQueryAsyncResult` object.

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.Doors.Add(doorGuid);
query.TimeRange.SetTimeRange(DateTime.UtcNow.AddHours(-24), TimeSpan.FromHours(24));

using var cts = new CancellationTokenSource(TimeSpan.FromMinutes(2));

ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, cts.Token);
```

#### How query dispatch works

When you execute a query, Security Center dispatches it to one or more **roles** that can fulfill the request. Each role processes its portion of the query independently and returns results separately. Understanding this architecture explains why `QueryAsync` returns a list of result chunks rather than a single result set.

##### Query dispatch flow

1. The client SDK sends the query to the Directory
2. The Directory identifies which roles can handle this query type
3. The Directory dispatches the query to all applicable roles
4. Each role processes the query against its managed entities
5. Each role sends its results back independently
6. The client SDK collects results from all roles
7. `QueryAsync` returns when all roles have responded (or timed out)

##### Which roles receive a query depends on the query type and target entities

| Query Type | Dispatched To |
|------------|---------------|
| Door/Area/Zone activity | Access Manager roles managing the target doors, areas, or zones |
| LPR reads/hits | LPM Manager roles managing the target LPR cameras |
| Intrusion activity | Access Manager roles managing the intrusion areas |
| Health events | All roles that report health status |
| Audit/Activity trails | Directory (single source) |
| Custom reports | Roles registered for the custom report type |

##### Example: Door activity across multiple Access Managers

If your system has three Access Manager roles, each managing different doors:
- Access Manager 1: Doors A, B, C
- Access Manager 2: Doors D, E, F
- Access Manager 3: Doors G, H, I

A door activity query for doors A, D, and G is dispatched to all three Access Managers. Each returns its results as a separate chunk. The `Results` list contains three items, one from each Access Manager.

```mermaid
sequenceDiagram
        participant Client as Client SDK
        participant Directory as Directory
        participant AM1 as Access Manager 1
        participant AM2 as Access Manager 2
        participant AM3 as Access Manager 3

        Client->>Directory: Query doors A, D, and G
        Directory->>AM1: Dispatch query for door A
        Directory->>AM2: Dispatch query for door D
        Directory->>AM3: Dispatch query for door G
        AM1-->>Client: Results chunk 1
        AM2-->>Client: Results chunk 2
        AM3-->>Client: Results chunk 3
```

#### Understanding ReportQueryAsyncResult

`QueryAsync` returns a `ReportQueryAsyncResult` containing completion metadata and all result chunks received from the dispatched roles.

```csharp
public class ReportQueryAsyncResult
{
    // Query completion metadata
    public IReportQueryCompletedEventArgs CompletionResult { get; }

    // Result chunks from each role that responded
    public List<IReportQueryResultReceivedEventArgs> Results { get; }
}
```

#### CompletionResult properties

The `CompletionResult` provides overall query status and metadata:

| Property | Type | Description |
|----------|------|-------------|
| `IsSuccessful` | `bool` | `true` if the query completed without errors |
| `Error` | `ReportError` | Error code if the query failed (see [ReportError values](#reporterror-values)) |
| `ErrorSeverity` | `Severity` | Severity level: `Information`, `Warning`, or `Error` |
| `TotalQueryResult` | `int` | Total row count across all result chunks |
| `MessageId` | `int` | Internal message identifier for this query |
| `QueryGuid` | `Guid` | Unique identifier for this query execution |
| `SubResults` | `List<SubReportQueryResult>` | Per-role completion status (see [Handling partial failures](#handling-partial-failures)) |

#### Results list structure

The `Results` property contains one entry for each role that returned results. Each entry (`IReportQueryResultReceivedEventArgs`) represents a chunk of data from a specific role:

| Property | Type | Description |
|----------|------|-------------|
| `ResultContainer` | `ResultContainer` | Contains the actual data rows |
| `QueryResultSource` | `Guid` | GUID of the role that produced this chunk |
| `ProgressState` | `ReportQueryResultProgressState` | State of this chunk: `Success`, `Error`, `Timeout`, or `WaitingForResults` |
| `Progress` | `int` | Percentage (0-100) of data received when this chunk was generated |
| `MessageId` | `int` | Internal message identifier |
| `QueryId` | `Guid` | Query identifier |

**ResultContainer** provides access to the data:

| Property | Type | Description |
|----------|------|-------------|
| `DataSet` | `DataSet` | ADO.NET DataSet containing result tables |
| `Count` | `int` | Number of rows in this chunk |

#### Understanding QueryResultSource

The `QueryResultSource` property is the **entity GUID of the role** that produced the result chunk. This is a role entity (for example, Access Manager, Archiver, LPM Manager), not a server or system identifier.

You can resolve the role entity to get more information:

```csharp
foreach (var chunk in result.Results)
{
    // QueryResultSource is the role's entity GUID
    Guid roleGuid = chunk.QueryResultSource;

    // Resolve to get the role entity (if needed)
    Role role = engine.GetEntity<Role>(roleGuid);
    Console.WriteLine($"Results from role: {role?.Name ?? roleGuid.ToString()}");
    Console.WriteLine($"  Rows: {chunk.ResultContainer.Count}");
}
```

For queries handled by the Directory (such as audit trails), `QueryResultSource` may be `Guid.Empty` or the Directory's system GUID.

#### Understanding Progress and ProgressState

Each result chunk includes `Progress` and `ProgressState` properties that indicate the delivery status of that chunk.

##### ProgressState values

| Value | Description |
|-------|-------------|
| `Success` | The chunk was received and contains valid data |
| `Error` | The role encountered an error processing this portion of the query |
| `Timeout` | The role did not respond within the timeout period |
| `WaitingForResults` | Internal state indicating the query is still processing (not normally seen in final results) |

##### Progress property

The `Progress` property is an integer (0-100) representing the percentage of data that had been received from that role when the chunk was generated.

For most queries, each role sends all its results in a single chunk, so `Progress` is `100`. For large result sets that arrive in multiple batches from the same role, earlier chunks show incremental progress values (for example, 25, 50, 75, 100).

```csharp
foreach (var chunk in result.Results)
{
    Console.WriteLine($"Source: {chunk.QueryResultSource}");
    Console.WriteLine($"  State: {chunk.ProgressState}");
    Console.WriteLine($"  Progress: {chunk.Progress}%");
    Console.WriteLine($"  Rows: {chunk.ResultContainer?.Count ?? 0}");
}
```

> [!NOTE]
> Because `QueryAsync` waits for the query to complete before returning, the `Progress` values in the results are historical. They show what the progress was when each chunk arrived, not real-time progress during execution. For most queries, you see a single chunk with `Progress = 100`.

#### When Results contains multiple chunks

The `Results` list contains multiple entries when:

##### 1. Multiple roles handle the query

If your query targets entities managed by different roles, each role returns its results separately.

```csharp
// Query doors managed by different Access Managers
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.Doors.Add(doorFromAccessManager1);
query.Doors.Add(doorFromAccessManager2);
query.Doors.Add(doorFromAccessManager3);

ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);

// Results contains one chunk per Access Manager
Console.WriteLine($"Received {result.Results.Count} result chunks");

foreach (var chunk in result.Results)
{
    Role sourceRole = engine.GetEntity<Role>(chunk.QueryResultSource);
    Console.WriteLine($"  {sourceRole?.Name}: {chunk.ResultContainer.Count} rows");
}
```

##### 2. Federated systems

When connected to a Security Center Federation, queries can be forwarded to child systems. Each federated system returns its results as a separate chunk.

```csharp
// Query across federated systems
ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);

foreach (var chunk in result.Results)
{
    // Each chunk comes from a different federated system
    Console.WriteLine($"System {chunk.QueryResultSource}: {chunk.ResultContainer.Count} rows");

    if (chunk.ProgressState == ReportQueryResultProgressState.Timeout)
    {
        Console.WriteLine($"  Warning: This system timed out");
    }
}
```

##### 3. Large result sets (batched delivery)

For very large result sets, a single role may send results in multiple batches. Each batch appears as a separate entry in the `Results` list with the same `QueryResultSource` but different `Progress` values.

```csharp
// Group chunks by source role
var chunksBySource = result.Results.GroupBy(r => r.QueryResultSource);

foreach (var group in chunksBySource)
{
    Console.WriteLine($"Role {group.Key}:");
    Console.WriteLine($"  Chunks received: {group.Count()}");
    Console.WriteLine($"  Progress values: {string.Join(", ", group.Select(c => c.Progress))}");
    Console.WriteLine($"  Total rows: {group.Sum(c => c.ResultContainer?.Count ?? 0)}");
}
```

#### Processing results

Use these patterns to handle both simple and multi-chunk query results correctly.

##### Simple case: Single chunk expected

For queries targeting entities managed by a single role:

```csharp
ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);

if (!result.CompletionResult.IsSuccessful)
{
    Console.WriteLine($"Query failed: {result.CompletionResult.Error}");
    return;
}

if (result.Results.Any())
{
    DataTable table = result.Results[0].ResultContainer.DataSet.Tables[0];

    foreach (DataRow row in table.Rows)
    {
        DateTime timestamp = row.Field<DateTime>("Timestamp");
        Guid entityGuid = row.Field<Guid>("EntityGuid");
        // Process row...
    }
}
```

##### General case: Handle multiple chunks

For queries that may return results from multiple sources:

```csharp
ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);

if (!result.CompletionResult.IsSuccessful)
{
    Console.WriteLine($"Query failed: {result.CompletionResult.Error}");

    // Check for partial failures
    foreach (var subResult in result.CompletionResult.SubResults)
    {
        if (!subResult.IsSuccessful)
        {
            Console.WriteLine($"  Role {subResult.SystemGuid}: {subResult.Error}");
        }
    }
    return;
}

// Process all chunks
int totalRows = 0;

foreach (var chunk in result.Results)
{
    // Skip chunks with errors
    if (chunk.ProgressState != ReportQueryResultProgressState.Success)
    {
        Console.WriteLine($"Skipping chunk from {chunk.QueryResultSource}: {chunk.ProgressState}");
        continue;
    }

    DataTable table = chunk.ResultContainer.DataSet.Tables[0];
    totalRows += table.Rows.Count;

    foreach (DataRow row in table.Rows)
    {
        // Process row...
    }
}

Console.WriteLine($"Processed {totalRows} total rows from {result.Results.Count} sources");
```

##### Merging results from multiple chunks

If you need a unified view of all results:

```csharp
ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);

// Create a merged DataTable
DataTable mergedTable = null;

foreach (var chunk in result.Results)
{
    if (chunk.ProgressState != ReportQueryResultProgressState.Success)
        continue;

    DataTable chunkTable = chunk.ResultContainer.DataSet.Tables[0];

    if (mergedTable == null)
    {
        // Clone schema from first chunk
        mergedTable = chunkTable.Clone();
    }

    // Merge rows
    foreach (DataRow row in chunkTable.Rows)
    {
        mergedTable.ImportRow(row);
    }
}

Console.WriteLine($"Merged table contains {mergedTable?.Rows.Count ?? 0} rows");
```

#### Handling partial failures

When a query is dispatched to multiple roles, some roles may succeed while others fail or timeout. The `CompletionResult.SubResults` property provides per-role status:

```csharp
ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);

// Check overall status
if (!result.CompletionResult.IsSuccessful)
{
    // Examine per-role results
    foreach (var subResult in result.CompletionResult.SubResults)
    {
        Role role = engine.GetEntity<Role>(subResult.SystemGuid);
        string roleName = role?.Name ?? subResult.SystemGuid.ToString();

        if (subResult.IsSuccessful)
        {
            Console.WriteLine($"  {roleName}: Success ({subResult.QueryCount} rows)");
        }
        else
        {
            Console.WriteLine($"  {roleName}: {subResult.Error} - {subResult.ErrorDetail}");
        }
    }
}

// You may still have partial results from roles that succeeded
int successfulChunks = result.Results.Count(c => c.ProgressState == ReportQueryResultProgressState.Success);
Console.WriteLine($"Received {successfulChunks} successful result chunks");
```

##### SubReportQueryResult properties

| Property | Type | Description |
|----------|------|-------------|
| `SystemGuid` | `Guid` | Role entity GUID |
| `HasReceivedResult` | `bool` | Whether any results were received from this role before completion |
| `IsSuccessful` | `bool` | Whether this role completed successfully |
| `Error` | `ReportError` | Error code if failed |
| `ErrorSeverity` | `Severity` | Severity level |
| `ErrorDetail` | `string` | Detailed error message |
| `QueryCount` | `int` | Number of results from this role |

#### ReportError values

The `ReportError` enum indicates why a query or sub-query failed:

| Value | Description |
|-------|-------------|
| `None` | No error |
| `Unknown` | The exact cause of the error is unknown |
| `TimeoutExpired` | The query exceeded its timeout |
| `PartialResult` | Some data sources failed to return results |
| `DispatchFailed` | No roles available to handle the query |
| `SystemNotRunning` | The target role is not running |
| `EmptyQuery` | Query filters matched no data |
| `TooManyResults` | Results exceeded `MaximumResultCount` |
| `InsufficientPrivileges` | User lacks permissions for this query |
| `NotSupportedOnTargetVersion` | Role version does not support this query |
| `ExportFailed` | Report export operation failed |
| `IncompleteResults` | The results returned are incomplete |
| `MissingEvents` | Some access control results might be missing |
| `ManagedApplianceUnreachable` | Managed appliance is unreachable |
| `MaxQueuedQueriesReached` | Maximum number of pending queries reached |

#### Complete example with error handling

```csharp
public async Task<List<DoorActivityRecord>> GetDoorActivityAsync(
    Engine engine,
    IEnumerable<Guid> doorGuids,
    DateTime startTime,
    TimeSpan duration,
    CancellationToken cancellationToken)
{
    var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);

    foreach (var doorGuid in doorGuids)
    {
        query.Doors.Add(doorGuid);
    }

    query.TimeRange.SetTimeRange(startTime, duration);
    query.MaximumResultCount = 10000;

    ReportQueryAsyncResult result;

    try
    {
        result = await engine.ReportManager.QueryAsync(query, cancellationToken);
    }
    catch (OperationCanceledException)
    {
        Console.WriteLine("Query was cancelled");
        return new List<DoorActivityRecord>();
    }

    // Check for complete failure
    if (result.CompletionResult.Error == ReportError.DispatchFailed)
    {
        throw new InvalidOperationException("No Access Manager roles available to process the query");
    }

    // Check for too many results
    if (result.CompletionResult.Error == ReportError.TooManyResults)
    {
        Console.WriteLine($"Warning: Results truncated. Total available: {result.CompletionResult.TotalQueryResult}");
    }

    // Log any partial failures
    if (!result.CompletionResult.IsSuccessful)
    {
        foreach (var subResult in result.CompletionResult.SubResults.Where(s => !s.IsSuccessful))
        {
            Console.WriteLine($"Warning: Role {subResult.SystemGuid} failed: {subResult.Error}");
        }
    }

    // Process successful results
    var records = new List<DoorActivityRecord>();

    foreach (var chunk in result.Results)
    {
        if (chunk.ProgressState != ReportQueryResultProgressState.Success)
        {
            Console.WriteLine($"Skipping failed chunk from {chunk.QueryResultSource}");
            continue;
        }

        DataTable table = chunk.ResultContainer.DataSet.Tables[0];

        foreach (DataRow row in table.Rows)
        {
            records.Add(new DoorActivityRecord
            {
                Timestamp = row.Field<DateTime>(AccessControlReportQuery.TimestampColumnName),
                DoorGuid = row.Field<Guid>(AccessControlReportQuery.DeviceGuidColumnName),
                CardholderGuid = row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName),
                EventType = row.Field<int>(AccessControlReportQuery.EventTypeColumnName),
                SourceRole = chunk.QueryResultSource
            });
        }
    }

    Console.WriteLine($"Retrieved {records.Count} records from {result.Results.Count} Access Manager(s)");

    return records;
}

public class DoorActivityRecord
{
    public DateTime Timestamp { get; set; }
    public Guid DoorGuid { get; set; }
    public Guid CardholderGuid { get; set; }
    public int EventType { get; set; }
    public Guid SourceRole { get; set; }
}
```

#### Supported query types for QueryAsync

`QueryAsync` supports the following query types. For any query type not listed here, use the `BeginQuery`/`EndQuery` pattern instead.

##### Access control activity
- `DoorActivityQuery` (`ReportType.DoorActivity`)
- `AreaActivityQuery` (`ReportType.AreaActivity`)
- `ZoneActivityQuery` (`ReportType.ZoneActivity`)
- `CardholderActivityQuery` (`ReportType.CardholderActivity`)
- `CredentialActivityQuery` (`ReportType.CredentialActivity`)
- `VisitorActivityQuery` (`ReportType.VisitorActivity`)
- `ElevatorActivityQuery` (`ReportType.ElevatorActivity`)
- `AccessControlUnitQuery` (`ReportType.AccessControlUnitActivity`)
- `AccessControlRawEventQuery` (`ReportType.AccessControlRawEvent`)
- `TimeAttendanceQuery` (`ReportType.TimeAttendanceActivity`)

##### Intrusion
- `IntrusionAreaActivityQuery` (`ReportType.IntrusionAreaActivity`)
- `IntrusionUnitQuery` (`ReportType.IntrusionUnitActivity`)

##### Audit and activity trails
- `AuditTrailQuery` (`ReportType.AuditTrailsReport`)
- `ActivityTrailsQuery` (`ReportType.ActivityTrailsReport`)

##### LPM (parking/ALPR)
- `ReadQuery` (`ReportType.LprRead`)
- `HitQuery` (`ReportType.LprHit`)
- `ReadByIdQuery` (`ReportType.LprReadById`)
- `HitByIdQuery` (`ReportType.LprHitById`)
- `PatrollerPositionQuery` (`ReportType.PatrollerPositions`)
- `LpmDailyUsageQuery` (`ReportType.LpmDailyUsage`)
- `LpmLoginRecorderPerPatrollerQuery` (`ReportType.LpmLoginRecorderPerPatroller`)
- `LpmReadsHitsStatsPerDayQuery` (`ReportType.LpmReadsHitsStatsPerDay`)
- `ParkingOccupancyQuery` (`ReportType.ParkingZoneOccupancy`)
- `InventoryQuery` (`ReportType.Inventory`)
- `ParkingSessionQuery` (`ReportType.ParkingSession`)
- `ParkingSessionByIdQuery` (`ReportType.ParkingSessionById`)
- `ParkingZoneActivityQuery` (`ReportType.ParkingZoneActivity`)
- `LpmImageReportQuery` (`ReportType.LpmImage`)

##### Health monitoring
- `HealthEventQuery` (`ReportType.HealthEvents`)
- `HealthStatisticsQuery` (`ReportType.HealthStatistics`)

##### Assets
- `AssetEventQuery` (`ReportType.AssetEvent`)
- `AssetAreaPresenceQuery` (`ReportType.AssetAreaPresence`)

##### Configuration
- `CameraConfigurationQuery` (`ReportType.CameraConfiguration`)
- `UnusedCardholderQuery` (`ReportType.UnusedCardholders`)
- `UnusedCredentialQuery` (`ReportType.UnusedCredentials`)
- `HardwareInventoryQuery` (`ReportType.HardwareInventoryReport`)

##### Custom
- `CustomQuery` (`ReportType.Custom`)
- `ExecuteSavedTaskReportQuery` (`ReportType.ExecuteSavedTask`)

> [!IMPORTANT]
> For query types not listed above, use the `BeginQuery`/`EndQuery` pattern instead. Unsupported query types include:
> - **Entity queries**: `EntityConfigurationQuery`, `CardholderConfigurationQuery`, `CredentialConfigurationQuery`, `AccessRuleConfigurationQuery`
> - **Video queries**: `SequenceQuery`, `VideoFileQuery`, `MotionQuery`, `BookmarkEventQuery`, `MotionEventQuery`, `RecordingEventQuery`, `CameraEventQuery`, `BlockingVideoEventQuery`, `FileDeletionEventQuery`, `ArchiverEventQuery`, `CameraIntegrityQuery`, `VideoThumbnailQuery`, `ArchiverStatisticsQuery`, `ArchiveTransferQuery`, `TransferHistoryQuery`, `TransferHistoryDetailsQuery`
> - **Other queries**: `AlarmActivityQuery`, `VisitorQuery`, `IncidentSdkQuery`

## Filter behavior

**All query filters are combined using AND logic.** When you set multiple filter properties, the query returns only results that match ALL specified criteria.

```csharp
var query = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);

// These filters are combined with AND - results must match ALL conditions:
query.LastName = "Smith";                           // AND
query.AccessStatus.Add(CardholderState.Active);     // AND
query.CardholderGroupIds.Add(employeesGroupGuid);   // Must be active Smith in employees group
```

### Collection-based filters

For collection-based filter properties, items within the SAME collection use **OR** logic:

```csharp
// Items within a collection are OR'd together:
query.AccessStatus.Add(CardholderState.Active);
query.AccessStatus.Add(CardholderState.Inactive);
// Result: Active OR Inactive (but NOT Expired)

// Different filter properties are still AND'd:
query.LastName = "Smith";  // AND with AccessStatus filter above
// Result: (Active OR Inactive) AND LastName="Smith"
```

> [!IMPORTANT]
> If you need OR logic across different filter properties, you must execute separate queries and combine the results yourself.

## MaximumResultCount and TooManyResults

For non-paginated queries (activity/event queries), `MaximumResultCount` controls the maximum number of results returned. 

> [!NOTE]
> For entity configuration queries, `MaximumResultCount` only caps how many rows the query returns. It does not limit which entity changes are reported by `EntitiesAdded`, `EntitiesInvalidated`, or `EntitiesRemoved`.

### How TooManyResults detection works

When more results exist than `MaximumResultCount`, the query returns only the requested number of rows and includes a `ReportError.TooManyResults` warning.

### Handling TooManyResults

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.Doors.Add(doorGuid);
query.MaximumResultCount = 5000;
query.TimeRange.SetTimeRange(TimeSpan.FromDays(7));

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

if (results.Error == ReportError.TooManyResults)
{
    // More results exist than MaximumResultCount
    // Results are truncated to MaximumResultCount
    // Consider using smaller time ranges or increasing MaximumResultCount
}
```

> [!IMPORTANT]
> When `TooManyResults` is returned, your result set is incomplete. You should either increase `MaximumResultCount` or break down the query into smaller time ranges to retrieve all data.

## Query result properties

| Property | Type | Description |
|----------|------|-------------|
| `Success` | `bool` | Whether the query completed successfully |
| `Data` | `DataTable` | The result data table |
| `Error` | `ReportError` | Error code if failed |
| `ErrorSeverity` | `Severity` | Severity level of the error |
| `TimedOut` | `bool` | Whether the query timed out |
| `IsLastResult` | `bool` | Whether this is the final result set |
| `QueryId` | `int` | Unique identifier (cookie) for the query |
| `SubQueryErrors` | `ReadOnlyCollection<SubQueryDetail>` | Errors from federated sub-queries |

## Common base properties

All queries inherit from `ReportQuery`:

| Property | Type | Description |
|----------|------|-------------|
| `MaximumResultCount` | `int` | Maximum number of results |
| `QueryTimeout` | `int` | Timeout in milliseconds (default: 180000) |
| `TimeRange` | `TimeRange` | Time-based filtering |
| `CustomFields` | `ICollection<CustomFieldFilter>` | Custom field filters |
| `SortOrder` | `OrderByType` | Result ordering |

### About entity expansion

Access control activity queries inherit from `AccessControlReportQuery` and support entity expansion through these additional properties:

| Property | Type | Description |
|----------|------|-------------|
| `IncludedExpansionEntities` | `ICollection<Guid>` | Area GUIDs to include (expands hierarchy) |
| `ExcludedExpansionEntities` | `ICollection<Guid>` | Area GUIDs to exclude from results |

Entity expansion filters query results based on area membership. When you add an Area GUID to `IncludedExpansionEntities`, the query returns results only for entities that belong to that area or its sub-areas. Use `ExcludedExpansionEntities` to exclude specific areas from the results.

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.TimeRange.SetTimeRange(DateTime.Now.AddDays(-7), DateTime.Now);

// Include only doors in Building A and its sub-areas
query.IncludedExpansionEntities.Add(buildingAAreaGuid);

// Exclude the Maintenance area
query.ExcludedExpansionEntities.Add(maintenanceAreaGuid);

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
```

To query all entities in the system, add `SystemConfiguration.SystemConfigurationGuid` to `IncludedExpansionEntities`. The expansion mechanism respects partition and privilege filtering.

```csharp
// Query all entities via System Configuration
query.IncludedExpansionEntities.Add(SystemConfiguration.SystemConfigurationGuid);
```

#### What entities are expanded

Each query type expands to specific entity types:

- `DoorActivityQuery` expands to Door entities
- `AreaActivityQuery` expands to Area entities
- `ElevatorActivityQuery` expands to Elevator entities
- `ZoneActivityQuery` expands to Zone entities
- `CardholderActivityQuery` expands to Cardholder, Door, Elevator, and Area entities
- `CredentialActivityQuery` expands to Credential, Door, Elevator, and Area entities
- `IntrusionAreaActivityQuery` expands to Area and IntrusionArea entities

When you add an Area GUID to `IncludedExpansionEntities`, the expansion traverses the entity hierarchy to find all matching entities of the query's target types within that area.

Not all queries support entity expansion. The following query types support `IncludedExpansionEntities` and `ExcludedExpansionEntities`:

- Access Control Activity queries (`DoorActivityQuery`, `AreaActivityQuery`, `ElevatorActivityQuery`, `ZoneActivityQuery`, `CardholderActivityQuery`, `CredentialActivityQuery`, `VisitorActivityQuery`)

The following query types use `IncludedAreas` and `ExcludedAreas` for similar functionality:

- `ActivityTrailsQuery`
- `AuditTrailQuery`

## See also

- [Report Manager query reference](platform-sdk-report-manager-query-reference): The full catalog of query types, filters, and result schemas.
- [About the Engine entity cache](platform-sdk-entity-cache): How the Engine caches entity data locally.
- [Understanding DownloadAllRelatedData and StrictResults](platform-sdk-download-all-related-data-and-strict-results): How configuration queries control which entities load and which appear in the result.
- [About entities](platform-sdk-entities): Entity model and `IPartitionSupport`.
