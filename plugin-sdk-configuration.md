# About plugin configuration

Plugins store role-specific configuration in `Role.SpecificConfiguration`, which accepts a string.

## Configuration architecture

```text
PluginDescriptor.SpecificDefaultConfig
    ↓
Provides the initial configuration when the role is created
    ↓
Role.SpecificConfiguration
    ↓
Persists with the role
    ↓
Plugin explicitly reads the value and, when needed, subscribes to:
├── Role.FieldsChanged for changes to the loaded role
└── Engine.EntitiesInvalidated for engine-wide invalidation notifications
```

Key points:

- Configuration is stored per role instance
- Multiple instances of the same plugin have separate configurations
- Changes persist across plugin restarts
- Changes to `SpecificConfiguration` raise `Role.FieldsChanged` for the loaded role and are included in `Engine.EntitiesInvalidated`
- Configuration is a string; the plugin chooses the serialization format

## Default configuration

Define defaults in `PluginDescriptor.SpecificDefaultConfig`:

```csharp
public class MyPluginDescriptor : PluginDescriptor
{
    public override string SpecificDefaultConfig
    {
        get
        {
            var config = new PluginConfig
            {
                ServerUrl = "http://localhost:8080",
                PollInterval = 30,
                EnableLogging = true,
                Timeout = TimeSpan.FromSeconds(10),
                SchemaVersion = 2
            };
            return JsonConvert.SerializeObject(config);
        }
    }
}
```

Default configuration is applied as follows:

- It is applied when a plugin role is first created in Config Tool.
- It is not applied to existing roles, preserving their customization.
- If `SpecificDefaultConfig` returns an empty string, no default is applied.

Serialization format:

`SpecificConfiguration` does not enforce a serialization format. Use a format supported by the plugin and any configuration UI that reads or writes the value, such as JSON or XML. Encode binary data as text before assigning it, for example by using Base64.

## Reading configuration

Read configuration in `OnPluginLoaded()`:

Inside a `Plugin` class, `Engine` is the SDK engine provided by the plugin host, and `PluginGuid` is the GUID of the current plugin role. Use `Engine.GetEntity<Role>(PluginGuid)` to read that role's `SpecificConfiguration`.

```csharp
public class PluginConfig
{
    public string ServerUrl { get; set; }
    public int PollInterval { get; set; }
    public bool EnableLogging { get; set; }
    public TimeSpan Timeout { get; set; }
    public int SchemaVersion { get; set; }
}

protected override void OnPluginLoaded()
{
    var config = LoadConfiguration();
    ApplyConfiguration(config);
}

private PluginConfig LoadConfiguration()
{
    var role = Engine.GetEntity<Role>(PluginGuid);
    string configJson = role.SpecificConfiguration;
    
    if (string.IsNullOrEmpty(configJson))
    {
        Logger.TraceWarning("No configuration found, using defaults");
        return CreateDefaultConfiguration();
    }
    
    try
    {
        PluginConfig config = JsonConvert.DeserializeObject<PluginConfig>(configJson);

        if (config == null)
        {
            Logger.TraceWarning("Configuration is null, using defaults");
            return CreateDefaultConfiguration();
        }

        bool migrated = NeedsMigration(config);
        if (migrated)
        {
            config = MigrateConfiguration(config);
        }

        if (!ValidateConfiguration(config, out string error))
        {
            Logger.TraceError($"Invalid configuration: {error}");
            ModifyPluginState(new PluginStateEntry("Configuration",
                $"Invalid configuration: {error}") { IsWarning = true });
            return CreateDefaultConfiguration();
        }

        ModifyPluginState(new PluginStateEntry("Configuration", string.Empty));

        if (migrated)
        {
            role.SpecificConfiguration = JsonConvert.SerializeObject(config);
            Logger.TraceInformation("Configuration migrated to the current schema version");
        }

        return config;
    }
    catch (Exception ex)
    {
        Logger.TraceError(ex, "Failed to load configuration, using defaults");
        return CreateDefaultConfiguration();
    }
}

private PluginConfig CreateDefaultConfiguration()
{
    return new PluginConfig
    {
        ServerUrl = "http://localhost:8080",
        PollInterval = 30,
        EnableLogging = true,
        Timeout = TimeSpan.FromSeconds(10),
        SchemaVersion = 2
    };
}

private void ApplyConfiguration(PluginConfig config)
{
    Logger.TraceInformation($"Applying configuration: ServerUrl={config.ServerUrl}");
    
    m_serverUrl = config.ServerUrl;
    m_pollInterval = config.PollInterval;
    m_enableLogging = config.EnableLogging;
    m_timeout = config.Timeout;
}
```

