# About entities

Security Center represents physical and logical objects, including cameras, doors, users, and access rules, as entities.

## Entity base class

All entities in the SDK inherit from the abstract `Entity` base class. Specific types such as `Camera`, `Cardholder`, `Door`, and `AccessRule` inherit the shared entity members and define type-specific members. The shared members are listed in [Common entity properties](#common-entity-properties).

The examples on this page are partial and assume that `engine` is a connected `Engine` instance and that variables ending in `Guid` identify existing entities.

## Use entity inheritance

Since all entities inherit from the base `Entity` class, you can work with them polymorphically:

```csharp
Entity someEntity = engine.GetEntity(entityGuid);
Console.WriteLine($"Entity: {someEntity.Name} (Type: {someEntity.EntityType})");

if (someEntity is Camera camera)
{
    Console.WriteLine($"Camera: {camera.Name} (Logical ID: {camera.LogicalId})");
}
else if (someEntity is Cardholder cardholder)
{
    Console.WriteLine($"Cardholder: {cardholder.FirstName} {cardholder.LastName}");
}

Camera knownCamera = (Camera)engine.GetEntity(cameraGuid);
Cardholder knownCardholder = (Cardholder)engine.GetEntity(cardholderGuid);
```

Or use the generic overload, which avoids the explicit cast:

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);
Cardholder cardholder = engine.GetEntity<Cardholder>(cardholderGuid);
```

## Common entity properties

All entities share common properties inherited from the base `Entity` class:

- `Name`: User-friendly display name. It is not unique; multiple entities can have the same name.
- `Description`: Optional detailed description.
- `Guid`: Globally unique identifier. See [GUID](#guid-globally-unique-identifier).
- `LogicalId`: System-specific numeric identifier. See [Logical ID](#logical-id).
- `CreatedOn`: When the entity was created.
- `EntityType`: Enumeration indicating the specific entity type.

Security Center persists entity definitions across application sessions, and some entity types support parent-child relationships. Entity changes can raise Engine-level and entity-level notifications. For details, see [Detecting entity changes](platform-sdk-detecting-entity-changes).

## Entity types

This list identifies entity types used for video, access control, system configuration, and custom integrations:

### Common entity types

- `EntityType.Camera`: Video surveillance devices
- `EntityType.Door`: Physical access points
- `EntityType.Area`: Geographic or logical zones
- `EntityType.Zone`: Security areas with specific rules
- `EntityType.Cardholder`: People with system access
- `EntityType.Credential`: Access cards, badges, or mobile credentials
- `EntityType.AccessRule`: Permissions defining who can access what
- `EntityType.Schedule`: Time-based access definitions
- `EntityType.Partition`: Logical groupings for organization
- `EntityType.User`: System users, such as administrators and operators
- `EntityType.UserGroup`: Collections of users with similar roles
- `EntityType.CustomEntity`: Your custom entity types

## Entity identifiers

Every entity in Security Center has two distinct identifiers that serve different purposes in system integration and management.

### GUID (globally unique identifier)

The GUID is a 128-bit unique identifier that **guarantees uniqueness across all Security Center systems**.

**Key characteristics of GUIDs**:

- **Globally unique**: No two entities ever have the same GUID, even across different Security Center installations
- **Persistent**: The GUID never changes for the lifetime of the entity
- **Cross-system safe**: You can safely reference entities by GUID across different Security Center systems

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);
Console.WriteLine($"Camera GUID: {camera.Guid}");
```

### Logical ID

The Logical ID is a unique identifier that you can assign to entities to help reference them more easily. Logical IDs are local to your system and do not change the entity's default system-generated ID (GUID). You can use Logical IDs to quickly find entities.

**Key characteristics of Logical IDs**:

- **System-specific**: Only unique within a single Security Center system
- **Unique within an entity group**: Cameras and public tasks share a group. Doors and cardholders share another group. The same logical ID can be used in different groups.
- **Assignment depends on entity type**: Cameras, public tasks, monitors, alarms, macros, and sequences receive logical IDs automatically. Other entity types require assignment through Config Tool or the SDK.
- **Nullable**: An entity without an assigned logical ID has a null value.
- **Human-readable**: Numeric values that are easier to work with than GUIDs
- **Reusable**: A released logical ID can be assigned to another entity in the same group.

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);
Door door = engine.GetEntity<Door>(doorGuid);

