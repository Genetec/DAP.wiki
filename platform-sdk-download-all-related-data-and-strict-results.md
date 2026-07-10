# Understanding DownloadAllRelatedData and StrictResults

`DownloadAllRelatedData` and `StrictResults` are properties on `EntityConfigurationQuery` and on the query types that inherit from it. They control two different things and are easy to confuse.

`DownloadAllRelatedData` controls how much data the query loads for each matched entity. `StrictResults` controls whether the result `DataTable` is guaranteed to contain only the matched entities.

“Local cache” refers to entity data that is available to the `Engine`. It does not necessarily mean your code has already retrieved an `Entity` object for that data. For the broader loading model, see [Understanding entity loading, cache behavior, and query options](platform-sdk-entity-loading-cache-and-query-behavior).

Use these rules to choose query options:

- `DownloadAllRelatedData = true` makes the query also load entities related to the matched entities.
- `StrictResults = true` guarantees that the result `DataTable` contains only the matched entities. Related entities load into the local cache and do not become result rows, so the result contains the matched entities in every combination.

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

The only relationship loaded under default mode is the parent-partition relationship. Other membership and dependency relationships (cardholder groups, access rules, child access points, video streams, and so on) are not loaded. Navigating from a matched entity to those relationships through `engine.GetEntity()` can cause additional Directory queries.

## What changes when DownloadAllRelatedData is true

With `DownloadAllRelatedData = true`, the query loads everything available in the default mode plus:

- All membership and hierarchy relationships
- All dependency relationships specific to the matched entity type
- Map and map-layer placement
- Owning role and event-filter-configuration

Because membership and dependency rows reference other entities, those related entities are also loaded into the local cache. For example, a `Cardholder` query also loads the cardholder's assigned credentials. A `Camera` query also loads the camera's video streams and archived streams.

Use `DownloadAllRelatedData = true` when the default result is not enough and your code reads relationship data, exports a comprehensive entity view, or needs to follow many references without issuing additional queries.

The tradeoff is performance: the query takes longer and returns more data.

## Universal relationships loaded on every entity

Under `DownloadAllRelatedData = true`, every matched entity loads the following relationships, regardless of its type:

- Hierarchical parents and children (the entity hierarchy that `Entity.HierarchicalChildren` and `HierarchicalParents` expose)
- Parent partition
- Owning role (relevant for federated entities and entities owned by a role)
- Parent map and the entity's map-layer placement (when the entity is placed on a map)
- Event-filter-configuration relationship (when one is configured)

These universal relationships apply whether you query a `Cardholder`, an `Alarm`, an `Area`, or any other type. They explain why a camera query also loads the partition each camera belongs to, the role that owns federated cameras, and the maps and map-layers the cameras are placed on.

## Type-specific relationships

With `DownloadAllRelatedData = true`, every matched entity loads the universal relationships listed above. The entity types in the following table also load the relationships shown in their row. Each row is complete, except for LPR-specific entity types, which can load additional relationships that the table does not list.

| Matched entity type | Additional related entities loaded |
|---------------------|-----------------------------------|
| Unit, IntrusionUnit, LprUnit, VideoUnit | Devices, interface modules. IntrusionUnit also loads its intrusion areas. |
| AccessPoint | Access rules referencing the access point. The parent access-point group (Door, Area, Elevator, Zone, ParkingZone) is loaded through the universal entity-hierarchy relationship. |
| AccessRule | Cardholders, cardholder groups, visitors, schedule, access points |
| Agent | Server hosting the agent |
| Alarm | User and user-group recipients, schedule |
| Application | Monitors and roles owned by the application |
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
> A related entity loads with its base entity data only (`Name`, `Guid`, and other common fields): no type-specific properties, status, custom fields, or relationships of its own. For example, querying `Cardholder` with `DownloadAllRelatedData = true` loads the assigned credentials enough to identify them, but not each credential's format or state. Reading an unloaded property fetches it on demand, one entity at a time, so query the related entities directly when you need full data in bulk. Two exceptions load with the same full data as the matched entities: a camera's video encoder device and a door's child access points.

LPR-specific entity types (`HotlistRule`, `ParkingRule`, `LprUnit` rules, and similar) are not exhaustively listed in the table above. If your code targets these types, verify the loaded relationships against your own integration before relying on a particular relationship being available.

## What StrictResults controls

`StrictResults` does not change which filters the query applies, and it does not change what the query loads into the local cache. It controls whether the result `DataTable` is guaranteed to contain only the matched entities.

- `StrictResults = true`: The result `DataTable` is guaranteed to contain only the entities that matched the filter.
- `StrictResults = false` (the default): The result `DataTable` can also include entities related to the matched entities. In practice it contains only the matched entities in this combination as well.

Set `StrictResults = true` when your code must rely on every row being an entity that matched the filter. Otherwise the setting makes no observable difference.

> [!IMPORTANT]
> `StrictResults = true` does not prevent related entities from being available locally. After a strict query, `engine.GetEntity(relatedGuid)` uses locally loaded related data when possible. If your code reads a property that the query did not load, the SDK can still fetch the missing data on demand.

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

## Choosing the right combination

| Goal | Combination |
|------|-------------|
| Read the matched entities and their own data | `DownloadAllRelatedData = false` (the default) |
| Read the matched entities and follow their relationships without issuing additional queries | `DownloadAllRelatedData = true` |

`StrictResults` is independent of the goal: the result `DataTable` contains the matched entities either way. Set `StrictResults = true` when your code must rely on that behavior as a guarantee.

## Edge cases

Some query combinations affect how `DownloadAllRelatedData` and `StrictResults` behave in practice. Most code does not need to handle these cases explicitly, but they explain results that are easy to misread.

### Partition queries

A `Partition` query with `DownloadAllRelatedData = true` loads the partition's member entities into the Engine's local data. Do not use this setting only to find one entity type inside a partition. For that case, read `Partition.Members`, add those GUIDs to `EntityGuids`, add the target type to `EntityTypeFilter`, and set `GuidsOnly = true` when you only need identifiers.

### Federated cameras

Federated cameras do not have a separate `VideoUnit` or `Device` entity. The SDK skips the explicit device prefetch for federated cameras to avoid loading the camera as if it were also its own device. The camera entity still loads with its full data; only the separate device entry does not exist.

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
