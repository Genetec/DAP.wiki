# EntityMappings Property

## Overview

The `EntityMappings` property is a `List<EntityMapping>` collection found on Role entities in the Genetec SDK. It provides a mechanism to store custom configuration data or metadata associated with specific entities within the context of a particular role. 

Think of EntityMappings as private custom fields that belong to your role. While Security Center's custom fields are system-wide and visible to all applications, EntityMappings allow your role to maintain its own private data associated with any entity. This data is only accessible through your role and won't interfere with other applications or system-wide configurations.

## EntityMapping Class Structure

The `EntityMapping` class contains three key properties:

```csharp
public class EntityMapping
{
    public Guid LocalEntityId { get; set; }
    public Guid RoleId { get; set; }
    public string XmlInfo { get; set; }
}
```

### Properties

- **LocalEntityId**: The GUID of the entity being mapped (e.g., Door, AccessPoint, Cardholder)
- **RoleId**: The GUID of the role that owns this mapping
- **XmlInfo**: A string field for storing custom configuration data, typically XML but can contain any string data

## Common Use Cases

### Plugin Role Configuration

EntityMappings is typically used with plugin roles to store custom configuration data specific to individual entities. This is the most common and recommended use case.

Unlike custom fields that are visible in Config Tool and Security Desk, EntityMappings provides role-private storage. Your plugin can associate custom data with any entity (doors, cardholders, cameras, etc.) without affecting other applications or appearing in Security Center's user interfaces.

### Entity-Specific Role Configuration

Store entity-specific configuration data within any role type. This allows roles to maintain custom settings or metadata for each entity they manage.

### Custom Entity Configuration

EntityMappings can store any custom configuration data that needs to be associated with a specific entity within a role's context.

### External System Integration

EntityMappings is commonly used to map Security Center entities to external third-party systems. This enables integration plugins to maintain correlations between entities and external data sources:
- Map cardholders to employee IDs in HR systems
- Connect entities to external database records

## EntityMappings vs Custom Fields

| Feature | EntityMappings | Custom Fields |
|---------|----------------|---------------|
| **Scope** | Role-private | System-wide |
| **Visibility** | Only accessible through your role | Visible in Config Tool and other applications |
| **Purpose** | Internal plugin data and integration mappings | User-configurable entity properties |
| **UI Integration** | No automatic UI representation | Appears in Security Center interfaces |
| **Use Case** | Plugin-specific configuration and external system mappings | Business properties users can modify |

EntityMappings is ideal when you need to store configuration data that should remain private to your application and not appear in the standard Security Center user interfaces.


### EntityMappings Property

The `role.EntityMappings` property returns a **copy** of the internal list, not a reference to the original collection. This means:

```csharp
// This will NOT work as expected
role.EntityMappings.Add(newMapping); // Adding to a copy, not the original

// This is the correct approach
var mappings = role.EntityMappings;
mappings.Add(newMapping);
role.EntityMappings = mappings; // Assign the modified list back
```

The Role class provides convenience methods for working with EntityMappings:

### AddMapping Method

```csharp
public void AddMapping(Guid localEntity, string info);
```

This method creates and adds a new EntityMapping to the role's EntityMappings collection.

### RemoveMapping Method

```csharp
public void RemoveMapping(EntityMapping mapping);
```

This method removes the specified EntityMapping from the role's collection.

### Performance Considerations for Bulk Operations

When working with large numbers of mappings, direct list assignment is significantly faster than using the individual helper methods:

**Slow approach for bulk operations:**
```csharp
// Inefficient for many mappings
foreach (var mapping in manyMappings)
{
    role.AddMapping(mapping.LocalEntityId, mapping.XmlInfo);
}
```

**Fast approach for bulk operations:**
```csharp
// Efficient for bulk operations
var mappings = role.EntityMappings;
mappings.AddRange(manyMappings);
role.EntityMappings = mappings;
```

Use the helper methods (`AddMapping`, `RemoveMapping`) for single operations, but prefer direct list manipulation for bulk operations.

## Working with EntityMappings

### Adding a Mapping

To add or update an EntityMapping:

```csharp
void SaveMapping(Role role, Guid entityId, string data)
{
    var mappings = role.EntityMappings;
    var existing = mappings.FirstOrDefault(m => m.LocalEntityId == entityId);
    
    if (existing != null)
        existing.XmlInfo = data;
    else
        mappings.Add(new EntityMapping { LocalEntityId = entityId, RoleId = role.Guid, XmlInfo = data });
    
    role.EntityMappings = mappings;
}
```

### Retrieving a Mapping

To retrieve configuration data from an EntityMapping:

```csharp
bool TryGetMapping(Role role, Guid entityId, out string data)
{
    EntityMapping mapping = role.EntityMappings
        .FirstOrDefault(m => m.LocalEntityId == entityId);
        
    if (mapping != null)
    {
        data = mapping.XmlInfo;
        return true;
    }
    
    data = default;
    return false;
}
```

### Removing a Mapping

To remove an EntityMapping from a role:

```csharp
role.RemoveMapping(mapping);
```

## Best Practices

### Data Storage Format

While the `XmlInfo` property can store any string data, consider using structured formats like JSON or XML for complex configuration data to ensure maintainability and parsing reliability.

### Data Size Guidelines

Keep the `XmlInfo` content small for optimal performance. The recommended maximum size is a few kilobytes per mapping.

### Thread Safety

EntityMappings collections are not thread-safe. When accessing or modifying EntityMappings from multiple threads, implement proper synchronization mechanisms such as locks or other thread-safe patterns.

### Performance Considerations

- EntityMappings are loaded as part of the role entity
- Use `DownloadAllRelatedData = true` when querying roles if you need immediate access to EntityMappings
- For roles with very large numbers of mappings (100,000+), query performance may be impacted depending on XmlInfo size
- Consider caching frequently accessed mappings in memory for better performance

## Event Notifications

When EntityMappings are modified, the system raises the following events:

-   **EntityInvalidated**: Raised on the Engine instance for the specific role entity
-   **EntitiesInvalidated**: Raised on the Engine instance for the collection of roles affected
-   **FieldsChanged**: Raised on the role instance to indicate that a field has been updated

These events allow applications to respond to changes in EntityMappings and update their internal state or user interfaces accordingly.

## Data Persistence

Changes to EntityMappings are automatically persisted to the Security Center database as part of the role entity. No explicit save operation is required. The changes are committed when the role entity is updated through the normal SDK mechanisms.