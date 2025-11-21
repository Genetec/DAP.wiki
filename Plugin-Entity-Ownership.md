# Plugin Entity Ownership in the Genetec SDK

When a plugin creates entities in Security Center using the SDK, those entities are **owned by the plugin** and marked with special properties that distinguish them from entities created by Config Tool or external applications. Understanding plugin entity ownership is crucial for proper plugin development.

## What is Plugin Entity Ownership?

Plugin entity ownership is an automatic mechanism where entities created by a plugin are:
- **Owned by the plugin's role**
- **Marked as synchronized** (`entity.Synchronised = true`)
- **Added to the plugin's root area** (for hierarchical entity types)
- **Managed by the plugin** for running state and lifecycle

This ownership model allows Security Center to track which plugin is responsible for an entity and ensures proper cleanup when the plugin is uninstalled or removed.

## How Ownership is Applied

When you create an entity from within a plugin using `engine.CreateEntity()`, the SDK **automatically** applies ownership:

**What happens automatically:**
- The entity is assigned to your plugin's role as the owner
- The entity is marked as `Synchronised = true`
- Hierarchical entities (areas, doors, access points, elevators, zones) are automatically added to the plugin's root area
- The entity becomes read-only to other plugins and external applications

## Entity Properties Related to Ownership

### OwnerRole Property

The `OwnerRole` property returns the GUID of the role that owns the entity. For plugin-created entities, this is the GUID of the plugin's role.

```csharp
// Get the owner role GUID
Guid ownerRoleGuid = entity.OwnerRole;

// For plugin-owned entities, this returns the plugin's role GUID
if (entity.IsOwnedByPlugin)
{
    // ownerRoleGuid is the GUID of the plugin role
    var pluginRole = engine.GetEntity<Role>(ownerRoleGuid);
    Console.WriteLine($"Entity owned by plugin: {pluginRole.Name}");
}
```

### OwnerRoleType Property

The `OwnerRoleType` property returns the type of role that owns the entity. For plugin-created entities, this is `RoleType.Plugin`.

```csharp
// Check the owner role type
RoleType ownerType = entity.OwnerRoleType;

if (ownerType == RoleType.Plugin)
{
    // Entity is owned by a plugin
}
else if (ownerType == RoleType.SecurityCenter)
{
    // Entity is from a federation
}
else if (ownerType == RoleType.Archiver)
{
    // Entity is owned by an Archiver role
}
// ... other role types
```

**Common RoleType values:**
- `RoleType.Plugin` - Plugin role
- `RoleType.SecurityCenter` - Federation (from another Security Center system)
- `RoleType.Archiver` - Archiver role
- `RoleType.AccessManager` - Access Manager role
- `RoleType.IntrusionDetection` - Intrusion Detection role
- Many others (see SDK documentation for complete list)

### IsOwnedByPlugin Property

```csharp
// Check if an entity is owned by a plugin
if (entity.IsOwnedByPlugin)
{
    // This entity was created by a plugin
}
```

This property returns `true` when the entity's master role type is a plugin. It helps differentiate between:
- Plugin-owned entities (synchronized from plugins)
- Federation-synchronized entities (from other Security Center systems)
- Regular entities (created by Config Tool or external applications)

### Synchronised Property

The `Synchronised` property indicates whether an entity is synchronized (from a plugin or federation):

```csharp
// Check if entity is synchronized
if (entity.Synchronised)
{
    // This entity is synchronized (plugin-owned or federated)
}
```

**Important:** Synchronized entities can **only be modified by their owner**. If you try to modify a synchronized entity that your plugin doesn't own, you'll get a `SdkException(SdkError.ReadonlyField)`.

## Plugin Responsibilities for Owned Entities

### 1. Managing Running State

Plugin-owned entities do **not** automatically have their running state managed. The plugin must explicitly set and maintain the `RunningState` property.

