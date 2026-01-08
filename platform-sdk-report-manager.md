# About the ReportManager

The `ReportManager` is the primary API for querying data from Security Center. Access it through the Engine:

```csharp
ReportManager reportManager = engine.ReportManager;
```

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

The `sourceTimeZone` overload applies only to time‑range queries. Use `null` to interpret your `TimeRange` as UTC, or provide a `TimeZoneInfo` to interpret it as device‑local time. See Time zone handling for details and examples.

### ReportType to query class mapping

Each `ReportType` enum value creates a specific query class. Cast the returned `ReportQuery` to the appropriate type to access query-specific properties and filters.

#### Entity configuration

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `AccessRuleConfiguration` | `AccessRuleConfigurationQuery` | Searches for access rules |
| `CardholderConfiguration` | `CardholderConfigurationQuery` | Searches for cardholders |
| `CredentialConfiguration` | `CredentialConfigurationQuery` | Searches for credentials |
| `CustomEntityConfiguration` | `CustomEntityConfigurationQuery` | Searches for custom entities |
| `EntityConfiguration` | `EntityConfigurationQuery` | Searches for entities |
| `UserGroupReport` | `UserGroupConfigurationQuery` | Searches for user groups (requires feature flag) |
| `UserReport` | `UserConfigurationQuery` | Searches for users (requires feature flag) |

#### Access control activity

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `AccessControlRawEvent` | `AccessControlRawEventQuery` | Shows low-level events from access control hardware |
| `AccessControlUnitActivity` | `AccessControlUnitQuery` | Shows unit status changes (online, offline, errors) |
| `AreaActivity` | `AreaActivityQuery` | Shows entries and exits for areas |
| `CardholderActivity` | `CardholderActivityQuery` | Shows where and when cardholders accessed doors, elevators, and zones |
| `CredentialActivity` | `CredentialActivityQuery` | Shows where and when credentials were used |
| `DoorActivity` | `DoorActivityQuery` | Shows access attempts (granted, denied, forced open, held open) |
| `ElevatorActivity` | `ElevatorActivityQuery` | Shows elevator access attempts and floor requests |
| `VisitorActivity` | `VisitorActivityQuery` | Shows visitor access attempts and check-ins |
| `ZoneActivity` | `ZoneActivityQuery` | Shows zone state changes (armed, disarmed, violations) |

#### Video

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `ArchiveTransferReport` | `ArchiveTransferQuery` | Shows which transfers are scheduled, running, or completed |
| `ArchiverEvent` | `ArchiverEventQuery` | Shows archiver status changes and errors |
| `ArchiverStatisticsReport` | `ArchiverStatisticsQuery` | Shows storage usage, recording rates, and archiver performance |
| `BlockingVideoEvent` | `BlockingVideoEventQuery` | Shows when cameras were blocked based on user security level |
| `Bookmark` | `BookmarkEventQuery` | Shows user-created bookmarks with descriptions and timestamps |
| `CameraConfiguration` | `CameraConfigurationQuery` | Searches for cameras |
| `CameraEvent` | `CameraEventQuery` | Shows camera status changes (online, offline, motion detected) |
| `CameraIntegrity` | `CameraIntegrityQuery` | Shows video tampering detection results |
| `FileDeletionEvent` | `FileDeletionEventQuery` | Shows when video files were deleted |
| `MotionEvent` | `MotionEventQuery` | Shows when motion was detected |
| `RecordingEvent` | `RecordingEventQuery` | Shows when recording started or stopped |
| `Thumbnail` | `VideoThumbnailQuery` | Provides snapshot images at specific times |
| `TransferHistoryDetailsReport` | `TransferHistoryDetailsQuery` | Shows individual file transfers with success or failure details |
| `TransferHistoryReport` | `TransferHistoryQuery` | Shows transfer job attempts and completion status |
| `VideoFile` | `VideoFileQuery` | Lists recorded files with size and duration |
| `VideoMotion` | `VideoMotionQuery` | Lists time ranges with detected motion |
| `VideoSequence` | `SequenceQuery` | Lists available recording time ranges |