## Updating configuration

Assign `Role.SpecificConfiguration` directly when the plugin changes settings stored on its own role. For settings changed by an administrator, assign the property in the Config Tool configuration page's `Save()` method.

```csharp
private void UpdateConfiguration(PluginConfig config)
{
    Role role = Engine.GetEntity<Role>(PluginGuid);
    role.SpecificConfiguration = JsonConvert.SerializeObject(config);

    Logger.TraceInformation("Configuration updated");
}
```

When to update from plugin code:

- To save settings that the plugin creates and needs after a restart
- To update settings for the current role instance

To change the initial configuration for roles created later, update `PluginDescriptor.SpecificDefaultConfig`.

Considerations:

- The value is stored on this role. Other roles created from the same plugin type keep their own `SpecificConfiguration`.
- Other SDK code can detect the role update with `Role.FieldsChanged`, or with `Engine.EntitiesInvalidated` by checking for this role GUID.
- Use a transaction to group this value with other entity changes that must be saved together.

## Monitoring configuration changes

Subscribe to the plugin role's `FieldsChanged` event to detect configuration changes:

```csharp
private Role m_pluginRole;
private string m_appliedConfigurationJson;

protected override void OnPluginLoaded()
{
    m_pluginRole = Engine.GetEntity<Role>(PluginGuid);
    m_pluginRole.FieldsChanged += OnPluginRoleFieldsChanged;

    PluginConfig config = LoadConfiguration();
    ApplyConfiguration(config);
    m_appliedConfigurationJson = m_pluginRole.SpecificConfiguration;
}

private void OnPluginRoleFieldsChanged(object sender, FieldsChangedEventArgs e)
{
    string configurationJson = m_pluginRole.SpecificConfiguration;

    if (string.Equals(
        configurationJson,
        m_appliedConfigurationJson,
        StringComparison.Ordinal))
    {
        return;
    }

    PluginConfig config = LoadConfiguration();
    ApplyConfiguration(config);
    m_appliedConfigurationJson = configurationJson;

    Logger.TraceDebug("Plugin configuration changed");
}

protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        if (m_pluginRole != null)
        {
            m_pluginRole.FieldsChanged -= OnPluginRoleFieldsChanged;
        }
    }
}
```

The event is raised when:

- Configuration changes in Config Tool.
- An SDK client updates configuration programmatically.
- Any other role property changes.

Do not assume that the handler runs on the engine thread. Check `Engine.IsEngineThread`, and use `Engine.QueueUpdate` or `Engine.QueueUpdateAndWait` when an operation must run there.

`FieldsChanged` does not identify which role property changed. Reload the configuration that the plugin uses and compare it with the previously applied values. For the event's scope and `IsLocalUpdate` behavior, see [Detecting entity changes](platform-sdk-detecting-entity-changes).

## Configuration validation

Validate configuration values to prevent invalid settings entered in Config Tool from disrupting plugin operation:

```csharp
private bool ValidateConfiguration(PluginConfig config, out string error)
{
    if (string.IsNullOrWhiteSpace(config.ServerUrl))
    {
        error = "ServerUrl is required";
        return false;
    }
    
    if (!Uri.IsWellFormedUriString(config.ServerUrl, UriKind.Absolute))
    {
        error = "ServerUrl is not a valid URL";
        return false;
    }
    
    if (config.PollInterval < 1 || config.PollInterval > 3600)
    {
        error = "PollInterval must be between 1 and 3600 seconds";
        return false;
    }
    
    if (config.Timeout < TimeSpan.FromSeconds(1))
    {
        error = "Timeout must be at least 1 second";
        return false;
    }
    
    error = null;
    return true;
}
```

After deserializing and migrating the configuration, call `ValidateConfiguration`. If validation fails, report the error and return `CreateDefaultConfiguration()`. If validation succeeds, clear any previous `"Configuration"` warning:

```csharp
if (!ValidateConfiguration(config, out string error))
{
    Logger.TraceError($"Invalid configuration: {error}");
    ModifyPluginState(new PluginStateEntry("Configuration",
        $"Invalid configuration: {error}") { IsWarning = true });
    return CreateDefaultConfiguration();
}

ModifyPluginState(new PluginStateEntry("Configuration", string.Empty));
```

`LoadConfiguration` runs this validation when the plugin starts and when `SpecificConfiguration` changes. A validation failure is logged and reported through `ModifyPluginState()`, and the plugin continues with the default configuration.