**Why entities appear "red" in Config Tool:**
When a plugin creates an entity but doesn't set its running state, the entity appears offline (red) in Config Tool because its running state defaults to `State.NotRunning`.

**Solution - Set Running State:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var userGroup = (UserGroup)engine.CreateEntity("My User Group", EntityType.UserGroup);
    userGroup.Description = "Created by my plugin";
    
    // IMPORTANT: Set running state so it doesn't appear red
    userGroup.RunningState = State.Running;
});
```

**Updating Running State:**
```csharp
// The plugin should update running state based on its operational status
if (pluginIsOperational)
{
    entity.RunningState = State.Running;
}
else if (pluginHasWarnings)
{
    entity.RunningState = State.Warning;
}
else
{
    entity.RunningState = State.NotRunning;
}
```

### 2. Entity Lifecycle Management

Plugin-owned entities follow the plugin's lifecycle:
- Created when the plugin creates them
- Maintained while the plugin is running
- Should be deleted or released when no longer needed

## Plugin Root Area

Hierarchical entity types (areas, doors, access points, elevators, zones) created by plugins are automatically added to a **plugin root area**.

**Purpose of Plugin Root Area:**
- Organizes all hierarchical entities owned by the plugin
- Automatically created when the first hierarchical entity is created
- Named after the plugin role
- Hidden from UI when empty
- Managed automatically by the SDK

**Hierarchical Entity Types:**
- Area
- Door
- Access Point
- Elevator
- Zone

**Non-Hierarchical Entity Types** (not added to root area):
- Cardholder
- User
- User Group
- Partition
- Credential
- Access Rule
- Schedule
- Most other entity types

## Deletion Restrictions for Plugin-Owned Entities

Plugin-owned entities **cannot be deleted from Config Tool** by administrators. Only the owning plugin can delete them using `engine.DeleteEntity()`.

**Why this restriction exists:**
- Prevents data inconsistency when external deletions occur without the plugin's knowledge
- Ensures the plugin maintains control over its managed entities
- Allows the plugin to perform cleanup operations before deletion

**Deleting Plugin-Owned Entities:**
```csharp
// Only the owning plugin can delete its entities
engine.TransactionManager.ExecuteTransaction(() =>
{
    engine.DeleteEntity(myPluginOwnedEntity);
});
```

**Attempting Deletion from Another Context:**
If a different plugin or external application tries to delete a plugin-owned synchronized entity, the operation will fail with a `SdkException(SdkError.ReadonlyField)`.

## Releasing Entity Ownership

A plugin can **release ownership** of entities it created, transferring control back to Security Center. Once ownership is released:
- The entity is no longer synchronized (`Synchronised = false`)
- Config Tool administrators can modify and delete the entity
- The entity is removed from the plugin's root area
- The plugin is no longer responsible for managing the entity

**Basic Release:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var userGroup = (UserGroup)engine.CreateEntity("Shared User Group", EntityType.UserGroup);
    userGroup.Description = "This will be managed by administrators";
    userGroup.RunningState = State.Running;
    
    // Release ownership to allow Config Tool management
    userGroup.ReleaseOwnership();
    
    // After this, the entity is no longer plugin-owned
});
```

**Using ReleaseOwnership():**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var userGroup = (UserGroup)engine.CreateEntity("Shared User Group", EntityType.UserGroup);
    userGroup.Description = "This will be managed by administrators";
    userGroup.RunningState = State.Running;
    
    // Release ownership to allow Config Tool management
    userGroup.ReleaseOwnership();
    
    // After this, the entity is no longer plugin-owned
});
```

**What Happens When You Call ReleaseOwnership():**
1. `Synchronised` is set to `false`
2. The plugin's ownership information is removed
3. The entity is removed from the plugin's root area (if applicable)
4. The entity becomes a regular entity manageable by anyone with appropriate privileges

### Releasing Ownership for Areas

Areas have special behavior when releasing ownership because they may contain child entities. When you call `ReleaseOwnership()` on an area:

**Area Release Behavior:**
- The area itself releases ownership
- **All child entities** also release ownership recursively
- This ensures consistent ownership state for the entire hierarchy
- Access points, doors, elevators, and zones under the area are all released

**Example:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var area = engine.GetEntity<Area>(myAreaGuid);
    
    // Releases ownership of the area AND all its children
    area.ReleaseOwnership();
});
```

