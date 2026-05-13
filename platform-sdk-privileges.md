# About privileges

Privileges control what actions users can perform in Security Center. Every operation, from viewing cameras to modifying cardholders, requires the user to have the appropriate privilege granted.

The SDK provides methods to check privileges, query privilege definitions, and modify privilege assignments on users and user groups.

## Privilege types

Security Center has three types of privileges:

| Type | Purpose | Displayed in partition treeview | Used in privilege computation |
|------|---------|--------------------------------|------------------------------|
| Entity | Controls operations on specific entity types (view, modify, add, delete) | Yes | Yes |
| Task | Controls system-wide functionality like reports or application access | No | Yes |
| Group | Organizes related privileges in the UI | Yes | No |

**Entity privileges** apply to specific entities and can be granted or denied per partition. Use these for operations like viewing cameras or modifying cardholders.

**Task privileges** apply globally and cannot have partition-specific exceptions. Use these for functionality like running Config Tool or accessing reports.

**Group privileges** are organizational containers. They appear in the Config Tool privilege tree but are not used when computing whether a user has permission.

## Checking privileges

Use `SecurityManager.IsPrivilegeGranted()` to check if a user has a specific privilege.

### Basic privilege check

Check if the logged-on user has a privilege:

```csharp
bool canViewCameras = engine.SecurityManager.IsPrivilegeGranted(SdkPrivilege.ViewCameras);
```

This returns `true` if the privilege is granted, `false` if denied or undefined.

### Entity-specific privilege check

Check if the logged-on user has a privilege on a specific entity:

```csharp
Guid cameraGuid = /* camera entity GUID */;
bool canModifyCamera = engine.SecurityManager.IsPrivilegeGranted(SdkPrivilege.ModifyCameras, cameraGuid);
```

This check considers partition access. The method returns `false` if:

- The privilege is denied or undefined.
- The user does not have access to the partition containing the entity.

If the user belongs to a user group that has partition access, the method returns `true` even if the user does not have direct partition membership.

### Checking another user's privilege

Check if a specific user has a privilege on an entity:

```csharp
Guid userGuid = /* user entity GUID */;
Guid cameraGuid = /* camera entity GUID */;
bool userCanModify = engine.SecurityManager.IsPrivilegeGranted(
    SdkPrivilege.RemoveCameras,
    userGuid,
    cameraGuid);
```

Pass `Guid.Empty` as the entity parameter to check a basic privilege without entity context.

Administrator users always return `true` for privilege checks.

### Async privilege checks

For workstation-aware privilege checking, use the async methods:

```csharp
bool granted = await engine.SecurityManager.IsPrivilegeGrantedAsync(
    SdkPrivilege.ViewCameras,
    userGuid,
    applicationGuid,
    entityGuid);
```

The async overload validates workstation access in addition to user privileges.

## Privilege states

A privilege can be in one of three states:

| State | Value | Meaning |
|-------|-------|---------|
| Granted | `PrivilegeAccess.Granted` | User can perform the action |
| Denied | `PrivilegeAccess.Denied` | User cannot perform the action |
| Undefined | `PrivilegeAccess.Undefined` | No explicit setting; treated as denied |

When checking privileges with `IsPrivilegeGranted()`, both `Denied` and `Undefined` return `false`.

For newly created users with undefined privileges, if they belong to a user group, the system evaluates the user group's privileges. The user may have effective access through group membership even if their own privilege is undefined.

## Querying privileges

Use the SecurityManager APIs to inspect the privilege definitions that are currently available in the system.

### Listing all privileges in the system

Use `GetPrivilegeDefinitions()` to retrieve all privilege definitions:

```csharp
var allPrivileges = engine.SecurityManager.GetPrivilegeDefinitions();

foreach (var privilege in allPrivileges)
{
    Console.WriteLine($"{privilege.Description}");
    Console.WriteLine($"  ID: {privilege.Id}");
    Console.WriteLine($"  Type: {privilege.Type}");
    Console.WriteLine($"  Parent: {privilege.ParentId}");
}
```

Each `PrivilegeDefinitionInformation` object contains:

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `Guid` | Unique identifier |
| `ParentId` | `Guid` | Parent privilege identifier |
| `Description` | `string` | Localized description |
| `Type` | `PrivilegeType` | Entity, Task, or Group |
| `Children` | `ReadOnlyCollection<Guid>` | Child privilege identifiers |

### Listing a user's privileges

Access the `Privileges` property on a `User` or `UserGroup` entity:

```csharp
var user = (User)engine.GetEntity(userGuid);

foreach (var privilege in user.Privileges)
{
    Console.WriteLine($"{privilege.PrivilegeGuid}: {privilege.State}");
}
```

Each `PrivilegeInformation` object contains:

| Property | Type | Description |
|----------|------|-------------|
| `PrivilegeGuid` | `Guid` | Privilege identifier |
| `State` | `PrivilegeAccess` | Granted, Denied, or Undefined |

The `Privileges` property returns the raw privilege assignments on the user. It does not reflect:

