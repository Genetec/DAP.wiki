# About the `ReportManager` class

The `ReportManager` class is the primary API for querying data from Security Center. Use it for entity configuration, activity, video, automatic license plate recognition (ALPR), health monitoring, and custom queries. Access it through the `Engine`:

```csharp
ReportManager reportManager = engine.ReportManager;
```

> [!TIP]
> Three query execution patterns are available: `Query()`, `BeginQuery`/`EndQuery`, and `QueryAsync`, which differ in supported query types, blocking behavior, and cancellation support. See [Choosing a query execution pattern](#choosing-a-query-execution-pattern) before writing query code.

## Creating queries with `CreateReportQuery`

Use `ReportManager.CreateReportQuery(ReportType)` to instantiate query objects. The method returns a specific query class based on the `ReportType` enum value you provide.

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
```

The method provides `CreateReportQuery(ReportType type)` and `CreateReportQuery(ReportType type, TimeZoneInfo sourceTimeZone)` overloads.

The `sourceTimeZone` overload applies only to time-range queries. Use `null` to interpret your `TimeRange` as UTC, or provide a `TimeZoneInfo` to interpret it as device-local time. See [Time zone handling](#time-zone-handling) for details and examples.

### `ReportType` to query class mapping

Each supported `ReportType` value creates a specific query class. Cast the returned `ReportQuery` to the class shown in the following table to access query-specific properties and filters.

| Category | Report type | Query class | Description |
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
| Video | `ArchiverEvent` | `ArchiverEventQuery` | Shows Archiver status changes and errors |
| Video | `ArchiverStatisticsReport` | `ArchiverStatisticsQuery` | Shows storage usage, recording rates, and Archiver performance |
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
| Parking and ALPR | `Inventory` | `InventoryQuery` | Shows current permit and vehicle inventory |
| Parking and ALPR | `LpmDailyUsage` | `LpmDailyUsageQuery` | Shows how many reads and hits each Genetec Patroller entity recorded per day |
| Parking and ALPR | `LpmImage` | `LpmImageReportQuery` | Provides license plate images captured during reads and hits |
| Parking and ALPR | `LpmLoginRecorderPerPatroller` | `LpmLoginRecorderPerPatrollerQuery` | Shows when Genetec Patroller users logged on and off |
| Parking and ALPR | `LpmReadsHitsStatsPerDay` | `LpmReadsHitsStatsPerDayQuery` | Shows daily totals of license plate reads and hits |
| Parking and ALPR | `LprHit` | `HitQuery` | Shows ALPR hits for hotlists, overtime rules, permits, and shared permits |
| Parking and ALPR | `LprHitById` | `HitByIdQuery` | Looks up details of one ALPR hit |
| Parking and ALPR | `LprRead` | `ReadQuery` | Shows license plates captured by ALPR cameras |
| Parking and ALPR | `LprReadById` | `ReadByIdQuery` | Looks up details of a specific license plate capture |
| Parking and ALPR | `ParkingSession` | `ParkingSessionQuery` | Shows vehicle entry and exit times in parking zones |
| Parking and ALPR | `ParkingSessionById` | `ParkingSessionByIdQuery` | Looks up a specific parking session with entry and exit details |
| Parking and ALPR | `ParkingZoneActivity` | `ParkingZoneActivityQuery` | Shows vehicles entering and leaving parking zones |
| Parking and ALPR | `ParkingZoneOccupancy` | `ParkingOccupancyQuery` | Shows how many vehicles were in each zone over time |
| Parking and ALPR | `PatrollerPositions` | `PatrollerPositionQuery` | Shows GPS locations of mobile Genetec Patroller entities |
| Intrusion | `IntrusionAreaActivity` | `IntrusionAreaActivityQuery` | Shows area armed/disarmed state and alarm triggers |
| Intrusion | `IntrusionUnitActivity` | `IntrusionUnitQuery` | Shows unit status changes and communication errors |
| Activity trails | `ActivityTrailsReport` | `ActivityTrailsQuery` | Shows user and application activity, including logons and entity modifications, across Security Center applications |
| Audit trails | `AuditTrailsReport` | `AuditTrailQuery` | Shows who created, modified, or deleted entities with before/after values |
| Alarms | `AlarmActivity` | `AlarmActivityQuery` | Shows when alarms triggered, who acknowledged them, and investigation notes |
| Incidents | `Incident` | `IncidentSdkQuery` | Shows incident reports with titles, categories, and notes |
| Visitors | `Visitor` | `VisitorQuery` | Searches for visitors |
| Time attendance | `TimeAttendanceActivity` | `TimeAttendanceQuery` | Shows cardholder clock-ins and clock-outs |
| Unused entities | `UnusedCardholders` | `UnusedCardholderQuery` | Reports on inactive or unreferenced cardholders |
| Unused entities | `UnusedCredentials` | `UnusedCredentialQuery` | Reports on unassigned or unused credentials |
| Used entities | `UsedCardholders` | `UsedCardholderQuery` | Reports cardholders with recorded access during the selected time range |
| Used entities | `UsedCredentials` | `UsedCredentialQuery` | Reports credentials with recorded access during the selected time range |
| Health monitoring | `HealthEvents` | `HealthEventQuery` | Shows system warnings and errors from roles and servers |
| Health monitoring | `HealthStatistics` | `HealthStatisticsQuery` | Shows availability and reliability statistics per source entity, including uptime, downtime, and failure counts |
| Hardware | `HardwareInventoryReport` | `HardwareInventoryQuery` | Lists connected hardware with model numbers and firmware versions |
| Assets | `AssetAreaPresence` | `AssetAreaPresenceQuery` | Shows which assets are currently in each area |
| Assets | `AssetEvent` | `AssetEventQuery` | Shows asset movement and detection events |
| Custom | `Custom` | `CustomQuery` | Executes a custom server-defined query |
| Reports | `ExecuteSavedTask` | `ExecuteSavedTaskReportQuery` | Runs a saved report task configured in Config Tool |

> [!NOTE]
> `CreateReportQuery` throws `SdkException` with `SdkError.InvalidOperation` when `ExecuteSavedTask`, `UserReport`, or `UserGroupReport` is unavailable because its required feature is disabled.

### Entity configuration queries

Entity configuration queries locate entities in the Directory. By default, they also load matching entity data into the local `Engine` cache. Set `GuidsOnly` to `true` to return matching identifiers without loading their entity data. All entity configuration queries inherit from `EntityConfigurationQuery` and share common behavior and filter properties.

Each query returns a `DataTable` with a single `Guid` column. Unless `GuidsOnly` is `true`, the query also loads matching entity data into the `Engine` cache.

When you execute an entity configuration query, the SDK:

1. Searches the Directory by using the configured filters.
2. Returns matching entity GUIDs in the query results.
3. Loads matching entity data into the `Engine` cache unless `GuidsOnly` is `true`.

The examples use `Genetec.Sdk`, `Genetec.Sdk.Entities`, `Genetec.Sdk.Workflows`, and `Genetec.Sdk.Queries`. For the access control column constants, also import `Genetec.Sdk.Queries.AccessControl`.

For examples that read a merged `EndQuery` result, check the overall flag, the error code, and the reported subquery failures first. The examples below use this check. `SubQueryErrors` is not the full set of target statuses; for query types that [support `QueryAsync`](#supported-query-types-for-queryasync), use it when you need those statuses.

```csharp
public static bool CanReadMergedResult(QueryCompletedEventArgs result)
{
    return result != null && result.Success && result.Error == ReportError.None &&
        result.SubQueryErrors.Count == 0;
}
```

After a query that loads entity data completes, `engine.GetEntity()` and `engine.GetEntities()` can return the cached entities without another Directory query. This behavior supports bulk operations that use entity objects.

`engine.GetEntities(type)` enumerates only entities already cached locally. `engine.GetEntity(guid)` returns a cache hit after an `EntityConfigurationQuery` prefetch; on a cache miss it queries the Directory and then caches that entity.

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Camera);
query.Name = "Lobby";
query.MaximumResultCount = 100;

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
if (!CanReadMergedResult(results))
    return;

// Results contain GUIDs
foreach (DataRow row in results.Data.Rows)
{
    var cameraGuid = row.Field<Guid>(nameof(Guid));
    var camera = engine.GetEntity<Camera>(cameraGuid);
    if (camera != null)
        Console.WriteLine($"{camera.Name}: {camera.RunningState}");
}
```

#### When to use entity search queries

Use an entity configuration query for these tasks:

- Loading entities to read or modify properties
- Building entity pickers, dropdowns, or lists in UIs
- Performing bulk operations on entities such as cameras, cardholders, and doors
- Preloading entities before working with them

Entity configuration queries support pagination through the `Page` and `PageSize` properties, along with `MaximumResultCount` to limit total results. See [Pagination](#pagination) for details on handling the overlap pattern.

For query-specific filter properties, see [Entity configuration queries](platform-sdk-report-manager-query-reference#entity-configuration-queries). Entity configuration queries do not support time-based filtering.

Set `DownloadAllRelatedData = true` to cache entities and their relationships (slower query, more complete cache). Use `DownloadAllRelatedData = false` (default) to cache basic entity data only (faster query, but accessing some properties may trigger additional queries).

> [!NOTE]
> For details on cache behavior and management, see [About the entity cache](platform-sdk-entity-cache). For query examples and filter options, see [Search and query entities](platform-sdk-entities#search-and-query-entities).

### Pagination

Entity configuration queries support pagination through `Page` and `PageSize`.

#### Pagination pattern

The pagination mechanism uses an overlap pattern to detect additional pages:

1. Set `PageSize` to the number of results you want per page
2. Set `Page` starting at 1
3. Execute the query
4. Check `results.Data.Rows.Count` to determine if more pages exist
5. Increment `Page` and repeat until results are exhausted

> [!IMPORTANT]
> When more pages exist, the query returns `PageSize + 1` rows. The extra row signals more data is available and also appears as the first row of the next page.

Handle the overlap row in one of these ways:

- Use `Take(query.PageSize)` to exclude the overlap row from your result set
- Collect all GUIDs into a `HashSet<Guid>` to deduplicate across pages

With either approach, stop after processing a page that returns `PageSize` or fewer rows.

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
    if (!CanReadMergedResult(args))
        return;

    List<Guid> pageGuids = args.Data.Rows
        .OfType<DataRow>()
        .Take(query.PageSize)
        .Select(row => row.Field<Guid>(nameof(Guid)))
        .ToList();
    allGuids.AddRange(pageGuids);

    query.Page++;
} while (args.Data.Rows.Count > query.PageSize);
```

### Activity and event queries

Activity and event queries retrieve historical timestamped event data from a specified time range. They return a `DataTable` with multiple columns, including timestamps and event-specific data.

Running an activity query can load entities used as query targets into the `Engine` cache. For example, adding door GUIDs to `DoorActivityQuery.Doors` loads those Door entities when the query runs.

Most activity queries do not load entities merely because their GUIDs appear in returned rows. Intrusion activity queries are an exception: they load the entities that initiated the returned events.

#### Time zone handling

The `sourceTimeZone` parameter on `CreateReportQuery(ReportType, TimeZoneInfo sourceTimeZone)` controls how your `TimeRange` is interpreted. It applies only to queries that support `TimeRange` filtering.

- `null`: Interpret your `TimeRange` as UTC. No time zone conversion is applied on the server. `null` is not the default: `CreateReportQuery(ReportType)` passes `TimeZoneInfo.Local` (the device-local path below), so pass `null` explicitly to the two-argument overload for this behavior.
- Any `TimeZoneInfo` (for example, `TimeZoneInfo.Local`): The server converts the UTC bounds in `TimeRange` to wall-clock values in `sourceTimeZone`, then matches events by using each device's local time.

> [!NOTE]
> Use a non-null `sourceTimeZone` when you want "yesterday" or a similar wall-clock range to align with each device's local day across time zones. With `null`, the server uses UTC directly.

##### Compare UTC and device-local time

UTC filtering (no device conversion):

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity, null);
query.Doors.Add(doorGuid);
query.TimeRange.SetTimeRange(DateTime.UtcNow.AddHours(-24), TimeSpan.FromHours(24));

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
if (!CanReadMergedResult(results))
    return;

foreach (DataRow row in results.Data.Rows)
{
    var utc = row.Field<DateTime>(AccessControlReportQuery.TimestampColumnName);
    DateTime utcWithKind = DateTime.SpecifyKind(utc, DateTimeKind.Utc);
    DateTime local = TimeZoneInfo.ConvertTimeFromUtc(utcWithKind, TimeZoneInfo.Local);
}
```

Device-local filtering (same wall-clock per device):

`TimeRange` stores UTC bounds. `SetTimeRange` converts `DateTimeKind.Local` and `DateTimeKind.Unspecified` values to UTC by using the computer's time zone. Therefore, `DateTime.Today` expresses the computer's local day, not the source zone's day. When the source zone differs from the computer's time zone, build both boundaries in the source zone and convert each boundary to UTC.

```csharp
// Provide a source zone to enable device-local querying
TimeZoneInfo sourceTimeZone = TimeZoneInfo.FindSystemTimeZoneById("Eastern Standard Time");

var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity, sourceTimeZone);

query.Doors.Add(doorGuid);

DateTime currentSourceTime = TimeZoneInfo.ConvertTimeFromUtc(DateTime.UtcNow, sourceTimeZone);
DateTime sourceStart = DateTime.SpecifyKind(currentSourceTime.Date.AddDays(-1), DateTimeKind.Unspecified);
DateTime sourceEnd = sourceStart.AddDays(1);

DateTime utcStart = TimeZoneInfo.ConvertTimeToUtc(sourceStart, sourceTimeZone);
DateTime utcEnd = TimeZoneInfo.ConvertTimeToUtc(sourceEnd, sourceTimeZone);

query.TimeRange.SetTimeRange(utcStart, utcEnd);

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
if (!CanReadMergedResult(results))
    return;

foreach (DataRow row in results.Data.Rows)
{
    DateTime utcTimestamp = DateTime.SpecifyKind(row.Field<DateTime>(AccessControlReportQuery.TimestampColumnName), DateTimeKind.Utc);
    DateTime sourceTimestamp = TimeZoneInfo.ConvertTimeFromUtc(utcTimestamp, sourceTimeZone);
}
```

> [!IMPORTANT]
> Result timestamps are provided in UTC. When a query includes local-time columns, its result schema identifies them explicitly, for example, `ZoneActivityQuery` with `TimeStampUtc` and `TimeStampLocal`.

##### Query-specific `sourceTimeZone` behavior

Most queries with a `TimeRange` use the behavior described above. The following query types behave differently:

- Entity configuration queries, `AlarmActivity`, `Visitor`, and `Incident` ignore `sourceTimeZone`.
- `AuditTrailsReport` and `ActivityTrailsReport` ignore `sourceTimeZone`. Both match on the UTC bounds in `TimeRange` regardless of the value you pass. To report on a day in a specific zone, build both boundaries in that zone and convert each to UTC before calling `SetTimeRange`, as shown above.
- For `LprReadById` and `ParkingSessionById`, the default overload and `TimeZoneInfo.Local` use UTC interpretation. An explicitly supplied non-local time zone is applied.

#### Running an activity query

Run a door activity query over a time range and read the event rows from the result table:

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.Doors.Add(doorGuid);
query.TimeRange.SetTimeRange(DateTime.UtcNow.AddHours(-24), TimeSpan.FromHours(24));
query.MaximumResultCount = 5000;

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
if (!CanReadMergedResult(results))
    return;

foreach (DataRow row in results.Data.Rows)
{
    var timestamp = row.Field<DateTime>(AccessControlReportQuery.TimestampColumnName);
    var eventType = row.Field<int>(AccessControlReportQuery.EventTypeColumnName);
    var cardholderGuid = row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName);

    Console.WriteLine($"{timestamp}: Event {eventType} by cardholder {cardholderGuid}");
}
```

> [!WARNING]
> Activity query result rows can contain entity GUIDs, such as `CardholderGuid` and `DeviceGuid`. Most activity queries do not load entities referenced only by those rows.

Use these practices to avoid unnecessary Directory requests:

- Calling `engine.GetEntity(guid)` for an uncached entity fetches it from the Directory and caches it. Repeating this operation for a large result set can create many network round trips.
- Preload the required entities with an `EntityConfigurationQuery` scoped to your target set. Subsequent `GetEntity(guid)` calls can then use the cached entities.
- If you need only identifiers or event fields, read them directly from the result rows without resolving the corresponding entities.

#### Resolving entities from activity results

Most activity results contain entity GUIDs without loading the referenced entities into the cache. To efficiently resolve uncached entities from a large result set, use one of these patterns:

##### Inefficient pattern (avoid)

```csharp
foreach (DataRow row in activityResults.Data.Rows)
{
    var cardholderGuid = row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName);
    var cardholder = engine.GetEntity<Cardholder>(cardholderGuid);
    if (cardholder != null)
        Console.WriteLine($"{cardholder.FirstName} {cardholder.LastName}");
}
```

##### Efficient pattern: batch-load specific entities

Extract unique GUIDs from activity results and use `EntityConfigurationQuery` with `EntityGuids` to load only those entities into cache:

```csharp
var activityQuery = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
activityQuery.Doors.Add(doorGuid);
activityQuery.TimeRange.SetTimeRange(DateTime.UtcNow.AddHours(-24), TimeSpan.FromHours(24));
activityQuery.MaximumResultCount = 5000;

QueryCompletedEventArgs activityResults = await Task.Factory.FromAsync(activityQuery.BeginQuery, activityQuery.EndQuery, null);
if (!CanReadMergedResult(activityResults))
    return;

List<Guid> uniqueCardholderGuids = activityResults.Data.Rows
    .OfType<DataRow>()
    .Select(row => row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName))
    .Where(guid => guid != Guid.Empty)
    .Distinct()
    .ToList();

