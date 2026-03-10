# Managing custom entity types

Custom entity types are user-defined entity types registered in Security Center. Each custom entity type defines its own name, icons, privileges, supported events, auditable properties, capabilities, and hierarchy rules. The Web SDK provides endpoints to list, retrieve, and delete custom entity type descriptors. Creating or modifying custom entity type descriptors is not available through the Web SDK.

## Listing all custom entity types

Retrieve every custom entity type registered in the system.

```http
GET /customEntityType/all
```

**Response:**

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Id": "025f7211-622e-4b4d-a155-ca5d69793e09",
        "Name": "AED Unit",
        "SingleInstance": false,
        "Capabilities": "CreateDelete, MapSupport, CanBeFederated, IsVisible, MaintenanceMode",
        "Version": {
          "Major": 1,
          "Minor": 0
        },
        "Icon": null,
        "LargeIcon": null,
        "SmallIcon": null,
        "ViewPrivilege": {
          "Id": "0896b350-7225-4a53-8ddc-e8365cae456e",
          "IsGlobalPrivilege": false,
          "IsEntityPrivilege": true
        },
        "AddPrivilege": { "..." : "..." },
        "DeletePrivilege": { "..." : "..." },
        "ModifyPrivilege": { "..." : "..." },
        "SupportedEvents": [],
        "SupportedCustomEvents": [],
        "AuditableProperties": [],
        "HierarchicalChildTypes": [],
        "HierarchicalChildCustomTypes": [],
        "DefaultMapLayerId": "00000000-0000-0000-0000-000000000000"
      }
    ]
  }
}
```

**Response fields:**

* **Id**: The unique identifier for the custom entity type
* **Name**: The display name of the custom entity type
* **SingleInstance**: `true` if only one entity of this type is allowed in the system, `false` if multiple entities are allowed
* **Capabilities**: Comma-separated list of capabilities. Possible values include `None`, `CreateDelete`, `MapSupport`, `CanBeFederated`, `IsVisible`, `MaintenanceMode`, and `HasRunningState`.
* **Version**: The version of the custom entity type descriptor
* **Icon**, **LargeIcon**, **SmallIcon**: Icon file paths, or `null` if no icons are defined
* **ViewPrivilege**, **AddPrivilege**, **DeletePrivilege**, **ModifyPrivilege**: Privilege descriptors that control access to entities of this type. Each contains the privilege `Id` and whether it is a global or entity-level privilege.
* **SupportedEvents**: List of event type names that entities of this type can raise
* **SupportedCustomEvents**: List of custom event IDs that entities of this type can raise
* **AuditableProperties**: List of properties that are tracked for audit purposes
* **HierarchicalChildTypes**: List of built-in entity types that are allowed as children in the entity hierarchy
* **HierarchicalChildCustomTypes**: List of custom entity type GUIDs that are allowed as children
* **DefaultMapLayerId**: The default map layer for entities of this type

## Retrieving a specific custom entity type

Retrieve a single custom entity type by its GUID.

```http
GET /customEntityType/{custom-entity-type-id}
```

Replace `{custom-entity-type-id}` with the GUID of the custom entity type descriptor. The response structure is the same as a single entry from the listing endpoint.

## Listing custom entities

The endpoints in this guide manage custom entity type descriptors. To list or search the custom entities created from those types, use the configuration report:

```http
GET /report/CustomEntityConfiguration?q=Page=1,PageSize=10
```

To restrict the results to one or more custom entity types:

```http
GET /report/CustomEntityConfiguration?q=CustomEntityTypes@{custom-entity-type-guid},Page=1,PageSize=10,ReturnFields@Name@Description
```

For the full query options, see [Referencing entities](web-sdk-referencing-entities#customentityconfiguration).

## Deleting a custom entity type

Delete a custom entity type descriptor from the system.

```http
DELETE /customEntityType/{custom-entity-type-id}
```

Replace `{custom-entity-type-id}` with the GUID of the custom entity type descriptor to delete.

> [!IMPORTANT]
> This operation fails if entities of the custom type still exist in the system. Delete all entities of the type before removing the type descriptor.

**Successful response:**

```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```
