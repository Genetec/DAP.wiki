# About the Engine entity cache

The Engine's entity cache stores entities retrieved from the Security Center system and keeps them synchronized with the server.

This page describes the behavior of cached `Entity` objects returned by `Engine.GetEntity` and `Engine.GetEntities`. A query can make entity data available to the Engine before your code retrieves the corresponding `Entity` object.

## Understanding entities in the SDK

Before you use the cache, understand what entities are in the Genetec SDK context.

### What is an entity?

An **Entity** is the base abstract class that represents any object in your Security Center system. All entities in Security Center inherit from this base Entity class, which provides common properties and functionality shared across all entity types.

### Entity identifiers

Every entity has two types of identifiers:

#### GUID

Globally unique identifiers have these characteristics:

- Always present and immutable
- 36-character format: `5645151a-d758-429c-8b09-25c125b6a6fb`
- Unique across the entire system
- Automatically assigned when the entity is created

#### Logical ID

Logical IDs have these characteristics:

- Integer value from 0 to 9,999,999 (7 digits maximum)
- Must be manually assigned through Config Tool or the SDK
- Can be changed after creation
- Not unique across entity types (a Camera and a Door can both have logical ID 123)
- Useful for human-readable identification
- `GetEntity(EntityType, logicalId)` throws `ArgumentOutOfRangeException` if outside valid range

### Entity types and inheritance

The SDK includes many specific entity types that inherit from the base Entity class:

```csharp
// Base class with common properties
Entity entity = engine.GetEntity(someGuid);
string name = entity.Name;        // Common property
string description = entity.Description; // Common property

// Specific entity types with additional properties
Camera camera = engine.GetEntity<Camera>(cameraGuid);
// Camera-specific properties would be available here

Cardholder cardholder = engine.GetEntity<Cardholder>(cardholderGuid);
string firstName = cardholder.FirstName; // Cardholder-specific property
string lastName = cardholder.LastName;   // Cardholder-specific property
```

The SDK includes common entity types such as:

- Camera, Door, Area, AccessPoint
- Cardholder, CardholderGroup, Credential
- Alarm, Schedule, AccessRule
- Role, User, UserGroup
- And many others

### Entity relationships

Entities can be related to each other, forming a hierarchy or network of connections. For example:

- A Camera belongs to a VideoUnit (physical device)
- A Door can have multiple AccessPoints (card readers)
- A Cardholder can belong to multiple CardholderGroups

These relationships affect how `DownloadAllRelatedData` loads related entities.

## Key benefits

- Performance: Fast local access to entity data without repeated server queries
- Real-time updates: Automatic synchronization with server-side changes
- Reduced network traffic: Minimizes communication with the server
- Consistency: Ensures your application has up-to-date entity information

## How the cache works

These sections describe the cache behavior you can observe when reading entities, holding references, and reconnecting.

### Thread safety
The entity cache is thread-safe for read operations. You can safely call `GetEntity()` and `GetEntities()` from any thread.

> [!NOTE]
> While cache access is thread-safe, `GetEntity(guid)` with default behavior can issue a server query if the entity is not cached. This I/O operation can block the calling thread. Use `GetEntity(guid, query: false)` when you need guaranteed non-blocking cache-only access.

### Single instance storage
The cache maintains exactly one object instance per entity. This means:

```csharp
// These both return the SAME object instance
Entity entity1 = engine.GetEntity(someGuid);
Entity entity2 = engine.GetEntity(someGuid);
// entity1 and entity2 point to the exact same object in memory
Console.WriteLine(ReferenceEquals(entity1, entity2)); // True, same reference!
```

### Multiple Engine instances
Each Engine instance maintains its own separate cache:

```csharp
using var engine1 = new Engine();
using var engine2 = new Engine();

// Both connect to the same Directory Server
await engine1.LogOnAsync(server, username, password);
await engine2.LogOnAsync(server, username, password);

// Both load the same camera
await LoadCameras(engine1);
await LoadCameras(engine2);

Entity camera1 = engine1.GetEntity(someCameraGuid);
Entity camera2 = engine2.GetEntity(someCameraGuid);

// These are DIFFERENT object instances
Console.WriteLine(ReferenceEquals(camera1, camera2)); // False, different references!
// But they represent the same logical entity
Console.WriteLine(camera1.Guid == camera2.Guid); // True, same entity GUID
```

