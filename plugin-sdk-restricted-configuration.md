# About plugin restricted configuration

The `RestrictedConfiguration` API provides secure storage for plugin credentials and admin-only configuration. This is separate from `SpecificConfiguration` and has stronger access controls.

## Overview

```text
Role.RestrictedConfiguration
├── AdminConfigXml        (Admin-only XML configuration)
└── Private Values        (Secure credential storage - SecureString)
    ├── SetPrivateValue()
    ├── GetPrivateValue()
    ├── TryGetPrivateValue()
    └── DeletePrivateValue()
```

Key differences from SpecificConfiguration:

| Feature | SpecificConfiguration | RestrictedConfiguration |
|---------|----------------------|------------------------|
| Purpose | General plugin settings | Credentials and admin config |
| Format | String (typically JSON) | XML (AdminConfigXml), SecureString (Private Values) |
| Access | Anyone with role access | Plugin itself or administrators only |
| Storage | Plaintext in database | Plaintext (AdminConfigXml), SecureString (Private Values) |
| Use Case | URLs, timeouts, options | Admin-only settings, passwords, API keys, certificates |

## When to use

Use RestrictedConfiguration for:
- Passwords and API keys
- Authentication tokens
- Certificates and private keys
- Admin-only configuration
- Sensitive connection strings

Use SpecificConfiguration for:
- Server URLs and endpoints
- Polling intervals and timeouts
- Feature flags and options
- Non-sensitive settings
- User-configurable options

## AdminConfigXml

Administrator-only configuration storage.

Storage format: The property stores a plain string, and any format works, JSON included; nothing parses or validates it as XML despite the name. The one thing worth knowing: the string round-trips through `System.Xml.Serialization` internally, which normalizes `\r\n`/`\r` line endings to `\n`. This affects any multi-line content you store here, XML or not, and is not a reason to prefer XML over another format.

### Access Control

Reading AdminConfigXml:
- Plugin itself (running in plugin role context)
- Administrator users

Writing AdminConfigXml:
- Plugin itself (running in plugin role context)
- Administrator users

### Reading AdminConfigXml

```csharp
protected override void OnPluginLoaded()
{
    try
    {
        var role = Engine.GetEntity<Role>(PluginGuid);
        string adminXml = role.RestrictedConfiguration.AdminConfigXml;
        
        if (!string.IsNullOrEmpty(adminXml))
        {
            var adminConfig = DeserializeAdminConfig(adminXml);
            ApplyAdminConfiguration(adminConfig);
        }
    }
    catch (SdkException ex) when (ex.ErrorCode == SdkError.UnsufficientPrivilege)
    {
        // Not plugin or not administrator
        Logger.TraceWarning("Insufficient privilege to read AdminConfigXml");
    }
    catch (SdkException ex) when (ex.ErrorCode == SdkError.NotConnected)
    {
        Logger.TraceError("Engine is not connected");
    }
    catch (SdkException ex) when (ex.ErrorCode == SdkError.InvalidOperation)
    {
        // Can only access AdminConfigXml of Plugin roles
        Logger.TraceError("AdminConfigXml only available for Plugin roles");
    }
}

private AdminConfiguration DeserializeAdminConfig(string xml)
{
    using (var reader = new StringReader(xml))
    {
        var serializer = new XmlSerializer(typeof(AdminConfiguration));
        return (AdminConfiguration)serializer.Deserialize(reader);
    }
}
```

### Writing AdminConfigXml

```csharp
private void UpdateAdminConfiguration(AdminConfiguration adminConfig)
{
    Engine.TransactionManager.ExecuteTransaction(() =>
    {
        var role = Engine.GetEntity<Role>(PluginGuid);

        using (var writer = new StringWriter())
        {
            var serializer = new XmlSerializer(typeof(AdminConfiguration));
            serializer.Serialize(writer, adminConfig);

            role.RestrictedConfiguration.AdminConfigXml = writer.ToString();
        }
    });

    Logger.TraceInformation("Admin configuration updated");
}
```

### AdminConfigXml Example

```csharp
[XmlRoot("AdminConfiguration")]
public class AdminConfiguration
{
    public string LicenseServer { get; set; }
    public bool DebugMode { get; set; }
    public int MaxConcurrentConnections { get; set; }
    public List<string> AllowedIpAddresses { get; set; }
}

// Usage
var adminConfig = new AdminConfiguration
{
    LicenseServer = "license.company.com",
    DebugMode = false,
    MaxConcurrentConnections = 100,
    AllowedIpAddresses = new List<string> { "192.168.1.0/24" }
};

UpdateAdminConfiguration(adminConfig);
```

