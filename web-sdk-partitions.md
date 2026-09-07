# Working with partitions

## Overview

A partition in Security Center is an entity that controls which parts of the system are visible to which users. It acts as a container that groups entities, and only users who are authorized for that partition can see the entities it contains. If a user has no rights to a partition, the partition and everything inside it is hidden from that user.

A partition contains two main elements:

1. **Members** - The entities that belong to the partition (areas, doors, cameras, cardholders, users, and other entities)
2. **Authorized users and groups** - Users who can see and work with those entities based on their privileges

**Why use partitions?**

Partitions break a system into smaller, independent sections. This reduces what each user can access and improves both security and usability, especially in multi-site environments where one team should not see another team's operations.

Common use cases:
- Multi-tenant systems where each organization sees only their own entities
- Geographic separation (building, campus, region)
- Departmental access control (HR, Security, Operations)
- Hierarchical security models with parent-child partition relationships

Key concepts:
- Entities belong to one or more partitions.
- Users must have access to a partition to see its entities.
- When `/creationpartition` is set, new entities that support partitions are placed in those partitions; otherwise, entities are placed in the root partition by default.
- Partitions can be nested in a hierarchy for inheritance.

## Understanding default partitions

You can override the default partition placement for your current Web SDK session by calling `/creationpartition`.

If the logged-on user cannot create entities in the default partition, set `/creationpartition` to one or more accessible partitions before you create new entities.

> [!IMPORTANT]
> In Security Center SaaS (Classic) and other partition-isolated deployments, users often do not have access to the root partition. In those environments, call `/creationpartition` before creating entities.
>
> Otherwise, do not rely on the create response alone. Depending on the deployment and entity type, the request can fail because the default partition is not writable, or the entity can be created in the default partition and the current user may not be able to see or manage it afterward.

Session behavior:
- The setting is stored in the current Web SDK session.
- Requests authenticated with the same username, password, and Application ID reuse that session.
- If the session ends, call `/creationpartition` again before creating more entities.

Recommended approach:

If your integration creates entities in partition-isolated environments, use one of these patterns:

1. **Set once and keep the session alive**
  - Call `/creationpartition` when your application starts or when it establishes the session it will reuse for create operations.
  - Send the keep-alive request `GET /` to the base URL before the inactivity timeout if you need that session to remain active.
  - This avoids repeating the partition call before every create request.

2. **Set it immediately before each create workflow**
  - Call `/creationpartition` directly before the create request.
  - This is the safest choice when you cannot guarantee that the previous session is still active.
  - It adds one extra request to each create workflow.

## Setting default creation partitions

Use the `/creationpartition` endpoint to set where new entities will be created.

Set single partition:
```http
POST /creationpartition/{partition-guid}
```

Set multiple partitions:
```http
POST /creationpartition/{partition-guid-1},{partition-guid-2},{partition-guid-3}
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

The creation-partition setting has these characteristics:

- You can set multiple default partitions.
- Entities created after this call are placed in these partitions.
- The setting persists only for the current Web SDK session.
- To change the set later in the same session, send another `POST` request to `/creationpartition/...` with the new partition GUIDs. To restore default root-partition placement, send the root partition GUID `00000000-0000-0000-0000-00000000000b`.
- If you do not set creation partitions, new entities follow the default partition assignment.
- The setting applies only to entity types that support partitions. Other entity types ignore it.
- When you create a partition while this setting is active, the new partition is added to the specified partitions.
- If a listed partition is inaccessible to the logged-on user, the call returns `Rsp.Status = "Fail"` with `SdkErrorCode = "UnsufficientPrivilege"` and HTTP 200. See the example below.

Failure response (partition not accessible):
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "UnsufficientPrivilege",
      "Message": "The current user doesn't have access to the specified partition: {partition-guid}"
    }
  }
}
```
HTTP status is 200; rely on `Rsp.Status` and `SdkErrorCode` to detect the failure.


## Querying partitions

Use these requests to list partitions and inspect their properties, members, and user access.

### List all partitions

```http
GET /report/EntityConfiguration?q=EntityTypes@Partition,Page=1,PageSize=100
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Guid": "00000000-0000-0000-0000-00000000000b"
      },
      {
        "Guid": "00000000-0000-0000-0000-0000000000bb"
      },
      {
        "Guid": "{partition-guid-1}"
      }
    ]
  }
}
```

The response has these characteristics:

- Each result item contains a `Guid`.
- Use pagination for large systems.
- The GUID `00000000-0000-0000-0000-00000000000b` is the root partition.
- The GUID `00000000-0000-0000-0000-0000000000bb` is the system partition.

### Get partition properties

```http
GET /entity?q=entity={partition-guid},Name,Description,Members
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Name": "Building A",
      "Description": "All entities for Building A",
      "Members": [
        "{entity-guid-1}",
        "{entity-guid-2}"
      ]
    }
  }
}
```

Available fields:
- `Name` - Partition name
- `Description` - Partition description
- `Members` - Array of entity GUIDs that belong to this partition
- `UserAccesses` - Array of user/user group GUIDs that have access to this partition