### Connection loss and entity disposal

When the Engine loses connection to the server:

- The cache is cleared, and all entity objects are disposed and removed
- `GetEntity()` will return `null` for previously cached entities
- Existing entity references continue to exist but point to disposed objects
- These disposed entity objects have `IsDisposed = true`
- A disposed entity reference is no longer usable; check `IsDisposed` before reading its data, and after reconnecting, reload and get fresh instances from the cache
- Upon reconnection, you must reload entities to repopulate the cache
- Existing references still point to the old disposed objects, not new fresh ones

> [!IMPORTANT]
> You cannot dispose entity objects yourself. Only the Engine manages entity lifecycle.

```csharp
Entity camera = engine.GetEntity(someCameraGuid);
Console.WriteLine(camera.IsDisposed); // False - entity is active
Console.WriteLine(camera.Name);       // "Camera 01" - actual name

// Connection is lost...
Console.WriteLine(camera.IsDisposed); // True - entity is disposed

// Always check IsDisposed before using entity data
if (!camera.IsDisposed)
{
    Console.WriteLine(camera.Name);
}

// After reconnection and reloading...
await LoadCameras(); // Must reload entities
Entity newCamera = engine.GetEntity(someCameraGuid);

Console.WriteLine(ReferenceEquals(camera, newCamera)); // False - different instances!
Console.WriteLine(camera.IsDisposed);    // True - old reference still disposed
Console.WriteLine(newCamera.IsDisposed); // False - new instance is active
Console.WriteLine(newCamera.Name);       // "Camera 01" - actual name restored
```

### Automatic updates
When an entity changes (locally or remotely), the cache updates the single object instance. Any references you hold to that entity will automatically reflect the changes because they all point to the same object.

## Entity cache lifecycle

This sequence shows what enters the cache automatically and what you must load explicitly.

### Initial state
When you create an Engine instance, the cache is empty:

```csharp
using var engine = new Engine();
// Cache is empty at this point
```

### After connection

After successful authentication, some entities are automatically loaded into the cache:

```csharp
ConnectionStateCode state = await engine.LogOnAsync(server, username, password);
// Cache now contains system entities like User, Role, Server, etc.
```

#### Entity types typically loaded automatically

The SDK typically loads these entity types automatically:

- Application (the SDK client application)
- Network (associated with connected servers)
- Partition (root partition)
- Role (directory failover role)
- Server (connected directory server and failover servers)
- SystemConfiguration
- User (logged-in user)
- UserGroup (parent groups of logged-in user)

> [!NOTE]
> The exact entities loaded depend on your system configuration and user privileges.

These system entities are loaded automatically because they are essential for the SDK to function properly. This also means your application receives notifications for changes to these entities without explicitly querying for them.

### Loading entities

Entities are loaded into the cache through queries. Querying for an entity type also registers your interest in that entity type with the server:

```csharp
async Task LoadCameras()
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityTypeFilter.Add(EntityType.Camera);
    await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
}
```

> [!IMPORTANT]
> Querying for a specific entity type registers your application for updates about that type, including entities created later.

## Understanding cache events

The Engine provides three batched events to notify you about cache changes. These events report cache operations, not necessarily system operations.

> [!NOTE]
> The single-entity events (`EntityAdded`, `EntityInvalidated`, `EntityRemoved`) are deprecated. Use the batched versions (`EntitiesAdded`, `EntitiesInvalidated`, `EntitiesRemoved`) for better scalability.

### EntitiesAdded event

The SDK raises this event when entities are added to the cache:

```csharp
engine.EntitiesAdded += (sender, e) =>
{
    foreach (EntityUpdateInfo info in e.Entities)
    {
        Entity entity = engine.GetEntity(info.EntityGuid);
        Console.WriteLine($"Added to cache: {entity.Name} (Local: {e.IsLocalUpdate})");
    }
};
```

#### When the SDK raises this event

