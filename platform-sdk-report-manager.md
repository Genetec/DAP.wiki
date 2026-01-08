# About the ReportManager

The `ReportManager` is the primary API for querying data from Security Center. Access it through the Engine:

```csharp
ReportManager reportManager = engine.ReportManager;
```

## Understanding query types

The ReportManager supports three distinct categories of queries based on output type.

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

The `sourceTimeZone` overload applies only to time‑range queries. Quick rule of thumb: `null` = interpret your `TimeRange` as UTC; non‑null = interpret as device‑local time. See Time zone handling for details and examples.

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

**Result sizing:** Use `Page`, `PageSize`, and `MaximumResultCount`. See [Pagination](#pagination) for overlap handling.

**Filtering:** Entity type, name, description, custom fields, logical ID, owner. No event-based time filtering.

**Cache scope:** Set `DownloadAllRelatedData = true` to cache entities and their relationships (slower query, more complete cache). Use `DownloadAllRelatedData = false` (default) to cache basic entity data only (faster query, but accessing some properties may trigger additional queries).

> [!NOTE]
> For details on cache behavior and management, see [About the entity cache](platform-sdk-entity-cache.md). For query examples and filter options, see [Searching and Querying Entities](platform-sdk-entities.md#searching-and-querying-entities).

### Activity and event queries

Activity and event queries retrieve historical timestamped event data from a specified time range. These queries do not load entities into the cache.

Returns a DataTable with multiple columns including timestamps and event-specific data. Results are historical event records.

**Required filter:** All activity and event queries require a `TimeRange` filter.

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

##### Queries that ignore `sourceTimeZone`

These query types do not use the `sourceTimeZone` parameter because they either don't have `TimeRange` filters or use different time handling:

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

Activity results contain entity GUIDs but don't load entities into cache. To efficiently resolve entities from large activity result sets, use one of these patterns:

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

**Result sizing:** Use `MaximumResultCount` only. Server returns `TooManyResults` if data exceeds limit. See [MaximumResultCount and TooManyResults](#maximumresultcount-and-toomanyresults).

**Filtering:** `TimeRange` (required), entity targets (e.g., doors, cardholders), event types, and query-specific filters. Supports hierarchy expansion via `IncludedExpansionEntities` to resolve areas and children.

### Other report queries

Other report queries retrieve specialized data including incidents, statistics, record lookups, video sequences, and inventory. These queries do not load entities into the cache.

Returns a DataTable with query-specific columns. Structure varies by query type.

#### Available query types

| Category | Query Types |
|----------|-------------|
| **Incidents** | `IncidentSdkQuery` |
| **Visitors** | `VisitorQuery` |
| **Unused Entities** | `UnusedCardholderQuery`, `UnusedCredentialQuery` |
| **Health Statistics** | `HealthStatisticsQuery` |
| **Hardware** | `HardwareInventoryQuery` |
| **Assets** | `AssetAreaPresenceQuery` |
| **Records** | `RecordFusionQuery`, `RecordExtendedFieldQuery`, `RecordFusionTextQuery`, `RecordFusionRecordByIdQuery` |
| **Video Sequences and Files** | `SequenceQuery`, `MotionQuery`, `VideoFileQuery`, `VideoThumbnailQuery` |
| **Video Administration** | `CameraConfigurationQuery`, `CameraIntegrityQuery`, `ArchiverStatisticsQuery`, `ArchiveTransferQuery` |
| **LPM Reports and Lookups** | `ReadByIdQuery`, `HitByIdQuery`, `ParkingSessionByIdQuery`, `LpmDailyUsageQuery`, `LpmReadsHitsStatsPerDayQuery`, `ParkingOccupancyQuery`, `InventoryQuery` |
| **Custom** | `CustomQuery`, `ExecuteSavedTaskReportQuery` |

**Result sizing:** Use `MaximumResultCount` where supported. Query-specific properties control result limits and pagination behavior.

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

## Entity Configuration Queries

These queries search for entities and load them into the Engine's entity cache. Results return entity GUIDs; use `Engine.GetEntity()` to access the entity objects.

> [!NOTE]
> All Entity Configuration queries support pagination using the `Page` and `PageSize` properties.

### Pagination

**Pagination is only available for Entity Configuration queries:**
- `EntityConfigurationQuery`
- `CardholderConfigurationQuery`
- `CredentialConfigurationQuery`
- `UserConfigurationQuery`
- `UserGroupConfigurationQuery`
- `AccessRuleConfigurationQuery`
- `CustomEntityConfigurationQuery`

**Activity/Event queries do NOT support pagination.** For these queries, use `MaximumResultCount` and `TimeRange` to limit results.

#### Pagination Pattern

The pagination mechanism uses an **overlap pattern** to detect additional pages:

1. Set `PageSize` to the number of results you want per page
2. Set `Page` starting at 1
3. Execute the query
4. Check `results.Data.Rows.Count` to determine if more pages exist
5. Increment `Page` and repeat until results are exhausted

> [!IMPORTANT]
> When more pages exist, the query may return up to `PageSize + 1` results. The boundary row can overlap with the next page.
> - Handle potential overlap by using `Take(query.PageSize)` to limit each page, or aggregate into a `HashSet<Guid>` to deduplicate across pages
> - When you receive `PageSize` or fewer results, you've reached the last page
> - Use `results.Data.Rows.Count > query.PageSize` or `results.Data.Rows.Count >= query.PageSize` as your loop condition depending on whether you want to handle overlap explicitly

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

### Result Schema (All Configuration Queries)

| Column | Type | Description |
|--------|------|-------------|
| Guid | `System.Guid` | Entity unique identifier |

### EntityConfigurationQuery

**ReportType:** `EntityConfiguration`
General-purpose entity search.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `EntityTypeFilter` | `EntityTypeCollection` | Entity types to query |
| `EntityGuids` | `Collection<Guid>` | Specific entity GUIDs |
| `CustomEntityTypes` | `Collection<Guid>` | Custom entity type GUIDs |
| `Name` | `string` | Entity name filter |
| `NameSearchMode` | `StringSearchMode` | Name matching mode |
| `Description` | `string` | Description filter |
| `DescriptionSearchMode` | `StringSearchMode` | Description matching mode |
| `LogicalId` | `int?` | Logical ID filter |
| `Owner` | `Guid` | Owner/external system GUID |
| `Page` | `int` | Page number |
| `PageSize` | `int` | Results per page |
| `DownloadAllRelatedData` | `bool` | Download all properties, memberships, and related entities |
| `StrictResults` | `bool` | Exclude related entities from the result DataTable |
| `GuidsOnly` | `bool` | Return only GUIDs (faster) |

### CardholderConfigurationQuery

**ReportType:** `CardholderConfiguration`

Search for cardholders with access control-specific filters.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `FirstName` | `string` | First name filter |
| `FirstNameSearchMode` | `StringSearchMode` | First name matching mode |
| `FirstNameOrder` | `OrderByType` | First name sort order |
| `LastName` | `string` | Last name filter |
| `LastNameSearchMode` | `StringSearchMode` | Last name matching mode |
| `LastNameOrder` | `OrderByType` | Last name sort order |
| `FullName` | `string` | Full name (FirstName + LastName) filter |
| `FullNameSearchMode` | `StringSearchMode` | Full name matching mode |
| `Email` | `string` | Email filter |
| `EmailSearchMode` | `StringSearchMode` | Email matching mode |
| `MobilePhoneNumber` | `string` | Mobile phone filter |
| `MobilePhoneNumberSearchMode` | `StringSearchMode` | Mobile phone matching mode |
| `CardholderGroupIds` | `List<Guid>` | Cardholder groups to search in |
| `AccessStatus` | `ICollection<CardholderState>` | Filter by status (Active, Inactive, Expired) |
| `ActivationTimeRange` | `TimeRange` | Activation date range |
| `ExpirationTimeRange` | `TimeRange` | Expiration date range |
| `VisitorsOnly` | `bool?` | `true` = visitors only, `false` = cardholders only, `null` = both |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Sharing criteria filter |

### CredentialConfigurationQuery

**ReportType:** `CredentialConfiguration`

Search for credentials.

Inherits all `EntityConfigurationQuery` filters, plus:

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `UniqueIds` | `CredentialUniqueIdCollection` | Credential unique IDs to search for |
| `FormatType` | `List<Guid>` | Credential format GUIDs to filter by |
| `UnassignedOnly` | `bool` | `true` = unassigned only, `false` = assigned only |
| `MobileCredentialOnly` | `bool?` | `true` = mobile only, `false` = exclude mobile, `null` = both |
| `MobileStatus` | `List<MobileStatus>` | Filter by mobile credential status |
| `ProfileReference` | `string` | Profile reference filter |

### UserConfigurationQuery

**ReportType:** `UserReport`

Search for Security Center users.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `FirstName` | `string` | First name filter |
| `FirstNameSearchMode` | `StringSearchMode` | First name matching mode |
| `FirstNameOrder` | `OrderByType` | First name sort order |
| `LastName` | `string` | Last name filter |
| `LastNameSearchMode` | `StringSearchMode` | Last name matching mode |
| `LastNameOrder` | `OrderByType` | Last name sort order |
| `Email` | `string` | Email filter |
| `EmailSearchMode` | `StringSearchMode` | Email matching mode |
| `UserGroupIds` | `List<Guid>` | User groups to search in |
| `GroupRecursive` | `bool` | Search groups recursively |
| `Status` | `ICollection<UserStatus>` | Filter by status (Activated, Deactivated) |
| `SecurityLevelLowerBound` | `int` | Minimum security level |
| `SecurityLevelLowerBoundOperator` | `FieldRangeType` | Lower bound operator |
| `SecurityLevelUpperBound` | `int` | Maximum security level |
| `SecurityLevelUpperBoundOperator` | `FieldRangeType` | Upper bound operator |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Sharing criteria filter |

### UserGroupConfigurationQuery

**ReportType:** `UserGroupReport`

Search for user groups.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Email` | `string` | Email filter |
| `EmailSearchMode` | `StringSearchMode` | Email matching mode |
| `UserGroupIds` | `List<Guid>` | Parent user groups to search in |
| `GroupRecursive` | `bool` | Search groups recursively |
| `Status` | `ICollection<UserStatus>` | Filter by status |
| `SecurityLevelLowerBound` | `int` | Minimum security level |
| `SecurityLevelLowerBoundOperator` | `FieldRangeType` | Lower bound operator |
| `SecurityLevelUpperBound` | `int` | Maximum security level |
| `SecurityLevelUpperBoundOperator` | `FieldRangeType` | Upper bound operator |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Sharing criteria filter |

### AccessRuleConfigurationQuery

**ReportType:** `AccessRuleConfiguration`

Search for access rules.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `AccessRuleType` | `AccessRuleType` | Type of access rule |

### CustomEntityConfigurationQuery

**ReportType:** `CustomEntityConfiguration`

Search for custom entities. Inherits from `EntityConfigurationQuery`.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `StateFlagFilters` | `List<int>` | State flag filters to apply |
| `StatusFlagFilters` | `List<int>` | Status flag filters to apply |
| `LastCustomEntityUpdateTimeRange` | `TimeRange` | Filter by last update time |

> [!NOTE]
> Supports pagination like other configuration queries.

---

## Access Control Activity Queries

These queries retrieve historical access control events. They share a common result schema.

### Querying all entities

Several query types support querying all entities of a specific type using the `SystemConfiguration.SystemConfigurationGuid` constant. There are two ways to use this:

**Method 1: Add to the entity collection directly**

Add `SystemConfiguration.SystemConfigurationGuid` to the query's entity collection (like `Doors`, `Areas`, `Elevators`):

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.TimeRange.SetTimeRange(DateTime.Now.AddDays(-7), DateTime.Now);

// Query all doors in the system
query.Doors.Add(SystemConfiguration.SystemConfigurationGuid);

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
```

**Method 2: Add to IncludedExpansionEntities**

Alternatively, add it to `IncludedExpansionEntities` for the same effect:

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.TimeRange.SetTimeRange(DateTime.Now.AddDays(-7), DateTime.Now);

// Query all doors using expansion
query.IncludedExpansionEntities.Add(SystemConfiguration.SystemConfigurationGuid);

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
```

Both methods produce the same results. Use Method 1 when querying all entities of a type, and use Method 2 when combining with area-based filtering.

#### Supported query types

This pattern works with the following query types:

| Query Type | Property | Effect |
|------------|----------|--------|
| `DoorActivityQuery` | `Doors` | Query all doors |
| `AreaActivityQuery` | `Areas` | Query all areas |
| `ElevatorActivityQuery` | `Elevators` | Query all elevators |
| `ZoneActivityQuery` | `Zones` | Query all zones |
| `CardholderActivityQuery` | `Cardholders` | Query all cardholders |
| `CredentialActivityQuery` | `Credentials` | Query all credentials |
| `VisitorActivityQuery` | `Visitors` | Query all visitors |
| `IntrusionAreaActivityQuery` | `IntrusionAreas` | Query all intrusion areas |
| `AssetAreaPresenceQuery` | `Areas` | Query all areas for asset presence |

For `DoorActivityQuery`, you can also add an Area GUID to the `Doors` collection to query all doors within that area. Similarly, `IntrusionAreaActivityQuery` accepts Area GUIDs to query all intrusion areas attached to that area.

### Filtering by area

Access control and intrusion detection activity queries support entity expansion using `IncludedExpansionEntities` and `ExcludedExpansionEntities`. See [About entity expansion](#about-entity-expansion) for details on how entity expansion works.

### Result Schema (Access Control Activity)

| Column | Type | Description |
|--------|------|-------------|
| Timestamp | `DateTime` | Event time (UTC) |
| EventType | `int` | Event type code |
| UnitGuid | `Guid` | Access control unit |
| DeviceGuid | `Guid` | Device (reader, input) |
| APGuid | `Guid` | Access point (door side) |
| SourceGuid | `Guid` | Source entity |
| CredentialGuid | `Guid` | Primary credential |
| CardholderGuid | `Guid` | Cardholder |
| Credential2Guid | `Guid` | Secondary credential |
| TimeZone | `string` | Event timezone |
| OccurrencePeriod | `int` | Offline period type |
| AccessPointGroupGuid | `Guid` | Door or area |
| CustomEventMessage | `string` | Custom event description |

### Common Filters (Access Control Activity)

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `TimeRange` | `TimeRange` | Event time range |
| `Events` | `Collection<EventType>` | Event types to include |
| `CustomEvents` | `Collection<int>` | Custom event IDs |
| `QueryEntities` | `Collection<Guid>` | Entities to query |
| `OfflinePeriodTypes` | `ICollection<OfflinePeriodType>` | Offline period filter |
| `AccessDecisionAuthorities` | `ICollection<AccessDecisionAuthority>` | Decision authority filter |

### DoorActivityQuery

**ReportType:** `DoorActivity`

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Doors` | `Collection<Guid>` | Door GUIDs, Area GUIDs (to query doors in that area), or `SystemConfiguration.SystemConfigurationGuid` (all doors) |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| `Timestamp` | `DateTime` | Event timestamp (UTC) |
| `EventType` | `int` | Event type code |
| `UnitGuid` | `Guid` | Access control unit GUID |
| `DeviceGuid` | `Guid` | Device GUID |
| `APGuid` | `Guid` | Access point (door) GUID |
| `SourceGuid` | `Guid` | Source entity GUID |
| `CredentialGuid` | `Guid` | Credential GUID |
| `CardholderGuid` | `Guid` | Cardholder GUID |
| `Credential2Guid` | `Guid` | Second credential GUID (for dual card readers) |
| `AccessPointGroupGuid` | `Guid` | Access point group GUID |
| `TimeZone` | `string` | Timezone identifier |
| `OccurrencePeriod` | `int` | Offline period type |
| `CustomEventMessage` | `string` | Custom event message text |

### AreaActivityQuery

**ReportType:** `AreaActivity`

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Areas` | `Collection<Guid>` | Area GUIDs or `SystemConfiguration.SystemConfigurationGuid` (all areas) |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| `Timestamp` | `DateTime` | Event timestamp (UTC) |
| `EventType` | `int` | Event type code |
| `UnitGuid` | `Guid` | Access control unit GUID |
| `DeviceGuid` | `Guid` | Device GUID |
| `APGuid` | `Guid` | Access point GUID |
| `SourceGuid` | `Guid` | Source entity GUID |
| `CredentialGuid` | `Guid` | Credential GUID |
| `CardholderGuid` | `Guid` | Cardholder GUID |
| `Credential2Guid` | `Guid` | Second credential GUID |
| `AccessPointGroupGuid` | `Guid` | Access point group GUID |
| `TimeZone` | `string` | Timezone identifier |
| `OccurrencePeriod` | `int` | Offline period type |
| `CustomEventMessage` | `string` | Custom event message text |

### CardholderActivityQuery

**ReportType:** `CardholderActivity`

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Cardholders` | `Collection<Guid>` | Cardholder GUIDs |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| `Timestamp` | `DateTime` | Event timestamp (UTC) |
| `EventType` | `int` | Event type code |
| `UnitGuid` | `Guid` | Access control unit GUID |
| `DeviceGuid` | `Guid` | Device GUID |
| `APGuid` | `Guid` | Access point GUID |
| `SourceGuid` | `Guid` | Source entity GUID |
| `CredentialGuid` | `Guid` | Credential GUID |
| `CardholderGuid` | `Guid` | Cardholder GUID |
| `Credential2Guid` | `Guid` | Second credential GUID |
| `AccessPointGroupGuid` | `Guid` | Access point group GUID |
| `TimeZone` | `string` | Timezone identifier |
| `OccurrencePeriod` | `int` | Offline period type |
| `CustomEventMessage` | `string` | Custom event message text |

### CredentialActivityQuery

**ReportType:** `CredentialActivity`

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Credentials` | `Collection<Guid>` | Credential GUIDs |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| `Timestamp` | `DateTime` | Event timestamp (UTC) |
| `EventType` | `int` | Event type code |
| `UnitGuid` | `Guid` | Access control unit GUID |
| `DeviceGuid` | `Guid` | Device GUID |
| `APGuid` | `Guid` | Access point GUID |
| `SourceGuid` | `Guid` | Source entity GUID |
| `CredentialGuid` | `Guid` | Credential GUID |
| `CardholderGuid` | `Guid` | Cardholder GUID |
| `Credential2Guid` | `Guid` | Second credential GUID |
| `AccessPointGroupGuid` | `Guid` | Access point group GUID |
| `TimeZone` | `string` | Timezone identifier |
| `OccurrencePeriod` | `int` | Offline period type |
| `CustomEventMessage` | `string` | Custom event message text |

### ElevatorActivityQuery

**ReportType:** `ElevatorActivity`

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Elevators` | `Collection<Guid>` | Elevator GUIDs or `SystemConfiguration.SystemConfigurationGuid` (all elevators) |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| `Timestamp` | `DateTime` | Event timestamp (UTC) |
| `EventType` | `int` | Event type code |
| `UnitGuid` | `Guid` | Access control unit GUID |
| `DeviceGuid` | `Guid` | Device GUID |
| `APGuid` | `Guid` | Access point GUID |
| `SourceGuid` | `Guid` | Source entity GUID |
| `CredentialGuid` | `Guid` | Credential GUID |
| `CardholderGuid` | `Guid` | Cardholder GUID |
| `Credential2Guid` | `Guid` | Second credential GUID |
| `AccessPointGroupGuid` | `Guid` | Access point group GUID |
| `TimeZone` | `string` | Timezone identifier |
| `OccurrencePeriod` | `int` | Offline period type |
| `CustomEventMessage` | `string` | Custom event message text |

### ZoneActivityQuery

**ReportType:** `ZoneActivity`

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Zones` | `Collection<Guid>` | Zone GUIDs or `SystemConfiguration.SystemConfigurationGuid` (all zones) |

#### Result Columns

Includes the common Access Control result schema plus:

| Column | Type | Description |
|--------|------|-------------|
| EventId | `int` | Zone event ID |
| TimeStampUtc | `DateTime` | Event time (UTC) |
| TimeStampLocal | `DateTime` | Event time (local) |
| TimeZoneId | `string` | Timezone ID |
| ZoneId | `Guid` | Zone entity GUID |
| OfflinePeriod | `int` | Offline period type |

### VisitorActivityQuery

**ReportType:** `VisitorActivity`

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Visitor` | `Guid` | Visitor entity GUID |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| `Timestamp` | `DateTime` | Event timestamp (UTC) |
| `EventType` | `int` | Event type code |
| `UnitGuid` | `Guid` | Access control unit GUID |
| `DeviceGuid` | `Guid` | Device GUID |
| `APGuid` | `Guid` | Access point GUID |
| `SourceGuid` | `Guid` | Source entity GUID |
| `CredentialGuid` | `Guid` | Credential GUID |
| `CardholderGuid` | `Guid` | Cardholder GUID |
| `Credential2Guid` | `Guid` | Second credential GUID |
| `AccessPointGroupGuid` | `Guid` | Access point group GUID |
| `TimeZone` | `string` | Timezone identifier |
| `OccurrencePeriod` | `int` | Offline period type |
| `CustomEventMessage` | `string` | Custom event message text |

### AccessControlUnitQuery

**ReportType:** `AccessControlUnitActivity`

Query events from access control units such as unit connected/disconnected and hardware tamper events.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Units` | `Collection<Guid>` | Access control unit GUIDs |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| `Timestamp` | `DateTime` | Event timestamp (UTC) |
| `EventType` | `int` | Event type code |
| `UnitGuid` | `Guid` | Access control unit GUID |
| `DeviceGuid` | `Guid` | Device GUID |
| `APGuid` | `Guid` | Access point GUID |
| `SourceGuid` | `Guid` | Source entity GUID |
| `CredentialGuid` | `Guid` | Credential GUID |
| `CardholderGuid` | `Guid` | Cardholder GUID |
| `Credential2Guid` | `Guid` | Second credential GUID |
| `AccessPointGroupGuid` | `Guid` | Access point group GUID |
| `TimeZone` | `string` | Timezone identifier |
| `OccurrencePeriod` | `int` | Offline period type |
| `CustomEventMessage` | `string` | Custom event message text |

### IntrusionAreaActivityQuery

**ReportType:** `IntrusionAreaActivity`

Query intrusion area activity events.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `IntrusionAreas` | `Collection<Guid>` | IntrusionArea GUIDs, Area GUIDs (to query intrusion areas in that area), or `SystemConfiguration.SystemConfigurationGuid` (all intrusion areas) |

```csharp
var query = (IntrusionAreaActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.IntrusionAreaActivity);
query.TimeRange.SetTimeRange(DateTime.Now.AddDays(-1), DateTime.Now);

// Query all intrusion areas in the system
query.IntrusionAreas.Add(SystemConfiguration.SystemConfigurationGuid);

// Or query intrusion areas within a specific area
query.IntrusionAreas.Add(buildingAreaGuid);

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
```

#### Result Schema

In addition to the common Access Control result schema, IntrusionAreaActivityQuery includes:

| Column | Type | Description |
|--------|------|-------------|
| Timestamp | `DateTime` | Event time (UTC) |
| EventType | `int` | Event type code |
| IntrusionAreaId | `Guid` | Intrusion area GUID |
| IntrusionUnitId | `Guid` | Intrusion unit GUID |
| DeviceId | `Guid` | Device GUID |
| SourceGuid | `Guid` | Source entity |
| TimeZoneId | `string` | Timezone ID |
| OccurrencePeriod | `int` | Offline period type |
| InitiatorId | `Guid` | User or cardholder who initiated the event |

### IntrusionUnitQuery

**ReportType:** `IntrusionUnitActivity`

Query intrusion unit activity events.

---

## Alarm Activity Query

**ReportType:** `AlarmActivity`

### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| InstanceID | `int` | Alarm instance ID |
| Alarm | `Guid` | Alarm entity GUID |
| TriggerEntity | `Guid` | Entity that triggered alarm |
| TriggerEvent | `int` | Triggering event type |
| TriggerTime | `DateTime` | Time triggered (UTC) |
| AckedTime | `DateTime` | Time acknowledged |
| AckedBy | `Guid` | User who acknowledged |
| CreationTime | `DateTime` | Alarm creation time |
| OfflinePeriod | `OfflinePeriodType` | Offline period |
| AckReason | `int` | Acknowledgement reason |
| ExternalInstanceID | `int` | External instance ID |
| InvestigatedBy | `Guid` | User who investigated |
| InvestigatedTime | `DateTime` | Investigation time |
| State | `byte` | Alarm state |
| Priority | `byte` | Alarm priority |
| DynamicContext | `string` | Dynamic context |

Additional tables: `DynamicAttachedEntities`, `DynamicUrls`, `Forwards`, `ForwardedTo`

### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Alarms` | `Collection<Guid>` | Alarm entity GUIDs |
| `InstanceId` | `int` | Specific instance ID |
| `States` | `Collection<AlarmState>` | Alarm states |
| `TriggeredTimeRange` | `TimeRange` | Trigger time range |
| `AcknowlegedTimeRange` | `TimeRange` | Acknowledgement time range |
| `InvestigatedTimeRange` | `TimeRange` | Investigation time range |
| `AckBy` | `Collection<Guid>` | Users who acknowledged |
| `AckReason` | `ICollection<AckReason>` | Acknowledgement reasons |
| `InvestigatedBy` | `Collection<Guid>` | Users who investigated |
| `TriggerEntities` | `ICollection<Guid>` | Triggering entities |
| `TriggerEvents` | `ICollection<EventType>` | Triggering event types |
| `DynamicContext` | `string` | Dynamic context filter |
| `User` | `Guid` | Recipient user |

> [!NOTE]
> `AlarmActivityQuery` does not support custom field filtering.

---

## Video Queries

All video queries inherit from `VideoQuery` and share common properties.

### Common Filters (All Video Queries)

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Cameras` | `Collection<Guid>` | Camera GUIDs to query |
| `TimeRange` | `TimeRange` | Time range filter |
| `MaximumResultCount` | `int` | Maximum results to return |

### SequenceQuery

**ReportType:** `VideoSequence`

Query video recording sequences.

> [!NOTE]
> Sequence query results are not influenced by the security level of the user, meaning it will include results when the camera was blocked. To query blocking video events, see `BlockingVideoEventQuery`.

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera GUID |
| ArchiveSourceGuid | `Guid` | Archive source GUID |
| StartTime | `DateTime` | Sequence start (UTC) |
| EndTime | `DateTime` | Sequence end (UTC) |
| Capabilities | `uint` | Sequence capabilities |
| TimeZone | `string` | Device timezone |
| EncoderGuid | `Guid` | Video unit GUID |
| UsageGuid | `Guid` | Usage GUID |
| OriginGuid | `Guid` | Origin GUID |
| MediaTypeGuid | `Guid` | Media type GUID |
| OriginType | `int` | Origin type |

### Video Event Queries

The following queries inherit from `VideoEventQuery` and share a common result schema.

#### Result Schema (Video Events)

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera GUID |
| ArchiveSourceGuid | `Guid` | Archive source GUID |
| EventTime | `DateTime` | Event time (UTC) |
| EventType | `uint` | Event type |
| Value | `uint` | Event value |
| Notes | `string` | Event notes |
| XMLData | `string` | Additional XML data |
| Capabilities | `uint` | Capabilities |
| TimeZone | `string` | Device timezone |
| Thumbnail | `byte[]` | Thumbnail image data |

#### Common Video Event Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Events` | `Collection<EventType>` | Event types to include |

### BookmarkEventQuery

**ReportType:** `Bookmark`

Query video bookmarks.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `DescriptionFilter` | `string` | Filter bookmarks by description |

### MotionQuery

**ReportType:** `VideoMotion`

Query motion detection data. Extends `SequenceQuery` and returns video sequences where motion was detected.

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `ConsecutivesFrames` | `int` | Number of consecutive frames required for motion detection |
| `MotionThreshold` | `int` | Motion threshold percentage required (0-100) |
| `TimeBetweenFrames` | `int` | Time between frames in milliseconds |
| `Mask` | `MotionMask` | Motion mask defining region of interest |

#### MotionMask Class

The `MotionMask` class defines a grid overlay for the camera image to specify which areas to analyze for motion:

```csharp
// Create a 10x10 mask covering the entire image
var mask = new MotionQuery.MotionMask(10, 10, true);

// Access mask dimensions and values
int width = mask.Width;
int height = mask.Height;
bool[] values = mask.Values;  // Array of width * height boolean values
```

### MotionEventQuery

**ReportType:** `MotionEvent`

Query motion events.

### RecordingEventQuery

**ReportType:** `RecordingEvent`

Query recording events.

### CameraEventQuery

**ReportType:** `CameraEvent`

Query camera events.

### FileDeletionEventQuery

**ReportType:** `FileDeletionEvent`

Query file deletion events.

### BlockingVideoEventQuery

**ReportType:** `BlockingVideoEvent`

Query blocking video events (when video was blocked due to security levels).

### VideoFileQuery

**ReportType:** `VideoFile`

Query video files.

### VideoThumbnailQuery

**ReportType:** `Thumbnail`

Query video thumbnails.

### CameraIntegrityQuery

**ReportType:** `CameraIntegrity`

Query camera integrity data.

### ArchiverEventQuery

**ReportType:** `ArchiverEvent`

Query archiver events.

### ArchiverStatisticsQuery

**ReportType:** `ArchiverStatisticsReport`

Query archiver statistics.

### ArchiveTransferQuery

**ReportType:** `ArchiveTransferReport`

Query archive transfer state.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `TransferGroupIds` | `Collection<Guid>` | Transfer group GUIDs to query |
| `OnlyActiveTransfers` | `bool` | Only return currently active transfers |
| `TotalDuration` | `TimeSpan` | Total query duration |
| `TimeRange` | `TimeRange` | Time range filter |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| TransferGroupId | `Guid` | Transfer group GUID |
| Name | `string` | Transfer group name |
| Type | `TransferGroupType` | Transfer type |
| Recurrence | `TimeSpan` | Recurrence interval |
| Status | `TransferStateStatus` | Current status |
| TransferredDataSize | `long` | Data size transferred |
| LastTransferStart | `DateTime` | Last transfer start time |
| LastTransferEnd | `DateTime` | Last transfer end time |
| LastTransferStatus | `TransferStateStatus` | Last transfer result |
| NextTransferStart | `DateTime` | Next scheduled transfer |
| ArchiveSourceGuid | `Guid` | Archive source GUID |

### TransferHistoryQuery

**ReportType:** `TransferHistoryReport`

Query archive transfer group attempts.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `TransferGroupsToQuery` | `List<Guid>` | Transfer group GUIDs to query |
| `ResultsTimeRange` | `DateTimeRange` | Time range for transfer attempts |
| `ResultsCount` | `int?` | Number of results per transfer group |
| `RowId` | `long?` | Specific database row ID to query |
| `TransferResultsFilter` | `List<TransferResult>` | Filter by transfer result status |
| `TransferTypeFilter` | `List<TransferType>` | Filter by transfer type |
| `TriggerReasonFilter` | `List<TriggerReason>` | Filter by trigger reason |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| TransferGroupId | `Guid` | Transfer group GUID |
| InitialStartTime | `DateTime` | Transfer start/trigger time |
| EndTransferTime | `DateTime` | Transfer end time |
| TriggerReason | `TriggerReason` | Why the transfer was triggered |
| TransferType | `TransferType` | Type of transfer |
| TransferResult | `TransferResult` | Result status |
| PartialFailure | `bool` | Whether transfer partially failed |
| RetryCount | `int` | Number of retry attempts |
| RowId | `long` | Database row ID (for pagination) |

### TransferHistoryDetailsQuery

**ReportType:** `TransferHistoryDetailsReport`

Query detailed transfer collection attempts for a specific transfer group.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `TransferGroupId` | `Guid` | Transfer group to query |
| `TransferAttemptIds` | `List<long>` | Specific transfer attempt IDs |
| `CollectionIds` | `List<Guid>` | Specific collection IDs to query |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| TransferGroupAttemptId | `long` | Transfer group attempt ID |
| CollectionId | `Guid` | Collection ID |
| TransferResult | `TransferStateStatus` | Transfer result status |
| ErrorCode | `TransferResultCode` | Error code if failed |
| TransferredDataSize | `long` | Bytes transferred |

---

## Audit and Activity Trails

### AuditTrailQuery

**ReportType:** `AuditTrailsReport`

Query audit trail records for entity modifications.

> [!NOTE]
> Does not support custom field filtering. Cannot query by both `QueryEntities` and `EntityTypes` simultaneously.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `QueryEntities` | `Collection<Guid>` | Entity GUIDs to query |
| `EntityTypes` | `Collection<EntityType>` | Entity types to query (mutually exclusive with QueryEntities) |
| `Users` | `Collection<Guid>` | Filter by users/roles who made modifications |
| `Applications` | `Collection<ApplicationType>` | Filter by source application type |
| `IncludedAreas` | `Collection<Guid>` | Area GUIDs to include (expands area hierarchy) |
| `ExcludedAreas` | `Collection<Guid>` | Area GUIDs to exclude from results |
| `AuditAttributes` | `Collection<Guid>` | Audit attribute (property) GUIDs to filter |
| `MaximumResultCount` | `int` | Maximum results |
| `TimeRange` | `TimeRange` | Time range filter |

Use `IncludedAreas` and `ExcludedAreas` to filter audit trails by area membership, similar to [entity expansion](#about-entity-expansion). Add `SystemConfiguration.SystemConfigurationGuid` to `IncludedAreas` to query audit trails for all entities.

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| Id | `int` | Audit trail ID |
| Guid | `Guid` | Entity GUID |
| ModificationTimestamp | `DateTime` | Modification time (UTC) |
| ModifiedBy | `Guid` | User/role who made the change |
| SourceApplicationGuid | `Guid` | Source application GUID |
| Name | `string` | Entity name |
| ModifiedByAsString | `string` | Modifier display name |
| SourceApplicationAsString | `string` | Source application display name |
| Machine | `string` | Machine name |
| SourceApplicationType | `ApplicationType` | Application type |
| OldValue | `string` | Previous value |
| NewValue | `string` | New value |
| CustomFieldId | `Guid` | Custom field ID (if applicable) |
| CustomFieldName | `string` | Custom field name (if applicable) |
| CustomFieldValueType | `CustomFieldValueType` | Custom field type |
| AuditTrailModificationType | `AuditTrailModificationType` | Type of modification |
| Type | `EntityType` | Entity type |
| Description | `string` | Modification description |
| Value | `string` | Serialized audit data |

### ActivityTrailsQuery

**ReportType:** `ActivityTrailsReport`

Query activity trails with detailed information about who performed actions and what was affected.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `ImpactedEntities` | `Collection<Guid>` | Entities affected by the activity |
| `ImpactedEntityTypes` | `Collection<EntityType>` | Entity types affected (mutually exclusive with ImpactedEntities) |
| `InitiatorEntities` | `Collection<Guid>` | Users/roles who initiated the activity |
| `InitiatorEntityTypes` | `Collection<EntityType>` | Entity types that initiated (User, Role only) |
| `Activities` | `Collection<ActivityType>` | Specific activity types to query |
| `Applications` | `Collection<ApplicationType>` | Filter by source application type |
| `Events` | `Collection<EventType>` | Event types (PTZ events only) |
| `Description` | `string` | Description filter |
| `IncludedAreas` | `Collection<Guid>` | Area GUIDs to include (expands area hierarchy) |
| `ExcludedAreas` | `Collection<Guid>` | Area GUIDs to exclude from results |
| `MaximumResultCount` | `int` | Maximum results |
| `TimeRange` | `TimeRange` | Time range filter |

Use `IncludedAreas` and `ExcludedAreas` to filter activity trails by area membership, similar to [entity expansion](#about-entity-expansion). Add `SystemConfiguration.SystemConfigurationGuid` to `IncludedAreas` to query activity trails for all entities.

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| InitiatorEntityId | `Guid` | Entity that initiated the activity |
| InitiatorEntityName | `string` | Initiator display name |
| InitiatorEntityType | `int` | Initiator entity type |
| InitiatorEntityTypeName | `string` | Initiator entity type display name |
| InitiatorEntityVersion | `string` | Initiator version |
| Description | `string` | Activity description |
| ActivityType | `int` | Activity type code |
| ActivityTypeName | `string` | Activity type display name |
| ImpactedEntityId | `Guid` | Entity affected by the activity |
| ImpactedEntityName | `string` | Impacted entity display name |
| ImpactedEntityType | `int` | Impacted entity type |
| ImpactedEntityTypeName | `string` | Impacted entity type display name |
| InitiatorMachineName | `string` | Machine where activity originated |
| InitiatorApplicationType | `int` | Source application type |
| InitiatorApplicationName | `string` | Source application display name |
| InitiatorApplicationVersion | `string` | Source application version |
| EventTimestamp | `DateTime` | Activity time (UTC) |

---

## Other Query Types

### VisitorQuery

**ReportType:** `Visitor`

Query visitor records.

### TimeAttendanceQuery

**ReportType:** `TimeAttendanceActivity`

Query if cardholders were in specific areas during a time range.

> [!NOTE]
> `MaximumResultCount` is not supported for this query (always returns -1).

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Areas` | `Collection<Guid>` | Area GUIDs to query |
| `Cardholders` | `Collection<Guid>` | Cardholder, CardholderGroup, or Visitor GUIDs |
| `DayStartOffset` | `TimeSpan` | Local day start time offset (default: midnight) |
| `TimeRange` | `TimeRange` | Time range to query |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| Date | `DateTime` | Date (local time) |
| CardholderGuid | `Guid` | Cardholder GUID |
| AreaGuid | `Guid` | Area GUID |
| TotalMinutes | `int` | Total minutes in area |
| FirstTimeIn | `DateTime` | First entry time |
| LastExitTime | `DateTime` | Last exit time |
| TotalMinutesInclusive | `int` | Total minutes (inclusive) |
| TimeZoneId | `string` | Timezone ID |

### IncidentSdkQuery

**ReportType:** `Incident`

Query incidents.

> [!NOTE]
> Does not support custom field filtering.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Guids` | `Collection<Guid>` | Specific incident GUIDs |
| `ReferenceGuids` | `Collection<Guid>` | Reference GUIDs |
| `CreationTimeRange` | `TimeRange` | Incident creation time range |
| `ModificationTimeRange` | `TimeRange` | Incident modification time range |
| `IncidentTimeRange` | `TimeRange` | Incident occurrence time range |
| `AlarmInstance` | `int` | Associated alarm instance |
| `EventType` | `int` | Event type filter |
| `Notes` | `string` | Notes filter |
| `NotesSearchMode` | `StringSearchMode` | Notes matching mode |
| `TopResult` | `int` | Maximum results |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| Guid | `Guid` | Incident instance GUID |
| IncidentTemplate | `Guid` | Incident template GUID |
| Data | `string` | Incident data |
| Note | `string` | Incident notes |
| CreatedBy | `Guid` | User who created |
| ModifiedBy | `Guid` | User who last modified |
| GuidReference | `string` | Reference GUID string |
| CreationTimestamp | `DateTime` | Creation time |
| ModificationTimestamp | `DateTime` | Last modification time |
| AlarmInstance | `int` | Associated alarm instance |
| EventType | `int` | Event type |
| IncidentTimestamp | `DateTime` | Incident occurrence time |
| Category | `string` | Incident category |
| AttachedData | `string` | Attached data |
| Title | `string` | Incident title |
| Latitude | `double` | Location latitude |
| Longitude | `double` | Location longitude |

### HealthEventQuery

**ReportType:** `HealthEvents`

Query system health events.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Sources` | `Collection<Guid>` | Source entity GUIDs (Application, Camera, Role, Server, Unit, etc.) |
| `ObserverEntities` | `Collection<Guid>` | Observer entity GUIDs |
| `HealthEvents` | `List<HealthEventType>` | Health event types to query |
| `EventSourceTypes` | `List<EventSourceType>` | Event source types |
| `Severities` | `List<HealthSeverity>` | Severity levels |
| `MachineName` | `string` | Machine name filter |
| `MachineNameSearchMode` | `StringSearchMode` | Machine name matching mode |
| `OnlyCurrentlyActiveEvents` | `bool` | Only retrieve active events (Error/Warning not recovered) |
| `MaximumResultCount` | `int` | Maximum results |
| `TimeRange` | `TimeRange` | Time range filter |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| HealthEventId | `int` | Health event type ID |
| EventSourceTypeId | `int` | Event source type ID |
| SourceEntityGuid | `Guid` | Source entity GUID |
| EventDescription | `string` | Event description |
| MachineName | `string` | Machine name |
| Timestamp | `DateTime` | Event time (UTC) |
| SeverityId | `int` | Severity level ID |
| ErrorNumber | `int` | Error number |
| Occurrence | `long` | Occurrence count |
| ObserverEntity | `Guid` | Observer entity GUID |

### HealthStatisticsQuery

**ReportType:** `HealthStatistics`

Query health statistics (uptime, MTTR, MTBF, availability).

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Sources` | `Collection<Guid>` | Source entity GUIDs (Application, IntrusionUnit, LprUnit, Role, Server, SystemConfiguration, Unit, VideoUnit) |
| `ObserverEntities` | `Collection<Guid>` | Observer entity GUIDs |
| `TimeRange` | `TimeRange` | Time range filter |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| FailureCount | `int` | Number of failures |
| RTPPacketLoss | `int` | RTP packet loss count |
| CalculationStatus | `int` | Availability calculation status |
| SourceEntityGuid | `Guid` | Source entity GUID |
| EventSourceType | `int` | Event source type ID |
| UnexpectedDowntime | `TimeSpan` | Unexpected downtime |
| ExpectedDowntime | `TimeSpan` | Expected downtime (maintenance) |
| Uptime | `TimeSpan` | Total uptime |
| Mttr | `float` | Mean Time To Repair |
| Mtbf | `float` | Mean Time Between Failures |
| Availability | `float` | Availability percentage |
| LastErrorTimestamp | `DateTime` | Last error time (UTC) |
| ObserverEntity | `Guid` | Observer entity GUID |
| LastSeenOnline | `DateTime` | Last seen online time (UTC) |

### HardwareInventoryQuery

**ReportType:** `HardwareInventoryReport`

Query hardware inventory for units (video, access control, LPR, intrusion).

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Entities` | `Collection<Guid>` | Specific entity GUIDs to query |
| `SourceTypes` | `Collection<HardwareUnitType>` | Unit types to include |
| `QueryControllers` | `bool` | Include access control controllers |
| `QueryExpanders` | `bool` | Include expander modules |
| `QueryLocksets` | `bool` | Include locksets |
| `QueryReaders` | `bool` | Include readers |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| UnitName | `string` | Unit name |
| UnitType | `EntityType` | Unit entity type |
| UnitManufacturer | `string` | Manufacturer |
| ProductType | `string` | Product/model type |
| Role | `Guid` | Managing role GUID |
| FirmwareVersion | `string` | Firmware version |
| IpAddress | `string` | IP address |
| PhysicalAddress | `string` | Physical/MAC address |
| TimeZone | `string` | Timezone |
| User | `string` | Username |
| PasswordStrength | `string` | Password strength |
| UpgradeStatus | `string` | Firmware upgrade status |

---

## Additional Query Types

### CustomQuery

**ReportType:** `Custom`

Execute custom queries (used by plugins and custom reports).

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `CustomReportId` | `Guid` | Custom report identifier |
| `QueryEntities` | `Collection<Guid>` | Entities to query |
| `FilterData` | `string` | Custom filter data (plugin-specific) |
| `EventTypes` | `ICollection<EventType>` | Event types to include |
| `CustomEvents` | `ICollection<int>` | Custom event IDs |
| `ExcludedExpansionEntities` | `ICollection<Guid>` | Entities to exclude |
| `TimeRange` | `TimeRange` | Time range filter |
| `MaximumResultCount` | `int` | Maximum results |

> [!NOTE]
> To propagate custom queries to federated systems, include the Federation role in `QueryEntities`. Result schema is defined by the custom report implementation.

### UnusedCardholderQuery

**ReportType:** `UnusedCardholders`

Query cardholders who have never used a credential (or not used within the time range).

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `TimeRange` | `TimeRange` | Time range to check for credential usage |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| Guid | `Guid` | Unused cardholder GUID |

### UnusedCredentialQuery

**ReportType:** `UnusedCredentials`

Query credentials that have never been used (or not used within the time range).

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `TimeRange` | `TimeRange` | Time range to check for credential usage |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| Guid | `Guid` | Unused credential GUID |

### AccessControlRawEventQuery

**ReportType:** `AccessControlRawEvent`

Query raw access control events from the EventStream database table. Supports position-based pagination for streaming large datasets.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `EventTypeFilter` | `ICollection<EventType>` | Event types to include |
| `InsertionStartTimeUtc` | `DateTime?` | Start of insertion time range (UTC) |
| `InsertionEndTimeUtc` | `DateTime?` | End of insertion time range (UTC) |
| `StartingAfterIndexes` | `ICollection<RawEventIndex>` | Resume from specific positions per Access Manager |
| `MaximumResultCount` | `int` | Maximum results (1-50000, default: 50000) |

#### RawEventIndex Structure

| Property | Type | Description |
|----------|------|-------------|
| `AccessManager` | `Guid` | Access Manager role GUID |
| `Position` | `long` | Position in EventStream DB |

#### Result Schema

| Column | Type | Description |
|--------|------|-------------|
| Position | `long` | Event position (for pagination) |
| AccessManagerGuid | `Guid` | Access Manager GUID |
| EventTimestamp | `DateTime` | Event time |
| InsertionTimestamp | `DateTime` | Database insertion time |
| EventType | `EventType` | Event type |
| UnitGuid | `Guid` | Access control unit |
| DeviceGuid | `Guid` | Device (reader, input) |
| AccessPointGuid | `Guid` | Access point (door side) |
| SourceGuid | `Guid` | Source entity |
| CredentialGuid | `Guid` | Primary credential |
| CardholderGuid | `Guid` | Cardholder |
| CredentialGuid2 | `Guid` | Secondary credential |
| TimeZone | `string` | Event timezone |
| OccurrencePeriod | `OfflinePeriodType` | Offline period type |
| AccessPointGroupGuid | `Guid` | Door or area |

### ExecuteSavedTaskReportQuery

**ReportType:** `ExecuteSavedTask`

Execute saved report tasks.

---

## LPR Queries

LPR (License Plate Recognition) queries retrieve data from the AutoVu system.

### ReadQuery

**ReportType:** `LprRead`

Query license plate reads.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Plates` | `Collection<string>` | License plates to search for |
| `PartialMatchPlates` | `bool` | If true, partial plate matching; if false, exact match |
| `SourceIds` | `ICollection<Guid>` | LPR units, Patrollers, or Devices |
| `ExcludedSourceIds` | `ICollection<Guid>` | Entities to exclude |
| `LprRuleIds` | `Collection<Guid>` | HotlistRule GUIDs |
| `PatrollerIds` | `Collection<Guid>` | Patroller GUIDs |
| `UserIds` | `Collection<Guid>` | User GUIDs |
| `UserGroupIds` | `Collection<Guid>` | User group GUIDs |
| `ReadIds` | `Collection<Guid>` | Specific read event GUIDs |
| `ImportedTimeRange` | `TimeRange` | Import time range filter |
| `Polygons` | `IEnumerable<Polygon>` | Geographic area filters |
| `RetrieveImagesOptions` | `RetrieveImagesOptions` | Which images to include |
| `AnnotationFieldFilters` | `Dictionary<string, string>` | Annotation field filters |
| `CustomFieldFilters` | `Dictionary<Guid, string>` | Custom field filters |
| `TimeRange` | `TimeRange` | Read time range |
| `MaximumResultCount` | `int` | Maximum results |
| `SortOrder` | `OrderByType` | Sort order by timestamp |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| ReadId | `Guid` | Read event GUID |
| Plate | `string` | License plate text |
| PlateState | `string` | Plate state/region |
| Timestamp | `DateTime` | Read time (local) |
| TimestampUtc | `DateTime` | Read time (UTC) |
| UnitId | `Guid` | LPR unit GUID |
| PatrollerId | `Guid` | Patroller GUID |
| X, Y | `double` | GPS coordinates |
| LprImage | `byte[]` | Plate image |
| ContextImage | `byte[]` | Context image |
| IsHit | `bool` | Whether this read triggered a hit |
| IsManualRead | `bool` | Manual read flag |
| IsProtected | `bool` | Protected from deletion |

### ReadByIdQuery

**ReportType:** `LprReadById`

Query a specific read by its ID. Same result schema as ReadQuery.

### HitQuery

**ReportType:** `LprHit`

Query license plate hits (when reads match hotlists, overtime rules, or permits).

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Plates` | `Collection<string>` | License plates to search for |
| `PartialMatchPlates` | `bool` | Partial vs exact matching |
| `SourceIds` | `ICollection<Guid>` | LPR units, Patrollers, or Devices |
| `ExcludedSourceIds` | `ICollection<Guid>` | Entities to exclude |
| `LprRuleIds` | `Collection<Guid>` | HotlistRule, OvertimeRule, or Permit GUIDs |
| `HitTypes` | `Collection<HitType>` | Hit type filter |
| `ReasonTypes` | `Collection<HitReason>` | Hit reason filter |
| `UserActions` | `Collection<HitUserAction>` | User action filter |
| `RejectReasons` | `Collection<string>` | Rejection reasons |
| `UserIds` | `Collection<Guid>` | User GUIDs |
| `UserGroupIds` | `Collection<Guid>` | User group GUIDs |
| `ImportedTimeRange` | `TimeRange` | Import time range filter |
| `Polygons` | `IEnumerable<Polygon>` | Geographic area filters |
| `Metadata` | `IEnumerable<KeyValuePair<string, string>>` | Metadata filters |
| `MetaFields` | `IEnumerable<MetaFieldFilter>` | Metafield filters |
| `RetrieveImagesOptions` | `RetrieveImagesOptions` | Which images to include |
| `TimeRange` | `TimeRange` | Hit time range |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| HitId | `Guid` | Hit GUID |
| LprRuleId | `Guid` | Matching rule GUID |
| HitType | `int` | Hit type (HitType enum) |
| ReasonType | `int` | Hit reason (HitReason enum) |
| UserActionType | `int` | User action taken |
| Timestamp | `DateTime` | Hit time |
| Read1* | various | First read data (plate, location, images, etc.) |
| Read2* | various | Second read data (for overtime hits) |
| IsProtected | `bool` | Protected from deletion |
| RejectReason | `string` | Rejection reason if rejected |

### HitByIdQuery

**ReportType:** `LprHitById`

Query a specific hit by its ID. Same result schema as HitQuery.

### PatrollerPositionQuery

**ReportType:** `PatrollerPositions`

Query patroller GPS position history.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Patrollers` | `Collection<Guid>` | Patroller GUIDs to query |
| `MapTypes` | `Collection<int>` | Map type filter |
| `TimeRange` | `TimeRange` | Time range for positions |
| `MaximumResultCount` | `int` | Maximum results |
| `SortOrder` | `OrderByType` | Sort order by timestamp |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| PatrollerPositionId | `Guid` | Position record GUID |
| PatrollerId | `Guid` | Patroller GUID |
| Timestamp | `DateTime` | Position time (local) |
| TimestampUtc | `DateTime` | Position time (UTC) |
| TimeZoneId | `string` | Timezone identifier |
| X | `double` | GPS X coordinate |
| Y | `double` | GPS Y coordinate |
| Speed | `double` | Vehicle speed |
| Heading | `double` | Vehicle heading |
| MapType | `int` | Map type identifier |

### ParkingOccupancyQuery

**ReportType:** `ParkingZoneOccupancy`

Query parking zone occupancy statistics.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `ParkingZones` | `ICollection<Guid>` | Parking zone GUIDs to query |
| `Granularity` | `ParkingOccupancyGranularity` | Data zoom level (Minute, Hour, Day) |
| `TimeRange` | `TimeRange` | Time range for occupancy data |
| `MaximumResultCount` | `int` | Maximum results |
| `RetrieveImagesOptions` | `RetrieveImagesOptions` | Which images to include |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| ZoneName | `string` | Parking zone name |
| ZoneId | `Guid` | Parking zone GUID |
| Capacity | `int` | Zone capacity |
| Vehicles | `int` | Number of vehicles |
| Violations | `int` | Number of violations |
| ViolationsEnforced | `int` | Enforced violations |
| Timestamp | `DateTime` | Measurement time (local) |
| TimestampUtc | `DateTime` | Measurement time (UTC) |
| TimeZoneId | `string` | Timezone identifier |

### ParkingSessionQuery

**ReportType:** `ParkingSession`

Query parking sessions.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `ParkingZones` | `Collection<Guid>` | Parking zone GUIDs |
| `MinimumDurationOfStay` | `TimeSpan` | Minimum session duration |
| `MaximumDurationOfStay` | `TimeSpan` | Maximum session duration |
| `PermitIds` | `ICollection<Guid>` | Permit GUIDs |
| `Plates` | `Collection<string>` | License plates to search |
| `PartialMatchPlates` | `bool` | Partial vs exact matching |
| `SessionStates` | `ICollection<SessionState>` | Session state filter |
| `TimeRange` | `TimeRange` | Session time range |
| `MaximumResultCount` | `int` | Maximum results |
| `RetrieveImagesOptions` | `RetrieveImagesOptions` | Which images to include |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| ParkingZoneId | `Guid` | Parking zone GUID |
| ParkingZoneRuleId | `Guid` | Parking rule GUID |
| ParkingSessionId | `Guid` | Session GUID |
| ParkingEntryReadId | `Guid` | Entry read GUID |
| ParkingExitReadId | `Guid` | Exit read GUID |
| EntryPlateNumber | `string` | Entry plate |
| EntryContextImage | `byte[]` | Entry context image |
| EntryLPRImage | `byte[]` | Entry LPR image |
| ExitPlateNumber | `string` | Exit plate |
| ExitContextImage | `byte[]` | Exit context image |
| ExitLPRImage | `byte[]` | Exit LPR image |
| StartTimestamp | `DateTime` | Session start |
| ViolationTimestamp | `DateTime` | Violation time |
| CompletedTimestamp | `DateTime` | Session completion |
| TotalDuration | `TimeSpan` | Total duration |
| SessionState | `int` | Session state (SessionState enum) |
| StateReason | `int` | State reason |
| ConvenienceTimeDuration | `TimeSpan` | Convenience time |
| ConvenienceTimeTimestamp | `DateTime` | Convenience timestamp |
| EnforcedDuration | `TimeSpan` | Enforced duration |
| EnforcedTimestamp | `DateTime` | Enforcement timestamp |
| GracePeriodDuration | `TimeSpan` | Grace period |
| GracePeriodTimestamp | `DateTime` | Grace period timestamp |
| PaidDuration | `TimeSpan` | Paid duration |
| PaidTimestamp | `DateTime` | Payment timestamp |
| ViolationDuration | `TimeSpan` | Violation duration |
| PermitId | `Guid` | Associated permit |

### ParkingSessionByIdQuery

**ReportType:** `ParkingSessionById`

Query a specific parking session by ID.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `ParkingZone` | `Guid` | Parking zone GUID |
| `ParkingSession` | `Guid` | Session GUID to query |
| `MaximumResultCount` | `int` | Maximum results |
| `RetrieveImagesOptions` | `RetrieveImagesOptions` | Which images to include |

#### Result Columns

Same columns as ParkingSessionQuery.

### ParkingZoneActivityQuery

**ReportType:** `ParkingZoneActivity`

Query parking zone entry/exit activity.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `ParkingZones` | `ICollection<Guid>` | Parking zone GUIDs |
| `Plates` | `Collection<string>` | License plates to search |
| `PartialMatchPlates` | `bool` | Partial vs exact matching |
| `EventsSelected` | `ICollection<EventType>` | Event types to filter |
| `TimeRange` | `TimeRange` | Activity time range |
| `MaximumResultCount` | `int` | Maximum results |
| `RetrieveImagesOptions` | `RetrieveImagesOptions` | Which images to include |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| EventId | `Guid` | Event unique identifier |
| EventTimestamp | `DateTime` | Event time |
| EventType | `EventType` | Event type |
| ParkingZoneId | `Guid` | Parking zone GUID |
| PlateRead | `string` | License plate |
| PlateImage | `byte[]` | Plate image |
| ContextImage | `byte[]` | Context image |
| ReadId | `Guid` | Read GUID |
| SessionId | `Guid` | Session GUID |
| LprPlateState | `string` | Plate state/region |
| ReadSourceId | `Guid` | Read source GUID |
| ReadTimestamp | `DateTime` | Read timestamp |
| ExpirationUtc | `DateTime` | Expiration time |
| IsProtected | `bool` | Protected flag |
| TimeZoneId | `string` | Timezone identifier |
| AttributesXml | `string` | Additional attributes |

### InventoryQuery

**ReportType:** `Inventory`

Query LPR inventory (vehicles in zones).

### LpmDailyUsageQuery

**ReportType:** `LpmDailyUsage`

Query daily usage statistics for patrollers.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `PatrollerId` | `Guid` | Patroller GUID to query |
| `RefTimeZone` | `TimeZoneInfo` | Reference timezone for day calculation (default: GMT) |
| `RelativeTimeRange` | `bool` | Whether query uses relative time range |
| `TimeRange` | `TimeRange` | Time range for statistics |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| Date | `DateTime` | Date of statistics |
| MaxShutdownTime | `double` | Maximum shutdown time |
| MaxShutdownTimePercent | `double` | Max shutdown as percentage |
| MaxStopTime | `double` | Maximum stop time |
| MaxStopTimePercent | `double` | Max stop as percentage |
| OperatingTime | `double` | Total operating time |
| TotalShutdownTime | `double` | Total shutdown time |
| TotalShutdownTimePercent | `double` | Total shutdown as percentage |
| TotalStopTime | `double` | Total stop time |
| TotalStopTimePercent | `double` | Total stop as percentage |
| Instances | `int` | Number of instances |

### LpmLoginRecorderPerPatrollerQuery

**ReportType:** `LpmLoginRecorderPerPatroller`

Query login records per patroller.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `PatrollerId` | `Guid` | Patroller GUID to query |
| `UserIds` | `HashSet<Guid>` | Filter by specific user GUIDs |
| `TimeRange` | `TimeRange` | Time range for login records |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| Date | `DateTime` | Login date |
| UserId | `Guid` | User GUID |
| LoginTimestamp | `DateTime` | Login time |
| LogoutTimestamp | `DateTime` | Logout time |

### LpmReadsHitsStatsPerDayQuery

**ReportType:** `LpmReadsHitsStatsPerDay`

Query reads/hits statistics aggregated by day.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `SourceIds` | `ICollection<Guid>` | LPR units, Patrollers, or Devices |
| `ExcludedSourceIds` | `ICollection<Guid>` | Sources to exclude |
| `LprRuleIds` | `IEnumerable<Guid>` | HotlistRule, OvertimeRule, Permit, ParkingFacility GUIDs |
| `HitTypes` | `IEnumerable<HitType>` | Hit types to include |
| `UserIds` | `IEnumerable<Guid>` | User GUIDs |
| `UserGroupIds` | `IEnumerable<Guid>` | User group GUIDs |
| `RejectReason` | `string` | Rejection reason filter |
| `RelativeTimeRange` | `bool` | Whether using relative time range |
| `TimeRange` | `TimeRange` | Time range for statistics |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| Date | `DateTime` | Statistics date |
| NbHits | `int` | Total number of hits |
| NbHitsEnforced | `int` | Enforced hits count |
| NbHitsNotEnforced | `int` | Not enforced hits count |
| NbHitsRejected | `int` | Rejected hits count |
| NbReads | `int` | Total reads count |

### LpmImageReportQuery

**ReportType:** `LpmImage`

Query full-size LPR images.

#### Filters

Use the `Add` method to add specific read or hit events to query:

```csharp
void Add(Guid eventId, Guid entityId, EntityType entityType, DateTime utcTimestamp, 
         bool isRead, bool isProtected, params Guid[] roles)
```

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `RetrieveImagesOptions` | `RetrieveImagesOptions` | Which images to retrieve |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| ReadId | `Guid` | Read event GUID |
| HitId | `Guid` | Hit event GUID |
| LprImage | `byte[]` | License plate image |
| ContextImage | `byte[]` | Context image |
| OverviewOrTireImage | `byte[]` | Overview or tire image |
| LprThumbnailImage | `byte[]` | Plate thumbnail |
| ContextThumbnailImage | `byte[]` | Context thumbnail |
| OverviewOrTireImageThumbnailImage | `byte[]` | Overview/tire thumbnail |
| AdditionalMediaContent | `byte[]` | Additional media data |
| AdditionalMediaThumbnailContent | `byte[]` | Additional media thumbnails |

### InventoryQuery

**ReportType:** `Inventory`

Query LPR inventory (vehicles in zones).

> [!NOTE]
> Inventory queries use complex filter criteria objects (`InventorySourceCriteria`, `InventoryComparisonCriteria`, `InventoryAdvancedSearchCriteria`) and support comparing two inventory snapshots to track vehicle movements.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `SourceCriteria` | `InventorySourceCriteria` | Source filter (mandatory) |
| `Comparison` | `InventoryComparisonCriteria` | Comparison filter for two inventories |
| `AdvancedSearchCriteria` | `InventoryAdvancedSearchCriteria` | Advanced search values |
| `Locations` | `List<Guid>` | Location GUIDs |
| `Plates` | `List<string>` | License plates to filter |
| `PartialMatchPlates` | `bool` | Partial vs exact matching |
| `RetrieveImagesOptions` | `RetrieveImagesOptions` | Which images to include |
| `MaximumResultCount` | `int` | Maximum results |

### AssetEventQuery

**ReportType:** `AssetEvent`

Query asset events.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Assets` | `Collection<Guid>` | Asset GUIDs to query |
| `Events` | `Collection<EventType>` | Event types to filter |
| `TimeRange` | `TimeRange` | Event time range |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| AssetGuid | `Guid` | Asset GUID |
| EventType | `int` | Event type (EventType enum) |
| EventTimestamp | `DateTime` | Event time |
| AccessPointGroupGuidFrom | `Guid` | Source door/area GUID |
| AccessPointGroupGuid | `Guid` | Destination door/area GUID |

### AssetAreaPresenceQuery

**ReportType:** `AssetAreaPresence`

Query asset area presence data.

#### Filters

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Areas` | `Collection<Guid>` | Area GUIDs to query |
| `TimeRange` | `TimeRange` | Presence time range |
| `MaximumResultCount` | `int` | Maximum results |

#### Result Columns

| Column | Type | Description |
|--------|------|-------------|
| AccessPointGroupGuid | `Guid` | Door/area GUID |
| AssetGuid | `Guid` | Asset GUID |
| EventTimestamp | `DateTime` | Presence event time |

---

## Error Handling

```csharp
QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

if (!results.Success)
{
    if (results.TimedOut)
    {
        // Handle timeout
    }
    else
    {
        // Handle error: results.Error, results.ErrorSeverity
    }

    // Check federated sub-query errors
    foreach (var subError in results.SubQueryErrors)
    {
        // Handle sub-query error
    }
}
```

### ReportError Values

| Value | Description |
|-------|-------------|
| `None` | No error occurred |
| `Unknown` | The exact cause of the error is unknown |
| `TimeoutExpired` | Query timed out |
| `PartialResult` | Some data sources failed to return results |
| `DispatchFailed` | Query could not be sent |
| `SystemNotRunning` | Application or external system being queried is not connected |
| `EmptyQuery` | The report query is empty |
| `TooManyResults` | Query returned more results than allowed; refine your search |
| `InsufficientPrivileges` | Current user lacks required privileges |
| `NotSupportedOnTargetVersion` | Report type not supported on federated system version |
| `ExportFailed` | Error occurred during export operation |
| `IncompleteResults` | Results returned are incomplete |
| `MissingEvents` | Some access control events might be missing |
| `ManagedApplianceUnreachable` | Managed appliance is unreachable |
| `MaxQueuedQueriesReached` | Maximum number of pending queries reached |

## Custom Field Filtering Limitations

The following queries do **not** support custom field filtering:
- `AlarmActivityQuery`
- `AuditTrailQuery`
- `IncidentSdkQuery`