#### LPM (parking/ALPR)

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `Inventory` | `InventoryQuery` | Shows current permit and vehicle inventory |
| `LpmDailyUsage` | `LpmDailyUsageQuery` | Shows how many reads and hits each patroller recorded per day |
| `LpmImage` | `LpmImageReportQuery` | Provides license plate images captured during reads and hits |
| `LpmLoginRecorderPerPatroller` | `LpmLoginRecorderPerPatrollerQuery` | Shows when patrollers logged in and out |
| `LpmReadsHitsStatsPerDay` | `LpmReadsHitsStatsPerDayQuery` | Shows daily totals of license plate reads and permit matches |
| `LprHit` | `HitQuery` | Shows when license plates matched a hotlist or permit |
| `LprHitById` | `HitByIdQuery` | Looks up details of a specific hotlist or permit match |
| `LprRead` | `ReadQuery` | Shows all license plates captured by LPR cameras |
| `LprReadById` | `ReadByIdQuery` | Looks up details of a specific license plate capture |
| `ParkingSession` | `ParkingSessionQuery` | Shows vehicle entry and exit times in parking zones |
| `ParkingSessionById` | `ParkingSessionByIdQuery` | Looks up a specific parking session with entry/exit details |
| `ParkingZoneActivity` | `ParkingZoneActivityQuery` | Shows vehicles entering and leaving parking zones |
| `ParkingZoneOccupancy` | `ParkingOccupancyQuery` | Shows how many vehicles were in each zone over time |
| `PatrollerPositions` | `PatrollerPositionQuery` | Shows GPS locations of mobile patrollers |

#### Intrusion activity

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `IntrusionAreaActivity` | `IntrusionAreaActivityQuery` | Shows area armed/disarmed state and alarm triggers |
| `IntrusionUnitActivity` | `IntrusionUnitQuery` | Shows unit status changes and communication errors |

#### Activity trails

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `ActivityTrailsReport` | `ActivityTrailsQuery` | Shows who performed actions in Config Tool (logins, entity modifications) |

#### Audit trails

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `AuditTrailsReport` | `AuditTrailQuery` | Shows who created, modified, or deleted entities with before/after values |

#### Alarms

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `AlarmActivity` | `AlarmActivityQuery` | Shows when alarms triggered, who acknowledged them, and investigation notes |

#### Incidents

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `Incident` | `IncidentSdkQuery` | Shows incident reports with titles, categories, and notes |

#### Visitors

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `Visitor` | `VisitorQuery` | Searches for visitors |

#### Time attendance

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `TimeAttendanceActivity` | `TimeAttendanceQuery` | Shows cardholder clock-ins and clock-outs |

#### Unused entities

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `UnusedCardholders` | `UnusedCardholderQuery` | Reports on inactive or unreferenced cardholders |
| `UnusedCredentials` | `UnusedCredentialQuery` | Reports on unassigned or unused credentials |

#### Health monitoring

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `HealthEvents` | `HealthEventQuery` | Shows system warnings and errors from roles and servers |
| `HealthStatistics` | `HealthStatisticsQuery` | Shows CPU, memory, and disk usage across roles |

#### Hardware

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `HardwareInventoryReport` | `HardwareInventoryQuery` | Lists connected hardware with model numbers and firmware versions |

#### Assets

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `AssetAreaPresence` | `AssetAreaPresenceQuery` | Shows which assets are currently in each area |
| `AssetEvent` | `AssetEventQuery` | Shows asset movement and detection events |

#### Records

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `RecordFusion` | `RecordFusionQuery` | Searches for records across multiple sources |
| `RecordFusionExtendedField` | `RecordExtendedFieldQuery` | Shows custom field data for records |
| `RecordFusionTextSearch` | `RecordFusionTextQuery` | Searches record content using keywords |
| `RecordsById` | `RecordFusionRecordByIdQuery` | Looks up a specific record by its identifier |

#### Custom

| ReportType | Query Class | Description |
|-----------|-------------|-------------|
| `Custom` | `CustomQuery` | Executes a custom server-defined query |
| `ExecuteSavedTask` | `ExecuteSavedTaskReportQuery` | Runs a saved report task configured in Config Tool (requires feature flag) |