- During initial query execution (IsLocalUpdate = false)
- When you create a new entity locally (IsLocalUpdate = true)
- When another client creates a new entity (IsLocalUpdate = false)

### EntitiesInvalidated event

The SDK raises this event after entities are updated in the cache:

```csharp
engine.EntitiesInvalidated += (sender, e) =>
{
    foreach (EntityUpdateInfo info in e.Entities)
    {
        Entity entity = engine.GetEntity(info.EntityGuid);
        // The entity object already has the updated properties
        Console.WriteLine($"Updated in cache: {entity.Name} (Local: {e.IsLocalUpdate})");
    }
};
```

#### When the SDK raises this event

- Immediately when you modify an entity locally (IsLocalUpdate = true)
- When another client modifies an entity and the change is committed to the server (IsLocalUpdate = false)

### EntitiesRemoved event

The SDK raises this event when entities are removed from the cache:

```csharp
engine.EntitiesRemoved += (sender, e) =>
{
    foreach (EntityUpdateInfo info in e.Entities)
    {
        // The entity is already gone from the cache at this point
        // GetEntity() will always return null here
        Entity entity = engine.GetEntity(info.EntityGuid); // Always null!
        
        Console.WriteLine($"Removed from cache: {info.EntityType} {info.EntityGuid}");
    }
};
```

The SDK raises this event when an entity is deleted from the system and removed from the cache.

> [!IMPORTANT]
> Since the entity has already been removed from the cache, calling `GetEntity()` in this event handler will always return null.
>
> Connection loss also removes all entities from the cache, but does not raise `EntitiesRemoved`. The cache is cleared and existing entity references become disposed.

## Understanding IsLocalUpdate

The `IsLocalUpdate` property is available on the event args (not on `EntityUpdateInfo`). It indicates the source of the change:

- `true`: The change was made through this same Engine instance.
- `false`: The change came from somewhere else, such as Config Tool, Security Desk, another SDK application, or system roles.

```csharp
engine.EntitiesInvalidated += (sender, e) =>
{
    if (e.IsLocalUpdate)
    {
        // Change originated from this Engine instance
    }
    else
    {
        // Change came from another client or system role
    }
};
```

> [!IMPORTANT]
> From the Directory Server's perspective, everything is a "client": your SDK app, Config Tool, Security Desk, and all system roles.

## Timing of events

Understand when the SDK raises cache events:

- Local changes: The SDK raises events immediately when you make the change, before server commitment.
- Remote changes: The SDK raises events after the change has been committed to the Directory Server.

### No rollback notification

If a local change fails to commit to the server, there is no automatic notification about the failure.

## Loading entities and related data

Use these query options to control how much data enters the cache and how the results are returned.

### Basic loading

Use a default entity configuration query to load entities of a specific type.

```csharp
async Task LoadCameras()
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityTypeFilter.Add(EntityType.Camera);
    await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
}
```

### Loading with related data

Set `DownloadAllRelatedData = true` when your code needs relationship data.

```csharp
async Task LoadCamerasWithRelatedData()
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityTypeFilter.Add(EntityType.Camera);
    query.DownloadAllRelatedData = true; // This loads related entities too
    await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
}
```

#### What `DownloadAllRelatedData` does

When set to `true`, the query downloads comprehensive entity data:

- All entity properties: Both common and type-specific properties are loaded immediately.
- Membership information: Which groups the entity belongs to and which entities it contains.
- Related entities: Dependent entities are loaded into the cache. See the related entities table.
- Event-to-action associations: Configured actions for entity events.
- Custom fields: All custom field values.

When set to `false` (default):

- Full entity data for the matched entities: Common properties, type-specific properties, running status, entity status, partition membership, and custom field values are all loaded.
- No related entities: You must query related entities separately.
- No memberships: Group membership data is not included. Reading it fetches the data on demand.

### Related entities by entity type

For certain entity types, `DownloadAllRelatedData = true` also loads related entities into the cache. These related entities do not appear in the query result DataTable but are available via `GetEntity()`.