if (uniqueCardholderGuids.Count == 0)
    return;

var entityQuery = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
foreach (Guid guid in uniqueCardholderGuids)
{
    entityQuery.EntityGuids.Add(guid);
}

QueryCompletedEventArgs loaded = await Task.Factory.FromAsync(entityQuery.BeginQuery, entityQuery.EndQuery, null);
if (!CanReadMergedResult(loaded))
    return;

foreach (DataRow row in activityResults.Data.Rows)
{
    var cardholderGuid = row.Field<Guid>(AccessControlReportQuery.CardholderGuidColumnName);
    if (cardholderGuid != Guid.Empty)
    {
        var cardholder = engine.GetEntity<Cardholder>(cardholderGuid);
        if (cardholder != null)
            Console.WriteLine($"{cardholder.FirstName} {cardholder.LastName}");
    }
}
```

When `EntityGuids` is the only filter, the query loads the specified entities directly. Set `GuidsOnly = true` when you need only the identifiers. With `DownloadAllRelatedData = true`, set `StrictResults = true` when the result table must contain only the specified entity GUIDs.

For large GUID sets, consider batching into multiple queries to reduce client-side memory usage.

##### Batching large GUID sets

```csharp
const int batchSize = 1000;

for (int i = 0; i < uniqueCardholderGuids.Count; i += batchSize)
{
    List<Guid> batch = uniqueCardholderGuids
        .Skip(i)
        .Take(batchSize)
        .ToList();

    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    foreach (Guid guid in batch)
    {
        query.EntityGuids.Add(guid);
    }
    QueryCompletedEventArgs loaded = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
    if (!CanReadMergedResult(loaded))
        return;
}
```

##### Using `GuidsOnly` for counting or GUID collection

Set `GuidsOnly = true` when you only need entity identifiers without loading entity data into cache:

```csharp
var query = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);

