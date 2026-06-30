# About partitions

Partitions organize entities in Security Center and control which users can access them. By assigning entities to partitions and granting users access to specific partitions, you control visibility and access throughout the system.

## How partitions work

A partition is a container for entities. When you add an entity to a partition, only users with access to that partition can see the entity.

Partitions work together with privileges:

- **Partition access** determines which entities a user can see.
- **Privileges** determine what operations a user can perform on those entities.

For a user to modify a camera, they need both access to the camera's partition and the `ModifyCameras` privilege.

## Adding entities to partitions

Use either the partition API or the entity API depending on which object you already have in scope.

### Using Partition.AddMember

Add an entity to a partition using the `AddMember()` method:

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
var camera = (Camera)engine.GetEntity(cameraGuid);

partition.AddMember(camera);
```

### Using Entity.InsertIntoPartition

Add an entity to a partition from the entity side:

```csharp
var camera = (Camera)engine.GetEntity(cameraGuid);
camera.InsertIntoPartition(partitionGuid);
```

Both approaches produce the same result. An entity can belong to multiple partitions.

Not all entity types support partition membership. Entity types like Camera, Alarm, Cardholder, Credential, and CustomEntity implement `IPartitionSupport` and can be added to or removed from partitions. Entity types like Server, Network, and Device do not support partition manipulation.

### Default creation partitions

Unless you set `DefaultEntityCreationPartitions`, Security Center places new partition-supporting entities in the root partition (`Partition.DefaultPartitionGuid`). To place new entities in specific partitions instead, set this property on the engine:

```csharp
// Set default partitions for the current Engine connection
engine.DefaultEntityCreationPartitions = new CreationPartitions(
    salesPartitionGuid,
    null,
    null);

// New entities are automatically added to the default partitions
var camera = (Camera)engine.CreateEntity("Lobby Camera", EntityType.Camera);
// camera is now a member of salesPartitionGuid
```

This setting only applies to the current `Engine` connection. Each connection maintains its own default partitions.

You can specify up to three default partitions:

```csharp
engine.DefaultEntityCreationPartitions = new CreationPartitions(
    partition1Guid,
    partition2Guid,
    partition3Guid);
```

Pass `null` for unused slots.

> [!IMPORTANT]
> In partition-isolated deployments, such as Security Center SaaS (Classic), users often do not have access to the root partition. In those environments, set `DefaultEntityCreationPartitions` to one or more partitions the user can access before you create entities.

If the user cannot access the partition where a new entity is placed, creation fails with a `SecurityException`. The message reports that the logged-on user does not have sufficient privileges for the `View` operation on the new entity. To create entities in a partition, the user also needs the add and view privileges for that entity type in that partition.

## Removing entities from partitions

Removing membership uses the same two-sided API pattern as adding membership.

### Using Partition.RemoveMember

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
var camera = (Camera)engine.GetEntity(cameraGuid);

partition.RemoveMember(camera);
```

### Using Entity.RemoveFromPartition

```csharp
var camera = (Camera)engine.GetEntity(cameraGuid);
camera.RemoveFromPartition(partitionGuid);
```

### Moving between partitions

To move an entity to a different partition, remove it from existing partitions and add it to the new one:

```csharp
var camera = (Camera)engine.GetEntity(cameraGuid);

// Remove from current partitions
foreach (Guid currentPartition in camera.GetPartitions())
{
    camera.RemoveFromPartition(currentPartition);
}

// Add to new partition
camera.InsertIntoPartition(newPartitionGuid);
```

## Querying partition membership

These APIs let you inspect partition membership from either the partition or the entity side.

### Getting partition members

Retrieve all entities in a partition:

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
ReadOnlyCollection<Guid> members = partition.Members;

foreach (Guid memberGuid in members)
{
    var entity = engine.GetEntity(memberGuid);
    Console.WriteLine(entity.Name);
}
```

### Getting an entity's partitions

Retrieve all partitions an entity belongs to:

```csharp
var camera = (Camera)engine.GetEntity(cameraGuid);
IEnumerable<Guid> partitions = camera.GetPartitions();

foreach (Guid partitionGuid in partitions)
{
    var partition = engine.GetEntity(partitionGuid);
    Console.WriteLine(partition.Name);
}
```

## User access to partitions

Partition access controls who can see entities in a partition. Privileges still control what actions that person can perform.

### Granting partition access

Add a user or user group to a partition:

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
partition.AddUserAccess(userGuid);
```

Users with partition access can see entities in that partition, subject to their privileges.

### Revoking partition access