| When You Query | Related Entities Loaded |
|----------------|------------------------|
| Cardholder | Credentials assigned to the cardholder |
| Visitor | Credentials assigned to the visitor |
| Camera | Video streams, archived streams, replacement-camera relationships, video encoder device |
| Door | Child access points (readers, REX devices), schedules |
| Device | Access points using the device, streams |
| Schedule | Access rules using the schedule |
| Role | Agents assigned to the role |
| User | Applications logged in with this user |
| Network | Routes associated with the network |
| InterfaceModule | Child interface modules |
| SystemConfiguration | Custom events |

In addition to the type-specific relationships above, every queried entity also loads the following relationships under `DownloadAllRelatedData = true`:

- Hierarchical parents and children (the entity hierarchy)
- Parent partition
- Owning role (relevant for federated and role-owned entities)
- Parent map and map-layer (when the entity is placed on a map)
- Event-filter-configuration entity (when one is configured)

Other entity types not listed in the table above (such as Unit, Alarm, Area, Zone, Elevator, CardholderGroup) load these universal relationships and may also load type-specific relationships such as user/user-group recipients (Alarm), child access points (Area, Zone, Elevator), or member cardholders (CardholderGroup).

#### When to use `DownloadAllRelatedData = true`
- When you need type-specific properties for multiple entities
- When you need membership information (group members or parent groups)
- When you need related entities (credentials, devices, streams, etc.)
- When building a comprehensive view of entity relationships

#### When to keep it `false`
- When you only need basic entity information (Name, GUID, Description)
- When querying large numbers of entities and only need common properties
- When optimizing for initial load time and network bandwidth

### Understanding StrictResults

The `StrictResults` property controls whether the query result DataTable includes only entities that match your filter criteria.

```csharp
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Camera);
query.DownloadAllRelatedData = true;
query.StrictResults = true; // Only cameras appear in results
```

#### When `StrictResults = true`
- The query result DataTable contains only GUIDs that match your filter criteria
- Related entities downloaded via `DownloadAllRelatedData` are still added to the cache but do not appear in the result DataTable

#### When `StrictResults = false` (default)
- The query result DataTable may include GUIDs for related entities in addition to the entities matching your filter
- This can be useful when you want to know which related entities were downloaded

#### When to use `StrictResults = true`
- When iterating over query results and you only want entities matching your filter
- When using the result DataTable to build a list of specific entity types

In most cases, the default value is fine since you typically access entities through `GetEntity()` or `GetEntities()` rather than iterating the result DataTable directly.

### Loading specific entities by GUID
You can also load specific entities if you already know their GUIDs:

```csharp
async Task LoadSpecificEntities(Engine engine, IEnumerable<Guid> entityGuids)
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    
    // Add specific GUIDs to load
    foreach (var guid in entityGuids)
    {
        query.EntityGuids.Add(guid);
    }
    
    await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
}
```

#### Important behaviors when using EntityGuids

These rules apply when you load entities by GUID:

- Known GUID set: `EntityGuids` targets a known candidate set.
- Type filtering: You can combine `EntityGuids` with `EntityTypeFilter` to return only entities of a specific type from the candidate set.
- Invalid GUIDs are skipped: The query loads only entities that actually exist.
- Notification registration: An `EntityGuids`-only query does not register interest in future changes for an entity type. A query that also uses `EntityTypeFilter` follows the normal entity-type query path.
- Pagination: An `EntityGuids`-only query processes the specified GUID set directly. When you combine `EntityGuids` with `EntityTypeFilter`, use `Page` and `PageSize` as with a normal entity configuration query.

To reduce the number of entities processed by each query, split the GUIDs into batches.

### Two-step loading pattern with GuidsOnly

For advanced scenarios, use a two-step approach to first get entity GUIDs, then selectively load them.

#### Get only the GUIDs

```csharp
var guidQuery = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
guidQuery.EntityTypeFilter.Add(EntityType.Camera);
guidQuery.Name = "Lobby"; // Only cameras whose names contain "Lobby"
guidQuery.GuidsOnly = true; // Only return GUIDs, do not load into cache

var guidResults = await Task.Factory.FromAsync(guidQuery.BeginQuery, guidQuery.EndQuery, null);
```

