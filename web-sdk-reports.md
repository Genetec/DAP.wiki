# The /report endpoint

The Security Center Web SDK provides reporting capabilities for querying historical activity data, events, and analytics. Reports allow you to retrieve audit trails, activity logs, and time-based data with filtering and time range support.

## Reports and entity searches

Use activity reports to retrieve historical data and entity configuration searches to find entities.

### Activity reports

Use activity reports to query historical events, activities, and time-based data.

Examples:
- "Show me all door access events in the last hour"
- "Which cardholders accessed Building A yesterday?"
- "List all unused credentials in the past 30 days"
- "Show time attendance data for specific areas"

Characteristics:
- Time-based queries (start/end times)
- Event-driven data
- Historical/audit information
- Activity trails and logs

Report types:
- `CardholderActivity`
- `DoorActivity`
- `AreaActivity`
- `TimeAttendanceActivity`
- `UnusedCredentials`

### Entity configuration searches

Use entity configuration reports to find entities for create, read, update, and delete operations.

Examples:
- "Find all cardholders named John"
- "List all doors in partition X"
- "Get all active users"
- "Find cameras in a specific area"
- "List all access rules for a cardholder"

Report types:
- `EntityConfiguration` - Search for any entity type
- `CardholderConfiguration` - Search for cardholders with specific criteria
- `CredentialConfiguration` - Search for credentials
- `AccessRuleConfiguration` - Search for access rules
- `CustomEntityConfiguration` - Search for custom entities by type or owner
- `UserReport` - Search for user accounts
- `UserGroupReport` - Search for user groups

Configuration queries are documented in [Referencing entities](web-sdk-referencing-entities).

## Report endpoint structure

Use this syntax when you already know the report type and need to apply filters in the `q=` parameter.

### Basic format

```http
GET /report/{reportType}?q={filters}
```

Components:
- `{reportType}`: The type of activity report, for example, `CardholderActivity` or `DoorActivity`.
- `{filters}`: Comma-separated filter expressions.

Response statuses:
- `Ok`: the query parsed, ran, and returned the full result within `MaximumResultCount`.
- `TooManyResults`: more results exist than the limit. The response returns `MaximumResultCount + 1` rows so the client can detect truncation.
- `Partial`: the query parsed and ran, but at least one targeted role or subsystem did not answer. The result set may be incomplete.
- `Fail`: the request was not processed. The error message in `Rsp.Result` identifies the cause, such as a missing `q=` parameter, an unknown filter name, or a malformed filter argument.

Always check `Rsp.Status` before treating the result as complete.

### Report privileges

The `/report/{reportType}` endpoint enforces the same Security Center report privileges as the matching report task in Config Tool and Security Desk. The Web SDK user must have **Log on using the SDK** and the report privilege required by each report type it calls.

If the user can log on but lacks the required report privilege, the request fails with `Rsp.Status: "Fail"` and `Message: "Query unsuccessful: InsufficientPrivileges"`.

The report types on this page require the following privileges:

| Report type | Required privilege |
|-------------|--------------------|
| `AlarmActivity` | Alarm report |
| `AreaActivity` | Area activities |
| `AuditTrailsReport` | Audit trails |
| `ActivityTrailsReport` | Activity trails |
| `CardholderActivity` | Cardholder activities |
| `CredentialActivity` | Credential activities |
| `DoorActivity` | Door activities |
| `ElevatorActivity` | Elevator activities |
| `AccessControlUnitActivity` | Access control unit events |
| `AccessControlRawEvent` | No additional report privilege |
| `VisitorActivity` | Visitor activities |
| `ZoneActivity` | Zone activities |
| `TimeAttendanceActivity` | Time and attendance |
| `VideoSequence` | View playback |
| `Bookmark` | Bookmarks |
| `VideoFile` | Archive storage details |
| `VideoMotion` | Motion search |
| `CameraEvent` | Camera events |
| `CameraIntegrity` | Camera events |
| `ArchiverEvent` | Archiver events |
| `HealthEvents` | Health history |
| `HealthStatistics` | Health history |
| `HardwareInventoryReport` | Hardware inventory |
| `LprRead` | Reads |
| `LprReadById` | Reads |
| `LprHit` | Hits |
| `LprHitById` | Hits |
| `LpmDailyUsage` | Daily usage per Patroller |
| `LpmLoginRecorderPerPatroller` | Logons per Patroller |
| `LpmReadsHitsStatsPerDay` | Reads/hits per day |
| `ParkingSession` | Parking sessions |
| `ParkingSessionById` | Parking sessions |
| `ParkingZoneActivity` | Parking zone activities |
| `IntrusionAreaActivity` | Intrusion detection area activities |
| `IntrusionUnitActivity` | Intrusion detection unit events |
| `Incident` | Incidents |
| `Visitor` | Visit details |

For least-privilege integrations, create a dedicated service account, grant only the report privileges for the report types that the integration calls, and test each report with that account before deploying.

### Filter syntax

> [!IMPORTANT]
> All activity reports require at least one filter.

Activity reports use specialized filters for time ranges and event filtering:

| Pattern | Purpose | Example |
|---------|---------|---------|
| `TimeRange.SetTimeRange(start,end)` | Set time window | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)` |
| `EntityFilter@guid1@guid2` | Filter by entities | `Doors@{guid1}@{guid2}` |
| `Events@eventId1@eventId2` | Filter by event types | `Events@CardholderAccessGranted@CardholderAccessRefused` |
| `CustomEvents@id1@id2` | Filter by custom events | `CustomEvents@1001@1002` |
| `MaximumResultCount=N` | Limit results | `MaximumResultCount=1000` |
| `SortOrder=value` | Sort direction | `SortOrder=Descending` |

### Example request

```http
GET /report/CardholderActivity?q=Cardholders@{cardholder-guid},TimeRange.SetTimeRange(2025-11-12T00:00:00Z,2025-11-13T00:00:00Z),Events@AccessGranted,MaximumResultCount=100
```

Response:

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Timestamp": "2025-11-12T06:34:12.92Z",
        "EventType": 45,
        "UnitGuid": "00000000-0000-0000-0000-000000000000",
        "DeviceGuid": "00000000-0000-0000-0000-000000000000",
        "APGuid": "43cd07a1-93d0-4a87-b6a1-2228ec033967",
        "SourceGuid": "00000000-0000-0000-0000-000000000000",
        "CredentialGuid": "00000000-0000-0000-0000-000000000000",
        "CardholderGuid": "5ef8b764-de93-4395-9347-fc931f95a702",
        "Credential2Guid": "00000000-0000-0000-0000-000000000000",
        "TimeZone": "Singapore Standard Time",
        "OccurrencePeriod": 0,
        "AccessPointGroupGuid": "4fb9b4d3-e9cf-45b4-b1a0-3809154ca544",
        "CustomEventMessage": ""
      }
    ]
  }
}
```



## Time range filtering

Most activity reports accept `TimeRange.SetTimeRange(...)`. Choose the form that matches the timestamps or duration you have.

### SetTimeRange forms

**1. SetTimeRange(start, end)**

Query between two specific timestamps.

```http
TimeRange.SetTimeRange(2025-01-10T00:00:00Z,2025-01-11T00:00:00Z)
```

**2. SetTimeRange(start, duration)**

Query from a start time for a specific duration. Duration format: `days.hours:minutes:seconds`

```http
TimeRange.SetTimeRange(2025-01-10T00:00:00Z,1.00:00:00)
```

**3. SetTimeRange(start)**

Query from a start time to the current UTC time.

```http
TimeRange.SetTimeRange(2025-01-10T00:00:00Z)
```

**4. SetTimeRange(durationInThePast)**

Query a time range in the past relative to the current time. Subtracts the duration from the current UTC time.

```http
TimeRange.SetTimeRange(7.00:00:00)
```

### Time range examples

Last 24 hours (using two timestamps):
```http
TimeRange.SetTimeRange(2025-01-10T00:00:00Z,2025-01-11T00:00:00Z)
```

Last 24 hours (using a duration):
```http
TimeRange.SetTimeRange(1.00:00:00)
```

Specific hour:
```http
TimeRange.SetTimeRange(2025-01-10T14:00:00Z,2025-01-10T15:00:00Z)
```

Last 7 days:
```http
TimeRange.SetTimeRange(7.00:00:00)
```

From specific date to now:
```http
TimeRange.SetTimeRange(2025-01-01T00:00:00Z)
```

### Time zone considerations

UTC timestamps (recommended):
```http
TimeRange.SetTimeRange(2025-01-10T14:00:00Z,2025-01-10T15:00:00Z)
```

Local time with offset:
```http
TimeRange.SetTimeRange(2025-01-10T09:00:00-05:00,2025-01-10T17:00:00-05:00)
```