## Private values (secure credentials)

Private values store credentials as `SecureString` with restricted access.

> [!IMPORTANT]
> The returned `SecureString` is read-only. Always dispose it after use to clear sensitive data from memory.

### Access Control

Reading Private Values:
- Allowed: the plugin itself (verified by GUID match)
- Not allowed: administrators
- Not allowed: other plugins

Writing/Deleting Private Values:
- Allowed: the plugin itself
- Allowed: administrators (but they cannot read the value back)

This allows administrators to SET credentials without being able to READ them.

### Storing Credentials

```csharp
protected override void OnPluginLoaded()
{
    // Check if credentials exist
    var role = Engine.GetEntity<Role>(PluginGuid);
    
    if (!role.RestrictedConfiguration.TryGetPrivateValue("ApiKey", out SecureString apiKey))
    {
        ModifyPluginState(new PluginStateEntry("Configuration",
            "API key not configured") { IsWarning = true });
        return;
    }
    
    try
    {
        // Use the credential
        string apiKeyValue = SecureStringToString(apiKey);
        InitializeApiClient(apiKeyValue);
        
        ModifyPluginState(new PluginStateEntry("Configuration", "API key loaded"));
    }
    finally
    {
        // Always dispose SecureString
        apiKey?.Dispose();
    }
}

private string SecureStringToString(SecureString secureString)
{
    IntPtr ptr = IntPtr.Zero;
    try
    {
        ptr = Marshal.SecureStringToGlobalAllocUnicode(secureString);
        return Marshal.PtrToStringUni(ptr);
    }
    finally
    {
        if (ptr != IntPtr.Zero)
            Marshal.ZeroFreeGlobalAllocUnicode(ptr);
    }
}
```

`TryGetPrivateValue` is not limited to startup: call it any time your plugin needs the value. Whatever tells your plugin the value may have changed, dispose the `SecureString` it hands back once you are done with it, as shown above; that matches the interface's own documented contract.

### Setting credentials from a config page

A config page runs in Config Tool, so it uses `Workspace.Sdk`, not the plugin's own `Engine`. Capture the value as a `SecureString` directly from the UI, a WPF `PasswordBox`'s `SecurePassword`, for example, and set it immediately; do not round-trip it through a plain `string` parameter first, since that defeats the point of keeping it out of ordinary managed memory.

```csharp
private Role m_role;

private void SaveCredentials(SecureString username, SecureString password)
{
    Workspace.Sdk.TransactionManager.ExecuteTransaction(() =>
    {
        IRestrictedConfiguration restrictedConfiguration = m_role.RestrictedConfiguration;
        restrictedConfiguration.SetPrivateValue("Username", username);
        restrictedConfiguration.SetPrivateValue("Password", password);
    });
}
```

Setting the value does not, on its own, tell the running plugin about it in a way it can act on. `SetPrivateValue` raises `FieldsChanged` on every connected client, including the plugin's own `Role` object, through the same mechanism `SpecificConfiguration` uses, but that event only says *something* on the role changed, not which private value, and not even that a private value changed rather than some unrelated field. Reacting to it the way a `SpecificConfiguration` change is normally handled, by unconditionally reloading everything, would mean decrypting and holding every credential in memory on any unrelated role change.

