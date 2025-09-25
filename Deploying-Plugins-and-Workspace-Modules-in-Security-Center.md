This guide describes how to deploy plugins (custom roles) and workspace modules (client-side extensions) in Genetec Security Center.

## Security Center 5.13 and Later

Starting from version 5.13, plugins and workspace modules are now registered using XML configuration files, replacing the Windows Registry used in older versions.

This file-based registration approach simplifies deployment by removing the need for administrative access to modify registry keys and improves reliability by allowing Security Center to monitor the configuration folder directly.

**Important:** Registry entries are still supported in 5.13+ for backward compatibility. When Security Center starts, any existing registry entries are **automatically migrated** to XML files. The registry is also monitored for changes during runtime, and new registry entries will automatically create corresponding XML files. However, XML files take precedence - once an XML file exists, registry changes for that plugin are ignored.

### Registration Directory

The location of registration files has changed across Security Center versions:

| Version | Directory |
|---------|-----------|
| 5.13.0 to 5.13.2 | `C:\ProgramData\Genetec Security Center\PluginInstallations\Plugins\` |
| 5.13.3 and later | `C:\Program Files (x86)\Common Files\Genetec System\PluginInstallations\Plugins\` |

**Note:** The location can be customized in `GeneralSettings.gconfig` using the `<PluginInstallation>` setting.

### File Naming Requirements

* Each file must end with `.Plugin.xml`.
* The prefix is arbitrary and does not affect plugin identity.

Examples of valid filenames:

```
MyPlugin.Plugin.xml
CustomReport.Plugin.xml
```

### Plugin vs Workspace Module Registration

Plugins and workspace modules are both registered using the same XML format. However, they serve different purposes and are loaded differently by the Security Center platform.

A plugin is a custom server-side role that performs background tasks, integrations, or logic execution. It includes both a `ServerModule` and optionally a `ClientModule` to expose configuration in Config Tool.

A workspace module is a purely client-side extension. It does not contain any backend logic and runs only inside Security Desk or Config Tool. It is registered using only the `ClientModule` field.

Both types can coexist in the same Security Center deployment.

### XML Configuration Examples

**Plugin with separate server and client assemblies:**

```xml
<PluginInstallation>
  <Version>1</Version>
  <Configuration>
    <Item Key="Enabled" Value="True" />
    <Item Key="ServerModule" Value="C:\Program Files\Genetec\Plugins\CardSync\MyServerModule.dll" />
    <Item Key="ClientModule" Value="C:\Program Files\Genetec\Plugins\CardSync\MyClientModule.dll" />
    <Item Key="AddFoldersToAssemblyProbe" Value="True" />
  </Configuration>
</PluginInstallation>
```

**Workspace module (client-only):**

```xml
<PluginInstallation>
  <Version>1</Version>
  <Configuration>
    <Item Key="Enabled" Value="True" />
    <Item Key="ClientModule" Value="C:\Program Files\Genetec\Plugins\MyMonitor\MyClientModule.dll" />
    <Item Key="AddFoldersToAssemblyProbe" Value="True" />
  </Configuration>
</PluginInstallation>
```

**Plugin using a single DLL for both roles:**

```xml
<PluginInstallation>
  <Version>1</Version>
  <Configuration>
    <Item Key="Enabled" Value="True" />
    <Item Key="ServerModule" Value="C:\Program Files\Genetec\Plugins\UnifiedBridge\MyPlugin.dll" />
    <Item Key="ClientModule" Value="C:\Program Files\Genetec\Plugins\UnifiedBridge\MyPlugin.dll" />
    <Item Key="AddFoldersToAssemblyProbe" Value="True" />
  </Configuration>
