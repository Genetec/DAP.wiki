# ReportManager Query Reference

This reference documents all available query types, their filters, and result schemas. For conceptual information about using the ReportManager, see [About the ReportManager](platform-sdk-report-manager.md).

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

---

## Access Control Activity Queries

These queries retrieve historical access control events. Results are not loaded into the entity cache.

For common usage patterns, see [Access Control activity queries](platform-sdk-report-manager.md#activity-and-event-queries).

### Common Result Schema

All Access Control activity queries return these columns:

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

### DoorActivityQuery

**ReportType:** `DoorActivity`

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Doors` | `Collection<Guid>` | Door GUIDs, Area GUIDs, or `SystemConfiguration.SystemConfigurationGuid` |

### AreaActivityQuery

**ReportType:** `AreaActivity`

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Areas` | `Collection<Guid>` | Area GUIDs or `SystemConfiguration.SystemConfigurationGuid` |

### CardholderActivityQuery

**ReportType:** `CardholderActivity`

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Cardholders` | `Collection<Guid>` | Cardholder GUIDs |

### CredentialActivityQuery

**ReportType:** `CredentialActivity`

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Credentials` | `Collection<Guid>` | Credential GUIDs |

### ElevatorActivityQuery

**ReportType:** `ElevatorActivity`

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Elevators` | `Collection<Guid>` | Elevator GUIDs or `SystemConfiguration.SystemConfigurationGuid` |

### ZoneActivityQuery

**ReportType:** `ZoneActivity`

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Zones` | `Collection<Guid>` | Zone GUIDs or `SystemConfiguration.SystemConfigurationGuid` |

**Additional Result Columns:**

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

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Visitor` | `Guid` | Visitor entity GUID |

### AccessControlUnitQuery

**ReportType:** `AccessControlUnitActivity`

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `Units` | `Collection<Guid>` | Access control unit GUIDs |

### IntrusionAreaActivityQuery

**ReportType:** `IntrusionAreaActivity`

**Filters:**

| Filter Property | Type | Description |
|-----------------|------|-------------|
| `IntrusionAreas` | `Collection<Guid>` | IntrusionArea GUIDs, Area GUIDs, or `SystemConfiguration.SystemConfigurationGuid` |

**Result Columns:**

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
| InitiatorId | `Guid` | User or cardholder who initiated |

### IntrusionUnitQuery

**ReportType:** `IntrusionUnitActivity`

Query intrusion unit activity events.

---

## Alarm and Video Queries

For complete documentation of Alarm, Video, Audit Trail, and other query types, see the sections below.

### AlarmActivityQuery

**ReportType:** `AlarmActivity`

**Filters:**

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

**Result Columns:**

| Column | Type | Description |
|--------|------|-------------|
| InstanceID | `int` | Alarm instance ID |
| Alarm | `Guid` | Alarm entity GUID |
| TriggerEntity | `Guid` | Entity that triggered |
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

---

For complete query reference including Video queries, LPM queries, Audit Trails, Health queries, and all others, refer to the full source documentation or use IntelliSense in your IDE when working with specific query types.