For `TimeRange.SetTimeRange(...)`, use UTC values with the `Z` suffix to avoid time zone ambiguity. The `AccessControlRawEvent` report uses insertion-time filters that take UTC values without a suffix. For more information, see [Insertion timestamps](#insertion-timestamps).

## Available activity reports

The sections below group report types by the kind of data they return so you can choose the right endpoint before building filters.

Reports are organized by functional similarity. Reports in the same group share common filters and response structures.

### Access control activity reports

Shared characteristics: All reports in this group except `ZoneActivity` share the same base filters and 13-column response format. `ZoneActivity` is documented separately because it returns additional zone-specific columns.

| Report type | Purpose | Primary entity filter |
|-------------|---------|-----------------------|
| `CardholderActivity` | Cardholder access events and activities | `Cardholders` |
| `CredentialActivity` | Credential usage events | `Credentials` |
| `DoorActivity` | Door access events (granted, denied, forced, held) | `Doors` |
| `AreaActivity` | Area entry/exit activities | `Areas` |
| `ZoneActivity` | Zone activities and violations | `Zones` |
| `ElevatorActivity` | Elevator access and floor activities | `Elevators` |
| `AccessControlUnitActivity` | Access control unit events | `Units` |
| `VisitorActivity` | Visitor check-in/check-out activities | `Visitor={visitor-guid}` |

### Time attendance reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `TimeAttendanceActivity` | Calculate time spent in areas by cardholders | Separate attendance schema, uses `Areas` and `Cardholders` |

### Video event reports

Shared characteristics: All reports share video event structure with 10-column response format including camera, timestamp, and event details.

| Report type | Purpose | Key differences |
|-------------|---------|-----------------|
| `Bookmark` | Query video bookmarks | Includes `DescriptionFilter` for text search |
| `MotionEvent` | Query motion detection events | Motion-specific event filtering |
| `FileDeletionEvent` | Query file deletion events | File deletion event types |
| `RecordingEvent` | Query recording start and stop events | Recording state change events |
| `CameraEvent` | Query camera state change events | Camera state transition events |
| `BlockingVideoEvent` | Query video blocking events | Privacy blocking events |

### Video sequence and file reports

Shared characteristics: Video-related queries with camera and time range filtering.

| Report type | Purpose | Unique features |
|-------------|---------|-----------------|
| `VideoSequence` | Query recorded video sequences | Sequence-based with motion filtering |
| `VideoMotion` | Query video motion data | Motion detection details |
| `VideoFile` | Query video archive files | Protection states and file metadata |
| `Thumbnail` | Query video thumbnails | Thumbnail image retrieval |
| `CameraIntegrity` | Query camera integrity check events | Integrity verification results |

### Archive management reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `ArchiverStatisticsReport` | Query archiver performance statistics | Performance metrics and statistics |
| `ArchiveTransferReport` | Query archive transfer group states | Transfer group status |
| `TransferHistoryReport` | Query archive transfer attempt history | Historical transfer data |
| `TransferHistoryDetailsReport` | Query detailed transfer attempt information | Detailed transfer metadata |
| `ArchiverEvent` | Query archiver role events | Archiver event tracking |

### Health and system monitoring reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `HealthEvents` | Query system health event history | Health event tracking |
| `HealthStatistics` | Query health statistics and availability metrics | MTTR, MTBF, uptime metrics |
| `HardwareInventoryReport` | Query hardware inventory for units and devices | Hardware configuration details |

### Audit and compliance reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `AuditTrailsReport` | Entity modification history and audit trails | Entity change tracking |
| `ActivityTrailsReport` | User and system activity tracking | Activity correlation |
| `UnusedCredentials` | List credentials not used in time period | Compliance reporting |
| `UnusedCardholders` | List cardholders with no activity in time period | Compliance reporting |


### License plate recognition (LPR) reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `LprRead` | Query license plate reads | 37 columns including plate, location, images |
| `LprReadById` | Query specific read by ID | Single read retrieval |
| `LprHit` | Query hotlist hits | 82 columns with two read records |
| `LprHitById` | Query specific hit by ID | Single hit retrieval |
| `PatrollerPositions` | Query patroller GPS positions | Location tracking over time |
| `LpmDailyUsage` | Query patroller daily usage statistics | Operating time, stop time metrics |
| `ParkingSession` | Query parking sessions | Entry/exit, durations, violations |
| `ParkingSessionById` | Query specific parking session | Single session retrieval |
| `ParkingZoneOccupancy` | Query parking zone occupancy | Real-time and historical occupancy |
| `ParkingZoneActivity` | Query parking zone activity | Entries, exits, violations |
| `Inventory` | Query LPR inventory records | Permit management |
| `LpmLoginRecorderPerPatroller` | Query patroller logon and logoff history | Logon session tracking |
| `LpmReadsHitsStatsPerDay` | Query daily LPR statistics | Aggregated read/hit counts per day |
| `LpmImage` | Query full-size LPR images | All image types and thumbnails |


### Intrusion management reports

Shared characteristics: Both reports share the same 11-column response format with intrusion-specific filters for areas and units.

| Report type | Purpose | Entity collection filter |
|-------------|---------|--------------------------|
| `IntrusionAreaActivity` | Intrusion area events (armed, disarmed, violations) | `IntrusionAreas` |
| `IntrusionUnitActivity` | Intrusion unit status events (AC fail, battery, tamper) | `IntrusionUnits` |
### Alarm management reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `AlarmActivity` | Query alarm activity and acknowledgments | 17 columns, multiple related tables |

### Incident management reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `Incident` | Query incident records | 15 columns including templates, references, attachments |

### Visitor management reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `Visitor` | Query visitor entity records | 18 columns including check-in/check-out status |

### Advanced access control reports

| Report type | Purpose | Key features |
|-------------|---------|--------------|
| `ExecuteSavedTask` | Execute saved task report configurations | Dynamic schema, pre-configured queries, privilege-based execution |
| `Custom` | Execute custom queries with event filtering | Custom events, entity expansion, extensible properties |
| `AccessControlRawEvent` | Read the events recorded by each Access Manager role and resume after the last processed event | Insertion-time filters, paging by position for each Access Manager role |

## Report-specific filters

Report filters and response formats are grouped by similarity below.

### Querying activity by entity

To query activity for all entities of a type without enumerating individual GUIDs, use the SystemConfiguration entity GUID (`00000000-0000-0000-0000-000000000007`):

| Report | Filter |
|--------|--------|
| `DoorActivity` | `Doors@00000000-0000-0000-0000-000000000007` |
| `ZoneActivity` | `Zones@00000000-0000-0000-0000-000000000007` |
| `ElevatorActivity` | `Elevators@00000000-0000-0000-0000-000000000007` |
| `AreaActivity` | `Areas@00000000-0000-0000-0000-000000000007` |
| `CardholderActivity` | `Cardholders@00000000-0000-0000-0000-000000000007` |
| `CredentialActivity` | `Credentials@00000000-0000-0000-0000-000000000007` |
| `AccessControlUnitActivity` | `Units@00000000-0000-0000-0000-000000000007` |

For `DoorActivity` and `ElevatorActivity`, you can also pass an Area GUID to query all entities attached to that area.

## Access control activity reports

Most access control activity reports share the same base structure, filters, and response format.

### Common characteristics

Reports in this group share the same filters and 13-column response format except for `ZoneActivity`, which is documented separately below.

#### Shared filters (collection-based access control reports)

> [!NOTE]
> `VisitorActivity` uses `Visitor={visitor-guid}`. It does not use a collection filter such as `Visitor@{guid1}@{guid2}`.

| Filter | Type | Required | Description | Example |
|--------|------|----------|-------------|---------|
| `{EntityCollection}` | GUID | Varies | Collection of entity GUIDs to query. The collection name varies by report type (see table below). Required for `DoorActivity` (`Doors`), `ZoneActivity` (`Zones`), and `ElevatorActivity` (`Elevators`). If omitted, the request succeeds but returns an empty result. Use the SystemConfiguration GUID (`00000000-0000-0000-0000-000000000007`) to query all entities of that type. Optional for all other access control reports. | `Cardholders@{guid1}@{guid2}` or `Doors@{door-guid}` |
| `TimeRange` | string | No | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `Events` | int | No | Collection of event types to filter by. Events are pre-filled with default events for the entity type. Use `Events*@` to clear defaults and specify new events (asterisk directly followed by @). | `Events@CardholderAccessGranted@CardholderAccessRefused` or `Events*@DoorForcedOpen@DoorOpenedForTooLong` |
| `CustomEvents` | int | No | Collection of custom event IDs to filter by. | `CustomEvents@1001@1002` |
| `ExcludedExpansionEntities` | GUID | No | Entity GUIDs to exclude from expansion in the query results. | `ExcludedExpansionEntities@{guid1}@{guid2}` |
| `IncludedExpansionEntities` | GUID | No | Area or entity GUIDs to include in the query expansion. | `IncludedExpansionEntities@{guid1}@{guid2}` |
| `OfflinePeriodTypes` | string | No | Not supported in Web SDK `q=` syntax for these reports. | Not supported |
| `AccessDecisionAuthorities` | string | No | Not supported in Web SDK `q=` syntax for these reports. | Not supported |
| `SortOrder` | string | No | Sort order for results. Values: Ascending, Descending. | `SortOrder=Descending` |
| `MaximumResultCount` | int | No | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | No | Query timeout in milliseconds. Default is 60000 (1 minute). | `QueryTimeout=30000` |
| `CustomFields` | string | No | Custom field filters to apply to the query. | `CustomFields@CustomField({custom-field-guid},value)` |

Valid query examples:

CardholderActivity:
```http
GET /report/CardholderActivity?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
GET /report/CardholderActivity?q=Events@AccessGranted,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
GET /report/CardholderActivity?q=Cardholders@{guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
```

DoorActivity:
```http
GET /report/DoorActivity?q=Doors@{door-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
GET /report/DoorActivity?q=Doors@00000000-0000-0000-0000-000000000007,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
```

#### Shared response format (most access control reports)

The response includes these columns:

| Name | Type | Description |
|------|------|-------------|
| Timestamp | Timestamp | The time (UTC) at which the event occurred. |
| EventType | int | The event type integer value of the access control event. |
| UnitGuid | GUID | The unique identifier of the access control unit involved in the event. |
| DeviceGuid | GUID | The unique identifier of the Device (Reader, InputDevice, and other entities) involved in the event. |
| APGuid | GUID | The unique identifier of the access point (DoorSide, and other entities) involved in the event. |
| SourceGuid | GUID | The GUID of the source entity (DoorSide, Door, Area). |
| CredentialGuid | GUID | The unique identifier of the primary Credential involved in the event. |
| CardholderGuid | GUID | The unique identifier of the Cardholder involved in the event. |
| Credential2Guid | GUID | The unique identifier of the second Credential involved in the event. |
| TimeZone | string | The standard name of the time zone in which the event occurred. |
| OccurrencePeriod | int | The offline period type during which the event took place. Values: 0=None (Online), 1=GracePeriod, 2=OfflineAlarmPeriod, 3=Offline. |
| AccessPointGroupGuid | GUID | The unique identifier of the access point group (Door, Area, and other entities) involved in the event. |
| CustomEventMessage | string | The message stored in the custom event description. |

#### Response status

The `Rsp.Status` value indicates whether the returned rows are complete. Handle each value as follows:

- `Ok`: The rows are complete.
- `Partial`: The rows are valid, but the result might be incomplete because an Access Manager role did not complete the query successfully. Possible causes are an access control unit or interface module that is disconnected or recently reconnected, a query error, or a role that is not running. The response does not identify the cause. Process the returned rows, and run the query again after the cause is resolved.
- `TooManyResults`: The rows are only a portion of the matching events. Narrow the time range or add filters so that each query matches fewer events than `MaximumResultCount`. `TooManyResults` takes precedence over `Partial`, so the response does not indicate whether the result is also incomplete for another reason.
- `Fail`: The request could not be completed. Check `Rsp.Result.Message` for error details. The message does not always identify the underlying cause.

The entity filters determine which disconnected units cause `Partial`:

- For `CardholderActivity` and `CredentialActivity` queries that target only cardholders or credentials, any disconnected access control unit on the Access Manager role causes `Partial`, even when those cardholders or credentials have no events on that unit. When `IncludedExpansionEntities` adds doors, elevators, or areas, only a disconnected unit that controls one of those entities causes `Partial`.
- For `DoorActivity`, `ElevatorActivity`, and `AreaActivity`, only a disconnected unit that controls a queried door, elevator, or area causes `Partial`.
- For `AccessControlUnitActivity`, only a disconnected queried unit causes `Partial`.

### Custom events in access control reports

When a Web SDK client raises a custom event on an entity managed by an Access Manager, Security Center records the event in the native access control activity reports. Use the positive custom event ID in the `CustomEvents` filter, and read the returned row from the report that matches the source entity type:

| Source entity | Web SDK report | Entity filter |
|---------------|----------------|---------------|
| Access-control area | `AreaActivity` | `Areas@{area-guid}` |
| Cardholder | `CardholderActivity` | `Cardholders@{cardholder-guid}` |
| Credential | `CredentialActivity` | `Credentials@{credential-guid}` |
| Door | `DoorActivity` | `Doors@{door-guid}` |

Query a door custom event:

```http
GET /report/DoorActivity?q=Doors@{door-guid},CustomEvents@12345,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z),MaximumResultCount=100
```

The report result uses a negative `EventType` value for custom events. For example, custom event ID `12345` appears as `-12345`. The event message appears in `CustomEventMessage`.

Custom events also appear in the `AccessControlRawEvent` report, but with an `EventType` of `0` and without `CustomEventMessage`. Use `DoorActivity`, `CardholderActivity`, `CredentialActivity`, or `AreaActivity` when you need the custom event ID or its message. Do not use `ActivityTrailsReport` for these events because activity trails report administrative activity, not access control event activity.

> [!IMPORTANT]
> Access Manager records custom events only for entities it manages. For areas, use an access-control area that participates in the access control topology.

### Access control report types

| Report type | Entity collection filter | Description | Special notes |
|-------------|-------------------------|-------------|---------------|
| `CardholderActivity` | `Cardholders` | Query cardholder access events | If CardholderGroup GUID is used, all cardholders in the group are queried. |
| `CredentialActivity` | `Credentials` | Query credential usage events | Track when specific credentials were used. |
| `DoorActivity` | `Doors` | Query door access events | If Area GUID is used, all doors in area are queried. If SystemConfiguration GUID is used, all doors in system are queried. |
| `AreaActivity` | `Areas` | Query area entry/exit events | If SystemConfiguration GUID is used, all areas in system are queried. |
| `ElevatorActivity` | `Elevators` | Query elevator access events | If Area GUID is used, all elevators in area are queried. If SystemConfiguration GUID is used, all elevators in system are queried. |
| `AccessControlUnitActivity` | `Units` | Query access control unit events | Track unit events, such as going online or offline. |
| `IntrusionAreaActivity` | `IntrusionAreas` | Query intrusion area events | Track intrusion detection events. |
| `IntrusionUnitActivity` | `IntrusionUnits` | Query intrusion unit events | Track intrusion unit status and events. |

### Example requests

These examples demonstrate common query patterns. Replace `{EntityCollection}` with the appropriate filter name from the table above (for example, `Cardholders`, `Doors`, `Areas`).

Basic query with time range:
```http
GET /report/CardholderActivity?q=Cardholders@{cardholder-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
```

Query multiple entities:
```http
GET /report/DoorActivity?q=Doors@{door-guid-1}@{door-guid-2},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
```

Filter by specific events:
```http
GET /report/CardholderActivity?q=Cardholders@{cardholder-guid},Events@CardholderAccessGranted@CardholderAccessRefused,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
```

Clear default events and add specific events:
```http
GET /report/DoorActivity?q=Doors@{door-guid},Events*@DoorForcedOpen@DoorOpenedForTooLong,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
```

Query by area (expand to all doors in area):
```http
GET /report/DoorActivity?q=Doors@{area-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
```

Query all entities in system:
```http
GET /report/AreaActivity?q=Areas@{system-config-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z),MaximumResultCount=1000
```

Combine multiple filters:
```http
GET /report/CardholderActivity?q=Cardholders@{cardholder-guid},Events@CardholderAccessGranted@CardholderAccessRefused,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z),SortOrder=Descending,MaximumResultCount=500
```

Access control unit activity:
```http
GET /report/AccessControlUnitActivity?q=Units@{unit-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z),MaximumResultCount=100
```

Use `Units@{unit-guid}` to focus the report on one access control unit.

## ZoneActivity report

Use `ZoneActivity` to query zone violations, arming and disarming events, and zone status changes.

> [!NOTE]
> ZoneActivity has a unique 19-column response format that extends the standard Access Control format with additional zone-specific fields (EventId, TimeStampUtc, TimeStampLocal, TimeZoneId, ZoneId, OfflinePeriod).

### Filters

All standard Access Control filters apply (see above), using the `Zones` collection filter.

The query has these characteristics:

- If you provide an area GUID, the report queries all zones attached to the area.
- If you provide the system configuration GUID, the report queries all zones in the system.

### Response format

| Name | Type | Description |
|------|------|-------------|
| `Timestamp` | Timestamp | The time (UTC) at which the event occurred. |
| `EventType` | int | The event type integer value of the access control event. |
| `UnitGuid` | GUID | The unique identifier of the access control unit involved in the event. |
| `DeviceGuid` | GUID | The unique identifier of the Device (Reader, InputDevice, and other entities) involved in the event. |
| `APGuid` | GUID | The unique identifier of the access point (DoorSide, and other entities) involved in the event. |
| `SourceGuid` | GUID | The GUID of the source entity (DoorSide, Door, Area). |
| `CredentialGuid` | GUID | The unique identifier of the primary Credential involved in the event. |
| `CardholderGuid` | GUID | The unique identifier of the Cardholder involved in the event. |
| `Credential2Guid` | GUID | The unique identifier of the second Credential involved in the event. |
| `TimeZone` | string | The standard name of the time zone in which the event occurred. |
| `OccurrencePeriod` | int | The offline period type during which the event took place. Values: 0=None (Online), 1=GracePeriod, 2=OfflineAlarmPeriod, 3=Offline. |
| `AccessPointGroupGuid` | GUID | The unique identifier of the access point group (Door, Area, and other entities) involved in the event. |
| `CustomEventMessage` | string | The message stored in the custom event description. |
| `EventId` | int | The unique identifier of the event occurrence. |
| `TimeStampUtc` | Timestamp | The timestamp (UTC) at which the event occurred. |
| `TimeStampLocal` | Timestamp | The timestamp (local) at which the event occurred. |
| `TimeZoneId` | string | The standard name of the time zone in which the event occurred. |
| `ZoneId` | GUID | The unique identifier of the Zone entity involved in the event. |
| `OfflinePeriod` | int | The offline period type during which the event took place. Values: 0=None (Online), 1=GracePeriod, 2=OfflineAlarmPeriod, 3=Offline. |

### Example request

```http
GET /report/ZoneActivity?q=Zones@{zone-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)
```

## TimeAttendanceActivity

Use `TimeAttendanceActivity` to calculate the time that cardholders spend in areas during a specified period.

> [!IMPORTANT]
> Both `Areas` and `Cardholders` filters are required for this report type.

### Available filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Areas` | GUID | Collection of area GUIDs to track. | `Areas@{area-guid1}@{area-guid2}` |
| `Cardholders` | GUID | Collection of cardholder, cardholder group, or visitor GUIDs to track. | `Cardholders@{cardholder-guid1}@{cardholder-guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `DayStartOffset` | Duration | Sets the local day start time offset. Default is midnight (00:00:00). Use format `HH:MM:SS`. | `DayStartOffset=08:00:00` |
| `SortOrder` | string | Sort order for results. Values: Ascending, Descending. | `SortOrder=Descending` |
| `QueryTimeout` | int | Query timeout in milliseconds. Default is 60000 (1 minute). | `QueryTimeout=30000` |
| `CustomFields` | string | Custom field filters to apply to the query. | `CustomFields@CustomField({custom-field-guid},value)` |

### Response format

The response includes these columns:

| Name | Type | Description |
|------|------|-------------|
| `Date` | string | The date (local time) for the attendance record. ISO 8601 format. |
| `CardholderGuid` | string | The unique identifier (GUID string) of the cardholder. |
| `AreaGuid` | string | The unique identifier (GUID string) of the area. |
| `TotalMinutes` | int | Total time in minutes spent in the area (exclusive). |
| `FirstTimeIn` | string | Timestamp of the first entry into the area. ISO 8601 format. |
| `LastExitTime` | string | Timestamp of the last exit from the area. ISO 8601 format. |
| `TotalMinutesInclusive` | int | Total time in minutes spent in the area (inclusive of entry/exit times). |
| `TimeZoneId` | string | The time zone identifier for the area. |

### Filter examples

Basic time attendance query:
```http
GET /report/TimeAttendanceActivity?q=Areas@{area-guid},Cardholders@{cardholder-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-08T00:00:00Z)
```

Set day start offset (8 AM):
```http
GET /report/TimeAttendanceActivity?q=Areas@{area-guid},Cardholders@{cardholder-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-08T00:00:00Z),DayStartOffset=08:00:00
```

Multiple areas and cardholders:
```http
GET /report/TimeAttendanceActivity?q=Areas@{area-1}@{area-2},Cardholders@{ch-1}@{ch-2},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-08T00:00:00Z)
```

Track cardholder group:
```http
GET /report/TimeAttendanceActivity?q=Areas@{area-guid},Cardholders@{cardholder-group-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-08T00:00:00Z)
```

## Video management reports

> [!IMPORTANT]
> Video reports require an Archiver role to be configured and running in the Security Center system. If video functionality is not available, video report queries will return `"Message": "Query unsuccessful: DispatchFailed"` errors.

### VideoSequence

Use `VideoSequence` to query the periods when video is available for cameras.

> [!NOTE]
> Sequence query results are not influenced by the security level of the user, meaning it will include results when the camera was blocked. To query blocking video events, see BlockingVideoEvent.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (required). | `Cameras@{guid1}@{guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. Defaults to no limit. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

The `Rsp.Result` array contains video sequence rows:

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `StartTime` | string | The start time (UTC) of the video sequence. ISO 8601 format. |
| `EndTime` | string | The end time (UTC) of the video sequence. ISO 8601 format. |
| `Capabilities` | int | Capabilities integer value. |
| `TimeZone` | string | The time zone of the device. |
| `EncoderGuid` | string | The unique identifier (GUID string) of the VideoUnit (video encoder). |
| `UsageGuid` | string | The stream usage GUID string. |
| `OriginGuid` | string | The unique identifier (GUID string) of the origin. |
| `MediaTypeGuid` | string | The media type GUID string. |
| `OriginType` | int | The origin type integer value. |

#### Examples

Query video sequences for a camera during a specified period:

```http
GET /report/VideoSequence?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Limit the number of returned video sequences:

```http
GET /report/VideoSequence?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),MaximumResultCount=100
```

### Bookmark

Use `Bookmark` to query bookmarks that identify points of interest on video timelines.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (required). | `Cameras@{guid1}@{guid2}` |
| `Events` | int | Collection of event types to filter by. | `Events@{event-type1}@{event-type2}` |
| `DescriptionFilter` | String | Filter bookmarks by description text. Searches for partial matches. | `DescriptionFilter=suspect` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. Defaults to no limit. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

The `Rsp.Result` array contains bookmark event rows:

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `EventTime` | string | The event time in UTC when the bookmark was created. ISO 8601 format. |
| `EventType` | int | The event type integer value. |
| `Value` | int | The value associated with the event. |
| `Notes` | string | The bookmark description/notes. |
| `XMLData` | string | Additional XML data associated with the bookmark. |
| `Capabilities` | int | The capabilities integer value. |
| `TimeZone` | string | The time zone of the device. |
| `Thumbnail` | string | Thumbnail image data as base64 string (if available). |

#### Examples

Query bookmarks for a camera over a 7-day period:

```http
GET /report/Bookmark?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-06T00:00:00Z,2025-01-13T00:00:00Z)
```

Query bookmarks for specific camera

```http
GET /report/Bookmark?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Query bookmarks with description filter

```http
GET /report/Bookmark?q=Cameras@{camera-guid},DescriptionFilter=suspect,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Query with specific event types

```http
GET /report/Bookmark?q=Cameras@{camera-guid},Events@42001,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### MotionEvent

Use `MotionEvent` to query motion events detected on camera video streams.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (required). | `Cameras@{guid1}@{guid2}` |
| `Events` | int | Collection of event types to filter by. | `Events@{event-type1}@{event-type2}` |
| `MotionThreshold` | int | The motion threshold value for filtering (0-100). Only returns motion events with motion percentage at or above this threshold. | `MotionThreshold=50` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. Defaults to no limit. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

The `Rsp.Result` array contains motion event rows:

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `EventTime` | string | The event time in UTC when motion was detected. ISO 8601 format. |
| `EventType` | int | The event type integer value. |
| `Value` | int | The motion percentage value (0-100). |
| `Notes` | string | Additional notes. |
| `XMLData` | string | Additional XML data associated with the motion event. |
| `Capabilities` | int | The capabilities integer value. |
| `TimeZone` | string | The time zone of the device. |
| `Thumbnail` | string | Thumbnail image data as base64 string (if available). |

#### Examples

Query motion events for a camera during a specified period:

```http
GET /report/MotionEvent?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Query motion events with a motion threshold:

```http
GET /report/MotionEvent?q=Cameras@{camera-guid},MotionThreshold=50,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Query motion events with a result limit and a motion threshold:

```http
GET /report/MotionEvent?q=Cameras@{camera-guid},MotionThreshold=75,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),MaximumResultCount=100
```

### VideoFile

Use `VideoFile` to query video files stored on archivers, including file paths, sizes, and protection status.

Time range behavior: The `TimeRange` filter matches video files whose recording period overlaps with the specified range. A file is included if it spans over the lower bound of `TimeRange` or starts and ends within the range.

The `SecondStartTime` filter restricts which files are returned by adding an upper limit on file start times. Only files that start before `SecondStartTime` are included.