## Secrets and sensitive data

> [!WARNING]
> Do not store passwords or API keys in `SpecificConfiguration`. SDK clients that can access the plugin role can read this string. Store credentials as `RestrictedConfiguration` private values.

The following example keeps ordinary settings in `SpecificConfiguration` and retrieves the password from a private value:

```csharp
// Do not put a password in SpecificConfiguration.
public class BadPluginConfig
{
    public string ServerUrl { get; set; }
    public string Password { get; set; }
}

// Retrieve the password from a restricted private value.
protected override void OnPluginLoaded()
{
    // Load non-sensitive config from SpecificConfiguration
    var config = LoadConfiguration();
    
    // Load credentials from RestrictedConfiguration
    var role = Engine.GetEntity<Role>(PluginGuid);
    if (role.RestrictedConfiguration.TryGetPrivateValue("Password", out SecureString securePassword))
    {
        try
        {
            InitializeConnection(config.ServerUrl, SecureStringToString(securePassword));
        }
        finally
        {
            securePassword.Dispose();
        }
    }
}
```

For the private-value access rules and the `SecureStringToString` helper, see [Plugin SDK Restricted Configuration](plugin-sdk-restricted-configuration).

### Configuration storage comparison

| Storage | Use it for | Value type | Read access | Change access |
|---|---|---|---|---|
| `SpecificConfiguration` | Ordinary role settings | `string` | SDK callers with access to the role | SDK callers with write access to the role |
| `RestrictedConfiguration.AdminConfigXml` | Administrator-managed settings consumed by the plugin | `string` | The owning plugin and administrators with access to the role | The owning plugin and administrators with write access to the role |
| `RestrictedConfiguration` private values | Credentials | `SecureString` | The owning plugin | The owning plugin and SDK callers authorized to edit the role |

Store ordinary settings in `SpecificConfiguration`. Store credentials in `RestrictedConfiguration` private values by using `TryGetPrivateValue()` and `SetPrivateValue()`.

## Configuration migration

Use `PluginConfig.SchemaVersion` to identify the serialized configuration schema. A configuration created before this property was added deserializes with the default integer value of `0`. Set `SchemaVersion` to the current schema value when creating new configuration. Maintain a migration path for each earlier schema that can still exist in deployed roles, and log each successful migration:

```csharp
private bool NeedsMigration(PluginConfig config)
{
    return config.SchemaVersion < 2;
}

private PluginConfig MigrateConfiguration(PluginConfig config)
{
    if (config.SchemaVersion < 2)
    {
        if (config.Timeout == TimeSpan.Zero)
        {
            config.Timeout = TimeSpan.FromSeconds(10);
        }

        config.SchemaVersion = 2;
    }

    return config;
}
```

Process serialized configuration in `LoadConfiguration` in this order:

1. Deserialize the value and reject a `null` result.
2. Migrate an older schema in memory.
3. Validate the migrated configuration.
4. Persist the migrated value only after validation succeeds.
5. Return the configuration for application.

## Configuration UI

A custom configuration page in Config Tool reads and writes `SpecificConfiguration` directly through `Workspace.Sdk`, the `IEngine` used by a `ConfigPage`, the same way the plugin itself reads and writes it through `Engine`. `SpecificConfiguration` is a plain property on the `Role` entity, which the config page already has access to once it resolves the entity in its `Entity` setter, so no request and response round trip through the plugin is involved:

```csharp
protected override void Refresh()
{
    m_configuration.Load(m_role.SpecificConfiguration);
}

protected override void Save()
{
    m_role.SpecificConfiguration = m_configuration.Serialize();
}
```

The plugin detects the change the same way it detects any other edit made in Config Tool: through the `FieldsChanged` event, shown in [Monitoring configuration changes](#monitoring-configuration-changes) above.

For the full `ConfigPage` implementation, including the `Entity` setter that resolves `m_role` and the `RoleConfiguration` serialization helper, see [Configuring plugin roles](workspace-sdk-config-pages#configuring-plugin-roles).

## See also

- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture, lifecycle, and components.
- [Plugin SDK lifecycle](plugin-sdk-lifecycle): Plugin initialization, startup, and disposal phases.
- [Workspace SDK config pages](workspace-sdk-config-pages): Building the Config Tool page that reads and writes this configuration.
- [Plugin SDK Restricted Configuration](plugin-sdk-restricted-configuration): Storing credentials and other sensitive values.
- [About transactions](platform-sdk-transactions): Batching multiple entity operations into one request.