Console.WriteLine($"Camera Logical ID: {camera.LogicalId?.ToString() ?? "Not assigned"}");
Console.WriteLine($"Door Logical ID: {door.LogicalId?.ToString() ?? "Not assigned"}");

if (camera.LogicalId.HasValue)
{
    Camera cameraByLogicalId = engine.GetEntity<Camera>(EntityType.Camera, camera.LogicalId.Value);
}

if (camera.LogicalId.HasValue)
{
    Console.WriteLine($"Processing Camera #{camera.LogicalId}: {camera.Name}");
}
else
{
    Console.WriteLine($"Processing Camera: {camera.Name} (No Logical ID assigned)");
}

var accessRule = engine.GetEntity<AccessRule>(accessRuleGuid);
door.AddAccessRule(accessRule.Guid, AccessRuleSide.In);

if (door.LogicalId.HasValue)
{
    Console.WriteLine($"Door #{door.LogicalId} - {door.Name}");
}
```

## Search and query entities

Create an `EntityConfigurationQuery` or one of its specialized subtypes to retrieve entity definitions.

> [!NOTE]
> For a complete guide to query types, pagination, cache behavior, and result limits, see [About the ReportManager](platform-sdk-report-manager).

### Understand query results

`EntityConfigurationQuery` and its specialized subtypes return a `DataTable` with a single `Guid` column. Each row contains the GUID of an entity that matches the query filters. Use the returned values with `engine.GetEntity` to retrieve entities.

### Understand filter behavior

> [!IMPORTANT]
> All filters on queries are combined using `AND` logic, not `OR` logic.

When you set multiple filters on a query, entities must match all specified criteria to be included in the results:

```csharp
var cardholderQuery = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);

cardholderQuery.FirstName = "John";
cardholderQuery.LastName = "Smith";
cardholderQuery.AccessStatus.Add(CardholderState.Active);
cardholderQuery.VisitorsOnly = false;
```

The following examples show how query filters combine:

```csharp
var cameraQuery = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
cameraQuery.EntityTypeFilter.Add(EntityType.Camera);
cameraQuery.Name = "Lobby";
cameraQuery.Description = "Main";

