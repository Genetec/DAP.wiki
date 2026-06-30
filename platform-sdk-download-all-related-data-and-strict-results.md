# Understanding DownloadAllRelatedData and StrictResults

`DownloadAllRelatedData` and `StrictResults` are properties on `EntityConfigurationQuery` and on the query types that inherit from it. They control two different things and are easy to confuse.

`DownloadAllRelatedData` controls how much data the query loads for each matched entity. `StrictResults` controls which entities appear in the result `DataTable`.

If you remember only one rule, remember this:

- `DownloadAllRelatedData = true` makes the query also load entities related to the matched entities.
- `StrictResults = true` keeps only the matched entities in the result `DataTable`. Related entities still load into the local cache, but they do not appear in the rows the SDK returns to you.

## Query types that support these properties

These properties are available on:

- `EntityConfigurationQuery`
- `AccessRuleConfigurationQuery`
- `CardholderConfigurationQuery`
- `CredentialConfigurationQuery`
- `CustomEntityConfigurationQuery`
- `UserConfigurationQuery`
- `UserGroupConfigurationQuery`

## What the default query loads

With `DownloadAllRelatedData = false` (the default), each matched entity returns with:

- Core properties such as `Name`, `Description`, and `Guid`
- Properties specific to the matched entity type. For example, a `Cardholder` includes `FirstName`, `LastName`, and `MobilePhoneNumber`.
- Running status and entity status
- Parent partition assignment
- Custom field values. In a standalone Platform SDK application, custom-field loading is enabled for default-mode entity configuration queries and cannot be disabled.

The only relationship loaded under default mode is the parent-partition relationship. Other membership and dependency relationships (cardholder groups, access rules, child access points, video streams, and so on) are not loaded. Navigating from a matched entity to those relationships through `engine.GetEntity()` may trigger additional Directory queries.

> [!NOTE]
> Because the parent-partition relationship loads even under default mode, a query with `DownloadAllRelatedData = false, StrictResults = false` can still produce result rows for the parent `Partition` entity in addition to the matched entities. Set `StrictResults = true` if you need a strict, single-type result `DataTable`.

## What changes when DownloadAllRelatedData is true

With `DownloadAllRelatedData = true`, the query loads everything available in the default mode plus:

- All membership and hierarchy relationships
- All dependency relationships specific to the matched entity type
- Map and map-layer placement
- Owning role and event-filter-configuration

Because membership and dependency rows reference other entities, those related entities are also loaded into the local cache. For example, a `Cardholder` query also loads the cardholder's assigned credentials. A `Camera` query also loads the camera's video streams and archived streams.

Use `DownloadAllRelatedData = true` when the default result is not enough and your code reads relationship data, exports a comprehensive entity view, or needs to follow many references without issuing additional queries.

The tradeoff is performance: the query takes longer and returns more data. With `StrictResults = false` (the default), the related entities also appear in the result `DataTable`, which means the result can contain entities of types other than the one you filtered on.

## Universal relationships loaded on every entity

Under `DownloadAllRelatedData = true`, every matched entity loads the following relationships, regardless of its type:

- Hierarchical parents and children (the entity hierarchy that `Entity.HierarchicalChildren` and `HierarchicalParents` expose)
- Parent partition
- Owning role (relevant for federated entities and entities owned by a role)
- Parent map and the entity's map-layer placement (when the entity is placed on a map)
- Event-filter-configuration relationship (when one is configured)

These universal relationships apply whether you query a `Cardholder`, an `Alarm`, an `Area`, or any other type. They explain why `StrictResults = false` can return entities of unexpected types: a query for cameras can also return the partition each camera belongs to, the role that owns federated cameras, and the maps and map-layers the cameras are placed on.

## Type-specific relationships

In addition to the universal relationships above, certain entity types load type-specific relationships under `DownloadAllRelatedData = true`. For a row that appears in the table below, relationships not listed in that row do not load. Entity types not listed in the table at all (such as the LPR types noted below) load only the universal relationships and any LPR-specific extras documented in the LPR-rules note that follows the table.

| Matched entity type | Additional related entities loaded |
|---------------------|-----------------------------------|
| Unit, IntrusionUnit, LprUnit, VideoUnit | Devices, interface modules. IntrusionUnit also loads its intrusion areas. |
| AccessPoint | Access rules referencing the access point. The parent access-point group (Door, Area, Elevator, Zone, ParkingZone) is loaded through the universal entity-hierarchy relationship. |
| AccessRule | Cardholders, cardholder groups, visitors, schedule, access points |
| Agent | Server hosting the agent |
| Alarm | User and user-group recipients, schedule |
| Application | Controlled and executing entities |
| Area | Child access points, schedules, threat levels, transfer-group parent |
| Camera | Video streams, archived streams, replacement cameras, transfer-group parent. The associated video encoder device is also prefetched. |
| Cardholder, Visitor | Assigned credentials, parent cardholder groups, access rules referencing the cardholder. Query the credential directly if you need full credential details. |
| CardholderGroup | Member cardholders, member visitors, nested cardholder groups, access rules referencing the group |
| Credential | (no type-specific extras beyond the universal relationships) |
| CustomEntity | (no type-specific extras beyond the universal relationships) |
| Device | Access points using the device, streams attached to the device, interface module |
| Door, Elevator, Zone | Child access points, schedules |
| InterfaceModule | Devices using this interface module |
| Network | Routes |
| Partition | Member entities of the partition. The same partition-membership relationship is walked from both directions: querying any entity loads its parent partition, and querying a `Partition` loads the entities assigned to it. |
| Role | Agents assigned to the role |
| Schedule | Access rules referencing the schedule |
| SystemConfiguration | Custom event definitions and custom-field definitions |
| User | Applications logged in as the user |
| UserGroup | (no type-specific extras beyond the universal relationships) |
| Workstation | Users and user groups assigned to the workstation |