`GuidsOnly = true` prevents entities from being loaded into the cache, but using `EntityTypeFilter` still registers for change notifications with the server. This means `GetEntities(EntityType.Camera)` returns an empty list after this query because no entities were cached. The notification registration only affects newly created entities of those types. When a new entity of a registered type is created by your application or any other client, your application receives an `EntitiesAdded` event.

The SDK raises `EntitiesInvalidated` and `EntitiesRemoved` events only for entities that are in the cache, loaded through `GetEntity()`, step 2, or a previous query. Existing entities that were never loaded into the cache do not raise those events when modified or deleted.

#### Load the selected entities

```csharp
var loadQuery = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
// Add the GUIDs from step 1
foreach (DataRow row in guidResults.Data.Rows)
{
    loadQuery.EntityGuids.Add(row.Field<Guid>("Guid"));
}
loadQuery.DownloadAllRelatedData = true;
await Task.Factory.FromAsync(loadQuery.BeginQuery, loadQuery.EndQuery, null);
```

This pattern is useful when you want to apply complex filters first, then decide which entities to actually load into the cache.

### Pagination behavior
When using pagination, entities are loaded per page:

```csharp
async Task LoadEntitiesWithPagination(Engine engine, params EntityType[] types)
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityTypeFilter.AddRange(types);
    query.DownloadAllRelatedData = true;
    query.Page = 1;
    query.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        // Entities from this page are immediately added to the cache,
        // and the SDK raises EntitiesAdded events.
        args = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
        query.Page++;
    } while (args.Data.Rows.Count >= query.PageSize);
}
```

## Accessing cached entities

After entities are in the cache, choose the retrieval method based on whether you want cache-only access or server fallback.

### Get individual entity

Use `GetEntity` when you need one entity by GUID, logical ID, or typed helper.

```csharp
// Default behavior, will query server if not in cache
Entity entity = engine.GetEntity(entityGuid);

// Using logical ID and entity type
Entity entity = engine.GetEntity(EntityType.Camera, logicalId);

// Explicit control over querying behavior
Entity entity = engine.GetEntity(entityGuid, query: true);  // Will query server if not cached
Entity entity = engine.GetEntity(entityGuid, query: false); // Only returns if already cached

// Generic versions for type safety (avoid casting)
Camera camera = engine.GetEntity<Camera>(cameraGuid);
Camera camera = engine.GetEntity<Camera>(cameraGuid, query: true);
Camera camera = engine.GetEntity<Camera>(cameraGuid, query: false);
```

#### GetEntity query behavior

- `GetEntity(guid)` or `GetEntity(guid, true)`: If the entity is not in the cache, the SDK queries the server to fetch it and adds it to the cache.
- `GetEntity(guid, false)`: Returns the entity only if it is already cached. Otherwise, it returns `null`.
- `GetEntity(EntityType, logicalId)`: Behaves like the default `GetEntity(guid)` and queries the server if the entity is not cached.

#### GetEntity notification behavior

- When `GetEntity()` fetches an entity from the server, the SDK raises an `EntitiesAdded` event.
- `GetEntity()` does not register interest in that entity type for future notifications.
- Only `EntityConfigurationQuery` and specialized queries register for notifications about new entities of those types created by other clients.

### Get all entities of a type

Use `GetEntities` to retrieve cached entities of a specific type.

```csharp
// Option 1: Non-generic with cast
var cameras = engine.GetEntities(EntityType.Camera).OfType<Camera>().ToList();

// Option 2: Generic overload (preferred)
var cameras = engine.GetEntities<Camera>(EntityType.Camera);
```

`GetEntities()` always returns entities that are already in the cache. It does not query the server to fetch entities that are not cached. Multiple calls return references to the same object instances.

## Understanding lazy loading of entity properties

The next sections explain which properties are available immediately and when additional data is loaded.

### Common vs specific properties

Entity properties are divided into two categories.

#### Common properties

- Name, Description, Logical ID, GUID, CreatedOn
- These are shared by all entity types

#### Specific properties

- FirstName, LastName (for Cardholders)
- EmailAddress, MobilePhoneNumber (for Cardholders)
- Recipients (for Alarms)
- Camera-specific capabilities and settings
- These are specific to each entity type and require special handling

### How lazy loading works