</PluginInstallation>
```

* Set `<AddFoldersToAssemblyProbe>true</AddFoldersToAssemblyProbe>` if your plugin or module uses other non-SDK DLLs located in the same folder. If you omit this line or set it to false, and your main DLL has dependencies in the same directory, the plugin will not load.
* If both `<ServerModule>` and `<ClientModule>` are declared, both DLLs will be loaded. If one of the paths is invalid or the DLL is missing, the corresponding component will fail silently. Security Center does not display an error or warning in the user interface.
* If `<ServerModule>` is declared, Security Center will attempt to register a plugin. However, the DLL must contain a valid plugin class for it to be recognized.
* If `<ClientModule>` is declared, the client extension will be loaded when Security Desk or Config Tool starts. If the DLL is invalid or missing, the module will not be available.

### .NET 8 Plugin Deployment (Security Center 5.13)

Starting with Security Center SDK 5.13, plugins can be built targeting .NET 8 for improved performance and modern framework features. .NET 8 plugins use a multi-project architecture to maintain compatibility with existing client applications.

#### .NET 8 Plugin Architecture

.NET 8 plugins require a split architecture because **client applications do not support .NET 8**:

* **Server Module**: Built for .NET 8 and runs in the GenetecPlugin.exe process
* **Client Module**: **Must be built for .NET Framework 4.8.1** and runs in Config Tool/Security Desk
* **Common Assembly**: Multi-targets both frameworks for shared code and interfaces

**Important**: Config Tool and Security Desk continue to run on .NET Framework 4.8.1 and **cannot load .NET 8 assemblies**. This is why .NET 8 plugins require separate client assemblies (Workspace module) built for .NET Framework.

#### XML Configuration for .NET 8 Plugins

**Modern .NET 8 plugin with separate server and client assemblies:**

```xml
<PluginInstallation>
  <Version>1</Version>
  <Configuration>
    <Item Key="Enabled" Value="True" />
    <Item Key="ServerModule" Value="C:\Program Files\Genetec\Plugins\MyPlugin\MyPlugin.Server.dll" />
    <Item Key="ClientModule" Value="C:\Program Files\Genetec\Plugins\MyPlugin\MyPlugin.Client.dll" />
    <Item Key="NetCore" Value="True" />
    <Item Key="AddFoldersToAssemblyProbe" Value="True" />
  </Configuration>