The plugin has to react to that coarse signal itself: reload and compare against the previously held value, as shown in [Complete example: external system integration](#complete-example-external-system-integration) below.

### Deleting Credentials

```csharp
private void ClearCredentials()
{
    Engine.TransactionManager.ExecuteTransaction(() =>
    {
        var role = Engine.GetEntity<Role>(PluginGuid);

        role.RestrictedConfiguration.DeletePrivateValue("Username");
        role.RestrictedConfiguration.DeletePrivateValue("Password");
        role.RestrictedConfiguration.DeletePrivateValue("ApiKey");
    });

    Logger.TraceInformation("Credentials cleared");
}
```

## Complete example: external system integration

```csharp
public class ExternalSystemPlugin : Plugin
{
    private HttpClient m_httpClient;
    private string m_apiKey;
    private Role m_role;

    protected override void OnPluginLoaded()
    {
        m_role = (Role)Engine.GetEntity(PluginGuid);
        m_role.FieldsChanged += OnRoleFieldsChanged;

        ApplyCredentials();
    }

    private void OnRoleFieldsChanged(object sender, FieldsChangedEventArgs e)
    {
        ApplyCredentials();
    }

    private void ApplyCredentials()
    {
        string previousApiKey = m_apiKey;

        if (!LoadCredentials())
        {
            m_httpClient?.Dispose();
            m_httpClient = null;

            ModifyPluginState(new PluginStateEntry("Configuration",
                "Credentials not configured") { IsWarning = true });
            return;
        }

        if (m_apiKey == previousApiKey)
        {
            return;
        }

        // The API key actually changed: rebuild the HTTP client with the new value.
        m_httpClient?.Dispose();
        m_httpClient = new HttpClient();
        m_httpClient.DefaultRequestHeaders.Add("X-API-Key", m_apiKey);

        ModifyPluginState(new PluginStateEntry("Configuration", "Configured"));
    }

    private bool LoadCredentials()
    {
        try
        {
            if (!m_role.RestrictedConfiguration.TryGetPrivateValue("ApiKey", out SecureString apiKey))
            {
                Logger.TraceWarning("API key not found in RestrictedConfiguration");
                return false;
            }
            
            try
            {
                m_apiKey = SecureStringToString(apiKey);
                
                if (string.IsNullOrWhiteSpace(m_apiKey))
                {
                    Logger.TraceError("API key is empty");
                    return false;
                }
                
                return true;
            }
            finally
            {
                apiKey?.Dispose();
            }
        }
        catch (SdkException ex) when (ex.ErrorCode == SdkError.UnsufficientPrivilege)
        {
            Logger.TraceError("Insufficient privilege to read credentials");
            return false;
        }
        catch (Exception ex)
        {
            Logger.TraceError(ex, "Failed to load credentials");
            return false;
        }
    }
    
    private string SecureStringToString(SecureString secureString)
    {
        IntPtr ptr = IntPtr.Zero;
        try
        {
            ptr = Marshal.SecureStringToGlobalAllocUnicode(secureString);
            return Marshal.PtrToStringUni(ptr);
        }
        finally
        {
            if (ptr != IntPtr.Zero)
                Marshal.ZeroFreeGlobalAllocUnicode(ptr);
        }
    }
    
    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            if (m_role is not null)
            {
                m_role.FieldsChanged -= OnRoleFieldsChanged;
            }

            // Clear sensitive data from memory
            m_apiKey = null;
            m_httpClient?.Dispose();
        }
    }
}
```

`m_role.FieldsChanged` fires for any change to the role, not specifically the API key, so `OnRoleFieldsChanged` cannot tell whether the credential itself changed or something else did entirely: an administrator renaming the role, editing its description, or changing any other field on it all raise the same event. Telling those apart needs decrypting the value: `SecureString` exposes no way to compare two values, or even get a stable fingerprint, without exposing the plaintext, and a cheap proxy like `SecureString.Length` is not safe here, since API keys and similar credentials are frequently a fixed length regardless of value, so a same-length rotation would go undetected. `ApplyCredentials` accepts that cost and decrypts on every `FieldsChanged`, but the `previousApiKey` comparison at least avoids the worse one: disposing and rebuilding the `HttpClient`, and disrupting in-flight requests, only when the decrypted value actually changed.

## Error handling

The RestrictedConfiguration API throws SdkException for standard SDK error conditions. Common SdkError values that you should handle are:

- NotConnected: the engine or proxy is not connected.
- InvalidOperation: operation not valid for the target role type (for example, accessing plugin-only features on a non-plugin role).
- UnsufficientPrivilege: caller lacks the required privileges for the operation.
- SdkRequestError: wrapped exceptions and transaction failures.

Guidance:
- Use TryGetPrivateValue when possible to avoid exceptions on missing keys.
- Always check engine connectivity before calling APIs that require a connected engine.
- When running inside a plugin role, many privilege checks are relaxed for the owning plugin; other callers (Config Tool, clients, other roles) will encounter standard privilege errors.

## See also

- [Plugin SDK configuration](plugin-sdk-configuration): Role-level configuration storage and update flow.
- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture, lifecycle, and components.
- [Plugin SDK lifecycle](plugin-sdk-lifecycle): Plugin initialization, startup, and disposal phases.