An entity configuration query loads both categories for its matched entities, even with `DownloadAllRelatedData = false`. Lazy loading applies when an entity enters the cache without a query, such as `GetEntity()` resolving a GUID that nothing has loaded yet. That resolves the entity with its base data only, and the first read of a type-specific property fetches the missing data:

```csharp
// Resolves a cardholder that no query has loaded: base data only
Cardholder cardholder = engine.GetEntity(cardholderGuid) as Cardholder;

// This sends a Directory query to load the cardholder-specific properties
string firstName = cardholder.FirstName; // Directory query happens here
string lastName = cardholder.LastName;   // No additional query, already loaded above
```

> [!IMPORTANT]
> `GetEntity()` resolves a single entity; it does not run a configuration query. An entity resolved this way starts with less data than one loaded by a query, and fills in on demand as you read its properties.

### Avoiding lazy loading performance issues

To prevent repeated Directory queries, load the entities with an `EntityConfigurationQuery` up front. The default mode already loads type-specific properties; set `DownloadAllRelatedData = true` only when you also need relationship data:

```csharp
// This loads both common AND specific properties upfront
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Cardholder);
await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

// Now accessing specific properties does not issue additional queries
var cardholders = engine.GetEntities(EntityType.Cardholder).OfType<Cardholder>();
foreach (var cardholder in cardholders)
{
    // These accesses are fast, no Directory queries
    string fullName = $"{cardholder.FirstName} {cardholder.LastName}";
}
```

### Performance impact

#### Inefficient pattern

This pattern sends one Directory query per cardholder:

```csharp
// Do not do this. Each FirstName access sends a Directory query.
for (int i = 0; i < 100; i++)
{
    Cardholder cardholder = engine.GetEntity(cardholderGuids[i]) as Cardholder;
    string name = cardholder.FirstName; // Directory query for each iteration
}
```

#### Recommended pattern

This pattern uses one query to load the cardholders first:

```csharp
// Do this instead, load all cardholders with specific properties upfront
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Cardholder);
// Add specific GUIDs if needed
foreach (var guid in cardholderGuids)
{
    query.EntityGuids.Add(guid);
}
await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

// Now all accesses are fast
foreach (var guid in cardholderGuids)
{
    Cardholder cardholder = engine.GetEntity(guid) as Cardholder;
    string name = cardholder.FirstName; // Fast, no additional query
}
```

## Specialized query types

While `EntityConfigurationQuery` is the most common way to load entities, the SDK also provides specialized query types that offer entity-specific filters and functionality.

### Examples of specialized queries

These query types provide entity-specific filters.

#### CardholderConfigurationQuery

`CardholderConfigurationQuery` provides cardholder-specific filters such as:

- FirstName, LastName, FullName filtering with search modes and sorting
- Email, MobilePhoneNumber filtering with search modes
- AccessStatus filtering (Active, Expired, Inactive)
- CardholderGroupIds filtering
- ActivationTimeRange and ExpirationTimeRange
- VisitorsOnly filtering (`true`, `false`, or `null`)

#### CredentialConfigurationQuery

`CredentialConfigurationQuery` provides credential-specific options:

- UniqueIds collection for searching specific credentials
- FormatType filtering for credential formats
- UnassignedOnly filtering
- MobileCredentialOnly filtering

#### UserConfigurationQuery

`UserConfigurationQuery` provides user-specific filters:

- FirstName, LastName filtering with search modes
- Email filtering
- Status filtering (Activated, Deactivated)
- UserGroupIds filtering
- Security-level range filtering (lower and upper bounds, each with a range operator)
- GroupRecursive search option

#### AccessRuleConfigurationQuery

`AccessRuleConfigurationQuery` provides access rule filtering:

- AccessRuleType filtering

### When to use specialized queries

Use specialized queries when:

- You need entity-specific filtering that `EntityConfigurationQuery` does not provide
- You are working extensively with one entity type and need its specialized features
- You want more intuitive, type-specific property names and filters

#### Cardholder query example