- Privileges inherited from user groups
- Partition exceptions
- Effective privilege computation

To determine the effective privilege state, use `IsPrivilegeGranted()` instead.

## Setting privileges on users

Use `SetPrivilegeState()` to grant or deny privileges on a user or user group:

```csharp
var user = (User)engine.GetEntity(userGuid);

// Grant a privilege
user.SetPrivilegeState(SdkPrivilege.ViewCameras, PrivilegeAccess.Granted, PrivilegeChangeBehavior.Default);

// Deny a privilege
user.SetPrivilegeState(SdkPrivilege.ModifyCameras, PrivilegeAccess.Denied, PrivilegeChangeBehavior.Default);
```

### Applying to child privileges

By default, `SetPrivilegeState()` only affects the specified privilege. To apply the state to all child privileges, use `PrivilegeChangeBehavior.ApplyToChildrenPrivileges`:

```csharp
user.SetPrivilegeState(
    SdkPrivilege.ViewCameras,
    PrivilegeAccess.Granted,
    PrivilegeChangeBehavior.ApplyToChildrenPrivileges);
```

### Restrictions

The following restrictions apply when setting privileges:

- **Administrator users and groups cannot be modified.** They always have all privileges. Attempting to change their privileges throws an exception.
- **The logged-on user must have modify access** to the target user's partition.
- **Cannot set state to `PrivilegeAccess.None`.** Use `Granted`, `Denied`, or `Undefined`.

## Built-in privileges

The `SdkPrivilege` class provides constants for all built-in Security Center privileges:

```csharp
// Application access
SdkPrivilege.RunConfigTool
SdkPrivilege.RunSecurityDesk
SdkPrivilege.SdkLogon

// Entity operations
SdkPrivilege.ViewCameras
SdkPrivilege.ModifyCameras
SdkPrivilege.AddCameras
SdkPrivilege.RemoveCameras

// Root privilege (parent of all privileges)
SdkPrivilege.Root
```

### Obsolete privileges

Some privileges were split into multiple privileges in later versions. When checking an obsolete privilege, the SDK checks both replacement privileges:

| Obsolete privilege | Replaced by |
|-------------------|-------------|
| `AddDeleteSchedules` | `AddSchedules` and `DeleteSchedules` |
| `AddDeleteUnits` | `AddAccessControlUnits` and `DeleteAccessControlUnits` |
| `AddDeleteCardholders` | `AddCardholders` and `DeleteCardholders` |

When you call `IsPrivilegeGranted()` with an obsolete privilege, it returns `true` only if both replacement privileges are granted.

When you call `SetPrivilegeState()` with an obsolete privilege, it sets the state on both replacement privileges.

## Privilege hierarchy

Privileges are organized in a tree structure. Each privilege has a parent, except for the root privilege (`SdkPrivilege.Root`).

### Getting child privileges

Use `SdkPrivilege.GetPrivilegeAndChildren()` to get a privilege and all its descendants:

```csharp
IEnumerable<SdkPrivilege> privileges = SdkPrivilege.GetPrivilegeAndChildren(
    SdkPrivilege.ViewCameras);

foreach (var privilege in privileges)
{
    Console.WriteLine(privilege.Id);
}
```

To exclude specific privilege types (for example, Task privileges when working with partition exceptions):

```csharp
IEnumerable<SdkPrivilege> entityPrivileges = SdkPrivilege.GetPrivilegeAndChildren(
    SdkPrivilege.ViewCameras,
    PrivilegeType.Task);  // Excludes Task type
```

### User group inheritance

When a user belongs to a user group:

- The user inherits privileges from the group.
- A privilege set on the user overrides the group setting.
- Nested user groups are supported; child groups inherit from parent groups.

## Partition interaction

Privileges and partitions work together to control access:

- **Partition access** determines which entities a user can see.
- **Privileges** determine what operations a user can perform.

For entity-specific privilege checks, the user must have both partition access and the appropriate privilege.

### Partition exceptions

Partition exceptions allow granting or denying specific privileges within a partition, overriding the user's global privilege setting. Only Entity privileges support partition exceptions; Task privileges do not.

For details on working with partitions and partition exceptions, see [About partitions](platform-sdk-partitions).

## Checking if a privilege exists

Use `HasPrivilege()` on a `User` or `UserGroup` to check if a privilege definition exists and is licensed:

```csharp
var user = (User)engine.GetEntity(userGuid);
bool exists = user.HasPrivilege(customPrivilegeGuid);
```

This method returns `true` if:

- The privilege is defined in the system.
- The required license is present.

This is different from `IsPrivilegeGranted()`, which checks whether the privilege is actually granted to the user.

Use `HasPrivilege()` to verify that a custom privilege is properly registered before attempting to check or set it.

## See also

- [About partitions](platform-sdk-partitions): Partition membership, access control, and partition exceptions.
- [About SDK certificates](platform-sdk-certificates): SDK certificate fundamentals shared across all SDK families.
- [About the Platform SDK](platform-sdk-overview): SDK assemblies and the `Engine` class.