cameraQuery.EntityTypeFilter.Add(EntityType.Camera);
cameraQuery.EntityTypeFilter.Add(EntityType.Door);
```

> [!NOTE]
> The `EntityTypeFilter` collection is the exception: adding multiple entity types creates an `OR` condition for entity types, but all other filters remain `AND` conditions.

### Query type capabilities

`EntityConfigurationQuery` supports multiple entity types and basic filters. Specialized query types support one entity type and add type-specific filters:

- `CardholderConfigurationQuery` - Only queries cardholders
- `CredentialConfigurationQuery` - Only queries credentials
- `UserConfigurationQuery` - Only queries users
- `UserGroupConfigurationQuery` - Only queries user groups
- `AccessRuleConfigurationQuery` - Only queries access rules

### `EntityConfigurationQuery`

The `EntityConfigurationQuery` class is used for querying entities:

#### Available filters

| Filter | Type | Description |
|--------|------|-------------|
| `EntityTypeFilter` | `EntityTypeCollection` | Entity types to include, combined using OR logic |
| `Name` | `string` | Filter by entity name |
| `NameSearchMode` | `StringSearchMode` | How to match the name: `Contains`, `StartsWith`, `EndsWith`, `Is`, and negated variants. Defaults to `StartsWith` when not set. |
| `Description` | `string` | Filter by entity description |
| `DescriptionSearchMode` | `StringSearchMode` | How to match the description. Defaults to `StartsWith` when not set. |
| `EntityGuids` | `Collection<Guid>` | Load specific entities by GUID |
| `CustomEntityTypes` | `Collection<Guid>` | Filter custom entities by their type GUID |
| `LogicalId` | `int?` | Filter by logical ID |
| `Owner` | `Guid` | Filter by owner |
| `MaximumResultCount` | `int` | Limit total number of results |
| `Page` | `int` | Page number for pagination. Starts at 1. |
| `PageSize` | `int` | Number of results per page |
| `GuidsOnly` | `bool` | Return only GUIDs without loading entity data |
| `DownloadAllRelatedData` | `bool` | Download all related data for returned entities. Results may include non-matching entities. |
| `DownloadCustomFields` | `bool` | Include custom field data |
| `StrictResults` | `bool` | When `true`, results contain only entities matching the query criteria. Use with `DownloadAllRelatedData`. |

```csharp
async IAsyncEnumerable<Camera> QueryCameras()
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityTypeFilter.Add(EntityType.Camera);
    query.Page = 1;
    query.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        args = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

        var pageCameras = args.Data.AsEnumerable()
            .Take(query.PageSize)
            .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))))
            .OfType<Camera>();

        foreach (var camera in pageCameras)
        {
            yield return camera;
        }

        query.Page++;

    } while (args.Data.Rows.Count > query.PageSize);
}
```

### Query multiple entity types

```csharp
async IAsyncEnumerable<Entity> QueryMultipleTypes()
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityTypeFilter.Add(EntityType.Camera);
    query.EntityTypeFilter.Add(EntityType.Door);
    query.EntityTypeFilter.Add(EntityType.Area);
    query.Page = 1;
    query.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        args = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

        var pageEntities = args.Data.AsEnumerable()
            .Take(query.PageSize)
            .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))));

        foreach (var entity in pageEntities)
        {
            yield return entity;
        }

        query.Page++;

    } while (args.Data.Rows.Count > query.PageSize);
}
```

### Entity-specific query types

Use entity-specific query types that provide additional filters beyond `EntityConfigurationQuery`:

#### `CardholderConfigurationQuery`

Query for cardholder entities with filters for names, access status, visitor filtering, and time-based criteria.

**Filters**:

| Filter | Type | Description |
|--------|------|-------------|
| `FirstName` | `string` | Filter by first name |
| `FirstNameSearchMode` | `StringSearchMode` | How to match first name |
| `FirstNameOrder` | `OrderByType` | Sort order for first name |
| `LastName` | `string` | Filter by last name |
| `LastNameSearchMode` | `StringSearchMode` | How to match last name |
| `LastNameOrder` | `OrderByType` | Sort order for last name |
| `FullName` | `string` | Filter by full name |
| `FullNameSearchMode` | `StringSearchMode` | How to match full name |
| `Email` | `string` | Filter by email address |
| `EmailSearchMode` | `StringSearchMode` | How to match email |
| `MobilePhoneNumber` | `string` | Filter by mobile phone number |
| `MobilePhoneNumberSearchMode` | `StringSearchMode` | How to match phone number |
| `AccessStatus` | `Collection<CardholderState>` | Filter by access status: Active, Expired, or Inactive |
| `CardholderGroupIds` | `Collection<Guid>` | Filter by cardholder group membership |
| `ActivationTimeRange` | `TimeRange` | Filter by activation time range |
| `ExpirationTimeRange` | `TimeRange` | Filter by expiration time range |
| `VisitorsOnly` | `bool?` | Filter visitors only (true/false/null for both) |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Entity sharing filters |

```csharp
async IAsyncEnumerable<Cardholder> FindCardholdersByName(string firstName)
{
    var cardholderQuery = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);

    cardholderQuery.FirstName = firstName;
    cardholderQuery.FirstNameSearchMode = StringSearchMode.StartsWith;
    cardholderQuery.AccessStatus.Add(CardholderState.Active);
    cardholderQuery.VisitorsOnly = false;
    cardholderQuery.Page = 1;
    cardholderQuery.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        args = await Task.Factory.FromAsync(cardholderQuery.BeginQuery, cardholderQuery.EndQuery, null);

        var pageCardholders = args.Data.AsEnumerable()
            .Take(cardholderQuery.PageSize)
            .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))))
            .OfType<Cardholder>();

        foreach (var cardholder in pageCardholders)
        {
            yield return cardholder;
        }

        cardholderQuery.Page++;

    } while (args.Data.Rows.Count > cardholderQuery.PageSize);
}
```

#### `CredentialConfigurationQuery`

Query for credential entities with filters for assignment status, mobile credentials, and format types.

**Filters**:

| Filter | Type | Description |
|--------|------|-------------|
| `FormatType` | `Collection<Guid>` | Filter by credential format type GUIDs |
| `UnassignedOnly` | `bool` | Show only unassigned credentials |
| `MobileCredentialOnly` | `bool?` | Filter mobile credentials only |
| `UniqueIds` | `CredentialUniqueIdCollection` | Filter by specific credential unique IDs |

```csharp
async IAsyncEnumerable<Credential> FindUnassignedCredentials()
{
    var credentialQuery = (CredentialConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CredentialConfiguration);

    credentialQuery.UnassignedOnly = true;
    credentialQuery.MobileCredentialOnly = false;
    credentialQuery.Page = 1;
    credentialQuery.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        args = await Task.Factory.FromAsync(credentialQuery.BeginQuery, credentialQuery.EndQuery, null);

        var pageCredentials = args.Data.AsEnumerable()
            .Take(credentialQuery.PageSize)
            .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))))
            .OfType<Credential>();

        foreach (var credential in pageCredentials)
        {
            yield return credential;
        }

        credentialQuery.Page++;

    } while (args.Data.Rows.Count > credentialQuery.PageSize);
}
```

#### `UserConfigurationQuery`

Query for user entities with filters for names, email, status, and security levels.

**Filters**:

| Filter | Type | Description |
|--------|------|-------------|
| `FirstName` | `string` | Filter by first name |
| `FirstNameSearchMode` | `StringSearchMode` | How to match first name |
| `FirstNameOrder` | `OrderByType` | Sort order for first name |
| `LastName` | `string` | Filter by last name |
| `LastNameSearchMode` | `StringSearchMode` | How to match last name |
| `LastNameOrder` | `OrderByType` | Sort order for last name |
| `Email` | `string` | Filter by email address |
| `EmailSearchMode` | `StringSearchMode` | How to match email |
| `Status` | `Collection<UserStatus>` | Filter by user status (Activated, Deactivated) |
| `UserGroupIds` | `Collection<Guid>` | Filter by user group membership |
| `SecurityLevelLowerBound` | `int` | Lower bound for security level range |
| `SecurityLevelLowerBoundOperator` | `FieldRangeType` | Operator for lower bound |
| `SecurityLevelUpperBound` | `int` | Upper bound for security level range |
| `SecurityLevelUpperBoundOperator` | `FieldRangeType` | Operator for upper bound |
| `GroupRecursive` | `bool` | Include nested group memberships |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Entity sharing filters |

```csharp
async IAsyncEnumerable<User> FindActiveUsers()
{
    var userQuery = (UserConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.UserReport);

    userQuery.Status.Add(UserStatus.Activated);
    userQuery.GroupRecursive = true;
    userQuery.Page = 1;
    userQuery.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        args = await Task.Factory.FromAsync(userQuery.BeginQuery, userQuery.EndQuery, null);

        var pageUsers = args.Data.AsEnumerable()
            .Take(userQuery.PageSize)
            .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))))
            .OfType<User>();

        foreach (var user in pageUsers)
            yield return user;

        userQuery.Page++;

    } while (args.Data.Rows.Count > userQuery.PageSize);
}
```

#### `UserGroupConfigurationQuery`

Query for user group entities with filters for email, status, and security levels.

**Filters**:

| Filter | Type | Description |
|--------|------|-------------|
| `Email` | `string` | Filter by email address |
| `EmailSearchMode` | `StringSearchMode` | How to match email |
| `Status` | `Collection<UserStatus>` | Filter by user status |
| `UserGroupIds` | `Collection<Guid>` | Filter by user group membership |
| `SecurityLevelLowerBound` | `int` | Lower bound for security level range |
| `SecurityLevelLowerBoundOperator` | `FieldRangeType` | Operator for lower bound |
| `SecurityLevelUpperBound` | `int` | Upper bound for security level range |
| `SecurityLevelUpperBoundOperator` | `FieldRangeType` | Operator for upper bound |
| `GroupRecursive` | `bool` | Include nested group memberships |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Entity sharing filters |

```csharp
async IAsyncEnumerable<UserGroup> FindUserGroups()
{
    var userGroupQuery = (UserGroupConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.UserGroupReport);

    userGroupQuery.GroupRecursive = true;
    userGroupQuery.Page = 1;
    userGroupQuery.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        args = await Task.Factory.FromAsync(userGroupQuery.BeginQuery, userGroupQuery.EndQuery, null);

        var pageUserGroups = args.Data.AsEnumerable()
            .Take(userGroupQuery.PageSize)
            .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))))
            .OfType<UserGroup>();

        foreach (var userGroup in pageUserGroups)
            yield return userGroup;

        userGroupQuery.Page++;

    } while (args.Data.Rows.Count > userGroupQuery.PageSize);
}
```

#### `AccessRuleConfigurationQuery`

Query for access rule entities with filters for rule types.

**Filters**:

| Filter | Type | Description |
|--------|------|-------------|
| `AccessRuleType` | `AccessRuleType` | Filter by access rule type |

```csharp
async IAsyncEnumerable<AccessRule> FindAccessRulesByType(AccessRuleType ruleType)
{
    var accessRuleQuery = (AccessRuleConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.AccessRuleConfiguration);

    accessRuleQuery.AccessRuleType = ruleType;
    accessRuleQuery.Page = 1;
    accessRuleQuery.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        args = await Task.Factory.FromAsync(accessRuleQuery.BeginQuery, accessRuleQuery.EndQuery, null);

        var pageAccessRules = args.Data.AsEnumerable()
            .Take(accessRuleQuery.PageSize)
            .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))))
            .OfType<AccessRule>();

        foreach (var accessRule in pageAccessRules)
            yield return accessRule;

        accessRuleQuery.Page++;

    } while (args.Data.Rows.Count > accessRuleQuery.PageSize);
}
```

### Pagination for large datasets

For large datasets, use pagination with `IAsyncEnumerable<T>` so that the application does not store the entire result set at once:

#### Understand pagination behavior

When using pagination, Security Center returns `pageSize + 1` results if more pages are available:

- The extra item (+1) is the first entity of the next page
- This helps detect if more pages exist without making additional queries
- Use `.Take(query.PageSize)` to exclude this extra item from your results

```csharp
async IAsyncEnumerable<Cardholder> QueryAllCardholders()
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityTypeFilter.Add(EntityType.Cardholder);
    query.Page = 1;
    query.PageSize = 1000;

    QueryCompletedEventArgs args;
    do
    {
        args = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

        var pageCardholders = args.Data.AsEnumerable()
            .Take(query.PageSize)
            .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))))
            .OfType<Cardholder>();

        foreach (var cardholder in pageCardholders)
            yield return cardholder;

        query.Page++;

    } while (args.Data.Rows.Count > query.PageSize);
}