> [!NOTE]
> Loading a related entity loads only its basic identifying data (`Name`, `Description`, `Guid`, and a small set of common entity fields). It does not load the related entity's type-specific properties, status, custom fields, or its own relationships. Querying `Cardholder` with `DownloadAllRelatedData = true` loads the cardholder's assigned credentials enough to identify them, but `FirstName` of a related cardholder, the recording state of a related camera, and similar type-specific data are not populated. Query the related entity directly when you need full data.

LPR-specific entity types (`HotlistRule`, `ParkingRule`, `LprUnit` rules, and similar) are not exhaustively listed in the table above. If your code targets these types, verify the loaded relationships against your own integration before relying on a particular relationship being available.

## What StrictResults controls

`StrictResults` does not change which filters the query applies. It changes what happens after the query has loaded related entities.

- `StrictResults = true`: the result `DataTable` contains only the entities that matched the filter. Related entities still load into the local cache, but they do not appear in the result rows.
- `StrictResults = false` (the default): the result `DataTable` may contain related entities in addition to the matched entities.

`StrictResults` is most meaningful when `DownloadAllRelatedData = true`, because that is when related entities are loaded in bulk. Under `DownloadAllRelatedData = false`, the only relationship that loads is the parent partition, so `StrictResults` only changes whether parent `Partition` rows can appear alongside the matched entities in the result `DataTable`.

> [!IMPORTANT]
> `StrictResults = true` does not prevent related entities from being available locally. After a strict query, calling `engine.GetEntity(relatedGuid)` on a related entity returns the cached data without a server round trip. The setting only changes the rows in the result `DataTable`.

## Examples

Query for cameras and request all related data, keeping only camera entities in the result:

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Camera);
query.PageSize = 100;
query.DownloadAllRelatedData = true;
query.StrictResults = true;

var result = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

foreach (DataRow row in result.Data.Rows)
{
    // Every row is a camera. Streams, partitions, maps, and other
    // related entities are in the local cache but not in result.Data.
    var cameraGuid = row.Field<Guid>("Guid");
    var camera = (Camera)engine.GetEntity(cameraGuid);
}
```

Query for cameras and let related entities also appear in the result:

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Camera);
query.PageSize = 100;
query.DownloadAllRelatedData = true;
// StrictResults defaults to false

var result = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

// result.Data may contain rows for partitions, maps, streams, and
// other entities related to the matched cameras.
```

## Choosing the right combination

| Goal | Combination |
|------|-------------|
| Read only the matched entities and their core properties | `DownloadAllRelatedData = false`. Set `StrictResults = true` to exclude parent-partition rows from the result `DataTable`. |
| Read the matched entities with full data and relationships, but keep result rows limited to the matched entities | `DownloadAllRelatedData = true`, `StrictResults = true` |
| Read the matched entities and let related entities appear in the result | `DownloadAllRelatedData = true`, `StrictResults = false` |

In most cases where you iterate the result `DataTable` to process entities of a specific type, set `StrictResults = true` so the loop processes only the type you queried. When you want a snapshot of an entity and everything connected to it, leave `StrictResults = false`.

## Edge cases

The following situations affect how `DownloadAllRelatedData` and `StrictResults` behave in practice. Most code does not need to handle these cases explicitly, but they explain results that can otherwise look surprising.

### Federated cameras

Federated cameras do not have a separate `VideoUnit` or `Device` entity. The SDK skips the explicit device prefetch for federated cameras to avoid loading the camera as if it were also its own device. The camera entity still loads with its full data; only the separate device entry does not exist.

### Pagination interaction

`DownloadAllRelatedData = true, StrictResults = false` evaluates the related-entity walk on each page individually. Related entities that appear in the result `DataTable` reflect the relationships of the entities returned on the current page, not the relationships of the full filter result. Changing `PageSize` changes the related-entity rows in the result.

### GuidsOnly queries

When `GuidsOnly = true`, the query returns only the matched GUIDs without loading any data into the cache. `DownloadAllRelatedData` and `StrictResults` have no observable effect on a `GuidsOnly = true` query.

### Deleted entities

Entities deleted between the query running and the result returning are excluded from the result `DataTable` regardless of the `StrictResults` value.

### DownloadCustomFields interaction

Custom-field loading affects only default mode (`DownloadAllRelatedData = false`). When `DownloadAllRelatedData = true`, custom field values are loaded as part of the related-data request. Standalone Platform SDK applications cannot turn custom-field loading off; the option to disable it is only honored for server-side plugin code.

## See also

- [Entity cache](platform-sdk-entity-cache): How the Engine caches entity data locally.
- [Report Manager](platform-sdk-report-manager): Running queries against the Directory and processing results.
- [Report Manager query reference](platform-sdk-report-manager-query-reference): The full catalog of query types, filters, and result schemas.
- [Entities](platform-sdk-entities): Entity model and `IPartitionSupport`.