> [!NOTE]
> Some query types require specific feature flags or licenses. If a query type is not available, `CreateReportQuery` throws a `SdkException` with `SdkError.InvalidOperation`.

### Entity configuration queries

Entity configuration queries locate entities in the Directory and load them into the engine's local cache. All entity configuration queries inherit from `EntityConfigurationQuery` and share common behavior and filter properties.

Returns a DataTable with a single "Guid" column containing entity identifiers. The query also loads those entities into the engine cache.

When you execute any entity configuration query, the SDK:
1. Searches the Directory based on your filters (entity type, name, custom fields, etc.)
2. Returns matching entity GUIDs in the query results
3. Loads the matching entities into the engine's local cache, so subsequent `engine.GetEntity(guid)` calls do not contact the Directory

> [!IMPORTANT]
> After the query completes, calling `engine.GetEntity()` or `engine.GetEntities()` returns the cached entities without additional Directory queries. This makes entity search queries ideal for bulk operations where you need to work with entity objects.

**Query results:** DataTable with a single "Guid" column
**Cached data:** `engine.GetEntities(EntityType)` returns only entities currently in the local cache without issuing Directory queries. `engine.GetEntity(guid)` queries the Directory if the entity is not cached and then caches it. Use `engine.GetEntity(guid, query: false)` to check the cache only without triggering a Directory request.

> [!NOTE]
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
    Console.WriteLine($"{camera.Name} - State: {camera.State}");
}
```

**When to use entity search queries:**
- Loading entities to read or modify properties
- Building entity pickers, dropdowns, or lists in UIs
- Bulk entity operations (iterate through cameras, cardholders, doors, etc.)
- Pre-loading entities before working with them

Entity configuration queries support pagination through the `Page` and `PageSize` properties, along with `MaximumResultCount` to limit total results. See [Pagination](#pagination) for details on handling the overlap pattern.

Entity configuration queries filter by entity attributes (for example, name, description, logical ID, owner, and custom fields). See the Query Reference for per-query filter properties. Entity configuration queries do not support time-based filtering.

Set `DownloadAllRelatedData = true` to cache entities and their relationships (slower query, more complete cache). Use `DownloadAllRelatedData = false` (default) to cache basic entity data only (faster query, but accessing some properties may trigger additional queries).

> [!NOTE]
> For details on cache behavior and management, see [About the entity cache](platform-sdk-entity-cache). For query examples and filter options, see [Searching and Querying Entities](platform-sdk-entities#searching-and-querying-entities).

### Activity and event queries

Activity and event queries retrieve historical timestamped event data from a specified time range. These queries do not load entities into the cache.

Returns a DataTable with multiple columns including timestamps and event-specific data. Results are historical event records.

When you execute an activity query, the SDK returns event rows with detailed columns (timestamp, event type, source, device, etc.). Results are pure event data and do **not** populate the entity cache.

#### Time zone handling

The `sourceTimeZone` parameter on `CreateReportQuery(ReportType, TimeZoneInfo sourceTimeZone)` controls how your `TimeRange` is interpreted. **This applies only to queries that support `TimeRange` filtering.**

- `null` (default): Interpret your `TimeRange` as UTC. No timezone conversion is applied on the server.
- Any `TimeZoneInfo` (for example, `TimeZoneInfo.Local`): Interpret your `TimeRange` as a wall‑clock range and query using each device's local timezone. The server converts from your source zone to each device's zone.

> [!NOTE]
> Use a non‑null `sourceTimeZone` when you want "yesterday" or similar wall‑clock ranges to align with each device's local day across timezones. With `null`, the server uses UTC directly.

##### Examples: UTC vs device‑local time

UTC filtering (no device conversion):

```csharp
// Uses UTC directly: CreateReportQuery(ReportType) or (ReportType, null)
var q = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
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

Device‑local filtering (same wall‑clock per device):