### Get partition members

```http
GET /entity?q=entity={partition-guid},Members
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Members": [
        "{entity-guid-1}",
        "{entity-guid-2}",
        "{entity-guid-3}"
      ]
    }
  }
}
```

The response has these characteristics:

- It returns the GUIDs of all entities in the partition.
- It includes all entity types, including doors, cameras, and cardholders.
- It can also return child partitions.

## Entity partition membership

Use these requests to see which partitions contain an entity and to change that membership.

### Get which partitions an entity belongs to

```http
GET /entity?q=entity={entity-guid},GetPartitions()
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetPartitions": [
        "00000000-0000-0000-0000-00000000000b",
        "{partition-guid}"
      ]
    }
  }
}
```

The response has these characteristics:

- An entity can belong to multiple partitions.
- It returns an array of partition GUIDs.
- Entities always belong to at least one partition.

### Add entity to partition

```http
POST /entity?q=entity={partition-guid},AddMember({entity-guid})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

The request has these requirements:

- The first parameter is the partition GUID.
- The second parameter is the entity GUID to add.
- The target entity must support partitions.
- The caller must have access to the partition and target entity. The Manage partition memberships privilege allows membership changes without the Modify partition properties privilege.

### Remove entity from partition

```http
POST /entity?q=entity={partition-guid},RemoveMember({entity-guid})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

The request has these requirements:

- It removes the entity from the specified partition.
- The target entity must support partitions.
- The caller must have access to the partition and target entity. The Manage partition memberships privilege allows membership changes without the Modify partition properties privilege.

## Creating partitions

Create partitions through `/entity?q=entity=NewEntity(Partition)...`, then add members and user access as needed.

### Create a new partition

```http
POST /entity?q=entity=NewEntity(Partition),Name=Building B,Description=Entities for Building B,Guid
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Guid": "{new-partition-guid}"
    }
  }
}
```

The request has these characteristics:

- Use `NewEntity(Partition)` to create a partition.
- Set `Name` and, optionally, `Description`.
- Include `Guid` in the projection to get the new partition's GUID.
- Newly created partitions start with no members.

## User access control

Partition access determines which users and groups can see the entities inside a partition.

### Get users with access to partition

```http
GET /entity?q=entity={partition-guid},UserAccesses
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "UserAccesses": [
        "{user-guid-1}",
        "{user-guid-2}"
      ]
    }
  }
}
```

The response has these characteristics:

- It returns the GUIDs of users and user groups that have effective access to the partition, including access inherited from parent partitions.
- Partition access does not replace the privileges required for the requested operation.

### Add user access to partition

```http
POST /entity?q=entity={partition-guid},AddUserAccess({user-guid})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

> [!NOTE]
> - First parameter is partition GUID
> - Second parameter is user or user group GUID
> - Adds the user or user group to the partition access list
> - These methods accept only `User` or `UserGroup` GUIDs. Other entity types fail.
> - The caller must have write access to the partition and sufficient rights to modify the target user or user group.

### Remove user access from partition

```http
POST /entity?q=entity={partition-guid},RemoveUserAccess({user-guid})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