async Task ProcessAllCardholders()
{
    await foreach (var cardholder in QueryAllCardholders())
    {
        Console.WriteLine($"Processing: {cardholder.FirstName} {cardholder.LastName}");
    }
}
```

#### Query without pagination

```csharp
async Task<Camera> FindCameraByName(string exactName)
{
    var query = (EntityConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.EntityConfiguration);
    query.EntityTypeFilter.Add(EntityType.Camera);
    query.Name = exactName;
    query.NameSearchMode = StringSearchMode.Is;
    query.MaximumResultCount = 1;

    QueryCompletedEventArgs args = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);

    return args.Data.AsEnumerable()
        .Select(row => engine.GetEntity(row.Field<Guid>(nameof(Guid))))
        .OfType<Camera>()
        .FirstOrDefault();
}
```

## Retrieve entities

After a query or event provides an entity GUID, call an `Engine.GetEntity` overload to retrieve the entity.

### `GetEntity` overloads

```csharp
Entity entity = engine.GetEntity(entityGuid);

Entity entity = engine.GetEntity(entityGuid, query: true);

Camera camera = engine.GetEntity<Camera>(cameraGuid);
Cardholder cardholder = engine.GetEntity<Cardholder>(cardholderGuid);

Camera camera = engine.GetEntity<Camera>(cameraGuid, query: true);