```csharp
// Provide a source zone to enable device-local querying
var sourceZone = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time");
var q = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity, sourceZone);

q.Doors.Add(doorGuid);
// Wall‑clock range based on sourceZone; server converts per device timezone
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
- Special queries: `AlarmActivity`, `Visitor`, `Incident`, `AuditTrailsReport`, `ActivityTrailsReport`, `LprReadById`, `LprHitById`, `ParkingSessionById`, `ArchiverStatisticsReport`, `ArchiveTransferReport`, `TransferHistoryReport`, `TransferHistoryDetailsReport`, `RecordFusion`, `RecordFusionExtendedField`, `RecordFusionTextSearch`, `RecordsById`, `ExecuteSavedTask`

For these queries, the `sourceTimeZone` parameter is ignored even if provided.

**Query results:** DataTable with event-specific columns (varies by query type)  
**No caching:** Event data only; entity objects are not loaded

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
> - Prefer preloading the needed entities first with an `EntityConfigurationQuery` scoped to your target set (for example, doors or cardholders). After that, `GetEntity(guid)` is a cache hit. See [Entity search queries](platform-sdk-report-manager.md#entity-search-queries).
> - If you only need identifiers or event fields, read the values directly from the result rows and avoid resolving entities.

#### Resolving entities from activity results

Activity results contain entity GUIDs but do not load entities into cache. To efficiently resolve entities from large activity result sets, use one of these patterns:

**Inefficient pattern (avoid):**

```csharp
// ❌ Fetches from Directory per row
foreach (DataRow row in activityResults.Data.Rows)
{
    Guid cardholderGuid = row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName);
    Cardholder ch = engine.GetEntity<Cardholder>(cardholderGuid); // Directory query if not cached
    Console.WriteLine($"{ch.FirstName} {ch.LastName}");
}
```

**Efficient pattern: Batch-load specific entities**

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
entityQuery.EntityGuids.AddRange(uniqueCardholderGuids);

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
> When using `EntityGuids` with no other filters (no `EntityTypeFilter`, `Name`, `Description`, `LogicalId`, `Owner`, or `CustomFields`), the query bypasses the Directory search and uses a direct prefetch path. This optimization requires either `DownloadAllRelatedData = false` or both `DownloadAllRelatedData = true` and `StrictResults = true`. The optimization does not apply when `GuidsOnly = true`. For large GUID sets (over 500-1000), batch into multiple queries to avoid overloading the request.

**Batching large GUID sets:**

```csharp
const int batchSize = 500;

for (int i = 0; i < uniqueCardholderGuids.Count; i += batchSize)
{
    var batch = uniqueCardholderGuids.Skip(i).Take(batchSize).ToList();
    
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityGuids.AddRange(batch);
    
    await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
}

// All entities now cached; process activity results
```

**Using GuidsOnly for counting or GUID collection**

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

Filtering options vary by query type (for example, `TimeRange` for time-based queries, entity targets, event types, and query-specific properties). See the Query Reference for per-query filter properties. Use `IncludedExpansionEntities` to filter by area membership and traverse the entity hierarchy; see [About entity expansion](#about-entity-expansion).

## Creating and Executing Queries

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

### Using QueryAsync

For queries with `ReportWorkflow.Report` or `ReportWorkflow.LicensePlateManagement` workflows, use `ReportManager.QueryAsync()` with modern async/await and cancellation support.

#### Understanding ReportQueryAsyncResult

`QueryAsync` returns a `ReportQueryAsyncResult` object that contains all query results and completion metadata. Unlike `BeginQuery`/`EndQuery` which streams results through callbacks, `QueryAsync` collects all results and returns them together when the query completes.

**ReportQueryAsyncResult structure:**

```csharp
public class ReportQueryAsyncResult
{
    // Query completion metadata
    public IReportQueryCompletedEventArgs CompletionResult { get; }
    