> [!NOTE]
> - `RemoveUserAccess(...)` removes the direct access entry on this partition. If the user or user group still inherits access from a parent partition, it continues to appear in `UserAccesses` and retains effective access. To deny effective access on a child partition when a parent grants it, use a privilege override (see [Per-partition privilege overrides](#per-partition-privilege-overrides)).
> - These methods accept only `User` or `UserGroup` GUIDs. Other entity types fail.
> - The caller must have write access to the partition and sufficient rights to modify the target user or user group.

## Per-partition privilege overrides

Use privilege overrides when partition visibility is not enough and you need different privilege states inside one partition.

Partition access controls whether a user can see entities in a partition. Privilege overrides go further by controlling what specific privileges a user has within that partition. For example, a user might have the "Modify cardholders" privilege globally but have it denied on a specific partition.

See [Privilege GUIDs](web-sdk-constants#privilege-guids) for the `{privilege-guid}` values used by these calls.

### Get privilege overrides for a user

```http
GET /entity?q=entity={partition-guid},GetPartitionExceptions({user-guid})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetPartitionExceptions": [
        {
          "PrivilegeGuid": "{privilege-guid-1}",
          "State": "Granted"
        },
        {
          "PrivilegeGuid": "{privilege-guid-2}",
          "State": "Denied"
        }
      ]
    }
  }
}
```

The response has these characteristics:

- It returns all privilege overrides for the specified user on the partition.
- Each entry contains a `PrivilegeGuid` and a `State`, either `Granted` or `Denied`.
- Overrides apply to one partition and do not inherit to child partitions.

### Check possible states for a privilege

Before creating a privilege override, you can check what states are available:

```http
GET /entity?q=entity={partition-guid},GetPrivilegeExceptionPossibleStates({user-guid},{privilege-guid})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetPrivilegeExceptionPossibleStates": "Denied, Granted"
    }
  }
}
```

The response has these characteristics:

- Use this call to confirm that the state you want to set is allowed for the privilege on the partition.
- Responses include `Denied`, `Granted`, or both as a comma-separated string.
- Privileges of type `Task` cannot be used for partition exceptions.

### Create or update a privilege override

```http
POST /entity?q=entity={partition-guid},CreateOrUpdatePartitionException({user-guid},{privilege-guid},{state})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

The request has these requirements:

- `{state}` must be `Granted` or `Denied`.
- The target user or user group must already have access to the partition.
- The call sets the selected privilege and its child privileges on the partition.
- You cannot create overrides for administrators.
- The call updates the existing override when one already exists for the privilege.

### Remove a privilege override

```http
POST /entity?q=entity={partition-guid},RemovePartitionException({user-guid},{privilege-guid})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

The request has these requirements:

- The target user or user group must already have access to the partition.
- Privileges are organized in a hierarchy. If a parent privilege has an override on the partition, remove the parent override first.

### Set configuration privilege overrides in bulk

```http
POST /entity?q=entity={partition-guid},SetConfigurationPrivilegesPartitionExceptions({user-guid},{read-only})
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

The request has these characteristics:

- `{read-only}` is `true` or `false`.
- The target user or user group must already have access to the partition.
- When `{read-only}` is `true`, the request grants all view privileges and denies all modify privileges for the partition.
- When `{read-only}` is `false`, the request grants all configuration privileges for the partition.
- This bulk operation sets overrides for multiple privileges at once.

## Complete workflow examples

These end-to-end examples show the normal request order for creation, reassignment, and access changes.

### Multi-tenant entity creation

Scenario: Creating a cardholder in a specific tenant's partition

Call these requests in order:

1. Set the default creation partition for the session:

   ```http
   POST /creationpartition/{tenant-a-partition-guid}
   ```

2. Create the cardholder:

   ```http
   POST /entity?q=entity=NewEntity(Cardholder),FirstName=John,LastName=Doe,Guid
   ```

3. Read the `Guid` returned from step 2, then verify the cardholder's partition membership:

   ```http
   GET /entity?q=entity={cardholder-guid},GetPartitions()
   ```

### Moving entity between partitions

Scenario: Transfer a camera from Building A to Building B partition

Call these requests in order:

1. Add the camera to the destination partition:

   ```http
   POST /entity?q=entity={building-b-partition-guid},AddMember({camera-guid})
   ```

2. Remove the camera from the original partition:

   ```http
   POST /entity?q=entity={building-a-partition-guid},RemoveMember({camera-guid})
   ```

3. Verify the camera's current partition membership:

   ```http
   GET /entity?q=entity={camera-guid},GetPartitions()
   ```

### Granting user access to multiple partitions

Scenario: Give a security manager access to all building partitions

Call one request per partition:

```http
POST /entity?q=entity={building-a-partition-guid},AddUserAccess({user-guid})
POST /entity?q=entity={building-b-partition-guid},AddUserAccess({user-guid})
POST /entity?q=entity={building-c-partition-guid},AddUserAccess({user-guid})
```

## Assigning entities in bulk

When you need to add many entities to the same partition, you can chain method calls in one request.

Add multiple entities to a partition in a single request by chaining method calls on the same entity:

```http
POST /entity?q=entity={partition-guid},AddMember({entity-guid-1}),AddMember({entity-guid-2}),AddMember({entity-guid-3})
```

This is equivalent to repeating `entity=` for each call:

```http
POST /entity?q=entity={partition-guid},AddMember({entity-guid-1}),entity={partition-guid},AddMember({entity-guid-2}),entity={partition-guid},AddMember({entity-guid-3})
```

Both forms produce the same result. The shorter form is easier to read when all calls target the same entity.

## System partitions

Security Center automatically creates two special partitions (see [Well-Known Entity GUIDs](web-sdk-constants#well-known-entity-guids) for complete list):

### Root partition

GUID: `00000000-0000-0000-0000-00000000000b`

The root partition is the default top-level partition.

Characteristics:
- Holds new partition-supporting entities by default when no creation-partition override is set.
- Cannot be deleted.
- Acts as the top-level partition in the hierarchy.
- Some deployments do not grant all users access to the root partition.

### System partition

GUID: `00000000-0000-0000-0000-0000000000bb`

The system partition contains essential system entities and cannot be modified.

Characteristics:
- Contains core system entities required for Security Center operation.
- Cannot be modified or deleted.
- Managed automatically by the system.

## Limitations

- Partition settings are session-specific and reset on session expiration.
- Entities must belong to at least one partition.

## See also

- [Getting started with Security Center Web SDK](web-sdk-getting-started): Authentication, your first API call, and Web SDK role setup.
- [The /entity endpoint](web-sdk-entity-operations): The `/entity` endpoint and shared `q=` query syntax.
- [Referencing entities](web-sdk-referencing-entities): Entity discovery, search, and parameter formats.
- [Optimizing Web SDK performance](web-sdk-performance-guide): Optimizing Web SDK performance.
