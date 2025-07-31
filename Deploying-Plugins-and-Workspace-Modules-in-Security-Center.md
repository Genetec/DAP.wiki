This guide describes how to deploy plugins (custom roles) and workspace modules (client-side extensions) in Genetec Security Center.

## Security Center 5.13 and Later

Starting from version 5.13, plugins and workspace modules are now registered using XML configuration files, replacing the Windows Registry used in older versions.

This file-based registration approach simplifies deployment by removing the need for administrative access to modify registry keys and improves reliability by allowing Security Center to monitor the configuration folder directly.

### Registration Directory

All registration files must be placed in:

```
\ProgramData\Genetec Security Center\PluginInstallations\Plugins\
```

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

* If `<ServerModule>` is defined, the system treats the registration as a plugin (custom role).
* If only `<ClientModule>` is defined, it is treated as a workspace module.

Both types can coexist in the same Security Center deployment.

### XML Configuration Examples

**Plugin with separate server and client assemblies:**

```xml
<PluginInstallationEntry>
  <Enabled>true</Enabled>
  <ServerModule>C:\Program Files\Genetec\Plugins\CardSync\CardSync.Server.dll</ServerModule>
  <ClientModule>C:\Program Files\Genetec\Plugins\CardSync\CardSync.UI.dll</ClientModule>
  <AddFoldersToAssemblyProbe>true</AddFoldersToAssemblyProbe>
</PluginInstallationEntry>
```

**Workspace module (client-only):**

```xml
<PluginInstallationEntry>
  <Enabled>true</Enabled>
  <ClientModule>C:\Program Files\Genetec\Plugins\MyMonitor\MyMonitor.dll</ClientModule>
  <AddFoldersToAssemblyProbe>true</AddFoldersToAssemblyProbe>
</PluginInstallationEntry>
```

**Plugin using a single DLL for both roles:**

```xml
<PluginInstallationEntry>
  <Enabled>true</Enabled>
  <ServerModule>C:\Program Files\Genetec\Plugins\UnifiedBridge\UnifiedBridge.dll</ServerModule>
  <ClientModule>C:\Program Files\Genetec\Plugins\UnifiedBridge\UnifiedBridge.dll</ClientModule>
  <AddFoldersToAssemblyProbe>true</AddFoldersToAssemblyProbe>
</PluginInstallationEntry>
```

### Registration Rules

* The file must have a `.Plugin.xml` extension. If the extension is missing or different, Security Center will ignore the file completely. The plugin or module will not be loaded.
* The filename can be anything, but it must be unique. Two XML files with the same name will conflict. However, the filename does not affect the plugin's identity or behavior.
* Every path inside the XML file must be an absolute path. If you use a relative path, Security Center will not resolve it and the plugin will not be loaded.
* Place the XML file directly in the following folder:

  ```
  C:\ProgramData\Genetec Security Center\PluginInstallations\Plugins\
  ```

  If you place it in a subfolder, Security Center will not detect it.
* Set `<AddFoldersToAssemblyProbe>true</AddFoldersToAssemblyProbe>` if your plugin or module uses other DLLs located in the same folder. If you omit this line or set it to false, and your main DLL has dependencies in the same directory, the plugin will not load.
* If both `<ServerModule>` and `<ClientModule>` are declared, both DLLs will be loaded. If one of the paths is invalid or the DLL is missing, the corresponding component will fail silently.
* If `<ServerModule>` is declared, Security Center will register a plugin type. If the DLL cannot be loaded or does not contain a valid plugin class, the plugin will not appear in the UI.
* If `<ClientModule>` is declared, the client extension will be loaded when Security Desk or Config Tool starts. If the DLL is invalid or missing, the module will not be available.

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

### Notes

* The 64-bit registry takes precedence over the 32 bit registry.
* Security Center must be restarted after making changes to the registry.
* Administrator privileges are required to edit the registry.
---

### How to Confirm That a Plugin or Workspace Module Is Registered and Loaded

#### For plugins

To verify that your plugin is registered and loaded:

1. Open **Config Tool**.
2. Navigate to the **Plugins** task.
3. Select an entity or partition, then click **Add an entity**, and choose **Plugin**.
4. The list of available plugin types is populated from all plugin DLLs that were successfully loaded.
5. If your plugin does not appear in the list, it was not loaded. This may indicate a missing or invalid XML file, an incorrect DLL path, or a load failure.


### How Assembly Resolution Works and When to Use `AddFoldersToAssemblyProbe`

When Security Center loads a plugin or workspace module, it attempts to resolve all referenced assemblies used by the DLL. By default, the runtime only searches the application’s base directory and the Global Assembly Cache (GAC).

