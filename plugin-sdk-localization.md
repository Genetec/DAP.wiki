# Plugin SDK localization

Plugin SDK code runs in a server host process, while companion Workspace SDK modules run in Security Desk or Config Tool. Treat the server and client as separate localization contexts so each client can render text in its own Security Center language.

## Use the plugin host culture

After the plugin is initialized, `Plugin.Culture` contains the Security Center culture selected for the plugin host process. Use it for server-side strings that genuinely follow the server host language.

```csharp
using System.Resources;
using Genetec.Sdk.Plugin;

public static class PluginStrings
{
    public static string Get(
        Plugin plugin,
        ResourceManager resources,
        string key,
        string fallback)
    {
        return resources.GetString(key, plugin.Culture)
            ?? fallback;
    }
}
```

`Plugin.Culture` does not identify the language of a remote Security Desk or Config Tool session. If a server response is rendered by a companion Workspace module, return stable data or codes and localize the display text on the client with `Workspace.Culture`.

## Localize custom entity type names

`CustomEntityTypeDescriptor` supports client-side localization of the entity type name. Configure all four properties as one contract:

| Property | Purpose |
|---|---|
| `Id` | Stable identifier for the custom entity type |
| `Name` | Neutral display name and fallback value |
| `NameKey` | Resource key for the localized type name |
| `ResourceManagerTypeName` | Assembly-qualified name of the generated resource class |

Use this sequence when you register the descriptor:

1. Pass a neutral fallback through the `name` constructor parameter.
2. Set `NameKey` to a key present in the integration resource files.
3. Set `ResourceManagerTypeName` to the assembly-qualified name of the generated class for the neutral `.resx` file.
4. Install the resource assembly on every client that displays the type.
5. Ensure a client module loads the assembly, and deploy its satellite assemblies in the matching culture directories.

When the resource manager type or key cannot be resolved, Security Center displays `Name`. Use one custom entity type ID across every language. Do not create a separate type per translation.

For the descriptor example, see [Localizing custom entity types](plugin-sdk-custom-entities#localizing-custom-entity-types). For resource packaging, see [Package satellite assemblies](workspace-sdk-localization#package-satellite-assemblies).

## Localize auditable property names

`CustomEntityAuditableProperty.NameKey` uses the resource manager configured on its `CustomEntityTypeDescriptor`. Set `Name` as the neutral fallback and `NameKey` as the translated resource key. If the key cannot be resolved, the audit trail uses `Name`. If both values are missing, it displays the Security Center unknown label.

## Localize custom privilege text

A `.privileges.xml` file can include culture-specific `Description` and `Detail` elements. Define an element without a `language` attribute as the fallback, and then add translated elements for supported cultures:

```xml
<?xml version="1.0" encoding="utf-8"?>
<ModulePrivileges>
  <Resources fallbackLanguage="en" />
  <Privileges>
    <Privilege
      id="{773DE5A8-450B-4E7B-8462-BD4E7A292F4B}"
      parentId="{38ACC600-4A32-44FF-8DF5-0797D888930B}"
      type="Task"
      description="View equipment status"
      priority="10"
      image="">
      <Description type="Embedded">
        View equipment status
      </Description>
      <Description language="fr" type="Embedded">
        Afficher l'état de l'équipement
      </Description>
      <Description language="es" type="Embedded">
        Ver el estado del equipo
      </Description>
      <Detail type="Embedded">
        Allows access to the equipment status task
      </Detail>
    </Privilege>
  </Privileges>
</ModulePrivileges>
```

Security Center first checks the selected culture, then its parent cultures and two-letter language, and finally the element without a `language` attribute. Use `type="Embedded"` for integration-owned text. The `Language` and `Trademark` types reference Security Center resource keys; they do not load strings from your integration `.resx` files.

Deploy the privilege file on the client and Directory server as described in [Defining custom privileges](plugin-sdk-custom-privileges#deploying-the-xml-file).

## Handle names without resource keys

Some definitions expose a stored name but no per-client resource key:

| Definition | Identifier | Stored display text |
|---|---|---|
| Custom field | `CustomField.Guid` | `Name` and `GroupName` |
| Custom event | `CustomEvent.Id` | `Name` |
| Custom entity instance | `Entity.Guid` | `Name` |

Create one definition or entity, and use its identifier in integration logic. Native Security Center pages display the stored name in every language. If a companion Workspace view requires a translated label, map the identifier to an integration resource key on the client.

## See also

- [About custom fields](platform-sdk-custom-fields): Custom field definitions and GUID lookup.
- [Custom events](platform-sdk-custom-events): Custom event definitions and ID lookup.