query.AccessStatus.Add(CardholderState.Active);
query.GuidsOnly = true;
query.PageSize = 1000;
query.Page = 1;

var activeCardholderGuids = new HashSet<Guid>();
QueryCompletedEventArgs results;

do
{
    results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
    if (!CanReadMergedResult(results))
        return;

    foreach (DataRow row in results.Data.Rows
        .OfType<DataRow>()
        .Take(query.PageSize))
    {
        activeCardholderGuids.Add(row.Field<Guid>(nameof(Guid)));
    }

    query.Page++;
} while (results.Data.Rows.Count > query.PageSize);

Console.WriteLine($"Active cardholders: {activeCardholderGuids.Count}");
```

> [!NOTE]
> When `GuidsOnly = true`, no entities are loaded into cache, and the query returns only the `Guid` column. Use pagination when counting or collecting identifiers from a large entity set.

A type-filtered `GuidsOnly` query still registers future additions and a limited set of core and type-specific updates for the complete entity type. Other configuration updates depend on the data loaded for each entity. It can raise `EntitiesAdded` when an entity of the registered type is created or when the `Engine` first receives data for an existing entity. It does not guarantee `EntitiesInvalidated` or `EntitiesRemoved` for every returned GUID, and it does not subscribe to relationship changes. For notification scope and event handling, see [Detecting entity changes](platform-sdk-detecting-entity-changes).

#### Activity and event query categories

The following table is a categorized subset of activity and event query types. For the complete mapping, see [ReportType to query class mapping](#reporttype-to-query-class-mapping).

| Category | Query types |
|----------|-------------|
| Access control | `DoorActivityQuery`, `AreaActivityQuery`, `ZoneActivityQuery`, `CardholderActivityQuery`, `CredentialActivityQuery`, `VisitorActivityQuery`, `ElevatorActivityQuery`, `AccessControlUnitQuery`, `AccessControlRawEventQuery` |
| Intrusion | `IntrusionAreaActivityQuery`, `IntrusionUnitQuery` |
| Alarms | `AlarmActivityQuery` |
| Activity trails | `ActivityTrailsQuery` |
| Audit trails | `AuditTrailQuery` |
| Time attendance | `TimeAttendanceQuery` |
| Video events | `BookmarkEventQuery`, `MotionEventQuery`, `RecordingEventQuery`, `CameraEventQuery`, `BlockingVideoEventQuery`, `FileDeletionEventQuery`, `ArchiverEventQuery` |
| Video transfer history | `TransferHistoryQuery`, `TransferHistoryDetailsQuery` |
| Parking and ALPR | `ReadQuery`, `HitQuery`, `PatrollerPositionQuery`, `ParkingSessionQuery`, `ParkingZoneActivityQuery`, `LpmImageReportQuery`, `LpmLoginRecorderPerPatrollerQuery` |
| Health events | `HealthEventQuery` |
| Asset events | `AssetEventQuery` |

Activity and event queries use `MaximumResultCount` to limit results. The server returns a `TooManyResults` error if the data exceeds this limit. See [MaximumResultCount and TooManyResults](#maximumresultcount-and-toomanyresults) for handling incomplete result sets.

For query-specific filter properties, see [Access control activity queries](platform-sdk-report-manager-query-reference#access-control-activity-queries). Use `IncludedExpansionEntities` to filter by area membership and traverse the entity hierarchy. For more information, see [About entity expansion](#about-entity-expansion).

### Access control raw events

`AccessControlRawEventQuery` (`ReportType.AccessControlRawEvent`) reads each Access Manager's recorded event stream incrementally, paging by position. It behaves differently from the other activity queries: it requires a configuration setting before it returns anything, it filters on insertion time rather than event time, and it is paged by a per-Access-Manager position cursor.

For the prerequisite setting, the event-time versus insertion-time distinction, position paging, multi-Access-Manager behavior, and a complete example, see [Access control raw events](platform-sdk-access-control-raw-events).

## Creating and executing queries

Use an asynchronous pattern when executing queries:

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Door);
query.MaximumResultCount = 100;

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
if (!CanReadMergedResult(results))
    return;

foreach (DataRow row in results.Data.Rows)
{
    var entityGuid = row.Field<Guid>(nameof(Guid));
    Entity entity = engine.GetEntity(entityGuid);
}
```