Camera entity = (Camera)engine.GetEntity(EntityType.Camera, logicalId);
Camera camera = engine.GetEntity<Camera>(EntityType.Camera, logicalId);
```

The `query` parameter determines whether to query the server if the entity is not present in the local cache:

- `true`: Query the server if the entity is not in the cache. This is the default when you omit the parameter.
- `false`: Return the entity only if it is already in the local cache.

### Usage examples

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);
if (camera != null)
{
    Console.WriteLine($"Camera: {camera.Name}");

    if (camera.LogicalId.HasValue)
    {
        Camera sameCamera = engine.GetEntity<Camera>(EntityType.Camera, camera.LogicalId.Value);
    }
}
```

## Create entities

The `Engine` class provides methods for creating general entities, access rules, custom entities, access points, and devices.

### `CreateEntity`

`CreateEntity` creates an entity of the specified `EntityType`:

```csharp
var cardholder = (Cardholder)engine.CreateEntity("John Doe", EntityType.Cardholder);
var camera = (Camera)engine.CreateEntity("Lobby Camera", EntityType.Camera);
var area = (Area)engine.CreateEntity("Building A", EntityType.Area);

var intrusionUnit = (IntrusionUnit)engine.CreateEntity(
    "Perimeter unit",
    EntityType.IntrusionUnit);

var intrusionArea = (IntrusionArea)engine.CreateEntity(
    "Perimeter",
    EntityType.IntrusionArea,
    intrusionUnit.Guid);

var predefinedGuid = Guid.NewGuid();
var secondIntrusionArea = (IntrusionArea)engine.CreateEntity(
    "Storage",
    EntityType.IntrusionArea,
    intrusionUnit.Guid,
    predefinedGuid);
```