To find all files that contain video in a specific window (for example, 10:00 to 11:00): set `TimeRange` from your start time to the maximum timestamp value (`9999-12-31T23:59:59Z`), and set `SecondStartTime` to your end time. The maximum timestamp value ensures no file is excluded by its end time, while `SecondStartTime` ensures no file is included that started after your end time.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (required). | `Cameras@{guid1}@{guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. See above for usage details. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `SecondStartTime` | Timestamp | Upper limit to the archive file start time. Use with TimeRange to query files intersecting a specific range. Format: UTC datetime. | `SecondStartTime=2025-01-12T11:00:00Z` |
| `IsInfiniteProtection` | Boolean | Filter to query files with infinite protection status. | `IsInfiniteProtection=true` |
| `ProtectionEndDate` | Timestamp | Filter by protection end date. Format: UTC datetime. | `ProtectionEndDate=2025-12-31T23:59:59Z` |
| `VideoProtectionStates` | string | Collection of video protection states to filter by. | `VideoProtectionStates@Protected@ProtectedByAlarm` |
| `MaximumResultCount` | int | Maximum number of results to return. Defaults to no limit. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

The `Rsp.Result` array contains video file rows:

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The camera unique identifier (GUID string). |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `StartTime` | string | The start time (UTC) of the video file. ISO 8601 format. |
| `EndTime` | string | The end time (UTC) of the video file. ISO 8601 format. |
| `FilePath` | string | The file path on the hard disk (server-side path). |
| `FileSize` | number | The file size in bytes. |
| `MetadataPath` | string | The file path of the metadata file. |
| `ProtectionStatus` | int | The video protection flags: `0=None`, `1=Unprotected`, `2=ProtectionEnding`, `4=Protected`, and `8=ProtectedByAlarm`. |
| `InfiniteProtection` | bool | True if the protection is infinite, otherwise false. |
| `Drive` | string | The hard drive location, such as C:\ or D:\. |
| `Error` | int | The error code integer value (0 if no error). |
| `ProtectionEndDateTime` | string | The date at which the protection ends (UTC). ISO 8601 format. Null if InfiniteProtection is true. |

#### Examples

Query video files for a camera during a specified period:

```http
GET /report/VideoFile?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Query files intersecting a specific time range (10:00 to 11:00)

Set the `TimeRange` upper bound to the maximum timestamp value so no file is excluded by its end time, and use `SecondStartTime` as the effective end of the search window:

```http
GET /report/VideoFile?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-12T10:00:00Z,9999-12-31T23:59:59Z),SecondStartTime=2025-01-12T11:00:00Z
```

Query protected video files