If your plugin depends on additional DLLs that are not located in those locations, they will not be found unless you enable probing.

Set `<AddFoldersToAssemblyProbe>true</AddFoldersToAssemblyProbe>` to instruct the runtime to search the same folder as your plugin or module DLL. This setting is not recursive and does not scan subfolders.

If this setting is not enabled, any local dependencies will not be resolved, and the plugin will not load.

### How Plugin Identity Is Determined

When Security Center loads a plugin DLL, it looks for classes that meet the following criteria:

* The class inherits from `Genetec.Sdk.Plugin.Plugin`.
* The class is decorated with the `[PluginPropertyAttribute]`.

The `PluginPropertyAttribute` specifies the `PluginDescriptor` type, which must point to a class that inherits from `PluginDescriptor`.

The platform uses two fields from `PluginDescriptor`:

* `PluginGuid`: This is the plugin’s unique identity. It must be different for every plugin. If two plugins return the same GUID, loading behavior is undefined.
* `Name`: This is the plugin’s display name shown in the Config Tool plugin selection list.

The XML filename has no effect on identity. It is only used to register the DLL’s location.

#### Check Installed Workspace Components

1. Open **Config Tool or Security Desk > About > Installed Components**.
2. If your <ClientModule> DLL is listed, the platform has loaded it successfully.
3. If it is missing, the DLL was not loaded due to a missing XML file, an invalid path, or a dependency resolution failure.

## Frequently Asked Questions (FAQ)

**Do I need to restart Security Center after modifying an XML file?**
No. A service restart is not required when deploying or modifying `.Plugin.xml` files. The Directory service continuously monitors the folder `C:\ProgramData\Genetec Security Center\PluginInstallations\Plugins\`. If you add a new file, remove an existing one, or modify the content of an XML file, the change will be detected automatically. The Directory will reload the plugin or module within a few seconds. There is no need to restart the Genetec Server service unless the DLL is currently in use and you are attempting to overwrite it.

**Can I use a relative path in the XML file?**
No. You must always use a full absolute path for both `<ServerModule>` and `<ClientModule>`. Relative paths such as `.\MyPlugin.dll` or `Plugins\MyPlugin.dll` will not be resolved. If the path is invalid, the system will silently skip the component.

**What happens if the DLL path in the XML file is invalid or the DLL file is missing?**
If the DLL file does not exist at the specified path, or if the file is corrupted or incomplete, the system will not load it. This applies independently to the server and client components. For example, if the `<ServerModule>` path is valid and the DLL loads correctly, but the `<ClientModule>` path is wrong, only the server component will load. The failure of one does not block the other. Security Center does not show a warning, notification, or dialog when this happens. The component simply will not appear in the UI, and the DLL will not be listed in the **Installed Components** panel.

**Can one DLL be used for both server and client components?**
Yes. It is valid to use the same DLL path in both the `<ServerModule>` and `<ClientModule>` fields. In this case, the DLL must contain both the plugin logic (a class inheriting from `Genetec.Sdk.Plugin.Plugin`) and the workspace logic (a class inheriting from `Genetec.Sdk.Workspace.Modules.Module`). Security Center will load the same file in both server and client processes. This approach is useful for simple or unified deployments, but you must ensure that the file is deployed to both the server and the client machines if both components are being used.

**What happens if I leave out `<AddFoldersToAssemblyProbe>`?**
If your DLL depends on other assemblies located in the same folder, and you do not include the `<AddFoldersToAssemblyProbe>` element or set it to `false`, the platform will not resolve those dependencies. It will attempt to resolve assemblies only from the base application directory and the Global Assembly Cache (GAC). If the required dependencies are not found in these locations, the plugin or module will fail to load. The failure is silent, no error will appear in the Config Tool or Security Desk interface.

**Can I still use the Windows Registry to register plugins in version 5.13 or later?**
Only if the `.Plugin.xml` file does not exist. If no XML file is found in the expected folder, Security Center will fall back to the legacy registry method. Once a `.Plugin.xml` file is detected, the registry is completely ignored for that plugin. Changes to the registry will have no effect. Security Center does not merge information from both sources. It uses one or the other, depending on which is present.

**What happens if I create both a registry entry and an XML file for the same plugin?**
The XML file takes precedence. Security Center will ignore the registry key entirely if a valid `.Plugin.xml` file exists in the plugin installations folder. This applies even if the registry key contains correct paths and values. You cannot override or extend an XML configuration using the registry. Only one method is active, and XML overrides the registry.

**Can I use a custom assembly resolver instead of AddFoldersToAssemblyProbe?**
Yes. Plugins may use a static assembly resolver to load dependencies manually. However, you must ensure the resolver is registered before any plugin logic executes.