The `CreateEntity` method has three overloads:

- `CreateEntity(name, entityType)`: Creates an entity with an auto-generated GUID.
- `CreateEntity(name, entityType, parent)`: Creates an entity with a parent relationship.
- `CreateEntity(name, entityType, parent, entityGuid)`: Creates an entity with a pre-specified GUID.

> [!NOTE]
> For `IntrusionArea`, pass the parent intrusion unit to `CreateEntity`. For `Device` and `AccessPoint`, use `CreateDevice` and `CreateAccessPoint` because those methods let you pass the device type or access point type. To place an `Area` under another `Area`, create the child area first, and then call `AddCaptiveArea` on the parent area.

To create a credential with a known format, call `engine.EntityManager.GetCredentialBuilder()`, set its name with `SetName` and its format with `SetFormat`, and then call `Build()`. See the [Credential Builder sample](https://github.com/Genetec/DAP/tree/main/Samples/Platform%20SDK/CredentialBuilderSample) on GitHub.

### `CreateAccessRule`

`CreateAccessRule` creates a permanent or temporary access rule:

```csharp
var accessRule = engine.CreateAccessRule("Standard Access", AccessRuleType.Permanent);
var temporaryRule = engine.CreateAccessRule("Temporary Access", AccessRuleType.Temporary);
```

### `CreateCustomEntity`

`CreateCustomEntity` creates an instance of a custom entity type:

```csharp
var customEntityTypeId = new Guid("12345678-1234-1234-1234-123456789ABC");
CustomEntity sensor = engine.CreateCustomEntity("Temperature Sensor 001", customEntityTypeId);

var parentEntity = engine.GetEntity(parentEntityGuid);
CustomEntity childSensor = engine.CreateCustomEntity("Child Sensor", customEntityTypeId, parentEntity.Guid);
```

### `CreateAccessPoint`

`CreateAccessPoint` creates an access point under a parent entity:

```csharp
var parentDoor = engine.GetEntity<Door>(doorGuid);
var rex = engine.CreateAccessPoint("Request to Exit", AccessPointType.Rex, parentDoor.Guid);

var doorSensor = engine.CreateAccessPoint("Request Door Sensor", AccessPointType.DoorSensor, parentDoor.Guid);

var lockSensor = engine.CreateAccessPoint("Lock Sensor", AccessPointType.LockSensor, parentDoor.Guid);
```

### `CreateDevice`

`CreateDevice` creates a device under a parent unit:

```csharp
var parentUnit = engine.GetEntity<Unit>(unitGuid);
var readerDevice = engine.CreateDevice("Reader", DeviceType.Reader, parentUnit.Guid);

var inputDevice = engine.CreateDevice("Input", DeviceType.Input, parentUnit.Guid);

var outputDevice = engine.CreateDevice("Output", DeviceType.Output, parentUnit.Guid);
```

## Modify entities

Assigning a writable entity property persists the change without a separate save operation.

### Cardholder

```csharp
var cardholder = engine.GetEntity<Cardholder>(cardholderGuid);
cardholder.FirstName = "John";
cardholder.LastName = "Smith";
cardholder.EmailAddress = "john.smith@company.com";
cardholder.MobilePhoneNumber = "+1-555-0123";
```

### Camera

```csharp
var camera = engine.GetEntity<Camera>(cameraGuid);
camera.Name = "Updated New Camera Name";
camera.Description = "Updated camera description";
```

### User

```csharp
var user = engine.GetEntity<User>(userGuid);
user.FirstName = "Admin";
user.LastName = "User";
```

### Area

```csharp
var area = engine.GetEntity<Area>(areaGuid);
area.Name = "Building A";
area.Description = "Main office building";
```

## Delete entities

Call an `Engine.DeleteEntity` overload to delete an entity:

### `DeleteEntity` overloads

```csharp
engine.DeleteEntity(entityGuid);

Entity entity = engine.GetEntity(entityGuid);
engine.DeleteEntity(entity);
```

## See also

- [About the Engine entity cache](platform-sdk-entity-cache): How the Engine caches entity data locally.
- [About transactions](platform-sdk-transactions): Batching multiple entity operations into one request.
- [About partitions](platform-sdk-partitions): Partition membership, access control, and partition exceptions.