</PluginInstallation>
```

The `NetCore` key with value `True` tells Security Center that **only the server module** is built for .NET 8 and should be loaded in the .NET 8 runtime environment. The client module must still be built for .NET Framework 4.8.1 because Config Tool and Security Desk continue to run on .NET Framework.

## Versions Prior to 5.13

In versions before 5.13, plugins and workspace modules must be registered through the Windows Registry. This method requires administrative permissions.

### Registry Paths

* 64-bit:

  ```
  HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins\
  ```
* 32-bit compatibility:

  ```
  HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Genetec\Security Center\Plugins\
  ```

Each plugin or module must have its own subkey.

### Values

| Name                      | Type                    | Description                                                                             |
| ------------------------- | ----------------------- | --------------------------------------------------------------------------------------- |
| Enabled                   | `REG_SZ`                | Must be `"True"` to enable loading. Any other value disables the entry.                 |
| ServerModule              | `REG_SZ`                | Full absolute path to the server DLL. Required for plugins.                             |
| ClientModule              | `REG_SZ`                | Full absolute path to the client DLL. Required for workspace modules.                   |
| AddFoldersToAssemblyProbe | `REG_SZ` or `REG_DWORD` | Set to `"True"` (string) or `1` (DWORD) if the DLL has dependencies in the same folder. |
| NetCore                   | `REG_SZ` or `REG_DWORD` | Set to `"True"` (string) or `1` (DWORD) for .NET 8 plugins. Requires Security Center 5.13. |

### Example

Key:

```
HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins\MyPlugin
```

Values:

```
Enabled = True
ServerModule = C:\Program Files\Genetec\Plugins\DeviceSync\MyPlugin.Server.dll
ClientModule = C:\Program Files\Genetec\Plugins\DeviceSync\MyPlugin.Client.dll
AddFoldersToAssemblyProbe = True
```

#### .NET 8 Plugin Registry Example

For .NET 8 plugins using multi-project architecture:

Key:
```
HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins\MyNetCorePlugin
```

Values:
```
Enabled = True
ServerModule = C:\Program Files\Genetec\Plugins\MyNetCorePlugin\MyPlugin.Server.dll
ClientModule = C:\Program Files\Genetec\Plugins\MyNetCorePlugin\MyPlugin.Client.dll
NetCore = True
AddFoldersToAssemblyProbe = True
```

The `NetCore = True` value indicates that the server module is built for .NET 8 and should be loaded by the .NET 8 runtime.

### Notes

* The 64-bit registry takes precedence over the 32-bit registry.
* Security Center must be restarted after making changes to the registry.
* Administrator privileges are required to edit the registry.

---

### How to verify that a Plugin or Workspace Module is registered and loaded

#### For plugins

To verify that your plugin is registered and loaded:

1. Open **Config Tool**.
2. Navigate to the **Plugins** task.
3. Click **Add an entity**, and choose **Plugin**.
4. The list of available plugin types is populated from all plugin DLLs that were successfully loaded.
5. If your plugin does not appear in the list, it was not loaded. This may indicate a missing or invalid XML file, an incorrect DLL path, or a load failure.

#### For Workspace modules

To verify that your workspace module is registered and loaded:

1. Open **Config Tool or Security Desk > About > Installed Components**.
2. If your <ClientModule> DLL is listed, the platform has loaded it successfully.
3. If it is missing, the DLL was not loaded due to a missing XML file, an invalid path, or a dependency resolution failure.

### How Assembly Resolution Works and When to Use `AddFoldersToAssemblyProbe`

When Security Center loads a plugin or workspace module, it attempts to resolve all referenced assemblies used by the DLL. By default, the runtime only searches the application’s base directory and the Global Assembly Cache (GAC).

If your plugin depends on additional DLLs that are not located in those locations, they will not be found unless you enable probing.

Set `<AddFoldersToAssemblyProbe>true</AddFoldersToAssemblyProbe>` to instruct the runtime to search the same folder as your plugin or module DLL. This setting is not recursive and does not scan subfolders.

If this setting is not enabled, any local dependencies will not be resolved, and the plugin will not load.

## Plugin Removal

To completely uninstall a plugin or workspace module from Security Center, you must remove all registration artifacts and the plugin binaries.

**Important:** The removal behavior depends on the Security Center version and which artifacts exist.

### Security Center 5.13+ Behavior

* **XML files take precedence** - if an XML file exists, the plugin will load regardless of registry state
* **Automatic recreation** - if you delete only an XML file but leave the registry entry, the XML file will be automatically recreated when Security Center starts
* **Bidirectional sync** - deleting an XML file will also delete the corresponding registry entry to prevent recreation

### Complete Removal Steps

1. **Delete the XML file** from the appropriate directory:
   * 5.13.0 to 5.13.2: `C:\ProgramData\Genetec Security Center\PluginInstallations\Plugins\`
   * 5.13.3+: `C:\Program Files (x86)\Common Files\Genetec System\PluginInstallations\Plugins\`

2. **Delete registry entries** from both locations:
   * `HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins`
   * `HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Genetec\Security Center\Plugins`

3. **Remove the plugin DLLs** from all referenced locations

**Note:** If you remove only the registry entry but leave the XML file, the plugin will continue to load. For complete uninstall, always remove both the XML file and registry entries, as well as the DLLs.

## Deployment Automation

### Recommended Deployment Strategy (5.13+)

For maximum compatibility and reliability, deploy **both** registration methods simultaneously:

1. **Create XML configuration files** in the appropriate directory:
   * 5.13.0 to 5.13.2: `C:\ProgramData\Genetec Security Center\PluginInstallations\Plugins\`
   * 5.13.3+: `C:\Program Files (x86)\Common Files\Genetec System\PluginInstallations\Plugins\`

2. **Create registry entries** for backward compatibility and automatic migration:
   * `HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins`
   * `HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Genetec\Security Center\Plugins`

3. **Deploy plugin DLLs** to their target locations

**Why deploy both methods?**
- XML files provide the primary registration for 5.13+
- Registry entries ensure compatibility with older versions and serve as a backup
- If XML files are deleted, they will be automatically recreated from registry entries
- Deployment scripts don't need version detection logic

### Legacy Deployment (Pre-5.13)

For Security Center versions before 5.13, only registry-based registration is supported.

### .NET 8 Plugin Deployment Considerations

For .NET 8 plugins (Security Center 5.12.2+):
* Include the `NetCore = True` setting in both XML and registry configurations
* Deploy separate .NET 8 server assemblies and .NET Framework 4.8.1 client assemblies
* Ensure Security Center 5.12.2+ is available before attempting .NET 8 plugin deployment

### Troubleshooting Plugin Loading Issues

#### Possible Reasons a Plugin Isn't Listed in the "Creating a Plugin" Dialog Box

* **Missing PluginProperty attribute**: The plugin class must be decorated with `[PluginProperty]` for Security Center to recognize it as a valid plugin.
* **No public default constructor**: The plugin class must expose a public parameterless constructor.
* **Missing or invalid plugin registration**: For version 5.13 and later, an XML file ending with `.Plugin.xml` must exist in `C:\ProgramData\Genetec Security Center\PluginInstallations\Plugins\`. For earlier versions, registration must be present in the registry under `HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins` or `HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Genetec\Security Center\Plugins`.
* **Missing or incorrect plugin DLL**: The server module DLL path does not point to the correct assembly.
* **Missing dependencies**: All dependent assemblies must be resolvable at runtime. See the notes below on proper resolution techniques.
* **Runtime error during plugin initialization**: Exceptions thrown during static construction or initialization can cause silent failures. Enable logging to diagnose.

#### Use Logs to Confirm Plugin Load Failures

Enable the following loggers in the Server Admin Console:

* `Genetec.Platform.Common.Core.PluginInstaller`
* `Genetec.Platform.Common.PluginInstaller`
* `Genetec.Plugin.Role.Services.PluginLoaderService`
* `Genetec.Reflection.PluginsProvider`

See [Running console traces for Security Center](https://techdocs.genetec.com/r/en-US/Working-with-logs-and-traces-for-Security-Center/Running-console-traces-for-Security-Center)

#### Notes on Assembly Resolution

If your plugin depends on other assemblies, either your own assemblies or third parties:

* Set `<AddFoldersToAssemblyProbe Value="True" />` in the plugin XML if your dependencies are deployed in the same folder. This allows Security Center to probe the folder where the plugin resides. Alternatively, register a custom assembly resolver using `AppDomain.CurrentDomain.AssemblyResolve`.
* The resolver must be registered early, ideally in the `static` constructor of your plugin class, before the runtime attempts to load any types from the dependent assemblies. If it is registered too late, resolution will fail.
* You can follow the pattern shown in the DAP sample `AssemblyResolver.cs`.

## Frequently Asked Questions (FAQ)

**Do I need to restart Security Center after modifying an XML file?**
No. A service restart is not required when deploying or modifying `.Plugin.xml` files. The Directory service continuously monitors the folder `C:\ProgramData\Genetec Security Center\PluginInstallations\Plugins\`. If you add a new file, remove an existing one, or modify the content of an XML file, the change will be detected automatically. The Directory will reload the plugin or module within a few seconds. There is no need to restart the Genetec Server service unless the DLL is currently in use and you are attempting to overwrite it.

**Can I use a relative path in the XML file?**
No. You must always use a full absolute path for both `<ServerModule>` and `<ClientModule>`. Relative paths such as `.\MyPlugin.dll` or `Plugins\MyPlugin.dll` will not be resolved. If the path is invalid, the system will silently skip the component.

**What happens if the DLL path in the XML file is invalid or the DLL file is missing?**
If the DLL file does not exist at the specified path, or if the file is corrupted or incomplete, the system will not load it. This applies independently to the server and client components. For example, if the `<ServerModule>` path is valid and the DLL loads correctly, but the `<ClientModule>` path is wrong, only the server component will load. The failure of one does not block the other. Security Center does not display an error or warning in the user interface, and the DLL will not be listed in the **Installed Components** panel.

**Can one DLL be used for both server and client components?**
Yes. It is valid to use the same DLL path in both the `<ServerModule>` and `<ClientModule>` fields. In this case, the DLL must contain both the plugin logic (a class inheriting from `Genetec.Sdk.Plugin.Plugin`) and the workspace logic (a class inheriting from `Genetec.Sdk.Workspace.Modules.Module`). Security Center will load the same file in both server and client processes. This approach is useful for simple or unified deployments, but you must ensure that the file is deployed to both the server and the client machines if both components are being used.

**What happens if I leave out `<AddFoldersToAssemblyProbe>`?**
If your DLL depends on other assemblies located in the same folder, and you do not include the `<AddFoldersToAssemblyProbe>` element or set it to `false`, the platform will not resolve those dependencies. It will attempt to resolve assemblies only from the base application directory and the Global Assembly Cache (GAC). If the required dependencies are not found in these locations, the plugin or module will not load. The failure is silent. Security Center does not display an error or warning in the user interface.

**Can I still use the Windows Registry to register plugins in version 5.13 or later?**
Yes! Registry entries are fully supported for backward compatibility. When Security Center starts, it automatically migrates existing registry entries to XML files. The registry is also monitored during runtime - if you create a new registry entry while Security Center is running, a corresponding XML file will be created automatically. However, once an XML file exists, it takes precedence and registry changes are ignored.

**What happens if I create both a registry entry and an XML file for the same plugin?**
The XML file takes precedence. Security Center will ignore the registry key entirely if a valid `.Plugin.xml` file exists. However, if you delete the XML file, it will be automatically recreated from the registry entry when Security Center starts (if the registry entry still exists).

**How does the automatic migration from registry to XML work?**
When Security Center starts, it scans both registry locations (`HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins` and `HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Genetec\Security Center\Plugins`) and creates XML files for any registry entries that don't already have corresponding XML files. The registry is also monitored during runtime, so new registry entries will trigger automatic XML file creation.

**Can I use a custom assembly resolver instead of AddFoldersToAssemblyProbe?**
Yes. Plugins may use a static assembly resolver to load dependencies manually. However, you must ensure the resolver is registered before any plugin logic executes.

**What happens if I delete a plugin XML file but leave the registry entry?**
If Security Center is not running, the plugin file will be recreated from the registry when the system starts, and the plugin will load normally (assuming the DLL still exists). To fully uninstall a plugin, you must remove both the XML file and the registry entry. If only the registry is deleted and the XML remains, the plugin will still load.