## Common Scenarios and Solutions

### Scenario 1: Entity Appears Red in Config Tool

**Problem:**
```csharp
var userGroup = (UserGroup)engine.CreateEntity("My Group", EntityType.UserGroup);
// Entity appears red/offline in Config Tool
```

**Solution:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var userGroup = (UserGroup)engine.CreateEntity("My Group", EntityType.UserGroup);
    userGroup.RunningState = State.Running;  // Set running state
});
```

### Scenario 2: Cannot Delete Entity from Config Tool

**Problem:**
Administrator tries to delete a plugin-created entity from Config Tool but the delete option is disabled or fails.

**Explanation:**
Plugin-owned synchronized entities can only be deleted by the owning plugin. This is by design to maintain data integrity.

**Solutions:**

**Option 1: Delete from the plugin code (recommended):**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    engine.DeleteEntity(myEntity);
});
```

**Option 2: Release ownership first, then delete from Config Tool:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    myEntity.ReleaseOwnership();
    // Now administrators can delete it from Config Tool
});
```

**Note:** Only the owning plugin can delete or release ownership of plugin-owned entities. If the plugin is no longer available, you'll need to either reinstall/reactivate the plugin to perform cleanup, or delete the plugin role from Config Tool (which will automatically delete all its owned entities).

### Scenario 3: Creating Entities for Shared Use

**Problem:**
Your plugin creates entities that should be managed by administrators after creation (e.g., reference data, configuration entities).

**Solution:**
Release ownership immediately after creation:
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var userGroup = (UserGroup)engine.CreateEntity("Engineering", EntityType.UserGroup);
    userGroup.Description = "Engineering team members";
    userGroup.RunningState = State.Running;
    
    // Release ownership so administrators can manage it
    userGroup.ReleaseOwnership();
});
```

### Scenario 4: Updating Running State Dynamically

**Problem:**
Your plugin's operational state changes and you need to reflect that in the entity's running state.

**Solution:**
```csharp
// Update running state based on plugin health
public void UpdateEntityHealth()
{
    State newState = DeterminePluginHealth();
    
    engine.TransactionManager.ExecuteTransaction(() =>
    {
        foreach (var entity in GetPluginOwnedEntities())
        {
            entity.RunningState = newState;
        }
    });
}

private State DeterminePluginHealth()
{
    if (HasCriticalErrors())
        return State.NotRunning;
    else if (HasWarnings())
        return State.Warning;
    else
        return State.Running;
}
```

### Scenario 5: Checking Entity Ownership

**Problem:**
You need to determine if an entity is owned by your plugin before modifying it.

**Solution:**
```csharp
var entity = engine.GetEntity(entityGuid);

if (entity.IsOwnedByPlugin)
{
    // Entity is owned by a plugin
    // Check if it's THIS plugin by attempting to modify
    try
    {
        engine.TransactionManager.ExecuteTransaction(() =>
        {
            entity.Name = "Updated Name";
        });
        // Success - this plugin owns it
    }
    catch (SdkException ex) when (ex.ErrorCode == SdkError.ReadonlyField)
    {
        // Owned by a different plugin - cannot modify
        Console.WriteLine("Entity is owned by a different plugin");
    }
}
else
{
    // Not plugin-owned - safe to modify if you have privileges
    engine.TransactionManager.ExecuteTransaction(() =>
    {
        entity.Name = "Updated Name";
    });
}
```

## Best Practices

### 1. Always Set Running State

