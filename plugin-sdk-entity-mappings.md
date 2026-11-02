# About plugin entity mappings

The `EntityMappings` property is a `List<EntityMapping>` collection on the Role entity that allows plugins to store custom configuration data or metadata associated with specific entities. A mapping associates the role with another entity, such as a door, a camera, or a cardholder, and stores a string payload of custom data or metadata for it.

A mapping behaves like a custom field scoped to a role rather than to the mapped entity. Security Center does not display mappings automatically in Config Tool or Security Desk, but an integration can expose them through its own UI. Mappings are not restricted to the application that created them. Any application that can access the role can read its mappings, and any application with write access to the role can add, change, or remove them.

> [!IMPORTANT]
> Because of this, mappings are not a secure or private store. Do not use them for secrets or for data that must be hidden from other integrations.

## EntityMapping class structure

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

- `LocalEntityId`: The GUID of the entity being mapped, such as Door, AccessPoint, or Cardholder.
- `RoleId`: The GUID of the role that owns this mapping.
- `XmlInfo`: A string field for storing custom configuration data. It typically contains XML but can contain any string data.

## Common use cases

Use entity mappings when a role needs role-scoped data associated with Security Center entities.

### Plugin role configuration

Plugin roles can use `EntityMappings` to store role-scoped configuration data for individual entities.

A plugin can associate custom data with any entity, including doors, cardholders, and cameras, and can expose the mappings through custom UI.

### Entity-specific role configuration

Store entity-specific configuration data within any role type, not only plugin roles. `EntityMappings` is defined on the base `Role`, so a built-in role can hold mappings as well; for example, mapping cameras on the Archiver role attaches custom metadata to those cameras.

### External system integration

An integration can use `EntityMappings` to associate Security Center entities with records in an external system:

- Map cardholders to employee IDs in HR systems
- Connect entities to external database records

## EntityMappings versus custom fields

| Feature | EntityMappings | Custom fields |
|---------|----------------|---------------|
| Scope | Role-scoped | System-wide |
| Visibility | Not displayed automatically; readable by applications with access to the role | Displayed in Config Tool and available to other applications |
| Purpose | Role-scoped configuration and integration metadata | User-configurable entity properties |
| UI integration | The integration provides any required UI | Security Center provides UI for configured custom fields |
| Use case | Entity-specific role configuration and external-system mappings | Business properties users can modify |

## Manage entity mappings

You can add, update, and remove entity mappings.

### EntityMappings property

The `role.EntityMappings` getter returns a detached `List<EntityMapping>`. The `EntityMapping` objects in the list are detached too. Adding or removing an item, or changing an item's `XmlInfo`, does not update the role until you assign the complete list to `role.EntityMappings`.

The following example updates an existing mapping and assigns the modified list back:

```csharp
void UpdateExistingMapping(Role role, Guid entityId, string data)
{
    List<EntityMapping> mappings = role.EntityMappings;
    EntityMapping mapping = mappings.Single(
        candidate => candidate.LocalEntityId == entityId);

    mapping.XmlInfo = data;
    role.EntityMappings = mappings;
}
```

The `Role` class also provides helper methods for individual changes:

### AddMapping method

```csharp
public void AddMapping(Guid localEntity, string info);
```

`AddMapping` associates `localEntity` with the current role and stores `info` in `XmlInfo`. If the role already has a mapping for the same entity, the method updates that mapping's `XmlInfo` instead of adding a duplicate. A role can have only one mapping for each `LocalEntityId`.

### RemoveMapping method

```csharp
public void RemoveMapping(EntityMapping mapping);
```

`RemoveMapping` removes the mapping identified by `mapping.RoleId` and `mapping.LocalEntityId`. The `XmlInfo` value does not affect which mapping is removed. You can retrieve the mapping to remove from the role's `EntityMappings` collection.

### Mapping lifecycle

Mappings are removed automatically when either end is deleted. Deleting the role removes all of its mappings, and deleting a mapped entity removes the mappings that reference it, so you do not need to clean up mappings yourself when an entity is removed.

Adding, changing, or removing a mapping requires write access to the role. Reading a role's mappings requires only that your application can access the role.

### Change mappings in bulk

> [!IMPORTANT]
> For performance reasons, Genetec does not recommend calling `AddMapping` or `RemoveMapping` repeatedly to process a collection. Use these methods for individual mapping changes; for bulk changes, modify the detached list returned by `EntityMappings` and assign the complete list back once.

Repeated helper calls become increasingly expensive as the number of mappings grows. The bulk pattern requires one property assignment instead of one helper-method call per mapping.

The following example adds mappings in bulk:

```csharp
private static void AddEntityMappings(
    Role role,
    IEnumerable<EntityMapping> mappingsToAdd)
{
    List<EntityMapping> mappings = role.EntityMappings;
    mappings.AddRange(mappingsToAdd);
    role.EntityMappings = mappings;
}
```

To update or remove multiple mappings, update or remove the corresponding items from the detached list before assigning the list back to `EntityMappings`.

### Add or update a mapping

Call `AddMapping` to add a mapping or update its `XmlInfo`:

```csharp
void SaveMapping(Role role, Guid entityId, string data)
{
    role.AddMapping(entityId, data);
}
```

### Retrieving a mapping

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

### Removing a mapping

To remove the existing mapping for an entity:

```csharp
void RemoveEntityMapping(Role role, Guid entityId)
{
    EntityMapping mapping = role.EntityMappings.Single(
        candidate => candidate.LocalEntityId == entityId);

    role.RemoveMapping(mapping);
}
```

## Event notifications

To receive mapping invalidations for a role, read `role.EntityMappings` before relying on `Engine.EntitiesInvalidated`; loading the `Role` entity alone is not sufficient. After the mappings have been read, a mapping change raises `Engine.EntitiesInvalidated` with the role among the invalidated entities. A mapping-only change does not raise `Role.FieldsChanged`. The invalidation does not identify which mapping was added, changed, or removed. To act on a change, check whether the role is in the invalidated set, and then re-read `role.EntityMappings` and compare it with your cached copy.

For the difference between broad invalidation and entity-level change events, see [Detecting entity changes](platform-sdk-detecting-entity-changes).

## Apply mapping changes

Outside an explicit transaction, setting `EntityMappings` or calling `AddMapping` or `RemoveMapping` applies the change without a separate save call. Within `ExecuteTransaction`, the changes are applied when the transaction completes.

When you need to group a mapping update with other entity changes in an explicit transaction, assign the modified `EntityMappings` list within the transaction. Do not call `AddMapping` or `RemoveMapping` repeatedly for bulk work, even inside a transaction; use the collection-assignment pattern instead.

## See also

- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture, lifecycle, and components.
- [Plugin SDK configuration](plugin-sdk-configuration): Role-level configuration storage and update flow.
- [Plugin SDK entity ownership](plugin-sdk-entity-ownership): Plugin-owned entities and their running-state contract.
- [About entities](platform-sdk-entities): Entity types, identifiers, queries, retrieval, creation, modification, and deletion.
- [About transactions](platform-sdk-transactions): Batching multiple entity operations into one request.