Remove a user or user group from a partition:

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
partition.RemoveUserAccess(userGuid);
```

### Querying partition access

Get all users and user groups with access to a partition:

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
ReadOnlyCollection<Guid> users = partition.UserAccesses;

foreach (Guid userGuid in users)
{
    var user = engine.GetEntity(userGuid);
    Console.WriteLine(user.Name);
}
```

This includes users with inherited access through the partition hierarchy.

## Partition hierarchy

Partitions can be organized in a hierarchy by adding partitions as members of other partitions.

### Creating a partition hierarchy

```csharp
var parentPartition = (Partition)engine.GetEntity(parentGuid);
var childPartition = (Partition)engine.GetEntity(childGuid);

parentPartition.AddMember(childPartition);
```

### Access inheritance

When a user has access to a parent partition:

- They can see the parent partition and its direct entity members.
- Child partition access follows the same rules as other entities.

When an intermediate partition is deleted, its child partitions are automatically moved to the parent partition.

## Partition exceptions

Partition exceptions allow you to override a user's global privilege setting within a specific partition. For example, you can grant a user `ModifyCameras` globally but deny it in a specific partition.

### Creating a partition exception

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);

partition.CreateOrUpdatePartitionException(
    userGuid,
    SdkPrivilege.ModifyCameras,
    PrivilegeAccess.Denied);
```

Only `PrivilegeAccess.Granted` or `PrivilegeAccess.Denied` are valid. You cannot set an exception to `Undefined`.

### Removing a partition exception

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
partition.RemovePartitionException(userGuid, SdkPrivilege.ModifyCameras);
```

### Checking possible exception states

Before creating an exception, check what states are possible:

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
PrivilegeAccess possibleStates = partition.GetPrivilegeExceptionPossibleStates(
    userGuid,
    SdkPrivilege.ModifyCameras);
```

### Restrictions

- Only Entity privileges can have partition exceptions. Task privileges cannot.
- When you set an exception on a parent privilege, child privileges are also affected.
- You cannot create exceptions for administrator users.
- You cannot manage your own partition exceptions.

### Read-only configuration access

Grant a user read-only access to configuration in a partition:

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
partition.SetConfigurationPrivilegesPartitionExceptions(userGuid, isReadOnly: true);
```

This sets all view privileges to `Granted` and all modify privileges to `Denied` for configuration-related items in that partition.

## Getting partition exceptions

Retrieve the current partition exceptions for a user:

```csharp
var partition = (Partition)engine.GetEntity(partitionGuid);
ReadOnlyCollection<PrivilegeInformation> exceptions = partition.GetPartitionExceptions(userGuid);

foreach (var exception in exceptions)
{
    Console.WriteLine($"{exception.PrivilegeGuid}: {exception.State}");
}
```

You can also retrieve exceptions from the user side:

```csharp
var user = (User)engine.GetEntity(userGuid);
ReadOnlyCollection<PrivilegeInformation> exceptions = user.GetPartitionExceptions(partitionGuid);
```

## System partitions

Security Center has built-in system partitions that cannot be deleted:

| Partition | Description |
|-----------|-------------|
| Root partition | The default partition (`Partition.DefaultPartitionGuid`) |
| System partition | Public partition accessible by all users |

Calling `DeleteEntity` for a system partition, such as the root partition (`Partition.DefaultPartitionGuid`), throws an `SdkException` with `SdkError.InvalidOperation`.

## Administrator bypass

Administrator users and members of the Administrators user group bypass all partition restrictions. They can see and modify all entities regardless of partition membership.

```csharp
var user = (User)engine.GetEntity(userGuid);
if (user.IsAdministrator)
{
    // User has access to all partitions
}
```

Because administrators bypass partition restrictions, you cannot limit their access with partition exceptions. Calling `CreateOrUpdatePartitionException`, `RemovePartitionException`, or `SetConfigurationPrivilegesPartitionExceptions` with an administrator as the target throws `SdkException` with `SdkError.InvalidOperation`.

## Creating partitions

Create a new partition using the `Engine.CreateEntity()` method:

```csharp
var partition = (Partition)engine.CreateEntity("Sales Department", EntityType.Partition);
```

After creating the partition, add users and entities as needed:

```csharp
partition.AddUserAccess(salesManagerGuid);
partition.AddMember(lobbyCamera);
```

## See also

- [About privileges](platform-sdk-privileges): Privilege types, states, and per-user privilege computation.
- [About entities](platform-sdk-entities): Entity model and `IPartitionSupport`.
- [About the Platform SDK](platform-sdk-overview): SDK assemblies and the `Engine` class.