    // List of result chunks (usually contains one chunk)
    public List<IReportQueryResultReceivedEventArgs> Results { get; }
}
```

**CompletionResult** contains query metadata:
- `IsSuccessful`: Whether the query completed successfully
- `Error`: Error code if the query failed (`ReportError` enum)
- `ErrorSeverity`: Severity level of the error (`Severity` enum)
- `TotalQueryResult`: Total number of result rows across all chunks
- `MessageId`: Internal message identifier
- `QueryGuid`: Unique identifier for this query execution
- `SubResults`: Results from federated sub-queries if querying across multiple systems

**Results** is a list of result chunks. Each chunk (`IReportQueryResultReceivedEventArgs`) contains:
- `ResultContainer`: Contains the actual data (`ResultContainer.DataSet.Tables[0]`)
- `Progress`: Progress percentage for this source (0-100)
- `ProgressState`: State of this chunk (`Success`, `Error`, or `Timeout`)
- `QueryResultSource`: GUID identifying the source that produced this chunk
- `MessageId`: Internal message identifier
- `QueryId`: Query identifier

**ResultContainer** holds the actual query data:
- `DataSet`: ADO.NET DataSet containing result tables
- `Count`: Number of rows in this result chunk

#### Why Results is a list

The `Results` property is a list because federated queries can return results from multiple systems. Each system sends its results as a separate chunk. However, for most queries against a single Security Center system, `Results` contains only one chunk.

**Single system (typical case):**
```csharp
ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);

// Results typically contains one chunk
if (result.Results.Any())
{
    DataTable table = result.Results[0].ResultContainer.DataSet.Tables[0];
    foreach (DataRow row in table.Rows)
    {
        // Process each result row
    }
}
```

**Multiple systems (federated):**
```csharp
ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);

// Each system returns a separate result chunk
foreach (var chunk in result.Results)
{
    Guid sourceSystem = chunk.QueryResultSource;
    DataTable table = chunk.ResultContainer.DataSet.Tables[0];
    
    Console.WriteLine($"Results from {sourceSystem}: {table.Rows.Count} rows");
    
    foreach (DataRow row in table.Rows)
    {
        // Process results from this system
    }
}
```

#### Complete example

```csharp
var query = (CustomQuery)engine.ReportManager.CreateReportQuery(ReportType.Custom);
query.CustomReportGuid = customReportId;
query.MaximumResultCount = 1000;

using var cts = new CancellationTokenSource();