```csharp
// GOOD - Set running state when creating entities
engine.TransactionManager.ExecuteTransaction(() =>
{
    var entity = (MyEntityType)engine.CreateEntity("Name", EntityType.MyType);
    entity.RunningState = State.Running;
});

// BAD - Entity will appear offline/red
var entity = (MyEntityType)engine.CreateEntity("Name", EntityType.MyType);
// Missing: entity.RunningState = State.Running;
```

### 2. Release Ownership for Shared Entities

```csharp
// GOOD - Release ownership if administrators should manage the entity
engine.TransactionManager.ExecuteTransaction(() =>
{
    var userGroup = (UserGroup)engine.CreateEntity("Shared Group", EntityType.UserGroup);
    userGroup.RunningState = State.Running;
    userGroup.ReleaseOwnership();  // Allow Config Tool management
});

// BAD - Entity remains plugin-owned and cannot be managed from Config Tool
var userGroup = (UserGroup)engine.CreateEntity("Shared Group", EntityType.UserGroup);
userGroup.RunningState = State.Running;
// Missing: userGroup.ReleaseOwnership();
```

### 3. Update Running State on Plugin State Changes

```csharp
// GOOD - Update running state when plugin health changes
private void OnPluginHealthChanged(State newState)
{
    engine.TransactionManager.ExecuteTransaction(() =>
    {
        foreach (var entity in pluginOwnedEntities)
        {
            entity.RunningState = newState;
        }
    });
}

// BAD - Running state never updates, doesn't reflect actual state
// No mechanism to update running state when plugin health changes
```

### 4. Clean Up on Plugin Shutdown

```csharp
// GOOD - Clean up entities when plugin stops
protected override void OnPluginStop()
{
    engine.TransactionManager.ExecuteTransaction(() =>
    {
        // Option 1: Release ownership
        foreach (var entity in GetPluginOwnedEntities())
        {
            entity.ReleaseOwnership();
        }
        
        // Option 2: Delete temporary entities
        foreach (var tempEntity in GetTemporaryEntities())
        {
            engine.DeleteEntity(tempEntity);
        }
    });
}
```

### 5. Handle Hierarchical Entities Properly

```csharp
// GOOD - Let SDK handle root area management automatically
var area = (Area)engine.CreateEntity("My Plugin Area", EntityType.Area);
area.RunningState = State.Running;
// SDK automatically adds it to plugin root area

// BAD - Don't try to manually manage plugin root area
// The SDK handles this automatically
```

### 6. Document Ownership in Comments

```csharp
// GOOD - Document ownership intentions
// Creates a shared user group that administrators can manage
engine.TransactionManager.ExecuteTransaction(() =>
{
    var group = (UserGroup)engine.CreateEntity("Engineering", EntityType.UserGroup);
    group.RunningState = State.Running;
    group.ReleaseOwnership();  // Released for Config Tool management
});

// Creates a plugin-managed configuration entity
engine.TransactionManager.ExecuteTransaction(() =>
{
    var config = (MyConfigEntity)engine.CreateEntity("Plugin Config", EntityType.MyType);
    config.RunningState = State.Running;
    // Ownership retained - plugin manages lifecycle
});
```

## Summary

Plugin entity ownership is a powerful mechanism that:

✅ **Automatically tracks** which plugin created which entities  
✅ **Prevents unauthorized modifications** to plugin-managed entities  
✅ **Organizes hierarchical entities** in plugin root areas  
✅ **Allows flexible ownership transfer** through `ReleaseOwnership()`  

**Key Takeaways:**
1. Entities created by plugins are automatically owned and synchronized
2. Plugin must set `RunningState` to avoid entities appearing red/offline
3. Plugin-owned entities can only be deleted by the owning plugin
4. Use `ReleaseOwnership()` to transfer control to Config Tool
5. Plugin root area automatically manages hierarchical entities
6. Areas recursively release ownership of all children

Understanding and properly managing entity ownership is essential for building robust and user-friendly Security Center plugins.