```csharp
// Using specialized query for advanced cardholder filtering
var cardholderQuery = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);

// Set cardholder-specific filters
cardholderQuery.FirstName = "John";
cardholderQuery.FirstNameSearchMode = StringSearchMode.StartsWith;
cardholderQuery.AccessStatus.Add(CardholderState.Active);
cardholderQuery.VisitorsOnly = false; // Only regular cardholders, not visitors

cardholderQuery.DownloadAllRelatedData = true;
await Task.Factory.FromAsync(cardholderQuery.BeginQuery, cardholderQuery.EndQuery, null);
```

Use the specialized query type for the entity type when you need filters that `EntityConfigurationQuery` does not provide.

## Important behaviors to understand

These behaviors affect notification timing, memory usage, and when the SDK sends requests to the server.

### Notification registration

To receive notifications about new entities created by other clients, you must have queried for that entity type at least once. The query filters do not affect notification registration; querying for the type registers your interest with the server.

```csharp
// This enables notifications for ALL new cameras, regardless of the filter
var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
query.EntityTypeFilter.Add(EntityType.Camera);
query.Name = "Some Specific Camera"; // Restrictive filter
await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

// Now the application receives EntitiesAdded events for any new cameras
// created by other clients.
```

### Entity relationship cascades

Modifying one entity can cause the SDK to raise `EntitiesInvalidated` events for multiple related entities because of relationships. All entities in a cascade have the same `IsLocalUpdate` value.

### Memory management

- Memory usage is the primary constraint for the cache
- There is no way to selectively remove entities from the cache
- The only way to clear the cache is to disconnect the Engine
- Be thoughtful about which entity types you load

### Queries always execute

Even if entities are already cached, running another query has these effects:

- Sends a query request to the server
- Does not raise duplicate `EntitiesAdded` events for already cached entities
- Updates the cache if any entities have changed since they were last loaded

This means `EntityConfigurationQuery` always reaches the server, regardless of what is in your cache.

### Connection loss

When the Engine loses connection:

- The cache is immediately cleared, and `GetEntity()` and `GetEntities()` calls no longer work
- Existing entity references continue to point to disposed objects with `IsDisposed = true`
- Upon reconnection, you must re-execute queries to repopulate the cache

## Common patterns

These patterns show common ways to subscribe to updates and work with cached references safely.

### Monitor specific entity types

```csharp
// Register interest in cameras
await LoadCameras();

// Now the application receives notifications for all camera changes.
engine.EntitiesAdded += (sender, e) =>
{
    foreach (var info in e.Entities.Where(i => i.EntityType == EntityType.Camera))
    {
        Console.WriteLine($"New camera: {engine.GetEntity(info.EntityGuid).Name}");
    }
};
```

### Working with entity references

```csharp
// Get a reference to an entity
Camera camera = engine.GetEntities(EntityType.Camera).OfType<Camera>().First();

// This reference will automatically reflect updates
// No need to call GetEntity() again after EntitiesInvalidated events
```

## Monitoring cache status

```csharp
void PrintEntityCache(Engine engine)
{
    Console.WriteLine("===== Entity Cache Summary =====");
    
    int totalEntities = 0;
    foreach (var entityType in Enum.GetValues(typeof(EntityType))
        .OfType<EntityType>()
        .Where(t => t != EntityType.None && t != EntityType.ReportTemplate)
        .OrderBy(t => t.ToString()))
    {
        int count = engine.GetEntities(entityType).Count;
        totalEntities += count;
        
        if (count > 0)
        {
            Console.WriteLine($"{entityType}: {count:N0}");
        }
    }
    
    Console.WriteLine($"Total entities: {totalEntities:N0}");
}
```

## See also

- [About entities](platform-sdk-entities): Entity model and `IPartitionSupport`.
- [About the Report Manager](platform-sdk-report-manager): Running queries against the Directory and processing results.
- [Understanding entity loading, cache behavior, and query options](platform-sdk-entity-loading-cache-and-query-behavior): Choosing between queries, GUID-only discovery, related data loading, and entity retrieval.
- [Understanding DownloadAllRelatedData and StrictResults](platform-sdk-download-all-related-data-and-strict-results): How configuration queries control which entities load and which appear in the result.
- [Working with events](platform-sdk-events): Subscribing to system events from the Platform SDK.