try
{
    ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, cts.Token);
    
    // Check completion status
    if (!result.CompletionResult.IsSuccessful)
    {
        Console.WriteLine($"Query failed: {result.CompletionResult.Error}");
        return;
    }
    
    // Process results
    if (result.Results.Any())
    {
        foreach (var chunk in result.Results)
        {
            if (chunk.ProgressState == ReportQueryResultProgressState.Error)
            {
                Console.WriteLine($"Error from source {chunk.QueryResultSource}");
                continue;
            }
            
            DataTable table = chunk.ResultContainer.DataSet.Tables[0];
            Console.WriteLine($"Received {table.Rows.Count} rows from {chunk.QueryResultSource}");
            
            foreach (DataRow row in table.Rows)
            {
                // Access columns by name or index
                Guid entityId = row.Field<Guid>("EntityGuid");
                string name = row.Field<string>("Name");
                DateTime timestamp = row.Field<DateTime>("Timestamp");
            }
        }
    }
    else
    {
        Console.WriteLine("Query returned no results");
    }
}
catch (OperationCanceledException)
{
    Console.WriteLine("Query cancelled");
}
catch (SdkException ex) when (ex.Error == SdkError.InvalidOperation)
{
    Console.WriteLine("QueryAsync not supported for this query type");
}
```

**Supported query types:**

Queries with `ReportWorkflow.Report`:
- `DoorActivityQuery` (`DoorActivity`)
- `AreaActivityQuery` (`AreaActivity`)
- `ZoneActivityQuery` (`ZoneActivity`)
- `CardholderActivityQuery` (`CardholderActivity`)
- `CredentialActivityQuery` (`CredentialActivity`)
- `TimeAttendanceQuery` (`TimeAttendanceActivity`)
- `IntrusionAreaActivityQuery` (`IntrusionAreaActivity`)
- `CustomQuery` (`Custom`)
- `AssetEventQuery` (`AssetEvent`)
- `AssetAreaPresenceQuery` (`AssetAreaPresence`)
- `HealthEventQuery` (`HealthEvents`)
- `VisitorActivityQuery` (`VisitorActivity`)
- `HealthStatisticsQuery` (`HealthStatistics`)
- `ElevatorActivityQuery` (`ElevatorActivity`)
- `CameraConfigurationQuery` (`CameraConfiguration`)
- `AccessControlUnitQuery` (`AccessControlUnitActivity`)
- `IntrusionUnitQuery` (`IntrusionUnitActivity`)
- `UnusedCardholderQuery` (`UnusedCardholders`)
- `UnusedCredentialQuery` (`UnusedCredentials`)
- `AuditTrailQuery` (`AuditTrailsReport`)
- `ActivityTrailsQuery` (`ActivityTrailsReport`)
- `RecordFusionQuery` (`RecordFusion`)
- `ListRecordFusionProvidersQuery` (`ListRecordFusionProviders`)
- `RecordExtendedFieldQuery` (`RecordFusionExtendedField`)
- `RecordFusionTextQuery` (`RecordFusionTextSearch`)
- `RecordFusionRecordByIdQuery` (`RecordsById`)
- `HardwareInventoryQuery` (`HardwareInventoryReport`)
- `AccessControlRawEventQuery` (`AccessControlRawEvent`)
- `ExecuteSavedTaskReportQuery` (`ExecuteSavedTask`)
- `UsedCardholderQuery` (`UsedCardholders`)
- `UsedCredentialQuery` (`UsedCredentials`)

Queries with `ReportWorkflow.LicensePlateManagement`:
- `ReadQuery` (`LprRead`)
- `HitQuery` (`LprHit`)
- `PatrollerPositionQuery` (`PatrollerPositions`)
- `LpmDailyUsageQuery` (`LpmDailyUsage`)
- `LpmLoginRecorderPerPatrollerQuery` (`LpmLoginRecorderPerPatroller`)
- `LpmReadsHitsStatsPerDayQuery` (`LpmReadsHitsStatsPerDay`)
- `ReadByIdQuery` (`LprReadById`)
- `HitByIdQuery` (`LprHitById`)
- `ParkingOccupancyQuery` (`ParkingZoneOccupancy`)
- `InventoryQuery` (`Inventory`)
- `ParkingSessionQuery` (`ParkingSession`)
- `ParkingSessionByIdQuery` (`ParkingSessionById`)
- `ParkingZoneActivityQuery` (`ParkingZoneActivity`)
- `LpmImageReportQuery` (`LpmImage`)

`QueryAsync` returns a `ReportQueryAsyncResult` containing:
- `CompletionResult`: Query completion status and metadata
- `Results`: List of result chunks received from the server

> [!IMPORTANT]
> `QueryAsync` only supports queries with `ReportWorkflow.Report` or `ReportWorkflow.LicensePlateManagement` workflows. Using it with other query types throws a `SdkException` with `SdkError.InvalidOperation`. For all other queries, use the `BeginQuery`/`EndQuery` pattern.

## Filter Behavior

**All query filters are combined using AND logic.** When you set multiple filter properties, the query returns only results that match ALL specified criteria.

```csharp
var query = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);

// These filters are combined with AND - results must match ALL conditions:
query.LastName = "Smith";                           // AND
query.AccessStatus.Add(CardholderState.Active);     // AND
query.CardholderGroupIds.Add(employeesGroupGuid);   // Must be active Smith in employees group
```

### Collection-Based Filters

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

### How TooManyResults Detection Works

The server internally requests `MaximumResultCount + 1` results. If more results exist than the requested limit:
1. The server detects that `ResultCount > MaximumResultCount`
2. The extra rows are trimmed from the result set
3. A `ReportError.TooManyResults` warning is returned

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

## Query Result Properties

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

## Common Base Properties

All queries inherit from `ReportQuery`:

| Property | Type | Description |
|----------|------|-------------|
| `MaximumResultCount` | `int` | Maximum number of results |
| `QueryTimeout` | `int` | Timeout in milliseconds (default: 180000) |
| `TimeRange` | `TimeRange` | Time-based filtering |
| `CustomFields` | `ICollection<CustomFieldFilter>` | Custom field filters |
| `SortOrder` | `OrderByType` | Result ordering |
| `IncludedExpansionEntities` | `Collection<Guid>` | Area GUIDs to include (expands hierarchy) |
| `ExcludedExpansionEntities` | `Collection<Guid>` | Area GUIDs to exclude from results |

### About entity expansion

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

---

## Query Reference

For detailed documentation of all query types, filters, and result schemas, see [ReportManager Query Reference](platform-sdk-report-manager-query-reference).