```http
GET /report/VideoFile?q=Cameras@{camera-guid},VideoProtectionStates@Protected,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Query files with infinite protection

```http
GET /report/VideoFile?q=Cameras@{camera-guid},IsInfiniteProtection=true,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-13T00:00:00Z)
```

### VideoMotion

Use `VideoMotion` to query periods when motion was detected in camera video. This report differs from `MotionEvent`, which returns individual motion events.

Motion is evaluated inside the mask: a frame counts as motion when the number of motion blocks inside the mask exceeds `MotionThreshold`, and a motion period starts when that holds for `ConsecutivesFrames` consecutive frames. `Mask` is required; the query fails on the server without it.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (required). | `Cameras@{guid1}@{guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `Mask` | MotionMask | Motion mask defining the area evaluated for motion (required). `MotionMask(width,height,value)` fills the whole grid with one value; `MotionMask(width,height,{v1,v2,...})` takes one value per block, row by row (width times height values). The type name must be written `MotionQuery+MotionMask`, with the `+` encoded as `%2B`. | `Mask=MotionQuery%2BMotionMask(2,2,true)` |
| `MotionThreshold` | int | Number of motion blocks inside the mask that a frame must exceed to count as motion. 0 means any motion in the mask. Values at or above the number of `true` blocks in the mask return nothing. | `MotionThreshold=10` |
| `ConsecutivesFrames` | int | Number of consecutive frames that must reach `MotionThreshold` before a motion period starts. | `ConsecutivesFrames=3` |
| `TimeBetweenFrames` | int | Minimum time between analyzed frames, in milliseconds. | `TimeBetweenFrames=500` |
| `MaximumResultCount` | int | Maximum number of results to return. Defaults to no limit. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

Include the `MotionQuery%2B` prefix in the mask type name. `Mask=MotionMask(...)` without the `MotionQuery%2B` prefix is rejected with an error ending `Please provide full class path (with namespace).`

#### Response format

The `Rsp.Result` array contains motion period rows:

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `StartTime` | string | The start time (UTC) of the motion period. ISO 8601 format. |
| `EndTime` | string | The end time (UTC) of the motion period. ISO 8601 format. |
| `Capabilities` | int | Capabilities integer value. |
| `TimeZone` | string | The time zone of the device. |
| `EncoderGuid` | string | The unique identifier (GUID string) of the VideoUnit (video encoder). |
| `UsageGuid` | string | The stream usage GUID string. |
| `OriginGuid` | string | The unique identifier (GUID string) of the origin. |
| `MediaTypeGuid` | string | The media type GUID string. |
| `OriginType` | int | The origin type integer value. |

#### Examples

Example 1: Query motion periods over the whole frame. A 44x30 mask covers the full frame at the default motion detection grid size:

```http
GET /report/VideoMotion?q=Cameras@{camera-guid},Mask=MotionQuery%2BMotionMask(44,30,true),TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query with a motion threshold sustained over consecutive frames

```http
GET /report/VideoMotion?q=Cameras@{camera-guid},Mask=MotionQuery%2BMotionMask(44,30,true),MotionThreshold=10,ConsecutivesFrames=3,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 3: Restrict detection to part of the frame by passing one value per block, row by row

```http
GET /report/VideoMotion?q=Cameras@{camera-guid},Mask=MotionQuery%2BMotionMask(2,2,{true,true,false,false}),TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### FileDeletionEvent

Use `FileDeletionEvent` to query events when video files were deleted from archive storage.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (optional). | `Cameras@{guid1}@{guid2}` |
| `Events` | int | Collection of event types to filter by. | `Events@{event-type1}@{event-type2}` |
| `DateTimeFilter` | Timestamp | Datetime to query for file deletion events. Format: UTC datetime. | `DateTimeFilter=2025-01-12T10:00:00Z` |
| `FileFilter` | String | File filter to query for file deletion events. Searches for partial file name matches. | `FileFilter=camera01` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. Defaults to no limit. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

The `Rsp.Result` array contains file deletion event rows:

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `EventTime` | string | The event time in UTC when the file was deleted. ISO 8601 format. |
| `EventType` | int | The event type integer value. |
| `Value` | int | The value associated with the event. |
| `Notes` | string | Additional notes about the file deletion. |
| `XMLData` | string | Additional XML data associated with the file deletion event. |
| `Capabilities` | int | The capabilities integer value. |
| `TimeZone` | string | The time zone of the device. |

#### Examples

Example 1: Query all file deletion events

```http
GET /report/FileDeletionEvent?q=TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query with file filter

```http
GET /report/FileDeletionEvent?q=FileFilter=camera01,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### RecordingEvent

Use `RecordingEvent` to query events when cameras start or stop recording.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (required). | `Cameras@{guid1}@{guid2}` |
| `Events` | int | Required. Select the recording event types to return. An empty collection returns no rows. | `Events@{event-type1}@{event-type2}` |
| `StartRecordingFilter` | Boolean | Does not restrict returned rows. Use `Events` instead. | `StartRecordingFilter=true` |
| `StopRecordingFilter` | Boolean | Does not restrict returned rows. Use `Events` instead. | `StopRecordingFilter=true` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. Defaults to no limit. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

The `Rsp.Result` array contains recording event rows:

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `EventTime` | string | The event time in UTC when recording started/stopped. ISO 8601 format. |
| `EventType` | int | The event type integer value. |
| `Value` | int | The value associated with the event. |
| `Notes` | string | Additional notes. |
| `XMLData` | string | Additional XML data associated with the recording event. |
| `Capabilities` | int | The capabilities integer value. |
| `TimeZone` | string | The time zone of the device. |

#### Examples

Example 1: Query automatic recording start and stop events for a camera

```http
GET /report/RecordingEvent?q=Cameras@{camera-guid},Events@ArchivingStartedAutomatically@ArchivingStoppedAutomatically,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query automatic recording start events only

```http
GET /report/RecordingEvent?q=Cameras@{camera-guid},Events@ArchivingStartedAutomatically,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### CameraEvent

Use `CameraEvent` to query camera events, including state changes, configuration changes, and camera-specific notifications.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (required). | `Cameras@{guid1}@{guid2}` |
| `Events` | int | Collection of event types to filter by. | `Events@{event-type1}@{event-type2}` |
| `DescriptionFilter` | String | Filter events by description text. Searches for partial matches. | `DescriptionFilter=offline` |
| `ValueFilter` | int | Filter events by value field. | `ValueFilter=1` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. Defaults to no limit. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

The `Rsp.Result` array contains camera event rows:

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `EventTime` | string | The event time in UTC when the camera event occurred. ISO 8601 format. |
| `EventType` | int | The event type integer value. |
| `Value` | int | The value associated with the event. |
| `Notes` | string | Additional notes or description of the camera event. |
| `XMLData` | string | Additional XML data associated with the camera event. |
| `Capabilities` | int | The capabilities integer value. |
| `TimeZone` | string | The time zone of the device. |

#### Examples

Example 1: Query events for a camera

```http
GET /report/CameraEvent?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query with description filter

```http
GET /report/CameraEvent?q=Cameras@{camera-guid},DescriptionFilter=offline,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### CameraConfiguration

Use `CameraConfiguration` to query camera configuration, including the manufacturer, model, stream settings, recording parameters, network settings, and retention policies.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query (required). | `Cameras@{guid1}@{guid2}` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `GUID` | GUID | The unique identifier of the camera. |
| `Manufacturer` | string | The manufacturer of the camera. |
| `Model` | string | The model of the camera. |
| `StreamUsage` | string | The available stream usage of the camera. |
| `Schedule` | string | The video quality schedule name of the camera. |
| `VideoFormat` | string | The video format. |
| `Resolution` | string | The resolution. |
| `RecordingMode` | string | The recording mode. |
| `NetworkSetting` | string | The network setting connection type. |
| `MulticastAddress` | string | The multicast address. |
| `Port` | string | The port. |
| `Trickling` | string | Trickling: Yes or No. |
| `BitRate` | int | The bitrate. |
| `ImageQuality` | int | The image quality. |
| `KeyFrameInterval` | int | The key frame interval. |
| `KeyFrameIntervalUnits` | int | The key frame interval unit. Values: 0=seconds, 1=images. |
| `FrameRate` | int | The frame rate. |
| `UnitFirmwareVersion` | string | The unit firmware version. |
| `UnitIpAddress` | string | The unit IP address. |
| `RetentionPeriod` | int | Retention period currently applied to the camera. |

#### Examples

Example 1: Query configuration for specific cameras

```http
GET /report/CameraConfiguration?q=Cameras@{camera-guid-1}@{camera-guid-2},MaximumResultCount=100
```

Example 2: Query configuration for a single camera

```http
GET /report/CameraConfiguration?q=Cameras@{camera-guid}
```

### BlockingVideoEvent

Use `BlockingVideoEvent` to query events when a camera is blocked or unblocked because of security level restrictions. The `XMLData` column contains the security level of the user who blocked the camera, `UserLevel`, and the level at which the camera was blocked, `BlockLevel`.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query. | `Cameras@{guid1}@{guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `Events` | int | Collection of event types to filter. | `Events@{eventType1}@{eventType2}` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `EventTime` | string | The event time in UTC. ISO 8601 format. |
| `EventType` | int | The event type integer value. |
| `Value` | int | The value associated with the event. |
| `Notes` | string | Additional notes. |
| `XMLData` | string | XML data containing UserLevel and BlockLevel information. |
| `Capabilities` | int | The capabilities integer value. |
| `TimeZone` | string | The time zone. |
| `Thumbnail` | string | Base64 encoded thumbnail data (if available). |

#### Examples

Example 1: Query all blocking video events

```http
GET /report/BlockingVideoEvent?q=Cameras@{camera-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query blocking events for specific cameras

```http
GET /report/BlockingVideoEvent?q=Cameras@{camera-guid-1}@{camera-guid-2},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### Thumbnail

Use `Thumbnail` to query thumbnail images for specified camera timestamps or time ranges. Use this report to generate thumbnail strips or retrieve thumbnails at specific points in time.

> [!NOTE]
> Every `Thumbnail` query must include at least one `AddTimestamp` or `AddTimestampRange` call. `Cameras@...` alone does not specify a timestamp and does not retrieve thumbnails.

#### Query settings

| Setting | Type | Description | Example |
|--------|------|-------------|---------|
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Timestamp methods

- `AddTimestamp(camera, timestamp, width)`: Query a thumbnail at a specific timestamp.
- `AddTimestamp(camera, timestamp, width, context)`: Query a thumbnail at a specific timestamp with a context GUID.
- `AddTimestampRange(camera, start, end, thumbnailCount, width)`: Query thumbnails in a time range.
- `AddTimestampRange(camera, start, end, thumbnailCount, width, context)`: Query thumbnails in a time range with a context GUID.

#### Response format

The `Rsp.Result` array contains thumbnail rows with these fields:

| Name | Type | Description |
|--------|------|-------------|
| `Camera` | string | The unique identifier (GUID string) of the camera. |
| `Timestamp` | string | The timestamp of the thumbnail. ISO 8601 format. |
| `Thumbnail` | string | Base64-encoded thumbnail image data. |
| `Context` | string | The GUID string of the context. Generally returns empty GUID. |
| `LatestFrame` | string | The timestamp of the last frame when available, otherwise minimum timestamp value. ISO 8601 format. |

#### Examples

Example 1: Query one thumbnail at a timestamp

```http
GET /report/Thumbnail?q=AddTimestamp({camera-guid},{timestamp-utc},{width})
```

Example 2: Query thumbnails over a time range

```http
GET /report/Thumbnail?q=AddTimestampRange({camera-guid},{start-utc},{end-utc},{count},{width})
```

### ArchiverStatisticsReport

Use `ArchiverStatistics` to query archiver statistics, including camera counts, disk space usage, network traffic, and cloud archive information. The query returns refreshed data.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Archivers` | GUID | Collection of archiver role GUIDs to query (required). | `Archivers@{guid1}@{guid2}` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `RoleId` | string | The unique identifier (GUID string) of the archiver role. |
| `ServerId` | string | The unique identifier (GUID string) of the server associated with the role. |
| `ActiveCameras` | int | The number of currently active cameras. |
| `ArchivingCameras` | int | The number of currently archiving cameras. |
| `LoadPercent` | number | The percent load on disk as UsedSpace / (UsedSpace + AvailableSpace) * 100. |
| `ReceivingRate` | int | The receiving rate in bytes per second. |
| `WritingRate` | int | The writing rate in bytes per second. |
| `ArchivingSpan` | string | The archiving span as a formatted time span. |
| `AvailableSpace` | int | The amount of available space on disk in bytes. |
| `FreeSpace` | int | The free space on disk in bytes. |
| `UsedSpace` | int | The amount of used space on disk in bytes. |
| `ComputerNetworkTrafficIn` | int | Network traffic in bytes per second. |
| `ComputerNetworkTrafficOut` | int | Network traffic out bytes per second. |
| `CloudArchivesUploadSpeedInBytesPerSecond` | int | Cloud archives upload speed in bytes per second. |
| `CloudArchivesUploadSpeedStartTime` | string | Cloud archives upload speed calculation range start time. ISO 8601 format. |
| `CloudArchivesUploadSpeedEndTime` | string | Cloud archives upload speed calculation range end time. ISO 8601 format. |
| `CloudArchivesBacklogFilesCount` | int | Cloud archives upload backlog files count. |
| `CloudArchivesBacklogOldestFileStartTime` | string | Cloud archives upload backlog oldest file date. ISO 8601 format. |
| `CloudArchivesBacklogSizeInBytes` | int | Cloud archives upload backlog size in bytes. |

#### Examples

Example 1: Query archiver statistics

```http
GET /report/ArchiverStatisticsReport?q=Archivers@{archiver-role-guid},MaximumResultCount=100
```

Example 2: Query statistics for multiple archivers

```http
GET /report/ArchiverStatisticsReport?q=Archivers@{archiver-role-guid-1}@{archiver-role-guid-2}
```

### ArchiverEvent

Use `ArchiverEvent` to query archiver events, including state changes and disk space warnings.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Archivers` | GUID | Collection of archiver role GUIDs to query. | `Archivers@{guid1}@{guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `Events` | int | Collection of event types to filter. | `Events@{eventType1}@{eventType2}` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |
| `EventTime` | string | The time when the event occurred. ISO 8601 format in UTC. |
| `EventType` | int | The event type integer value. |

#### Examples

Example 1: Query all archiver events

```http
GET /report/ArchiverEvent?q=TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query archiver events for specific archivers

```http
GET /report/ArchiverEvent?q=Archivers@{archiver-role-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### CameraIntegrity

Use `CameraIntegrity` to query events from the Camera Integrity Monitor Analysis Module when the system detects changes such as tampering, obstruction, or scene changes.

> [!NOTE]
> This query will not return any results unless the Camera Integrity Monitor Analysis Module is enabled and one or more cameras are being monitored.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Cameras` | GUID | Collection of camera GUIDs to query. | `Cameras@{guid1}@{guid2}` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `CameraGuid` | string | The unique identifier (GUID string) of the camera. |
| `EventTime` | string | The date of the event. ISO 8601 format in UTC. |
| `EventType` | int | The event type integer value. |
| `Notes` | string | The event notes. |
| `Thumbnail` | string | Base64 encoded thumbnail of the video feed at the time integrity changed. |
| `Value` | int | The value depends on the EventType. |

#### Examples

Example 1: Query all camera integrity events

```http
GET /report/CameraIntegrity?q=Cameras@{camera-guid},MaximumResultCount=100
```

Example 2: Query integrity events for specific cameras

```http
GET /report/CameraIntegrity?q=Cameras@{camera-guid}
```

### ArchiveTransferReport

Use `ArchiveTransferGroup` to query transfer groups and their current state, including their type, status, and timing information.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `TransferGroupIds` | GUID | Collection of transfer group GUIDs to query. | `TransferGroupIds@{guid1}@{guid2}` |
| `OnlyActiveTransfers` | Boolean | Whether to only return currently active transfer groups. | `OnlyActiveTransfers=true` |
| `TotalDuration` | Duration | Duration for collecting transfer-state updates. Maximum: one hour. | `TotalDuration=00:00:10` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `TransferGroupId` | string | The unique identifier (GUID string) of the transfer group. |
| `Name` | string | The name of the transfer group. |
| `Type` | int | The transfer group type integer value. |
| `Duration` | string | The duration as a formatted time span. |
| `Status` | int | The transfer state status integer value. |
| `Progress` | int | Progress value. |
| `LastTransferStart` | string | Last transfer start time. ISO 8601 format. |
| `LastTransferEnd` | string | Last transfer end time. ISO 8601 format. |
| `LastTransferStatus` | int | Last transfer status integer value. |
| `NextTransferStart` | string | Next transfer start time. ISO 8601 format. |
| `ArchiveSourceGuid` | string | The unique identifier (GUID string) of the source archiver. |

#### Examples

Example 1: Query all archive transfers

```http
GET /report/ArchiveTransferReport?q=MaximumResultCount=100
```

Example 2: Query only active transfers

```http
GET /report/ArchiveTransferReport?q=OnlyActiveTransfers=true
```

### TransferHistoryReport

Use `ArchiveTransferAttempt` to query transfer group attempt history, including the trigger reason, type, result, and retry information.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `TransferGroupsToQuery` | GUID | List of transfer group GUIDs to query. | `TransferGroupsToQuery@{guid1}@{guid2}` |
| `ResultsCount` | int | Number of results returned for each transfer group. | `ResultsCount=50` |
| `RowId` | Long | Specific report row to query. | `RowId=12345` |
| `ResultsTimeRange` | DateTimeRange | Specific date time range to query. | `ResultsTimeRange=DateTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `TransferResultsFilter` | int | Specific transfer results to filter. | `TransferResultsFilter@{result1}@{result2}` |
| `TransferTypeFilter` | int | Specific transfer types to filter. | `TransferTypeFilter@{type1}@{type2}` |
| `TriggerReasonFilter` | int | Specific trigger reasons to filter. | `TriggerReasonFilter@{reason1}@{reason2}` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `TransferGroupId` | string | The unique identifier (GUID string) of the transfer group. |
| `InitialStartTime` | string | The start time (trigger time) of the transfer group attempt. ISO 8601 format. |
| `EndTransferTime` | string | The end time of the transfer group attempt. ISO 8601 format. |
| `triggerReason` | int | The trigger reason integer value of the transfer group attempt. |
| `transferType` | int | The transfer type integer value of the transfer group. |
| `transferResult` | int | The transfer result integer value of the transfer group attempt. |
| `PartialFailure` | bool | Whether the transfer group attempt partially failed. |
| `RetryCount` | int | The number of retry attempts for the transfer group attempt. |
| `RowId` | int | The row ID of the transfer group attempt. |

#### Examples

Example 1: Query transfer history

```http
GET /report/TransferHistoryReport?q=ResultsTimeRange=DateTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query transfer history with result count limit

```http
GET /report/TransferHistoryReport?q=TransferGroupsToQuery@{guid},ResultsCount=10
```

### TransferHistoryDetailsReport

Use `ArchiveTransferAttemptDetail` to query collection-level details for specific archive transfer attempts, including transfer results, error codes, and transferred data.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `TransferGroupId` | GUID | The specific transfer group to query. | `TransferGroupId={guid}` |
| `TransferAttemptIds` | int | List of specific transfer group attempt row IDs to query (long integers, not GUIDs). | `TransferAttemptIds@{row-id1}@{row-id2}` |
| `CollectionIds` | GUID | List of specific collection GUIDs to query. | `CollectionIds@{guid1}@{guid2}` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `TransferGroupAttemptId` | int | The unique identifier of the transfer group attempt associated with this result. |
| `CollectionId` | string | The Collection id (GUID string) of the associated transfer collection attempt. |
| `transferResult` | int | The transfer result integer value of the associated transfer collection attempt. |
| `errorCode` | int | The error code integer value of the associated transfer collection attempt. |
| `TransferredDataSize` | int | The amount of data transferred on the associated transfer collection attempt in bytes. |

#### Examples

Example 1: Query transfer history details for a transfer group

```http
GET /report/TransferHistoryDetailsReport?q=TransferGroupId={transfer-group-guid}
```

Example 2: Query transfer history details for specific attempts

```http
GET /report/TransferHistoryDetailsReport?q=TransferAttemptIds@{row-id1}@{row-id2}
```

### AuditTrailsReport

Use the audit trail report to query entity modifications, including who made each change, when the change occurred, what changed, and the old and new values.

> [!NOTE]
> This query does not support custom field filtering.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `QueryEntities` | GUID | Collection of entity GUIDs to query audit trails for. | `QueryEntities@{guid1}@{guid2}` |
| `Users` | GUID | Collection of user/role GUIDs who made modifications. | `Users@{guid1}@{guid2}` |
| `EntityTypes` | `EntityType` | Collection of entity types to query. Cannot be used with `QueryEntities`. | `EntityTypes@Cardholder@AccessPoint` |
| `Applications` | `ApplicationType` | Collection of application types that made modifications. | `Applications@SecurityDesk@ConfigTool` |
| `IncludedAreas` | GUID | Area GUIDs to include in query. | `IncludedAreas@{guid1}@{guid2}` |
| `ExcludedAreas` | GUID | Area GUIDs to exclude from query. | `ExcludedAreas@{guid1}@{guid2}` |
| `AuditAttributes` | GUID | Specific audit attribute (property ID) GUIDs to query. | `AuditAttributes@{guid1}@{guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `Id` | int | The unique Id number. |
| `Guid` | string | The GUID string of the entity being audited. |
| `ModificationTimeStamp` | string | The modification time stamp in UTC. ISO 8601 format. |
| `ModifiedBy` | string | The GUID string of the entity that modified the audited entity. |
| `SourceApplicationGuid` | string | The GUID string of the application entity (Config Tool, Security Desk, SDK, and other entities). |
| `Name` | string | The name of the audited entity. |
| `ModifiedByAsString` | string | The name of the entity that modified the audited entity. |
| `SourceApplicationAsString` | string | The name of the application that did the modification. |
| `Machine` | string | The machine name. |
| `SourceApplicationType` | int | The application type integer value. |
| `OldValue` | string | The old value. |
| `NewValue` | string | The new value. |
| `CustomFieldId` | string | The custom field id (GUID string). Can be empty GUID. |
| `CustomFieldName` | string | The custom field name. Can be empty. |
| `CustomFieldValueType` | int | The custom field value type integer. |
| `AuditTrailModificationType` | int | The audit trail modification type integer. |
| `Type` | int | The entity type integer value. |
| `Description` | string | The description. |
| `AuditTrailModificationSubTypes` | int | Obsolete. Always returns None (0). |
| `Value` | string | Serialized meta information about the audit trail. |

#### Examples

Example 1: Query audit trails for specific entities

```http
GET /report/AuditTrailsReport?q=QueryEntities@{entity-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query audit trails by entity type

```http
GET /report/AuditTrailsReport?q=EntityTypes@{type1}@{type2},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### ActivityTrailsReport

Use `ActivityTrailsReport` to query user and system activities, including the initiator, activity, impacted entity, time, and source.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `ImpactedEntities` | GUID | Collection of entity GUIDs that were affected by activities. | `ImpactedEntities@{guid1}@{guid2}` |
| `InitiatorEntities` | GUID | Collection of role/user GUIDs that caused activities. | `InitiatorEntities@{guid1}@{guid2}` |
| `ImpactedEntityTypes` | `EntityType` | Collection of entity types that were impacted. Cannot be used with `ImpactedEntities`. | `ImpactedEntityTypes@Cardholder@Door` |
| `InitiatorEntityTypes` | `EntityType` | Collection of entity types that initiated activities. Cannot be used with `InitiatorEntities`. | `InitiatorEntityTypes@User@Role` |
| `Activities` | `ActivityType` | Collection of specific activity types to filter. | `Activities@VideoExport@GenerateReport` |
| `Applications` | `ApplicationType` | Collection of application types that initiated activities. | `Applications@SecurityDesk@ConfigTool` |
| `Events` | `EventType` | Collection of event types to filter (PTZ events). | `Events@{event-type}@{event-type}` |
| `Description` | String | Description text to search for. | `Description=login` |
| `IncludedAreas` | GUID | Area GUIDs to include in query. | `IncludedAreas@{guid1}@{guid2}` |
| `ExcludedAreas` | GUID | Area GUIDs to exclude from query. | `ExcludedAreas@{guid1}@{guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. | `QueryTimeout=30000` |

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `InitiatorEntityId` | string | GUID string of the initiator of the activity. |
| `InitiatorEntityName` | string | Name of the initiator of the activity. |
| `InitiatorEntityType` | int | Type integer of the initiator. |
| `InitiatorEntityTypeName` | string | Type name of the initiator. |
| `InitiatorEntityVersion` | string | Version of the initiator (if applicable). |
| `Description` | string | Description of the activity. |
| `ActivityType` | int | Type integer of activity. |
| `ActivityTypeName` | string | Activity type name. |
| `ImpactedEntityId` | string | GUID string of the entity impacted by the activity. |
| `ImpactedEntityName` | string | Name of the entity impacted. |
| `ImpactedEntityType` | int | Type integer of the impacted entity. |
| `ImpactedEntityTypeName` | string | Type name of impacted entity. |
| `InitiatorMachineName` | string | Machine name initiating the activity. |
| `InitiatorApplicationType` | int | Application type integer that initiated the activity. |
| `InitiatorApplicationName` | string | Application name that initiated the activity. |
| `InitiatorApplicationVersion` | string | Version of the application. |
| `EventTimestamp` | string | Timestamp when the activity occurred in UTC. ISO 8601 format. |

#### Examples

Example 1: Query all activity trails

```http
GET /report/ActivityTrailsReport?q=TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 2: Query activities for specific impacted entities

```http
GET /report/ActivityTrailsReport?q=ImpactedEntities@{entity-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Example 3: Query activities by initiator users

```http
GET /report/ActivityTrailsReport?q=InitiatorEntities@{user-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

## License plate recognition (LPR) reports

These reports cover reads, hits, patroller activity, parking activity, and related images.

### LprRead

Use `LprRead` to query license plate reads captured by LPR units or patrollers.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `SourceIds` | GUID | Collection of LPR unit, patroller, or device GUIDs. | `SourceIds@{lpr-unit-guid}` |
| `Plates` | string | License plate numbers to filter by. | `Plates@ABC123@XYZ789` |
| `PartialMatchPlates` | Boolean | Perform partial matching on plates. | `PartialMatchPlates=true` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `ReadId` | GUID | Unique identifier for the license plate read |
| `UserId` | GUID | User who performed the read (for manual reads) |
| `UnitId` | GUID | LPR unit that captured the read |
| `PatrollerId` | GUID | Patroller associated with the read |
| `LotId` | GUID | Parking lot where the read occurred |
| `PermitCategoryId` | GUID | Permit category associated with the read |
| `LprCameraDeviceId` | GUID | LPR camera device that captured the plate |
| `Timestamp` | Timestamp | Local timestamp when the read occurred |
| `TimestampUtc` | Timestamp | UTC timestamp when the read occurred |
| `TimeZoneId` | string | Time zone identifier for the read location |
| `Plate` | string | License plate number captured |
| `PlateState` | string | State/province of the license plate |
| `MapType` | int | Map coordinate system type |
| `X` | double | X coordinate on the map |
| `Y` | double | Y coordinate on the map |
| `Street` | string | Street name where the read occurred |
| `CivicNumber` | int | Civic/street number where the read occurred |
| `UnitHeading` | double | Heading direction of the LPR unit (degrees) |
| `UnitSpeed` | double | Speed of the LPR unit when read was captured |
| `IsManualRead` | bool | Indicates if the read was manually entered |
| `IsHit` | bool | Indicates if the read matched a hotlist rule |
| `LprImage` | byte[] | Full-size LPR image data |
| `LprThumbnailImage` | byte[] | Thumbnail version of the LPR image |
| `ContextImage` | byte[] | Full-size context image showing vehicle and surroundings |
| `ContextThumbnailImage` | byte[] | Thumbnail version of the context image |
| `OverviewOrTireImage` | byte[] | Full-size overview or tire image |
| `OverviewOrTireThumbnailImage` | byte[] | Thumbnail version of the overview or tire image |
| `Watermark` | byte[] | Digital watermark data for image authentication |
| `IsProtected` | bool | Indicates if the read is protected from deletion |
| `ZoneId` | GUID | Parking zone where the read occurred |
| `TimestampImported` | Timestamp | Local timestamp when the read was imported to the system |
| `TimestampImportedUtc` | Timestamp | UTC timestamp when the read was imported to the system |
| `AttributesXml` | string | XML-formatted custom attributes for the read |
| `ProtectionExpirationUtc` | Timestamp | UTC timestamp when protection expires |
| `InventoryIndex` | short | Index for inventory tracking |
| `AdditionalMediaContent` | byte[] | Full-size additional media content |
| `AdditionalMediaThumbnailContent` | byte[] | Thumbnail version of additional media content |

#### HTTP request example

```http
GET /report/LprRead?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),SourceIds@{lpr-unit-guid},MaximumResultCount=100
```

### LprHit

Use `LprHit` to query license plate hits, which are reads that match hotlist rules. The report includes details for up to two associated reads and hit metadata.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `SourceIds` | GUID | Collection of LPR unit, patroller, or device GUIDs. | `SourceIds@{lpr-unit-guid}` |
| `Plates` | string | License plate numbers to filter by. | `Plates@ABC123` |
| `LprRuleIds` | GUID | LPR rule GUIDs (hotlist, overtime, permit). | `LprRuleIds@{rule-guid}` |
| `HitTypes` | string | Hit types to filter by. | `HitTypes@Hotlist@Overtime` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `HitId` | GUID | Unique identifier for the hit |
| `LprRuleId` | GUID | LPR rule (hotlist) that triggered the hit |
| `HitType` | int | Type of hit. Values: 0=Hotlist, 1=Overtime, 2=Permit, 3=SharedPermit. |
| `ReasonType` | int | Reason code for the hit |
| `UserActionType` | int | User action taken on the hit |
| `Timestamp` | Timestamp | Local timestamp when the hit occurred |
| `TimestampUtc` | Timestamp | UTC timestamp when the hit occurred |
| `Read1Id` | GUID | GUID of the first associated read |
| `Read2Id` | GUID | GUID of the second associated read (for overtime hits) |
| `TimeZoneId` | string | Time zone identifier for the hit |
| `Read1ReadId` | GUID | Unique identifier for the first read |
| `Read1UserId` | GUID | User who performed the first read |
| `Read1UnitId` | GUID | LPR unit that captured the first read |
| `Read1PatrollerId` | GUID | Patroller associated with the first read |
| `Read1LotId` | GUID | Parking lot where the first read occurred |
| `Read1PermitCategoryId` | GUID | Permit category for the first read |
| `Read1LprCameraDeviceId` | GUID | LPR camera device for the first read |
| `Read1Timestamp` | Timestamp | Local timestamp of the first read |
| `Read1TimestampUtc` | Timestamp | UTC timestamp of the first read |
| `Read1TimeZoneId` | string | Time zone identifier for the first read |
| `Read1Plate` | string | License plate number from the first read |
| `Read1PlateState` | string | State/province from the first read |
| `Read1MapType` | int | Map coordinate system type for the first read |
| `Read1X` | double | X coordinate for the first read |
| `Read1Y` | double | Y coordinate for the first read |
| `Read1Street` | string | Street name for the first read |
| `Read1CivicNumber` | int | Civic number for the first read |
| `Read1UnitHeading` | double | Unit heading for the first read (degrees) |
| `Read1UnitSpeed` | double | Unit speed for the first read |
| `Read1IsManualRead` | bool | Indicates if the first read was manual |
| `Read1IsHit` | bool | Indicates if the first read matched a rule |
| `Read1LprImage` | byte[] | LPR image from the first read |
| `Read1LprThumbnailImage` | byte[] | LPR thumbnail from the first read |
| `Read1ContextImage` | byte[] | Context image from the first read |
| `Read1ContextThumbnailImage` | byte[] | Context thumbnail from the first read |
| `Read1OverviewOrTireImage` | byte[] | Overview/tire image from the first read |
| `Read1OverviewOrTireThumbnailImage` | byte[] | Overview/tire thumbnail from the first read |
| `Read1Watermark` | byte[] | Watermark from the first read |
| `Read1IsProtected` | bool | Protection status of the first read |
| `Read1ZoneId` | GUID | Zone where the first read occurred |
| `Read1TimestampImported` | Timestamp | Local import timestamp for the first read |
| `Read1TimestampImportedUtc` | Timestamp | UTC import timestamp for the first read |
| `Read1AttributesXml` | string | Custom attributes for the first read |
| `Read1ProtectionExpirationUtc` | Timestamp | Protection expiration for the first read |
| `Read1InventoryIndex` | short | Inventory index for the first read |
| `Read1AdditionalMediaContent` | byte[] | Additional media from the first read |
| `Read2ReadId` | GUID | Unique identifier for the second read |
| `Read2UserId` | GUID | User who performed the second read |
| `Read2UnitId` | GUID | LPR unit that captured the second read |
| `Read2PatrollerId` | GUID | Patroller associated with the second read |
| `Read2LotId` | GUID | Parking lot where the second read occurred |
| `Read2PermitCategoryId` | GUID | Permit category for the second read |
| `Read2LprCameraDeviceId` | GUID | LPR camera device for the second read |
| `Read2Timestamp` | Timestamp | Local timestamp of the second read |
| `Read2TimestampUtc` | Timestamp | UTC timestamp of the second read |
| `Read2TimeZoneId` | string | Time zone identifier for the second read |
| `Read2Plate` | string | License plate number from the second read |
| `Read2PlateState` | string | State/province from the second read |
| `Read2MapType` | int | Map coordinate system type for the second read |
| `Read2X` | double | X coordinate for the second read |
| `Read2Y` | double | Y coordinate for the second read |
| `Read2Street` | string | Street name for the second read |
| `Read2CivicNumber` | int | Civic number for the second read |
| `Read2UnitHeading` | double | Unit heading for the second read (degrees) |
| `Read2UnitSpeed` | double | Unit speed for the second read |
| `Read2IsManualRead` | bool | Indicates if the second read was manual |
| `Read2IsHit` | bool | Indicates if the second read matched a rule |
| `Read2LprImage` | byte[] | LPR image from the second read |
| `Read2LprThumbnailImage` | byte[] | LPR thumbnail from the second read |
| `Read2ContextImage` | byte[] | Context image from the second read |
| `Read2ContextThumbnailImage` | byte[] | Context thumbnail from the second read |
| `Read2OverviewOrTireImage` | byte[] | Overview/tire image from the second read |
| `Read2OverviewOrTireThumbnailImage` | byte[] | Overview/tire thumbnail from the second read |
| `Read2Watermark` | byte[] | Watermark from the second read |
| `Read2IsProtected` | bool | Protection status of the second read |
| `Read2ZoneId` | GUID | Zone where the second read occurred |
| `Read2TimestampImported` | Timestamp | Local import timestamp for the second read |
| `Read2TimestampImportedUtc` | Timestamp | UTC import timestamp for the second read |
| `Read2AttributesXml` | string | Custom attributes for the second read |
| `Read2ProtectionExpirationUtc` | Timestamp | Protection expiration for the second read |
| `Read2InventoryIndex` | short | Inventory index for the second read |
| `Read2AdditionalMediaContent` | byte[] | Additional media from the second read |

#### HTTP request example

```http
GET /report/LprHit?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),HitTypes@Hotlist,MaximumResultCount=100
```

### PatrollerPositions

Use `LpmGpsPosition` to query GPS position history for patrollers and track their movements over time.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Patrollers` | GUID | Patroller GUIDs to query positions for. | `Patrollers@{patroller-guid}` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=1000` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `PatrollerPositionId` | GUID | The unique identifier of the Patroller position. |
| `PatrollerId` | GUID | The unique identifier of the Patroller. |
| `Timestamp` | Timestamp | The timestamp. |
| `TimestampUtc` | Timestamp | The timestamp (UTC). |
| `TimeZoneId` | string | The time zone. |
| `MapType` | int | The map type. |
| `X` | int | The x position. |
| `Y` | int | The y position. |
| `Heading` | string | The heading. |
| `Speed` | string | The speed. |

#### HTTP request example

```http
GET /report/PatrollerPositions?q=TimeRange.SetTimeRange(2025-01-15T12:00:00Z,2025-01-15T13:00:00Z),Patrollers@{patroller-guid},MaximumResultCount=1000
```

### LpmDailyUsage

Use `LpmDailyUsage` to query daily patroller usage statistics, including operating time, stop time, and application usage patterns.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `PatrollerId` | GUID | Patroller GUID to query (required). | `PatrollerId={patroller-guid}` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=31` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `Timestamp` | Timestamp | Day of the Patroller shift. |
| `MaxShutdownTime` | double | Single longest number of minutes in a day that the Patroller application is closed. |
| `MaxShutdownTimePercent` | double | Percentage of Longest shutdown over the total number of minutes in a day. |
| `MaxStopTime` | double | Single longest number of minutes in a day that the vehicle is stationary. |
| `MaxStopTimePercent` | double | Percentage of longest stop time over operating time. |
| `OperatingTime` | double | Total number of minutes in a day that the Patroller application is open. |
| `TotalShutdownTime` | double | Total shutdown duration for the day, in minutes. |
| `TotalShutdownTimePercent` | double | Total shutdown duration as a percentage of a 24-hour day. |
| `TotalStopTime` | double | Total number of minutes in operating time when the vehicle is stationary. |
| `TotalStopTimePercent` | double | Percentage of total stop time over operating time. |
| `Instances` | int | Total number of times the Patroller application is opened during the day. |

#### HTTP request example

```http
GET /report/LpmDailyUsage?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),PatrollerId={patroller-guid},MaximumResultCount=31
```

### LprReadById

Use `LprReadById` to query a specific license plate read by its unique identifier.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `ReadId` | GUID | The unique identifier of the read (required). | `ReadId={read-guid}` |
| `UnitSource` | GUID | The GUID of the LPR unit (required if PatrollerSource not set). | `UnitSource={lpr-unit-guid}` |
| `PatrollerSource` | GUID | The GUID of the patroller (required if UnitSource not set). | `PatrollerSource={patroller-guid}` |
| `TimeRange` | string | Time range where the read occurred. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |

> [!NOTE]
> Either `UnitSource` or `PatrollerSource` must be specified.

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `ReadId` | GUID | The unique identifier of the read. |
| `UserId` | GUID | The unique identifier of the User. |
| `UnitId` | GUID | The unique identifier of the LprUnit. |
| `PatrollerId` | GUID | The unique identifier of the Patroller. |
| `LotId` | GUID | The unique identifier of the Lot. This can be Guid.Empty |
| `PermitCategoryId` | GUID | The unique identifier of the permit category. This can be Guid.Empty |
| `LprCameraDeviceId` | GUID | The unique identifier of the LprCamera. |
| `Timestamp` | Timestamp | The Timestamp. |
| `TimestampUtc` | Timestamp | The Timestamp (UTC). |
| `TimeZoneId` | string | The time zone. |
| `Plate` | string | The plate number. |
| `PlateState` | string | The plate state. |
| `MapType` | int | The map type. |
| `X` | double | The X coordinate. |
| `Y` | double | The Y Coordinate. |
| `Street` | string | The street name. |
| `CivicNumber` | int | The civic number. |
| `UnitHeading` | double | The heading of the unit. |
| `UnitSpeed` | double | The speed of the unit. |
| `IsManualRead` | bool | Boolean indicating whether the read is manual or automatic. |
| `IsHit` | bool | The hit, true or false. |
| `LprImage` | byte[] | The Lpr image. |
| `LprThumbnailImage` | byte[] | The Lpr thumbnail image. |
| `ContextImage` | byte[] | The context image. |
| `ContextThumbnailImage` | byte[] | The context thumbnail image. |
| `OverviewOrTireImage` | byte[] | The overview or tire image. |
| `OverviewOrTireThumbnailImage` | byte[] | The overview or tire thumbnail image. |
| `Watermark` | byte[] | The watermark. |
| `IsProtected` | bool | The protected information. True if it is protected, otherwise false. |
| `ZoneId` | GUID | The unique identifier of the shared permit rule. |
| `HasValidWatermark` | bool | True if it has a valid watermark, otherwise false. |
| `TimestampImported` | Timestamp | The timestamp imported. |
| `TimestampImportedUtc` | Timestamp | The timestamp imported (UTC). |
| `AttributesXml` | string | The xml attributes. |
| `AdditionalMediaContent` | byte[] | The additional media content. |
| `AdditionalMediaThumbnailContent` | byte[] | The additional media thumbnail content. |

#### HTTP request example

```http
GET /report/LprReadById?q=ReadId={read-guid},UnitSource={lpr-unit-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)
```

### LprHitById

Use `LprHitById` to query a specific license plate hit by its unique identifier.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `HitId` | GUID | The unique identifier of the hit (required). | `HitId={hit-guid}` |
| `UnitSource` | GUID | The GUID of the LPR unit (required if PatrollerSource not set). | `UnitSource={lpr-unit-guid}` |
| `PatrollerSource` | GUID | The GUID of the patroller (required if UnitSource not set). | `PatrollerSource={patroller-guid}` |
| `TimeRange` | string | Time range where the hit occurred. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |

> [!NOTE]
> Either `UnitSource` or `PatrollerSource` must be specified.

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `HitId` | GUID | The unique identifier of the Hit. |
| `LprRuleId` | GUID | The unique identifier of the SharedPermitRule entity. |
| `Timestamp` | Timestamp | The timestamp of the hit. |
| `TimestampUtc` | Timestamp | The timestamp of the hit (UTC). |
| `TimeZoneId` | string | The time zone. |
| `UserActionType` | int | The operator action taken on the hit. See [HitUserAction enumeration](web-sdk-enumerations#hituseraction-enumeration). |
| `HitType` | int | The hit type. See [HitType enumeration](web-sdk-enumerations#hittype-enumeration). |
| `ReasonType` | int | The hit reason. See [HitReason enumeration](web-sdk-enumerations#hitreason-enumeration). |
| `ExtraInfo` | string | The extra information. |
| `AttributesXml` | string | The xml attributes. |
| `Read1Id` | GUID | The unique identifier of the Read1. |
| `Read1UserId` | GUID | The unique identifier of the user id. This can return Guid.Empty. |
| `Read1UnitId` | GUID | The unique identifier of the LprUnit entity. |
| `Read1PatrollerId` | GUID | The unique identifier of the Patroller. |
| `Read1LotId` | GUID | The unique identifier of the LotId. |
| `Read1PermitCategoryId` | GUID | The unique identifier of the Permit category id. |
| `Read1LprCameraDeviceId` | GUID | The unique identifier of the Device entity. |
| `Read1Timestamp` | Timestamp | The read timestamp. |
| `Read1TimestampUtc` | Timestamp | The read timestamp (UTC). |
| `Read1TimeZoneId` | string | The time zone. |
| `Read1Plate` | string | The license plate. |
| `Read1PlateState` | string | The license plate state. |
| `Read1MapType` | int | The map type. |
| `Read1X` | double | The read x coordinates. |
| `Read1Y` | double | The read y coordinates. |
| `Read1Street` | string | The street. |
| `Read1CivicNumber` | int | The civic number. |
| `Read1UnitHeading` | double | The heading coordinates. |
| `Read1UnitSpeed` | double | The unit speed. |
| `Read1IsManualRead` | bool | Boolean indicating whether the read is manual or automatic. |
| `Read1LprImage` | Byte[] | The Lpr image. |
| `Read1LprThumbnailImage` | Byte[] | The Lpr thumbnail image. |
| `Read1ContextImage` | Byte[] | The context image. |
| `Read1ContextThumbnailImage` | Byte[] | The context thumbnail image. |
| `Read1OverviewOrTireImage` | Byte[] | The overview or tire image. |
| `Read1OverviewOrTireThumbnailImage` | Byte[] | The overview of thumbnail image. |
| `Read1Watermark` | Byte[] | The read watermark. |
| `Read2Id` | GUID | The unique identifier of the Read2. |
| `Read2UserId` | GUID | The unique identifier of the user id. This can return Guid.Empty. |
| `Read2UnitId` | GUID | The unique identifier of the LprUnit entity. |
| `Read2PatrollerId` | GUID | The unique identifier of the Patroller. |
| `Read2LotId` | GUID | The unique identifier of the LotId. |
| `Read2PermitCategoryId` | GUID | The unique identifier of the Permit category id. |
| `Read2LprCameraDeviceId` | GUID | The unique identifier of the Device entity. |
| `Read2Timestamp` | Timestamp | The read timestamp. |
| `Read2TimestampUtc` | Timestamp | The read timestamp (UTC). |
| `Read2TimeZoneId` | String | The time zone. |
| `Read2Plate` | String | The license plate. |
| `Read2PlateState` | String | The license plate state. |
| `Read2MapType` | Int32 | The map type. |
| `Read2X` | double | The read x coordinates. |
| `Read2Y` | double | The read y coordinates. |
| `Read2Street` | string | The street. |
| `Read2CivicNumber` | int | The civic number. |
| `Read2UnitHeading` | double | The heading coordinates. |
| `Read2UnitSpeed` | double | The unit speed. |
| `Read2IsManualRead` | bool | Boolean indicating whether the read is manual or automatic. |
| `Read2LprImage` | Byte[] | The Lpr image. |
| `Read2LprThumbnailImage` | Byte[] | The Lpr thumbnail image. |
| `Read2ContextImage` | Byte[] | The context image. |
| `Read2ContextThumbnailImage` | Byte[] | The context thumbnail image. |
| `Read2OverviewOrTireImage` | Byte[] | The overview or tire image. |
| `Read2OverviewOrTireThumbnailImage` | Byte[] | The overview or tire thumbnail image from the second read. |
| `Read2Watermark` | Byte[] | The read watermark. |
| `Watermark` | Byte[] | The watermark. |
| `IsProtected` | bool | The isProtected. true if it is protected, otherwise false. |
| `RejectReason` | string | The reject reason. |
| `Read1ZoneId` | GUID | The unique identifier of the SharedPermitRule entity. |
| `Read2ZoneId` | GUID | The unique identifier of the SharedPermitRule entity. |
| `TimestampImported` | Timestamp | The timestamp imported. |
| `TimestampImportedUtc` | Timestamp | The timestamp imported (Utc). |
| `Read1TimestampImported` | Timestamp | The read1 timestamp imported. |
| `Read1TimestampImportedUtc` | Timestamp | The read1 timestamp imported (Utc). |
| `Read2TimestampImported` | Timestamp | The read2 timestamp imported. |
| `Read2TimestampImportedUtc` | Timestamp | The read2 timestamp imported (Utc). |
| `Read1AttributesXml` | string | The read1 attributes xml. |
| `Read2AttributesXml` | string | The read2 attributes xml. |
| `ProtectionExpirationUtc` | Timestamp | The protection expiration (UTC). |
| `Read1AdditionalMediaContent` | Byte[] | The additional media content. |
| `Read1AdditionalMediaThumbnailContent` | Byte[] | The additional media thumbnail content. |
| `Read2AdditionalMediaContent` | Byte[] | The additional media content. |
| `Read2AdditionalMediaThumbnailContent` | Byte[] | The additional media thumbnail content. |

#### HTTP request example

```http
GET /report/LprHitById?q=HitId={hit-guid},UnitSource={lpr-unit-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)
```

### ParkingSession

Use `ParkingSession` to query parking session information, including entry and exit times, durations, violations, and payment status.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `ParkingZones` | GUID | Parking zone GUIDs to filter by. | `ParkingZones@{zone-guid}` |
| `PermitIds` | GUID | Permit GUIDs to filter by. | `PermitIds@{permit-guid}` |
| `Plates` | string | License plate numbers to filter by. | `Plates@ABC123` |
| `SessionStates` | int | Session states to filter by. | `SessionStates@0@3` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `ParkingZoneId` | GUID | Unique identifier of the parking zone |
| `ParkingZoneRuleId` | GUID | Parking zone rule that governs this session |
| `ParkingSessionId` | GUID | Unique identifier for the parking session |
| `EntryPlateNumber` | string | License plate number captured at entry |
| `EntryContextImage` | byte[] | Context image captured at session entry |
| `EntryLPRImage` | byte[] | LPR image captured at session entry |
| `ExitPlateNumber` | string | License plate number captured at exit |
| `StartTimestamp` | Timestamp | Timestamp when the parking session started |
| `ViolationTimestamp` | Timestamp | Timestamp when a violation was detected |
| `CompletedTimestamp` | Timestamp | Timestamp when the session was completed |
| `TotalDuration` | Duration | Total duration of the parking session |
| `SessionState` | int | Current state of the parking session. Values: 0=Completed, 1=Enforced, 2=Violation, 3=Valid. |
| `StateReason` | int | Reason code for the current session state |
| `ConvenienceTimeDuration` | Duration | Duration of convenience time applied |
| `ConvenienceTimeTimestamp` | Timestamp | Timestamp when convenience time was applied |
| `EnforcedDuration` | Duration | Duration the session was under enforcement |
| `EnforcedTimestamp` | Timestamp | Timestamp when enforcement began |
| `ExitContextImage` | byte[] | Context image captured at session exit |
| `ExitLPRImage` | byte[] | LPR image captured at session exit |
| `GracePeriodDuration` | Duration | Duration of grace period applied |
| `GracePeriodTimestamp` | Timestamp | Timestamp when grace period was applied |
| `PaidDuration` | Duration | Duration of time that was paid for |
| `PaidTimestamp` | Timestamp | Timestamp when payment was made |
| `ViolationDuration` | Duration | Duration the vehicle was in violation |
| `ParkingEntryReadId` | GUID | Read ID associated with the parking entry |
| `ParkingExitReadId` | GUID | Read ID associated with the parking exit |
| `PermitId` | GUID | Permit ID if session is associated with a permit |

#### HTTP request example

```http
GET /report/ParkingSession?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),ParkingZones@{zone-guid},MaximumResultCount=100
```

### ParkingSessionById

Use `ParkingSessionById` to query a specific parking session by its unique identifier.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `ParkingSession` | GUID | The unique identifier of the parking session (required). | `ParkingSession={session-guid}` |
| `TimeRange` | string | Time range where the session occurred. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `ParkingZoneId` | GUID | The unique identifier of the Parking Zone. |
| `ParkingRuleId` | GUID | The unique identifier of the Parking Rule. |
| `ParkingSessionId` | GUID | The unique identifier of the Parking Session. |
| `EntryPlateNumber` | string | The entry plate number. |
| `EntryContextImage` | byte[] | The entry context image. |
| `EntryLPRImage` | byte[] | The entry LPR image. |
| `ExitPlateNumber` | string | The exit plate number. |
| `StartTimestamp` | Timestamp | The start timestamp. |
| `ViolationTimestamp` | Timestamp | The violation timestamp. |
| `CompletedTimestamp` | Timestamp | The completed timestamp. |
| `TotalDuration` | Duration | The total duration timespan. |
| `SessionState` | int | The session state. |
| `StateReason` | int | The state reason. |
| `ConvenienceTimeDuration` | Duration | The convenience time duration. |
| `ConvenienceTimeTimestamp` | Timestamp | The convenience time timestamp. |
| `EnforcedDuration` | Duration | The enforced duration timespan. |
| `EnforcedTimestamp` | Timestamp | The enforced timestamp. |
| `ExitContextImage` | byte[] | The exit context image. |
| `ExitLPRImage` | byte[] | The exit lpr image. |
| `GracePeriodDuration` | Duration | The grace period duration. |
| `GracePeriodTimestamp` | Timestamp | The grace period timestamp. |
| `PaidDuration` | Duration | The paid duration timespan. |
| `PaidTimestamp` | Timestamp | The paid timestamp. |
| `ViolationDuration` | Duration | The violation duration timespan. |
| `ParkingEntryReadIdColumnName` | GUID | The entry read ID. |
| `ParkingExitReadIdColumnName` | GUID | The exit read ID. |

#### HTTP request example

```http
GET /report/ParkingSessionById?q=ParkingSession={session-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)
```

### ParkingZoneOccupancy

Use `ParkingZoneOccupancy` to query real-time and historical occupancy information for parking zones.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `ParkingZones` | GUID | Parking zone GUIDs to query. | `ParkingZones@{zone-guid}` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

Returns occupancy data including zone capacity, current occupancy, timestamps, and occupancy percentages.

#### HTTP request example

```http
GET /report/ParkingZoneOccupancy?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),ParkingZones@{zone-guid}
```

### ParkingZoneActivity

Use `ParkingZoneActivity` to query activity events within parking zones, including entries, exits, and violations.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `ParkingZones` | GUID | Parking zone GUIDs to query. | `ParkingZones@{zone-guid}` |
| `EventsSelected` | int | Event types to filter by. | `EventsSelected@123@456` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

Returns activity records including timestamps, plate numbers, activity types, and associated session information.

#### HTTP request example

```http
GET /report/ParkingZoneActivity?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),ParkingZones@{zone-guid},MaximumResultCount=200
```

### Inventory

Use `LprInventory` to query LPR inventory records for permit management and vehicle tracking.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `InventoryIndexes` | int | Inventory index identifiers. | `InventoryIndexes@1@2` |
| `Plates` | string | License plate numbers to filter by. | `Plates@ABC123` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

Returns inventory records including plate information, permit status, and associated metadata.

#### HTTP request example

```http
GET /report/Inventory?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),MaximumResultCount=100
```

### LpmLoginRecorderPerPatroller

Use `LpmLoginRecorderPerPatroller` to query patroller logon and logoff history in the LPM system.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `PatrollerId` | GUID | Patroller GUID to query (required). | `PatrollerId={patroller-guid}` |
| `UserIds` | GUID | User GUIDs to filter by. | `UserIds@{user-guid}` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `Date` | Timestamp | Day of the Patroller shift. |
| `UserId` | GUID | The unique identifier of the Patroller. |
| `LoginTimestamp` | Timestamp | Log on timestamp. |
| `LogoutTimestamp` | Timestamp | Log off timestamp. |

#### HTTP request example

```http
GET /report/LpmLoginRecorderPerPatroller?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),PatrollerId={patroller-guid},MaximumResultCount=100
```

### LpmReadsHitsStatsPerDay

Use `LpmReadsHitsStatsPerDay` to query daily LPR statistics, including aggregated counts of reads, hits, enforced hits, and rejected hits.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `ExcludedSourceIds` | GUID | LPR units, patrollers, or devices to exclude. | `ExcludedSourceIds@{source-guid}` |
| `HitTypes` | string | Hit types to include in statistics. | `HitTypes@Hotlist@Overtime` |
| `LprRuleIds` | GUID | LPR rule GUIDs to filter by. | `LprRuleIds@{rule-guid}` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=365` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `Date` | Timestamp | Day of the Patroller shift. |
| `NbHits` | int | The number of hits. |
| `NbHitsEnforced` | int | The number of enforced hits. |
| `NbHitsNotEnforced` | int | The number of hits that were not enforced. |
| `NbHitsRejected` | int | The number of hits that were rejected. |
| `NbReads` | int | The number of license plate reads. |

#### HTTP request example

```http
GET /report/LpmReadsHitsStatsPerDay?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),MaximumResultCount=365
```

### LpmImage

Use `LprImage` to query full-size images associated with LPR reads or hits, including LPR, context, overview, tire, and thumbnail images.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Add(...)` | Method | Adds an LPR read or hit event to the query. | `Add({event-guid},{entity-guid},Camera,2025-01-01T00:00:00Z,true,false,{role-guid})` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `ReadId` | GUID | The unique identifier of the Read. |
| `HitId` | GUID | The unique identifier of the Hit. |
| `LprImage` | byte[] | Image associated with the Read or Hit. |
| `ContextImage` | byte[] | Context image associated with the Read or Hit. |
| `OverviewOrTireImage` | byte[] | Overview or tire image associated with the Read or Hit. |
| `LprThumbnailImage` | byte[] | Thumbnail of the image associated with the Read or Hit. |
| `ContextThumbnailImage` | byte[] | Thumbnail of the context image associated with the Read or Hit. |
| `OverviewOrTireImageThumbnailImage` | byte[] | Thumbnail of the overview or tire image associated with the Read or Hit. |
| `AdditionalMediaContent` | byte[] | Additional media content associated with the Read or Hit. |
| `AdditionalMediaThumbnailContent` | byte[] | Thumbnail of the additional media content associated with the read or hit. |

#### HTTP request example

```http
GET /report/LpmImage?q=Add({event-guid},{entity-guid},Camera,2025-01-01T00:00:00Z,true,false,{role-guid}),MaximumResultCount=100
```





## Health monitoring and system reports

Use these reports to investigate health events, availability metrics, and hardware inventory.

### HealthEvents

Use `HealthEvents` to query system health events, including errors, warnings, and recovery notifications across system components.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Sources` | GUID | Collection of entity GUIDs that are the source of health events. | `Sources@{entity-guid1}@{entity-guid2}` |
| `ObserverEntities` | GUID | Collection of entity GUIDs that are observers of health events. | `ObserverEntities@{role-guid}` |
| `HealthEvents` | int | Collection of health event types to filter by. | `HealthEvents@{event-type1}@{event-type2}` |
| `EventSourceTypes` | int | Collection of event source types to filter by. | `EventSourceTypes@Application@Role@Unit` |
| `Severities` | int | Collection of severity levels to filter by. | `Severities@Error@Warning` |
| `MachineName` | string | Machine name where the event originated. | `MachineName=Server01` |
| `MachineNameSearchMode` | string | String search mode. Values: Exact, StartsWith, Contains, EndsWith. | `MachineNameSearchMode=Contains` |
| `OnlyCurrentlyActiveEvents` | bool | If true, returns only currently active events (errors/warnings not yet recovered). | `OnlyCurrentlyActiveEvents=true` |
| `TimeRange` | string | Time range for health events. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |

> [!NOTE]
> Sources can be Application, Camera, IntrusionUnit, LprUnit, Patroller, Role, Server, SystemConfiguration, Unit, or VideoUnit entities.

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `HealthEventId` | int | The health event type ID. See [HealthEventType enumeration](web-sdk-enumerations#healtheventtype-enumeration). |
| `EventSourceTypeId` | int | The event source type ID. See [EventSourceType enumeration](web-sdk-enumerations#eventsourcetype-enumeration). |
| `SourceEntityGuid` | string | The GUID of the source entity. |
| `EventDescription` | string | The description of the event. |
| `MachineName` | string | The machine name where the event occurred. |
| `Timestamp` | string | The timestamp of the event (UTC, ISO 8601 format). |
| `SeverityId` | int | The severity ID: `0` = Error, `1` = Warning, `2` = Information. See [Severity enumeration](web-sdk-enumerations#severity-enumeration). |
| `ErrorNumber` | int | The error number. |
| `Occurence` | int | The occurrence number. |
| `ObserverEntity` | string | The GUID of the observer entity. |

#### HTTP request examples

Example 1: Query all health events in time range

```http
GET /report/HealthEvents?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),MaximumResultCount=50
```

Example 2: Query only error and warning events

```http
GET /report/HealthEvents?q=Severities@Error@Warning,TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)
```

Example 3: Query currently active (unresolved) events

```http
GET /report/HealthEvents?q=OnlyCurrentlyActiveEvents=true,MaximumResultCount=100
```

Example 4: Query health events for specific source entity

```http
GET /report/HealthEvents?q=Sources@{entity-guid},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)
```

### HealthStatistics

Use `HealthStatistics` to query health statistics and availability metrics for system entities, including uptime, downtime, MTTR, MTBF, and availability percentages.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Sources` | GUID | Collection of entity GUIDs to query statistics for. | `Sources@{entity-guid1}@{entity-guid2}` |
| `ObserverEntities` | GUID | Collection of entity GUIDs that are observers. | `ObserverEntities@{role-guid}` |
| `TimeRange` | string | Time range for statistics calculation. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |

> [!NOTE]
> Sources can be Application, IntrusionUnit, LprUnit, Role, Server, SystemConfiguration, Unit, or VideoUnit entities.

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `FailureCount` | int | The total number of failures. |
| `RTPPacketLoss` | int | The RTP packet loss count. |
| `CalculationStatus` | int | The calculation status. See [AvailabilityCalculationStatus enumeration](web-sdk-enumerations#availabilitycalculationstatus-enumeration). |
| `SourceEntityGuid` | string | The GUID of the source entity. |
| `EventSourceType` | int | The event source type ID. See [EventSourceType enumeration](web-sdk-enumerations#eventsourcetype-enumeration). |
| `UnexpectedDowntime` | string | The unexpected downtime duration (ISO 8601 duration format). |
| `ExpectedDowntime` | string | The expected downtime duration (ISO 8601 duration format). |
| `Uptime` | string | The uptime duration (ISO 8601 duration format). |
| `Mttr` | number | Mean Time To Repair (MTTR) in seconds. |
| `Mtbf` | number | Mean Time Between Failures (MTBF) in seconds. |
| `Availability` | number | Availability percentage (0-100). |
| `LastErrorTimestamp` | string | The timestamp of the last error (UTC, ISO 8601 format). |
| `ObserverEntity` | string | The GUID of the observer entity. |

#### HTTP request examples

Example 1: Query health statistics for specific entities

```http
GET /report/HealthStatistics?q=Sources@{role-guid1}@{role-guid2},TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)
```

Example 2: Query health statistics for all entities in time range

```http
GET /report/HealthStatistics?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),MaximumResultCount=50
```

### HardwareInventoryReport

Use `HardwareInventoryReport` to query hardware inventory for units, controllers, expanders, locksets, and readers, including firmware versions, IP addresses, upgrade status, and encryption status.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Entities` | GUID | Collection of entity GUIDs (units or roles) to query. | `Entities@{entity-guid1}@{entity-guid2}` |
| `SourceTypes` | int | Collection of hardware unit types to query. | `SourceTypes@AccessControl@Video` |
| `QueryControllers` | bool | If true, include access control controllers in results. | `QueryControllers=true` |
| `QueryExpanders` | bool | If true, include expander modules in results. | `QueryExpanders=true` |
| `QueryLocksets` | bool | If true, include locksets in results. | `QueryLocksets=true` |
| `QueryReaders` | bool | If true, include readers in results. | `QueryReaders=true` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |

> [!NOTE]
> If you omit `SourceTypes`, the query includes all available unit types. The `QueryControllers`, `QueryExpanders`, `QueryLocksets`, and `QueryReaders` flags apply only to `AccessControl` unit types.

#### Response format

| Name | Type | Description |
|--------|------|-------------|
| `UnitName` | string | The name/breadcrumb path of the unit. |
| `UnitType` | int | The unit type ID. See [EntityType enumeration](web-sdk-enumerations#entitytype-enumeration). |
| `UnitManufacturer` | string | The manufacturer name. |
| `ProductType` | string | The product model/type. |
| `Role` | string | The GUID of the parent role. |
| `FirmwareVersion` | string | The firmware version. |
| `IpAddress` | string | The IP address. |
| `PhysicalAddress` | string | The physical/MAC address. |
| `TimeZone` | string | The time zone display name. |
| `User` | string | The username for unit access. |
| `PasswordStrength` | string | The password strength level. |
| `UpgradeStatus` | string | The firmware upgrade status. |
| `NextUpgrade` | string | The next scheduled upgrade time. |
| `UpgradeFailureReason` | int | The upgrade failure reason. See [UnitUpgradeErrorDetails enumeration](web-sdk-enumerations#unitupgradeerrordetails-enumeration). |
| `State` | int | The running state. See [State enumeration](web-sdk-enumerations#state-enumeration). |
| `PlatformVersion` | string | The platform version. |
| `Password` | string | The password (always masked as "****"). |
| `LastPasswordUpdate` | string | The last password update timestamp. |
| `Progress` | string | The upgrade progress percentage. |
| `ReaderType` | string | The reader type (only for readers). |
| `ReaderEncryptionStatus` | int | The reader encryption status, for readers only. See [DeviceReaderEncryptionStatus enumeration](web-sdk-enumerations#devicereaderencryptionstatus-enumeration). |
| `Related` | string | Related entity name (door name for readers). |
| `LicenseConsumption` | string | License consumption information. |

#### HTTP request examples

Example 1: Query all hardware in a specific role

```http
GET /report/HardwareInventoryReport?q=Entities@{role-guid},MaximumResultCount=100
```

Example 2: Query all access control units including readers

```http
GET /report/HardwareInventoryReport?q=SourceTypes@AccessControl,QueryControllers=true,QueryReaders=true,MaximumResultCount=100
```

Example 3: Query specific unit details

```http
GET /report/HardwareInventoryReport?q=Entities@{unit-guid}
```

Example 4: Query all video units

```http
GET /report/HardwareInventoryReport?q=SourceTypes@Video,MaximumResultCount=50
```

## Compliance reports

These reports help you identify inactive credentials and inactive cardholders over a time range.

### UnusedCredentials

Use `UnusedCredentials` to find credentials that have not been used during a specified period for compliance auditing and inactive-credential reviews.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `TimeRange` | string | Time range to check for credential usage. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-02-01T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=500` |
| `SortOrder` | string | Sort order for results. Values: Ascending, Descending. | `SortOrder=Descending` |
| `QueryTimeout` | int | Query timeout in milliseconds. Default is 60000 (1 minute). | `QueryTimeout=30000` |

#### Example request

```http
GET /report/UnusedCredentials?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-02-01T00:00:00Z),MaximumResultCount=500
```

### UnusedCardholders

Use `InactiveCardholders` to find cardholders with no activity during a specified period for compliance auditing and inactive-account reviews.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `TimeRange` | string | Time range to check for cardholder activity. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-02-01T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=500` |
| `SortOrder` | string | Sort order for results. Values: Ascending, Descending. | `SortOrder=Descending` |
| `QueryTimeout` | int | Query timeout in milliseconds. Default is 60000 (1 minute). | `QueryTimeout=30000` |

#### Example request

```http
GET /report/UnusedCardholders?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-02-01T00:00:00Z),MaximumResultCount=500
```

## Alarm management reports

Use these reports when you need alarm history, acknowledgments, or investigation details.

### AlarmActivity

Use `AlarmActivity` to query alarm events, including triggers, acknowledgments, and investigations. In standard Web SDK JSON responses, this report returns the main alarm rows shown below. Dynamic alarm content can affect fields such as `DynamicContext`, but the related attached-entity, URL, and forward details are not returned as separate tables in the standard response. The JSON response keeps only the main alarm row and `DynamicContext`; it omits dynamic attached entities, dynamic URLs, forwards, and forward recipients. For richer live-state details for active alarms, use `/activealarms`, or use `/alarm?q=GetActiveAlarms()` only for legacy integrations.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Alarms` | GUID | Collection of alarm entity GUIDs to query. | `Alarms@{alarm-guid1}@{alarm-guid2}` |
| `InstanceId` | int | Specific alarm instance ID to query. | `InstanceId=12345` |
| `TriggeredTimeRange` | string | Time range when alarms were triggered. Use `TriggeredTimeRange.SetTimeRange(start,end)` in UTC. | `TriggeredTimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `AcknowlegedTimeRange` | string | Time range when alarms were acknowledged. Use `AcknowlegedTimeRange.SetTimeRange(start,end)` in UTC. | `AcknowlegedTimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `InvestigatedTimeRange` | string | Time range when alarms were investigated. Use `InvestigatedTimeRange.SetTimeRange(start,end)` in UTC. | `InvestigatedTimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `AckBy` | GUID | Collection of user GUIDs who acknowledged the alarms. | `AckBy@{user-guid1}@{user-guid2}` |
| `InvestigatedBy` | GUID | Collection of user GUIDs who investigated the alarms. | `InvestigatedBy@{user-guid1}@{user-guid2}` |
| `States` | string | Collection of alarm states to filter by. Values: `None`, `Active`, `Acked`, `SourceConditionInvestigating`, `AknowledgeRequired`. | `States@Active@Acked` |
| `TriggerEntities` | GUID | Collection of entity GUIDs that triggered the alarms. | `TriggerEntities@{entity-guid1}@{entity-guid2}` |
| `TriggerEvents` | string | One or more alarm trigger event types. Use brace syntax with `EventType` names or numeric values. | `TriggerEvents={ManualAction,AlarmAcknowledged}` |
| `CustomFields` | string | Filter by alarm custom field values. Use `CustomFields@CustomField(customFieldGuid,value)`. | `CustomFields@CustomField({custom-field-guid},MatchMe)` |
| `User` | GUID | GUID of user (recipient) for the alarm. | `User={user-guid}` |
| `DynamicContext` | String | Dynamic context string to search for. | `DynamicContext=camera` |
| `DynamicContextSearchMode` | string | How to search dynamic context. Values: Exact, StartsWith, Contains, EndsWith. | `DynamicContextSearchMode=Contains` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `SortOrder` | string | Sort order for results. Values: Ascending, Descending. | `SortOrder=Descending` |
| `QueryTimeout` | int | Query timeout in milliseconds. Default is 60000 (1 minute). | `QueryTimeout=30000` |

> [!NOTE]
> `AcknowlegedTimeRange` and `AknowledgeRequired` are the exact legacy Web SDK identifiers. Use these spellings in Web SDK queries.

#### Response format

Main Table (Table 0):

| Name | Type | Description |
|------|------|-------------|
| `InstanceID` | int | The unique identifier of this alarm instance. |
| `Alarm` | string | The alarm entity GUID string. |
| `TriggerEntity` | string | Source entity GUID string that generated the alarm (for example, a user). |
| `TriggerEvent` | int | Source event integer value of the origin of the trigger (for example, manual action). |
| `TriggerTime` | string | Time (UTC) at which the alarm was triggered in Security Center. ISO 8601 format. |
| `AckedTime` | string | Time in UTC when the alarm was acknowledged. ISO 8601 format. Null or the minimum value if not acknowledged. |
| `AckedBy` | string | GUID string identifying who acknowledged the alarm. Empty GUID if not acknowledged. |
| `CreationTime` | string | Time at which the alarm was created. ISO 8601 format. TriggerTime != CreationTime when alarm was created in third party system. |
| `OfflinePeriod` | int | The integer value of OfflinePeriodType during which the event took place. |
| `AckReason` | int | The integer value of AckReason of the alarm. |
| `ExternalInstanceID` | int | External instance ID (for a federated alarm). |
| `InvestigatedBy` | string | GUID string of who investigated the alarm, empty GUID if no investigation. |
| `InvestigatedTime` | string | Time (UTC) at which the alarm was investigated. ISO 8601 format (null or min value if never investigated). |
| `State` | int | The alarm state: `0` = `None`, `1` = `Active`, `2` = `Acked`, `3` = `SourceConditionInvestigating`, `4` = `AknowledgeRequired`. See [AlarmState enumeration](web-sdk-enumerations#alarmstate-enumeration). |
| `HasSourceCondition` | bool | Whether the alarm has a source condition. |
| `Priority` | int | Priority integer value of the alarm. |
| `DynamicContext` | string | Dynamic Context of the alarm. |

#### Example requests

Query alarms triggered during a specified period:
```http
GET /report/AlarmActivity?q=TriggeredTimeRange.SetTimeRange(2025-11-01T00:00:00Z,2025-11-13T23:59:59Z),MaximumResultCount=100
```

Query specific alarm:
```http
GET /report/AlarmActivity?q=Alarms@{alarm-guid},TriggeredTimeRange.SetTimeRange(2025-11-01T00:00:00Z,2025-11-13T23:59:59Z)
```

Query alarms by acknowledgment time:
```http
GET /report/AlarmActivity?q=AcknowlegedTimeRange.SetTimeRange(2025-11-12T00:00:00Z,2025-11-13T23:59:59Z),MaximumResultCount=50
```

Query alarms acknowledged by specific user:
```http
GET /report/AlarmActivity?q=AckBy@{user-guid},TriggeredTimeRange.SetTimeRange(2025-11-01T00:00:00Z,2025-11-13T23:59:59Z)
```

Query alarms by trigger event:
```http
GET /report/AlarmActivity?q=TriggerEvents={ManualAction,AlarmAcknowledged},MaximumResultCount=100
```

Query alarms by custom field:
```http
GET /report/AlarmActivity?q=CustomFields@CustomField({custom-field-guid},MatchMe),MaximumResultCount=100
```

Query alarms by state:
```http
GET /report/AlarmActivity?q=States@Active@Acked,TriggeredTimeRange.SetTimeRange(2025-11-01T00:00:00Z,2025-11-13T23:59:59Z)
```

Query alarms by dynamic context:
```http
GET /report/AlarmActivity?q=DynamicContext=test,DynamicContextSearchMode=Contains,TriggeredTimeRange.SetTimeRange(2025-11-01T00:00:00Z,2025-11-13T23:59:59Z)
```

Query without time range (queries all alarms):
```http
GET /report/AlarmActivity?q=MaximumResultCount=10
```

## Incident management reports

Use this report to search incident history instead of reading incidents one by one through `/incident`.

### Incident

Use `Incident` to query incident records created in Security Center. Incidents can originate from alarms, operators, or other sources. The report returns incident information including descriptions, timestamps, references, and attached data.

> [!NOTE]
> This query does not support custom field filtering.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Guids` | GUID | Specific incident GUIDs to retrieve. | `Guids@{incident-guid}` |
| `ReferenceGuids` | GUID | Reference entity GUIDs to filter by. | `ReferenceGuids@{entity-guid}` |
| `EventType` | int | Event type that triggered the incident. | `EventType=10` |
| `AlarmInstance` | int | Alarm instance ID to filter by. | `AlarmInstance=42` |
| `CreationTimeRange` | string | Incident creation time range filter. | `CreationTimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `ModificationTimeRange` | string | Incident modification time range filter. | `ModificationTimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `TimeRange` | string | Time range to query. | `TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z)` |
| `Notes` | string | Filter by incident note text. Combine with `NotesSearchMode`. | `Notes=left unlocked` |
| `NotesSearchMode` | string | Search mode for `Notes`. Values: `StartsWith`, `Contains`, `EndsWith`, `Is`, `DoesNotStartWith`, `DoesNotEndWith`, `DoesNotContain`, `IsNot`. | `NotesSearchMode=Contains` |
| `MaximumResultCount` | int | Maximum number of results. | `MaximumResultCount=100` |

#### Response format

| Name | Type | Description |
|------|------|-------------|
| `GUID` | GUID | The unique identifier of the incident. |
| `IncidentTemplate` | GUID | The unique identifier of the IncidentTemplate. Generally, this is Guid.Empty when there is no template applied. |
| `Data` | string | An XML string that represents the incident. It contains the information regarding the FormattedText, the language, the source guid, and other entities |
| `Note` | string | The description field of the incident. |
| `CreatedBy` | GUID | The unique identifier of the user that created the incident. |
| `ModifiedBy` | GUID | The unique identifier of the user that modified the incident. When an incident is created, this field is generally the same as the user that created the incident. |
| `GuidReference` | string | An XML string that represents the entities that are attached as reference to this incident. |
| `CreationTimestamp` | Timestamp | The timestamp in UTC when the incident was created. This is the time saved when the user clicks **Create**. |
| `ModificationTimestamp` | Timestamp | The timestamp (UTC) of the modification of the incident. |
| `AlarmInstance` | int | The unique ID of the alarm responsible for the incident. |
| `EventType` | int | The EventType responsible for the incident. |
| `IncidentTimestamp` | Timestamp | The timestamp (UTC) the incident initially got created. This happens as soon as the alarm is acknowledged. |
| `Category` | string | The category of the incident. |
| `AttachedData` | string | An XML string that represents the attached video sequence to the incident |
| `Title` | string | The title of the incident. |
| `Latitude` | double | Latitude coordinate of the incident location. `0.0` when not set. |
| `Longitude` | double | Longitude coordinate of the incident location. `0.0` when not set. |

#### HTTP request examples

Example 1: Query incidents during a specified period

```http
GET /report/Incident?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),MaximumResultCount=100
```

Example 2: Query incidents that reference a specific entity

```http
GET /report/Incident?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),ReferenceGuids@{entity-guid},MaximumResultCount=100
```

Example 3: Query specific incident by GUID

```http
GET /report/Incident?q=TimeRange.SetTimeRange(2025-01-01T00:00:00Z,2025-01-31T23:59:59Z),Guids@{incident-guid}
```

## Visitor management reports

These reports cover both visitor records and visitor activity.

### Visitor

Use `Visitor` to query visitor records, including activation, check-in, check-out, escort, and current visitor state information.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `FirstName` | string | Filter by visitor first name. | `FirstName=David` |
| `FirstNameSearchMode` | string | Search mode for `FirstName`. Values: `StartsWith`, `Contains`, `EndsWith`, `Is`, `DoesNotStartWith`, `DoesNotEndWith`, `DoesNotContain`, `IsNot`. | `FirstNameSearchMode=Is` |
| `LastName` | string | Filter by visitor last name. | `LastName=Park` |
| `LastNameSearchMode` | string | Search mode for `LastName`. Uses the same values as `FirstNameSearchMode`. | `LastNameSearchMode=StartsWith` |
| `FullName` | string | Filter by combined first and last name. | `FullName=David Park` |
| `FullNameSearchMode` | string | Search mode for `FullName`. Uses the same values as `FirstNameSearchMode`. | `FullNameSearchMode=StartsWith` |
| `VisitorStates` | string | Filter by visitor state. Values: `Active`, `Archived`. | `VisitorStates@Active` |
| `ActivationTimeRange` | string | Filter by activation time in UTC. | `ActivationTimeRange.SetTimeRange(2026-03-01T00:00:00Z,2026-03-31T23:59:59Z)` |
| `ExpirationTimeRange` | string | Filter by expiration time in UTC. | `ExpirationTimeRange.SetTimeRange(2026-03-01T00:00:00Z,2026-03-31T23:59:59Z)` |
| `ArrivalTimeRange` | string | Filter by visitor check-in time in UTC. | `ArrivalTimeRange.SetTimeRange(2026-03-01T00:00:00Z,2026-03-31T23:59:59Z)` |
| `DepartureTimeRange` | string | Filter by visitor check-out time in UTC. | `DepartureTimeRange.SetTimeRange(2026-03-01T00:00:00Z,2026-03-31T23:59:59Z)` |
| `LastConfiguration` | bool | If `true`, returns only the records related to the last checkout for a visitor. If `false`, returns all matching visitor records. Defaults to `true`. | `LastConfiguration=false` |
| `MaximumResultCount` | int | Maximum number of rows to return. | `MaximumResultCount=100` |

#### Response format

The response includes these fields:

| Name | Type | Description |
|------|------|-------------|
| `Guid` | GUID | Visitor GUID. |
| `FirstName` | string | Visitor first name. |
| `LastName` | string | Visitor last name. |
| `Email` | string | Visitor email address. |
| `CustomFields` | object | Visitor custom-field values. |
| `ActivationDate` | string | Activation time in UTC. |
| `ExpirationDate` | string | Expiration time in UTC. |
| `Picture` | GUID | Picture resource GUID. |
| `Thumbnail` | GUID | Thumbnail resource GUID. |
| `CheckinDate` | string | Check-in time in UTC. |
| `CheckoutDate` | string | Check-out time in UTC. |
| `Description` | string | Visitor description. |
| `Escort` | GUID | Primary escort GUID. |
| `Escort2` | GUID | Secondary escort GUID. |
| `MandatoryEscort` | bool | Whether an escort is mandatory. |
| `VisitDate` | string | Visit date, if set. |
| `MobilePhoneNumber` | string | Visitor mobile phone number. |
| `VisitorState` | int | Visitor state value (`0` = Active, `1` = Archived). |

#### Example requests

Query active visitors:
```http
GET /report/Visitor?q=VisitorStates@Active,MaximumResultCount=100
```

Query visitors named David:
```http
GET /report/Visitor?q=FirstName=David,FirstNameSearchMode=Is,MaximumResultCount=10
```

### VisitorActivity

Use `VisitorActivity` to query visitor check-in, check-out, and access activity.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `Visitor` | GUID | GUID of the visitor to query. If not specified, queries all visitors. | `Visitor={visitor-guid}` |
| `Events` | int | Collection of event types to filter by. Events are pre-filled with visitor events. Use `Events*@` to clear defaults and specify new events (asterisk directly followed by @). | `Events@259@260` or `Events*@259@260` |
| `CustomEvents` | int | Collection of custom event IDs to filter by. | `CustomEvents@1001@1002` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `ExcludedExpansionEntities` | GUID | Entity GUIDs to exclude from expansion in the query results. | `ExcludedExpansionEntities@{guid1}@{guid2}` |
| `IncludedExpansionEntities` | GUID | Area or entity GUIDs to include in the query expansion. | `IncludedExpansionEntities@{guid1}@{guid2}` |
| `OfflinePeriodTypes` | string | Not supported in Web SDK `q=` syntax for this report. | Not supported |
| `AccessDecisionAuthorities` | string | Not supported in Web SDK `q=` syntax for this report. | Not supported |
| `SortOrder` | string | Sort order for results. Values: Ascending, Descending. | `SortOrder=Descending` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | Query timeout in milliseconds. Default is 60000 (1 minute). | `QueryTimeout=30000` |
| `CustomFields` | string | Custom field filters to apply to the query. | `CustomFields@CustomField({custom-field-guid},value)` |

#### Response format

The response includes these columns:

| Name | Type | Description |
|------|------|-------------|
| `Timestamp` | string | The time (UTC) at which the event occurred. ISO 8601 format. |
| `EventType` | int | The EventType integer value of the access control event. |
| `UnitGuid` | string | The unique identifier (GUID string) of the access control unit involved in the event. |
| `DeviceGuid` | string | The unique identifier (GUID string) of the Device (Reader, InputDevice, and other entities) involved in the event. |
| `APGuid` | string | The unique identifier (GUID string) of the access point (DoorSide, and other entities) involved in the event. |
| `SourceGuid` | string | The GUID string of the source entity (DoorSide, Door, Area). |
| `CredentialGuid` | string | The unique identifier (GUID string) of the primary Credential involved in the event. |
| `CardholderGuid` | string | The unique identifier (GUID string) of the Cardholder (visitor) involved in the event. |
| `Credential2Guid` | string | The unique identifier (GUID string) of the second Credential involved in the event. |
| `TimeZone` | string | The standard name of the time zone in which the event occurred. |
| `OccurrencePeriod` | int | The offline period type during which the event took place. Values: 0=None (Online), 1=GracePeriod, 2=OfflineAlarmPeriod, 3=Offline. |
| `AccessPointGroupGuid` | string | The unique identifier (GUID string) of the access point group (Door, Area, and other entities) involved in the event. |
| `CustomEventMessage` | string | The message stored in the custom event description. |

#### Example requests

Query all visitor activity:
```http
GET /report/VisitorActivity?q=TimeRange.SetTimeRange(2025-11-01T00:00:00Z,2025-11-13T23:59:59Z),MaximumResultCount=100
```

Query specific visitor:
```http
GET /report/VisitorActivity?q=Visitor={visitor-guid},TimeRange.SetTimeRange(2025-11-01T00:00:00Z,2025-11-13T23:59:59Z)
```

Query all visitors:
```http
GET /report/VisitorActivity?q=TimeRange.SetTimeRange(2025-11-01T00:00:00Z,2025-11-13T23:59:59Z)
```

## Intrusion management reports

Intrusion Management reports track intrusion detection events from intrusion areas and intrusion units. Both reports share the same 11-column response structure.

### Common characteristics

`IntrusionAreaActivity` and `IntrusionUnitActivity` share the same response format and most filters. Entity expansion is supported only by `IntrusionAreaActivity`. For `IntrusionUnitActivity`, specify unit GUIDs in `IntrusionUnits`.

#### Intrusion report filters

| Filter | Type | Required | Description | Example |
|--------|------|----------|-------------|---------|
| `{EntityCollection}` | GUID | Yes | Collection of entity GUIDs to query. Use `IntrusionAreas` for area activity or `IntrusionUnits` for unit activity. **This filter is required - you cannot query without specifying at least one entity GUID.** | `IntrusionAreas@{guid1}@{guid2}` or `IntrusionUnits@{unit-guid}` |
| `TimeRange` | string | No | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `Events` | int | No | Collection of event types to filter by. Events are pre-filled with default intrusion events. Use `Events*@` to clear defaults and specify new events. | `Events@IntrusionDetected@Tamper` |
| `CustomEvents` | int | No | Collection of custom event IDs to filter by. | `CustomEvents@1001@1002` |
| `ExcludedExpansionEntities` | GUID | No | `IntrusionAreaActivity` only. Entity GUIDs to exclude during expansion. | `ExcludedExpansionEntities@{guid1}@{guid2}` |
| `IncludedExpansionEntities` | GUID | No | `IntrusionAreaActivity` only. Area or entity GUIDs to include during expansion. | `IncludedExpansionEntities@{guid1}@{guid2}` |
| `OfflinePeriodTypes` | string | No | Not supported in Web SDK `q=` syntax for this report. | Not supported |
| `SortOrder` | string | No | Sort order for results. Values: Ascending, Descending. | `SortOrder=Descending` |
| `MaximumResultCount` | int | No | Maximum number of results to return. | `MaximumResultCount=100` |
| `QueryTimeout` | int | No | Query timeout in milliseconds. Default is 60000 (1 minute). | `QueryTimeout=30000` |

> [!IMPORTANT]
> Include at least one entity GUID in every intrusion activity query. Use `IntrusionAreas` with `IntrusionAreaActivity`, and use `IntrusionUnits` with `IntrusionUnitActivity`.

#### Shared response format (11 columns)

| Name | Type | Description |
|------|------|-------------|
| `Timestamp` | Timestamp | The UTC timestamp for the event |
| `EventType` | int | The type of event that was raised |
| `IntrusionUnitId` | GUID | The GUID for the intrusion unit involved in the event |
| `IntrusionAreaId` | GUID | The GUID for the intrusion area involved in the event |
| `DeviceId` | GUID | The GUID for the device involved in the event |
| `SourceGuid` | GUID | The GUID for the source entity for the event |
| `OccurrencePeriod` | int | The offline period classification. See [OfflinePeriodType enumeration](web-sdk-enumerations#offlineperiodtype-enumeration). |
| `TimeZoneId` | string | The string representing the source time zone |
| `UserId` | GUID | The GUID for the user involved in the event |
| `CardholderId` | GUID | The GUID for the cardholder involved in the event |
| `InitiatorId` | GUID | The GUID for the entity that caused the event |

### IntrusionAreaActivity

Use `IntrusionAreaActivity` to query intrusion detection area activity, including area arming and disarming, zone violations, and intrusion alarms.

#### Filters

Uses the shared intrusion filters listed above with `IntrusionAreas` as the entity collection filter.

The entities queried depend on the GUID you specify:

- An `Area` entity GUID queries all intrusion areas attached to that area.
- The `SystemConfiguration` entity GUID queries all intrusion areas in the system.

#### Response format

Returns 11 columns as documented in the shared response format above. Focus on `IntrusionAreaId` column for area-specific events.

#### HTTP request examples

Query specific intrusion areas:
```http
GET /report/IntrusionAreaActivity?q=IntrusionAreas@{area-guid-1}@{area-guid-2},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),MaximumResultCount=100
```

Query all intrusion areas with specific events:
```http
GET /report/IntrusionAreaActivity?q=IntrusionAreas@{system-configuration-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),Events*@IntrusionDetected@Tamper,MaximumResultCount=500
```

Query areas within a logical area:
```http
GET /report/IntrusionAreaActivity?q=IntrusionAreas@{logical-area-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),SortOrder=Descending
```

### IntrusionUnitActivity

Use `IntrusionUnitActivity` to query intrusion unit activity, including status changes such as AC failure, battery failure, unit loss, communication errors, and tamper events.

#### Filters

Uses the shared intrusion filters listed above with `IntrusionUnits` as the entity collection filter.

#### Response format

Returns 11 columns as documented in the shared response format above. Focus on `IntrusionUnitId` column for unit-specific events.

#### HTTP request examples

Query specific intrusion units:
```http
GET /report/IntrusionUnitActivity?q=IntrusionUnits@{unit-guid-1}@{unit-guid-2},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),MaximumResultCount=100
```

Query selected intrusion units with specific events:
```http
GET /report/IntrusionUnitActivity?q=IntrusionUnits@{unit-guid-1}@{unit-guid-2},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),Events*@UnitLost@BatteryFail,MaximumResultCount=500
```

Monitor unit health events:
```http
GET /report/IntrusionUnitActivity?q=IntrusionUnits@{unit-guid},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),Events*@AcFail@BatteryFail@CommunicationError,SortOrder=Descending
```

## Advanced reports

Use these reports to execute saved tasks, run custom queries, or read raw access control events by position.

### ExecuteSavedTask

Use `ExecuteSavedTask` to execute a saved task report configuration and retrieve its results. The report runs the preconfigured query and returns the results that the task produces when run manually. Use this report to execute saved tasks created in Config Tool without specifying every filter parameter.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `TaskGuid` | GUID | The GUID of the saved task to execute (required). | `TaskGuid={task-guid}` |
| `UserGuid` | GUID | The GUID of the user executing the task (required). Used for privilege checking. | `UserGuid={user-guid}` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=1000` |

> [!NOTE]
> - Both `TaskGuid` and `UserGuid` are **required** parameters
> - The executing user must have privileges to run the specified saved task
> - `ExecuteSavedTask` depends on server-side support for saved-task execution. If that capability is unavailable, the request fails with `Query unsuccessful: SystemNotRunning`.
> - For the dedicated saved-task endpoints, see [Executing saved tasks](web-sdk-tasks).
> - The response schema is dynamic and depends on the underlying report type configured in the saved task
> - Column names are determined by the saved task configuration

#### Response format (dynamic schema)

The saved task's report type and configuration determine the response columns and data types at runtime.

Response structure:
- Header row contains column names and types from the saved task's report definition
- Data rows contain the actual query results
- If the task has never been executed or has no column definitions, the schema is built dynamically from the first query execution

#### Example requests

Execute a saved task:
```http
GET /report/ExecuteSavedTask?q=TaskGuid={saved-task-guid},UserGuid={user-guid}
```

Execute with result limit:
```http
GET /report/ExecuteSavedTask?q=TaskGuid={saved-task-guid},UserGuid={user-guid},MaximumResultCount=500
```

For example, a saved task configured to run a `CardholderActivity` report returns columns such as `Timestamp`, `EventType`, and `CardholderGuid`. A saved task configured to run an LPR report returns that report’s columns.

### Custom

Use `Custom` to execute report queries with event filters and entity targeting. Use this report for custom dashboards, specific event combinations, custom events, and queries that do not fit the standard report types.

#### Filters

| Filter | Type | Description | Example |
|--------|------|-------------|---------|
| `CustomReportId` | GUID | Identifies the custom report type. Useful for distinguishing different custom report configurations. | `CustomReportId={report-guid}` |
| `QueryEntities` | GUID | Collection of entity GUIDs to include in the query. Entities are automatically expanded based on their type. | `QueryEntities@{entity-guid-1}@{entity-guid-2}` |
| `EventTypes` | int | Collection of standard event types to filter by (does not include custom events). | `EventTypes@CardholderAccessGranted@DoorForceOpen` |
| `CustomEvents` | int | Collection of custom event IDs to filter by. Use the positive IDs exposed by the API. | `CustomEvents@1001@1002` |
| `FilterData` | string | Custom filter data string for extended filtering logic. Format depends on the custom report configuration. | `FilterData=custom-filter-expression` |
| `ExcludedExpansionEntities` | GUID | Entity GUIDs to exclude from expansion in the query results. | `ExcludedExpansionEntities@{guid1}@{guid2}` |
| `TimeRange` | string | Time range to search. Use `TimeRange.SetTimeRange(start,end)` in UTC. | `TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)` |
| `MaximumResultCount` | int | Maximum number of results to return. | `MaximumResultCount=1000` |

The custom report has these characteristics:

- `CustomEvents` accepts positive integer IDs, for example, `1001`.
- `EventTypes` and `CustomEvents` are separate filters. Use both to combine standard and custom events.
- `QueryEntities` can include Federation role GUIDs to propagate queries to Security Center Federation.
- The response schema depends on the custom report configuration.
- When you use `FilterData`, its format and behavior depend on the custom report configuration.

#### Response format (dynamic schema)

Each custom report defines its response columns and their data types.

Empty results may not return column definitions.

#### Example requests

Query entities with custom events:
```http
GET /report/Custom?q=QueryEntities@{door-guid}@{camera-guid},CustomEvents@1001@1002,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),MaximumResultCount=100
```

Query with standard and custom events:
```http
GET /report/Custom?q=QueryEntities@{entity-guid},EventTypes@CardholderAccessGranted@DoorForceOpen,CustomEvents@1001,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

Query with custom report ID and filter data:
```http
GET /report/Custom?q=CustomReportId={report-guid},QueryEntities@{entity-guid},FilterData=custom-expression,TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z),MaximumResultCount=500
```

Query excluding specific entities:
```http
GET /report/Custom?q=QueryEntities@{entity-guid},ExcludedExpansionEntities@{excluded-guid-1}@{excluded-guid-2},TimeRange.SetTimeRange(2025-01-12T00:00:00Z,2025-01-13T00:00:00Z)
```

### AccessControlRawEvent

Use `AccessControlRawEvent` to read the access control events that each Access Manager role records, and to resume reading after the last event you processed. Each Access Manager role inserts captured events into its own stream and assigns each event an increasing position. This report uses its own filters and response format, described in this section.

#### Enabling raw event capture

Enable capture before you query this report. Until capture is enabled, the report returns no rows, even when entity activity reports return events for the same period.

1. Open Config Tool.
2. In the **System** task, select the **General settings** view.
3. Click the **Advanced settings** tab.
4. Click **Add an item**.
5. In the **Name** field, type `AccessManagerEventStream`.
6. In the **Value** field, type `True`.
7. Click **Apply**.

Type the setting name exactly as shown. The change takes effect without restarting the Access Manager role. The report returns only events recorded after you enable capture.

#### Raw event filters

Supply at least one filter in `q`, such as `MaximumResultCount=100`. If you omit an insertion-time filter, that end of the range is open.

| Filter | Type | Required | Description | Example |
|--------|------|----------|-------------|---------|
| `InsertionStartTimeUtc` | Timestamp | No | Start of the insertion-time range, as a UTC value without a `Z` suffix. | `InsertionStartTimeUtc=2026-09-28T00:00:00` |
| `InsertionEndTimeUtc` | Timestamp | No | End of the insertion-time range, as a UTC value without a `Z` suffix. | `InsertionEndTimeUtc=2026-09-29T00:00:00` |
| `EventTypeFilter` | Event type collection | No | Event types to include, by name or by integer value. Omit to include all event types. Custom events are returned only when you omit this filter. | `EventTypeFilter@AccessGranted@AccessRefused` |
| `StartingAfterIndexes` | Access Manager GUID and position pairs | No | Returns only events after the supplied position for each listed Access Manager role. Roles that are not listed return no rows. | `StartingAfterIndexes@RawEventIndex({access-manager-guid},23810)` |
| `MaximumResultCount` | Integer | No | Maximum number of rows that each Access Manager role returns. Accepts `1` to `50000`. The default is `50000`. | `MaximumResultCount=5000` |
| `QueryTimeout` | Integer | No | Query timeout in milliseconds. The default is `60000`. | `QueryTimeout=120000` |

These filters and values fail or have no effect with `AccessControlRawEvent`:

| Filter | Result | Use instead |
|--------|--------|-------------|
| `Events` | The request fails with `Could not find property 'Events' from filter: 'Events@AccessGranted'`. | `EventTypeFilter` |
| `TimeRange.SetTimeRange(...)` | The request succeeds, but the time range is not applied. | `InsertionStartTimeUtc` and `InsertionEndTimeUtc` |
| `SortOrder` | The request succeeds, but rows are always returned in ascending position order. | None |
| `ReturnFields` | When the report returns rows, the request fails with `Specified cast is not valid.` | None |
| `MaximumResultCount` below `1` or above `50000` | The request fails with `Exception has been thrown by the target of an invocation.` | A value from `1` to `50000` |

#### Insertion timestamps

Each row contains two timestamps. `EventTimestamp` is when the event occurred. `InsertionTimestamp` is when the Access Manager role inserted the event into its stream. When a unit reconnects after operating offline, the events it held keep their original `EventTimestamp` and receive a later `InsertionTimestamp`. The insertion-time filters apply to `InsertionTimestamp`.

> [!IMPORTANT]
> Format `InsertionStartTimeUtc` and `InsertionEndTimeUtc` as UTC values in the form `yyyy-MM-ddTHH:mm:ss`, without `Z` or an offset. A `Z` suffix shifts both bounds by the server's UTC offset. For example, on a UTC+8 server, the range starts and ends 8 hours later.

The JSON values of `EventTimestamp` and `InsertionTimestamp` have no time zone suffix, for example `2026-09-23T10:43:06.137`. Treat them as UTC.

#### Reading successive batches

A position is a 64-bit integer that increases in insertion order within one Access Manager role. Positions from different roles are unrelated, so store a separate last processed position for each role. Read positions as 64-bit integers to keep their exact values.

Query one Access Manager role per request, and get the list of roles from the system configuration, not from the rows that this report returns:

```http
GET /report/EntityConfiguration?q=EntityTypes@Role,ReturnFields@Name@Type,PageSize=100,Page=1
```

Keep the rows whose `Type` is `AccessManager`. When `Rsp.Status` is `TooManyResults`, request the next page with `Page=2`, `Page=3`, and so on. Refresh this list before each polling pass, and start each role that has no saved position at position `0`.

Do not build the list of roles from the `AccessManagerGuid` values in the report results. A role that returns no rows does not appear in the results. This happens when the role has no events yet, did not respond, returned a query error, or had its rows omitted because of `TooManyResults`. After you supply a position for at least one role in `StartingAfterIndexes`, every role without a position returns no rows. A role missing from your list is therefore excluded from every later request, and no error indicates it.

In `StartingAfterIndexes`, pass one `RawEventIndex` with the role GUID and a position, as shown in the examples below. The report returns only events after that position, and a position of `0` starts at the beginning of the stream. Pass the position as a plain integer; enclosing it in braces makes the request fail.

If you omit `StartingAfterIndexes` or list several roles in one request, each role returns up to `MaximumResultCount` rows. When the rows from all roles together exceed `MaximumResultCount`, the report returns `TooManyResults` and can omit rows from roles that have not responded yet. When you query one role per request, a batch never contains more than `MaximumResultCount` rows, so continue reading when a batch reaches that limit instead of waiting for `TooManyResults`.

`Rsp.Status` has these meanings for this report:

- `Ok`: Every Access Manager role that received the query responded, and the access control units and interface modules it checks are connected.
- `Partial`: The returned rows are valid, but the result might be incomplete. At least one Access Manager role reported a unit or interface module that is disconnected or has reconnected recently, returned a query error, or was not running. The response does not identify which of these occurred. The role can differ from the role in `StartingAfterIndexes`, because every Access Manager role receives the query. Events that a disconnected unit holds are inserted with higher positions when the unit reconnects, and a later request after your saved position returns them.
- `Fail`: The request failed and returns no rows. `Rsp.Result.Message` identifies errors such as an unknown filter or an invalid value. The request also fails when an Access Manager role does not respond within `QueryTimeout`. In that case, the message can be `Query unsuccessful: None` or `Query unsuccessful: TimeoutExpired`.

Read successive batches for one Access Manager role in this order:

1. Send the role GUID and its last saved position in `StartingAfterIndexes`.
2. If `Rsp.Status` is `Fail`, keep the saved position. Correct the request, or increase `QueryTimeout` if the query timed out, and then send the request again.
3. If `Rsp.Status` is `Ok` or `Partial`, process the returned rows, and then save the highest `Position` in the batch. If the batch contains no rows, keep the saved position.
4. If the batch contains `MaximumResultCount` rows, return to step 1 to request the next batch.
5. If the batch contains fewer rows than `MaximumResultCount`, end the current pass. A `Partial` response does not establish that you have read every event for the period. Events already recorded might not have been returned because of a query error, and events held by a disconnected unit can still arrive with higher positions and later insertion times. To read them, and to monitor the stream continuously, poll again later from the saved position, and omit `InsertionEndTimeUtc` or move it forward.

If your application stops after it processes rows but before it saves the position, the next request returns those rows again. Identify duplicate rows by `AccessManagerGuid` and `Position`.

Keep the event type filter and the insertion-time range unchanged while you read a fixed period. Use the position, not `EventTimestamp`, to track your progress. Events held by an offline unit are inserted after events that occurred later, and progress tracked by event time skips them.

The examples below are request patterns. Replace `{access-manager-guid}` with the GUID of the Access Manager role you want to query, and URL-encode the `q` value when you send the request.

Read the first batch for one role:

```http
GET /report/AccessControlRawEvent?q=StartingAfterIndexes@RawEventIndex({access-manager-guid},0),MaximumResultCount=5000
```

If the highest processed position is `23810`, resume after that position:

```http
GET /report/AccessControlRawEvent?q=StartingAfterIndexes@RawEventIndex({access-manager-guid},23810),MaximumResultCount=5000
```

Read access granted events for an insertion-time range:

```http
GET /report/AccessControlRawEvent?q=InsertionStartTimeUtc=2026-09-28T00:00:00,InsertionEndTimeUtc=2026-09-29T00:00:00,EventTypeFilter@AccessGranted,StartingAfterIndexes@RawEventIndex({access-manager-guid},0),MaximumResultCount=5000
```

#### Raw event response format

`Rsp.Result` contains an array of rows with these fields. An entity GUID field contains `null` or the empty GUID `00000000-0000-0000-0000-000000000000` when the event does not involve that entity.

| Field | JSON value | Description |
|-------|------------|-------------|
| `Position` | Integer | Position of the event in the stream of the Access Manager role. |
| `AccessManagerGuid` | String | GUID of the Access Manager role that recorded the event. |
| `EventTimestamp` | String | UTC time when the event occurred. |
| `InsertionTimestamp` | String | UTC time when the event was inserted into the stream. |
| `EventType` | Integer | Event type integer value, for example `35` for `AccessGranted`. Custom events have the value `0`. |
| `UnitGuid` | String or `null` | Access control unit involved in the event. |
| `DeviceGuid` | String or `null` | Device involved in the event, such as a reader. |
| `AccessPointGuid` | String or `null` | Access point involved in the event. |
| `SourceGuid` | String or `null` | Entity that originated the event. |
| `CredentialGuid` | String or `null` | Primary credential involved in the event. |
| `CardholderGuid` | String or `null` | Cardholder involved in the event. |
| `CredentialGuid2` | String or `null` | Second credential involved in the event. |
| `TimeZone` | String or `null` | Name of the time zone associated with the event. |
| `OccurrencePeriod` | Integer | The offline period type during which the event took place. Values: 0=None (Online), 1=GracePeriod, 2=OfflineAlarmPeriod, 3=Offline. |
| `AccessPointGroupGuid` | String or `null` | Entity that groups the access points, such as a door or area. |

This report does not return `CustomEventMessage` or the custom event ID. To read the ID or message of a custom event, use the entity activity report described in [Custom events in access control reports](#custom-events-in-access-control-reports).

## See also

- [Getting started with Security Center Web SDK](web-sdk-getting-started): Authentication, your first API call, and Web SDK role setup.
- [Optimizing Web SDK performance](web-sdk-performance-guide): Optimizing Web SDK performance.
- [Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN): Ready-to-use example requests for Web SDK endpoints.