> [!NOTE]
> While `query.Query()` (synchronous) exists, the asynchronous pattern using `BeginQuery`/`EndQuery` is recommended to avoid blocking the calling thread.

### Choosing a query execution pattern

The SDK provides three ways to execute queries. Choose based on your query type and requirements:

| Pattern | Supported query types | Blocking | Cancellation | Result format |
|---------|----------------------|----------|--------------|---------------|
| `Query()` | All constructed `ReportQuery` types | Yes | No | Merged `DataTable` |
| `BeginQuery`/`EndQuery` | All constructed `ReportQuery` types | No | No | Merged `DataTable` |
| `QueryAsync` | Query types listed below | No | Yes (`CancellationToken`) | Result chunks with source metadata |

#### Use `QueryAsync` when

Use `QueryAsync` in these situations:

- You need `CancellationToken` support
- Your query type is listed under [Supported query types for `QueryAsync`](#supported-query-types-for-queryasync)
- You want to process the returned result chunks and their source metadata

#### Use `BeginQuery`/`EndQuery` when

Use `BeginQuery`/`EndQuery` in these situations:

- Your query type does not support `QueryAsync`
- You need streaming results through `callbackPerQuery`
- You want results merged into a single `DataTable` automatically

#### Use `Query()` only when

Use `Query()` only in these situations:

- You explicitly need synchronous execution
- Blocking the calling thread is acceptable for that call

#### Understanding `callbackPerQuery`

The `BeginQuery` overload with `callbackPerQuery` enables streaming results:

```csharp
public void StreamResults(ReportQuery query, Action<DataTable> showPage, Action<QueryCompletedEventArgs> completed)
{
    AsyncCallback onPage = pending =>
    {
        DataTable rows = query.EndPageQuery(pending)?.Data;
        if (rows != null)
            showPage(rows);
    };
    query.BeginQuery(pending => completed(query.EndQuery(pending)), onPage, null);
}
```

Treat page rows as provisional. `EndPageQuery` does not expose the chunk's `ProgressState`; the page's `Success` is not a chunk status. Inspect the final `EndQuery` result (`Success`, `Error`, and `SubQueryErrors`). If you must validate the status of each chunk before consuming it, use `QueryAsync` instead.

The `callbackPerQuery` callback is invoked for query types that return report chunks, including access control, video, ALPR, health, and custom report queries. It is not invoked for entity configuration, alarm, visitor, incident, audit-trail, or activity-trail queries.

> [!NOTE]
> The example uses the `AsyncCallback` overload. Call `EndPageQuery` inside this callback to retrieve the result. The obsolete `Action<QueryCompletedEventArgs>` overload receives the result directly and does not require `EndPageQuery`.

### Using `QueryAsync`

`ReportManager.QueryAsync()` provides async/await and cancellation support for executing report queries. This method waits for the query to complete and returns completion metadata and the collected result chunks in a `ReportQueryAsyncResult` object.

```csharp
public async Task<ReportQueryAsyncResult> RunQueryAsync(Engine engine, Guid doorGuid)
{
    var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
    query.Doors.Add(doorGuid);
    query.TimeRange.SetTimeRange(DateTime.UtcNow.AddHours(-24), TimeSpan.FromHours(24));

    using var cts = new CancellationTokenSource(TimeSpan.FromMinutes(2));

    return await engine.ReportManager.QueryAsync(query, cts.Token);
}
```

Cancellation can be reported in the returned completion metadata as `ReportError.DispatchFailed` instead of an `OperationCanceledException`. Check both the cancellation token and `CompletionResult.Error` when distinguishing cancellation from another dispatch failure.

#### Result sources

A query can return multiple chunks from the same source, including successful chunks with no data. Read three separate signals:

- `CompletionResult`: the overall success flag **and** error code. For example, `true` with `TooManyResults` means that the answer is truncated.
- `CompletionResult.SubResults`: the success flag **and** error code for each reported dispatch target, even when the overall result is `true` with `None`. The list can be null or empty; it is not an inventory of contributors.
- `chunk.ProgressState`: read rows only from a `Success` chunk with a result table. Skip progress-only notifications. An `Error` or `Timeout` chunk is not an empty successful result.

#### Understanding `ReportQueryAsyncResult`

`QueryAsync` returns a `ReportQueryAsyncResult`. Its `CompletionResult` property contains query completion metadata, and its `Results` property contains the returned result chunks.

#### `CompletionResult` properties

The `CompletionResult` provides overall query status and metadata:

| Property | Type | Description |
|----------|------|-------------|
| `IsSuccessful` | `bool` | Overall completion flag. Check `Error` separately, including when this flag is true |
| `Error` | `ReportError` | Reported outcome or warning (see [Common ReportError values](#common-reporterror-values)) |
| `ErrorSeverity` | `Severity` | Severity level: `Information`, `Warning`, or `Error` |
| `TotalQueryResult` | `int` | Count reported when the query completes. This value can differ from the number of delivered rows and does not indicate the total number of matching rows |
| `MessageId` | `int` | Message identifier for this query |
| `QueryGuid` | `Guid` | Unique identifier for this query execution |
| `SubResults` | `List<SubReportQueryResult>` | Statuses reported for dispatched systems or targets (see [Handling partial failures](#handling-partial-failures)) |

#### Results list structure

The `Results` property contains the result chunks returned for the query. Each entry is an `IReportQueryResultReceivedEventArgs` object that identifies its source through `QueryResultSource`.

| Property | Type | Description |
|----------|------|-------------|
| `ResultContainer` | `ResultContainer` | Contains the data returned for this chunk. Can be null, including for some chunks whose `ProgressState` is `Success` |
| `QueryResultSource` | `Guid` | Source GUID carried by this chunk; a forwarding Federation role can supply its own GUID |
| `ProgressState` | `ReportQueryResultProgressState` | State of this chunk: `Success`, `Error`, `Timeout`, or `WaitingForResults` |
| `Progress` | `int` | Progress value reported for this chunk |
| `MessageId` | `int` | Message identifier |
| `QueryId` | `Guid` | Query identifier |

`ResultContainer` provides access to the data:

| Property | Type | Description |
|----------|------|-------------|
| `DataSet` | `DataSet` | ADO.NET `DataSet` containing result tables |
| `Count` | `int` | Number of rows in this chunk |

#### Understanding `QueryResultSource`

For a host query spanning remote systems, add the **host-side Federation role GUIDs** to `CustomQuery.QueryEntities`. A returned chunk or completion can identify a Federation role rather than a remote plugin. Check both overall and subresult error codes, including on empty results. See [custom reports across two sites](plugin-sdk-messaging-federation#custom-reports-query-two-remote-sites).

A local report producer can set `ResultSource` to its role GUID. A host can receive several remote contributors' chunks with the same `QueryResultSource`. If you need the originating plugin role, include its GUID in the row schema. Do not join chunks to completion entries solely because both have GUIDs.

To label a chunk in the UI, resolve its source on the receiving connection. Keep the GUID if the entity is not visible:

```csharp
public string GetSourceLabel(Engine engine, IReportQueryResultReceivedEventArgs chunk)
{
    return engine.GetEntity(chunk.QueryResultSource)?.Name ?? chunk.QueryResultSource.ToString();
}
```

#### Understanding `Progress` and `ProgressState`

Each result chunk includes `Progress` and `ProgressState` properties that indicate the delivery status of that chunk.

##### `ProgressState` values

| Value | Description |
|-------|-------------|
| `Success` | The source completed this chunk successfully. `ResultContainer` can still be null |
| `Error` | The source reported an error for this chunk |
| `Timeout` | The source reported a timeout for this chunk |
| `WaitingForResults` | The source was still waiting for results |

##### `Progress` property

The `Progress` property is the progress value reported for that chunk. Do not use it to infer the number or source of remaining chunks.

For a progress display, use the chunk's `QueryResultSource`, `ProgressState`, and `Progress`. A missing table does not indicate whether a source succeeded.

> [!NOTE]
> Because `QueryAsync` waits for the query to complete before returning, the `Progress` values are historical. Use `CompletionResult` for the overall outcome and `ProgressState` for the state of each returned chunk.

#### Processing results

The examples below use this check when a caller must reject partial data. It tests the overall outcome, every available target status, and any failed or timed-out chunks. A clean result means **no reported problem**, not proof that every expected role participated.

```csharp
using System;
using System.Collections.Generic;
using System.Data;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.EventsArgs.Query;
using Genetec.Sdk.Queries;
using Genetec.Sdk.Queries.AsyncResult;

public static bool HasCleanStatus(ReportQueryAsyncResult result)
{
    IReportQueryCompletedEventArgs completion = result?.CompletionResult;
    if (completion == null || !completion.IsSuccessful || completion.Error != ReportError.None)
        return false;

    if (completion.SubResults?.Any(target => !target.IsSuccessful || target.Error != ReportError.None) == true)
        return false;

    return result.Results?.Any(chunk => chunk.ProgressState == ReportQueryResultProgressState.Error ||
        chunk.ProgressState == ReportQueryResultProgressState.Timeout) != true;
}
```

##### Single expected result chunk

If the application expects exactly one chunk with a table, return null when the query does not meet that contract:

```csharp
public static DataTable ReadSingleTable(ReportQueryAsyncResult result)
{
    if (!HasCleanStatus(result) || result.Results?.Count != 1)
        return null;

    IReportQueryResultReceivedEventArgs chunk = result.Results[0];
    if (chunk.ProgressState != ReportQueryResultProgressState.Success)
        return null;

    DataTableCollection tables = chunk.ResultContainer?.DataSet?.Tables;
    return tables != null && tables.Count > 0 ? tables[0] : null;
}
```

##### General case: handle multiple chunks

To display available rows even when a target fails, keep the original result alongside the rows. This example reads only successful chunks. Use `HasCleanStatus(result)` to decide whether to mark the display as partial.

```csharp
public static IEnumerable<DataTable> ReadReturnedTables(ReportQueryAsyncResult result)
{
    if (result?.Results == null)
        yield break;

    foreach (IReportQueryResultReceivedEventArgs chunk in result.Results)
    {
        if (chunk.ProgressState != ReportQueryResultProgressState.Success)
            continue;

        DataTableCollection tables = chunk.ResultContainer?.DataSet?.Tables;
        if (tables != null && tables.Count > 0)
            yield return tables[0];
    }
}
```

##### Merging results from multiple chunks

For a report with one table schema, check the outcome before merging. This example returns null for an incomplete answer and an empty table when there are no reported issues and no rows.

```csharp
public async Task<DataTable> MergeChunksAsync(Engine engine, ReportQuery query, CancellationToken token)
{
    ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, token);
    if (!HasCleanStatus(result))
        return null;

    DataTable merged = null;
    foreach (DataTable table in ReadReturnedTables(result))
    {
        if (merged == null)
            merged = table.Clone();
        foreach (DataRow row in table.Rows)
            merged.ImportRow(row);
    }
    return merged ?? new DataTable();
}
```

#### Handling partial failures

Inspect target outcomes even if the overall flag is true and its code is `None`. For example, a host can receive that overall outcome with a target marked successful and `NotSupportedOnTargetVersion`. Successful chunks from other targets can still contain useful rows. A failed target is not a target with zero matches.

```csharp
public static IEnumerable<SubReportQueryResult> TargetIssues(ReportQueryAsyncResult result)
{
    List<SubReportQueryResult> targets = result?.CompletionResult?.SubResults;
    if (targets == null)
        yield break;

    foreach (SubReportQueryResult target in targets)
        if (!target.IsSuccessful || target.Error != ReportError.None)
            yield return target;
}
```

Use `SystemGuid`, `Error`, and `ErrorDetail` from each returned entry for diagnostics. An empty list of target issues does not override the overall outcome or chunk status.

##### `SubReportQueryResult` properties

| Property | Type | Description |
|----------|------|-------------|
| `SystemGuid` | `Guid` | Identifier of the dispatched system or target for this status. A Federation role can report remote completion under its own GUID |
| `HasReceivedResult` | `bool` | Whether any results were received from this source before completion |
| `IsSuccessful` | `bool` | Completion flag for this target. Check its `Error` independently |
| `Error` | `ReportError` | Reported error or warning; can be nonzero even when the success flag is true |
| `ErrorSeverity` | `Severity` | Severity level |
| `ErrorDetail` | `string` | Detailed error message |
| `QueryCount` | `int` | Result count reported by this source. The value can be `0` or `-1` even when rows were returned |

#### Common `ReportError` values

Common `ReportError` values include:

| Value | Description |
|-------|-------------|
| `None` | No error |
| `Unknown` | The exact cause of the error is unknown |
| `TimeoutExpired` | The query exceeded its timeout |
| `PartialResult` | Some data sources failed to return results |
| `DispatchFailed` | The query could not be dispatched, the SDK connection ended, or the query was canceled before completion |
| `SystemNotRunning` | The target role is not running |
| `EmptyQuery` | The query had no target entities to process; this value does not generally mean that filters matched no rows |
| `TooManyResults` | Results exceeded `MaximumResultCount` |
| `InsufficientPrivileges` | User lacks permissions for this query |
| `NotSupportedOnTargetVersion` | Role version does not support this query |
| `ExportFailed` | Report export operation failed |
| `IncompleteResults` | The results returned are incomplete |
| `MissingEvents` | Some access control results might be missing |
| `ManagedApplianceUnreachable` | Managed appliance is unreachable |
| `MaxQueuedQueriesReached` | Maximum number of pending queries reached |

#### Complete example with error handling

`QueryAsync` and `BeginQuery`/`EndQuery` return different door-activity schemas. In a `QueryAsync` chunk, use `EventTimestamp` for the timestamp and `AccessPointGroupGuid` for the door. `DeviceGuid` identifies the reader device. The numeric value in `EventType` is not a `Genetec.Sdk.EventType` value. This example uses `HasCleanStatus` from [Processing results](#processing-results): null means incomplete, an empty list means no returned rows, and cancellation is propagated to the caller.

```csharp
public async Task<List<(DateTime Timestamp, Guid DoorGuid, Guid CardholderGuid, int EventTypeValue, Guid QueryResultSource)>> GetDoorActivityAsync(
    Engine engine,
    IEnumerable<Guid> doorGuids,
    DateTime startTime,
    TimeSpan duration,
    CancellationToken cancellationToken)
{
    var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);

    foreach (Guid doorGuid in doorGuids)
    {
        query.Doors.Add(doorGuid);
    }

    query.TimeRange.SetTimeRange(startTime, duration);
    query.MaximumResultCount = 10000;

    ReportQueryAsyncResult result = await engine.ReportManager.QueryAsync(query, cancellationToken);

    cancellationToken.ThrowIfCancellationRequested();
    if (!HasCleanStatus(result))
        return null;

    var records = new List<(DateTime Timestamp, Guid DoorGuid, Guid CardholderGuid, int EventTypeValue, Guid QueryResultSource)>();
    if (result.Results == null)
        return records;

    foreach (IReportQueryResultReceivedEventArgs chunk in result.Results)
    {
        if (chunk.ProgressState != ReportQueryResultProgressState.Success)
            continue;

        DataTableCollection tables = chunk.ResultContainer?.DataSet?.Tables;
        if (tables == null || tables.Count == 0)
            continue;

        DataTable table = tables[0];
        foreach (DataRow row in table.Rows)
        {
            records.Add((
                Timestamp: row.Field<DateTime>("EventTimestamp"),
                DoorGuid: row.Field<Guid>("AccessPointGroupGuid"),
                CardholderGuid: row.Field<Guid>("CardholderGuid"),
                EventTypeValue: row.Field<int>("EventType"),
                QueryResultSource: chunk.QueryResultSource));
        }
    }

    return records;
}
```

#### Supported query types for `QueryAsync`

`QueryAsync` supports the following query types. For a constructed `ReportQuery` type not listed here, use the `BeginQuery`/`EndQuery` pattern instead.

##### Access control activity

The following access control activity queries are supported:

- `AccessControlRawEventQuery` (`ReportType.AccessControlRawEvent`)
- `AccessControlUnitQuery` (`ReportType.AccessControlUnitActivity`)
- `AreaActivityQuery` (`ReportType.AreaActivity`)
- `CardholderActivityQuery` (`ReportType.CardholderActivity`)
- `CredentialActivityQuery` (`ReportType.CredentialActivity`)
- `DoorActivityQuery` (`ReportType.DoorActivity`)
- `ElevatorActivityQuery` (`ReportType.ElevatorActivity`)
- `TimeAttendanceQuery` (`ReportType.TimeAttendanceActivity`)
- `VisitorActivityQuery` (`ReportType.VisitorActivity`)
- `ZoneActivityQuery` (`ReportType.ZoneActivity`)

##### Intrusion

The following intrusion queries are supported:

- `IntrusionAreaActivityQuery` (`ReportType.IntrusionAreaActivity`)
- `IntrusionUnitQuery` (`ReportType.IntrusionUnitActivity`)

##### Audit and activity trails

The following audit and activity trail queries are accepted:

- `ActivityTrailsQuery` (`ReportType.ActivityTrailsReport`)
- `AuditTrailQuery` (`ReportType.AuditTrailsReport`): `QueryAsync` accepts this query, but its result chunks do not expose the audit rows through `ResultContainer`. Use `BeginQuery`/`EndQuery` to retrieve audit-trail rows.

##### Parking and ALPR

The following parking and ALPR queries are supported:

- `HitByIdQuery` (`ReportType.LprHitById`)
- `HitQuery` (`ReportType.LprHit`)
- `InventoryQuery` (`ReportType.Inventory`)
- `LpmDailyUsageQuery` (`ReportType.LpmDailyUsage`)
- `LpmImageReportQuery` (`ReportType.LpmImage`)
- `LpmLoginRecorderPerPatrollerQuery` (`ReportType.LpmLoginRecorderPerPatroller`)
- `LpmReadsHitsStatsPerDayQuery` (`ReportType.LpmReadsHitsStatsPerDay`)
- `ParkingOccupancyQuery` (`ReportType.ParkingZoneOccupancy`)
- `ParkingSessionByIdQuery` (`ReportType.ParkingSessionById`)
- `ParkingSessionQuery` (`ReportType.ParkingSession`)
- `ParkingZoneActivityQuery` (`ReportType.ParkingZoneActivity`)
- `PatrollerPositionQuery` (`ReportType.PatrollerPositions`)
- `ReadByIdQuery` (`ReportType.LprReadById`)
- `ReadQuery` (`ReportType.LprRead`)

##### Health monitoring

The following health monitoring queries are supported:

- `HealthEventQuery` (`ReportType.HealthEvents`)
- `HealthStatisticsQuery` (`ReportType.HealthStatistics`)

##### Assets

The following asset queries are supported:

- `AssetAreaPresenceQuery` (`ReportType.AssetAreaPresence`)
- `AssetEventQuery` (`ReportType.AssetEvent`)

##### Configuration

The following configuration queries are supported:

- `CameraConfigurationQuery` (`ReportType.CameraConfiguration`)
- `UnusedCardholderQuery` (`ReportType.UnusedCardholders`)
- `UnusedCredentialQuery` (`ReportType.UnusedCredentials`)
- `UsedCardholderQuery` (`ReportType.UsedCardholders`)
- `UsedCredentialQuery` (`ReportType.UsedCredentials`)
- `HardwareInventoryQuery` (`ReportType.HardwareInventoryReport`)

##### Custom

The following custom report queries are supported:

- `CustomQuery` (`ReportType.Custom`)
- `ExecuteSavedTaskReportQuery` (`ReportType.ExecuteSavedTask`)

For constructed `ReportQuery` types not listed above, use the `BeginQuery`/`EndQuery` pattern instead. Unsupported query types include:

- Entity queries: `EntityConfigurationQuery`, `CardholderConfigurationQuery`, `CredentialConfigurationQuery`, `AccessRuleConfigurationQuery`
- Video queries: `SequenceQuery`, `VideoFileQuery`, `MotionQuery`, `BookmarkEventQuery`, `MotionEventQuery`, `RecordingEventQuery`, `CameraEventQuery`, `BlockingVideoEventQuery`, `FileDeletionEventQuery`, `ArchiverEventQuery`, `CameraIntegrityQuery`, `VideoThumbnailQuery`, `ArchiverStatisticsQuery`, `ArchiveTransferQuery`, `TransferHistoryQuery`, `TransferHistoryDetailsQuery`
- Other queries: `AlarmActivityQuery`, `VisitorQuery`, `IncidentSdkQuery`

## Filter behavior

Filter combination rules depend on the query type. For `CardholderConfigurationQuery`, different filter properties are combined with AND logic:

```csharp
var query = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);

query.LastName = "Smith";
query.AccessStatus.Add(CardholderState.Active);
query.CardholderGroupIds.Add(employeesGroupGuid);
```

This query returns active cardholders whose last name is Smith and who belong to the specified cardholder group.

### Collection-based filters

For `CardholderConfigurationQuery`, values in the `AccessStatus` collection are combined with OR logic. The collection is then combined with `LastName` by using AND logic:

For example, add `CardholderState.Active` and `CardholderState.Inactive` to `AccessStatus`, and then set `LastName` to `"Smith"`. The query returns cardholders whose state is `Active` or `Inactive` and whose last name is Smith.

Filter collections do not all use the same combination rule. For example, every filter added to `CustomFields` must match, so those filters are combined with AND logic. Some query types also combine specific filter properties with OR logic. Use the behavior documented for the query type instead of assuming one rule applies to every query.

## `MaximumResultCount` and `TooManyResults`

For report queries that support `MaximumResultCount`, the property limits the returned result set. Some query types, including `TimeAttendanceQuery`, do not support setting this property.

> [!NOTE]
> For entity configuration queries, `MaximumResultCount` caps the number of returned rows. It does not narrow the entity-type registration used for change notifications. The notifications that the `Engine` receives still depend on which entity data it has loaded.

### How `TooManyResults` detection works

When a query reaches `MaximumResultCount`, it can report `ReportError.TooManyResults` with warning severity while still reporting a successful completion. The number of returned rows depends on the query type and can exceed `MaximumResultCount` by one. Check `Error` for `TooManyResults` instead of using the row count as the truncation signal.

### Handling `TooManyResults`

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.Doors.Add(doorGuid);
query.MaximumResultCount = 5000;
query.TimeRange.SetTimeRange(TimeSpan.FromDays(7));

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

if (results.Error == ReportError.TooManyResults)
{
    Console.WriteLine("The result set is incomplete. Use a smaller time range.");
}
```

> [!IMPORTANT]
> When `TooManyResults` is returned, your result set is incomplete. You should either increase `MaximumResultCount` or break down the query into smaller time ranges to retrieve all data.

### Splitting large time ranges

Do not page a time-based report with a timestamp cursor unless the query documents a stable global sort order. Some query types accept `SortOrder` without applying it, and multiple rows can share a timestamp. A cursor can therefore skip rows without reporting an error.

Instead, split a truncated time range and run both smaller ranges. Continue splitting until every query completes without `TooManyResults`. Because adjacent ranges can include the same boundary timestamp, deduplicate rows with a stable composite key.

The following example retries truncated ranges without consuming their rows. It stops on other reported failures. It splits an audit trail query. It uses the timestamp, ID, and entity GUID together because the ID alone is not unique across a long time range. Apply any required entity, user, or application filters to every query created in the loop.

```csharp
public async Task<int> ProcessAuditTrailsAsync(Engine engine, DateTime fromUtc, DateTime toUtc, Action<DataRow> processRow)
{
    if (fromUtc.Kind != DateTimeKind.Utc ||
        toUtc.Kind != DateTimeKind.Utc)
    {
        throw new ArgumentException("The time range must use UTC values.");
    }

    if (fromUtc >= toUtc)
    {
        throw new ArgumentException("The start time must precede the end time.");
    }

    const int maximumResultCount = 5000;
    var pending = new Stack<(DateTime Start, DateTime End)>();
    var processed = new HashSet<(DateTime Timestamp, int Id, Guid EntityGuid)>();

    pending.Push((fromUtc, toUtc));

    while (pending.Count > 0)
    {
        (DateTime start, DateTime end) = pending.Pop();

        var query = (AuditTrailQuery)engine.ReportManager.CreateReportQuery(ReportType.AuditTrailsReport, TimeZoneInfo.Utc);
        query.TimeRange.SetTimeRange(start, end);
        query.MaximumResultCount = maximumResultCount;

        QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

        if (results.Error == ReportError.TooManyResults &&
            results.SubQueryErrors.All(target => target.ReportError == ReportError.TooManyResults))
        {
            DateTime midpoint = start.AddTicks((end - start).Ticks / 2);

            if (midpoint <= start || midpoint >= end)
            {
                throw new InvalidOperationException("Increase MaximumResultCount or add a non-time filter.");
            }

            pending.Push((midpoint, end));
            pending.Push((start, midpoint));
            continue;
        }

        if (!CanReadMergedResult(results))
        {
            throw new InvalidOperationException($"Audit query: success={results.Success}, error={results.Error}, failed targets={results.SubQueryErrors.Count}.");
        }

        foreach (DataRow row in results.Data.Rows)
        {
            var timestamp = row.Field<DateTime>(AuditTrailQuery.ModificationTimestampColumnName);
            var id = row.Field<int>(AuditTrailQuery.IdColumnName);
            var entityGuid = row.Field<Guid>(AuditTrailQuery.EntityGuidColumnName);

            if (processed.Add((timestamp, id, entityGuid)))
            {
                processRow(row);
            }
        }
    }

    return processed.Count;
}
```

If a minimum-size range still returns `TooManyResults`, increase `MaximumResultCount` or add another filter. Entity configuration queries use the `Page` and `PageSize` pagination pattern described earlier.

## Query result properties

| Property | Type | Description |
|----------|------|-------------|
| `Success` | `bool` | Overall completion flag. Check `Error` as well |
| `Data` | `DataTable` | The result data table |
| `Error` | `ReportError` | Reported error or warning; can be nonzero even when the success flag is true |
| `ErrorSeverity` | `Severity` | Severity level of the error |
| `TimedOut` | `bool` | Whether the query timed out |
| `IsLastResult` | `bool` | Whether this is the final result set |
| `QueryId` | `int` | Unique identifier (cookie) for the query |
| `SubQueryErrors` | `ReadOnlyCollection<SubQueryDetail>` | Reported unsuccessful subqueries, not a list of all target statuses. Use `QueryAsync` for the available `SubResults`, including warnings on successful targets |

## Common base properties

All queries inherit from `ReportQuery`:

| Property | Type | Description |
|----------|------|-------------|
| `MaximumResultCount` | `int` | Maximum number of results |
| `QueryTimeout` | `int` | Timeout in milliseconds. The effective default depends on the query type. Read this property after creating the query to obtain its effective value |
| `TimeRange` | `TimeRange` | Time-based filtering |
| `CustomFields` | `ICollection<CustomFieldFilter>` | Custom field filters |
| `SortOrder` | `OrderByType` | Result ordering |

### About entity expansion

Access control activity queries inherit from `AccessControlReportQuery` and support entity expansion through these additional properties:

| Property | Type | Description |
|----------|------|-------------|
| `IncludedExpansionEntities` | `ICollection<Guid>` | Area GUIDs to include (expands hierarchy) |
| `ExcludedExpansionEntities` | `ICollection<Guid>` | Area GUIDs to exclude from results |

Entity expansion filters query results based on area membership. When you add an Area GUID to `IncludedExpansionEntities`, the query returns results only for entities that belong to that area or its sub-areas. Populate `IncludedExpansionEntities` before using `ExcludedExpansionEntities` to exclude areas from that selection. `ExcludedExpansionEntities` has no effect when `IncludedExpansionEntities` is empty.

```csharp
var query = (DoorActivityQuery)engine.ReportManager.CreateReportQuery(ReportType.DoorActivity);
query.TimeRange.SetTimeRange(DateTime.Now.AddDays(-7), DateTime.Now);

query.IncludedExpansionEntities.Add(buildingAAreaGuid);

query.ExcludedExpansionEntities.Add(maintenanceAreaGuid);

QueryCompletedEventArgs results = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
```

To query all entities in the system, add `SystemConfiguration.SystemConfigurationGuid` to `IncludedExpansionEntities`. The expansion mechanism respects partition and privilege filtering.

#### What entities are expanded

Each query type expands to specific entity types:

- `DoorActivityQuery` expands to Door entities
- `AreaActivityQuery` expands to Area entities
- `ElevatorActivityQuery` expands to Elevator entities
- `ZoneActivityQuery` expands to Zone entities
- `AccessControlUnitQuery` expands to access control unit entities
- `CardholderActivityQuery` expands to Cardholder, Door, Elevator, and Area entities
- `CredentialActivityQuery` expands to Credential, Door, Elevator, and Area entities
- `IntrusionAreaActivityQuery` expands to Area and IntrusionArea entities

When you add an Area GUID to `IncludedExpansionEntities`, the expansion traverses the entity hierarchy to find all matching entities of the query's target types within that area.

Not all queries support entity expansion. The following query types support `IncludedExpansionEntities` and `ExcludedExpansionEntities`:

- Access control activity queries (`DoorActivityQuery`, `AreaActivityQuery`, `ElevatorActivityQuery`, `ZoneActivityQuery`, `CardholderActivityQuery`, `CredentialActivityQuery`, `VisitorActivityQuery`, `AccessControlUnitQuery`)
- `IntrusionAreaActivityQuery`

`IntrusionUnitQuery` exposes these properties, but entity expansion does not work for that query type. Do not set them on an `IntrusionUnitQuery`.

The following query types use `IncludedAreas` and `ExcludedAreas` for similar functionality:

- `ActivityTrailsQuery`
- `AuditTrailQuery`

## See also

- [`ReportManager` query reference](platform-sdk-report-manager-query-reference): Find filters and result schemas for report queries
- [Understanding `DownloadAllRelatedData` and `StrictResults`](platform-sdk-download-all-related-data-and-strict-results): Control which entities load and which appear in configuration query results
- [About entities](platform-sdk-entities): Work with the entity model, identifiers, and configuration queries
