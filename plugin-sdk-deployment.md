# About plugin deployment

Deploy a plugin by copying its assemblies, dependencies, and certificate to the machines that use them, and then registering the assembly paths with Security Center.

Use the [Security Center 5.14 and later](#security-center-514-and-later) procedure for those deployments. Use the [Security Center 5.13](#security-center-513) procedure when your integration supports 5.13. For project setup, see [Building modern .NET plugins](plugin-sdk-net8).

## Preparing deployment files

Build your solution in Release configuration. Keep the ServerModule output separate from the ClientModule output because they run in different processes and can target different frameworks.

Deploy your own assemblies and non-SDK dependencies. Set `<Private>False</Private>` on Genetec SDK references so these assemblies are not copied to the build output. Security Center supplies the Genetec SDK assemblies at runtime.

Place the plugin's SDK certificate in a `Certificates` subfolder beside the ServerModule assembly. Name the certificate after the fully qualified plugin class name, followed by `.cert`. See [About plugin certificates](plugin-sdk-certificates) for the required naming and folder structure.

## XML registration files

Use XML registration for new deployments on Security Center 5.13 and later. Create registration files on each machine where a component is installed. Paths in a registration file refer to files accessible on that machine.

### XML file locations

Choose the directory for the installed Security Center version:

| Security Center version | Directory |
|-------------------------|-----------|
| 5.13.0 to 5.13.2 | `C:\ProgramData\Genetec Security Center\PluginInstallations\Plugins\` |
| 5.13.3 and later | `C:\Program Files (x86)\Common Files\Genetec System\PluginInstallations\Plugins\` |

### XML file naming

Name each file `REGISTRATION-NAME.Plugin.xml`, replacing `REGISTRATION-NAME` with your plugin's registration name, such as `MyPlugin`. Keep the registration name stable across upgrades. Security Center ignores files that do not end in `.Plugin.xml`.

The examples below use XML schema version 2. Replace the example assembly paths with your deployment paths.

## Security Center 5.14 and later

Deploy the ServerModule on the server that hosts the plugin role. Deploy an optional ClientModule on the workstations that need its custom user interface in Config Tool or Security Desk.

### Registering the ServerModule

1. Create a deployment folder on the server, such as `C:\Program Files\Genetec\Plugins\MyPlugin\`.
2. Copy the ServerModule, its non-SDK dependencies, and its `Certificates` subfolder to that folder.
3. Create `MyPlugin.Plugin.xml` in the XML registration directory on that server, using this configuration:

```xml
<PluginInstallation>
  <Version>2</Version>
  <Configuration>
    <Item Key="Enabled" Value="True" />
    <Item Key="ServerModule" Value="C:\Program Files\Genetec\Plugins\MyPlugin\MyPlugin.ServerModule.dll" />
    <Item Key="NetCore" Value="True" />
    <Item Key="AddFoldersToAssemblyProbe" Value="True" />
  </Configuration>
</PluginInstallation>
```

Set `NetCore=True` when the ServerModule targets modern .NET. Choose its target from the [server-side role plugin compatibility table](plugin-sdk-net8#server-side-role-plugin-compatibility). Security Center 5.14.0 supports .NET 8 role plugins; .NET 10 role hosting requires 5.14.1 or later.

Config Tool retrieves the available plugin list from the selected server. The server registration determines which plugin types appear in the role creation wizard.

### Registering the ClientModule

The ClientModule must target .NET Framework. Complete these steps on each workstation that uses the plugin's custom user interface:

1. Copy the ClientModule and its non-SDK dependencies to a deployment folder on the workstation.
2. Create `MyPlugin.Plugin.xml` in that workstation's XML registration directory:

```xml
<PluginInstallation>
  <Version>2</Version>
  <Configuration>
    <Item Key="Enabled" Value="True" />
    <Item Key="ClientModule" Value="C:\Program Files\Genetec\Plugins\MyPlugin\MyPlugin.ClientModule.dll" />
    <Item Key="AddFoldersToAssemblyProbe" Value="True" />
  </Configuration>
</PluginInstallation>
```

If the same machine hosts the role and runs the client application, include `ServerModule` and `ClientModule` in the same registration file. Keep `NetCore=True` for the modern .NET ServerModule.

If a client module declares a custom privilege for a custom entity, also install that module on the main server so Security Center can perform the privilege check. This requirement is documented as limitation 1537301 in the [Genetec SDK release notes](https://developer.genetec.com/r/en-us/security-center-sdk-release-notes-5.14.1.0/limitations-in-the-security-center-5.14.1.0-sdk?contentId=xRaRqaFZ0eX_TiQpOLOtPQ).

## Security Center 5.13

Modern .NET plugins require a .NET Framework Client assembly for discovery. Install and register this assembly on the server alongside the ServerModule. The server reads the Client assembly and provides the plugin list requested by Config Tool.

### Registering the server components

1. Create a deployment folder on the server hosting the role.
2. Copy the modern .NET ServerModule, its non-SDK dependencies, and its `Certificates` subfolder to that folder.
3. Copy the .NET Framework Client assembly and its non-SDK dependencies to the server. Keep conflicting dependency versions in separate component folders.
4. Create `MyPlugin.Plugin.xml` in the XML registration directory for that server's Security Center version:

```xml
<PluginInstallation>
  <Version>2</Version>
  <Configuration>
    <Item Key="Enabled" Value="True" />
    <Item Key="ServerModule" Value="C:\Program Files\Genetec\Plugins\MyPlugin\Server\MyPlugin.ServerModule.dll" />
    <Item Key="Client" Value="C:\Program Files\Genetec\Plugins\MyPlugin\Client\MyPlugin.Client.dll" />
    <Item Key="NetCore" Value="True" />
    <Item Key="AddFoldersToAssemblyProbe" Value="True" />
  </Configuration>
</PluginInstallation>
```

`Client` identifies the discovery assembly on the server. `ClientModule` identifies a Workspace SDK user interface module. These are separate registration keys, even when a multi-targeted project supplies both components.

### Deploying the user interface on 5.13

Deploy an optional .NET Framework ClientModule on each workstation that needs custom configuration pages, tasks, or tiles. Use the ClientModule registration example above, with the XML directory for the workstation's installed version. The custom-privilege requirement for installation on the main server also applies to 5.13.

### Updating a 5.13 deployment to 5.14 or later

1. Update the server package to use the 5.14+ ServerModule registration.
2. Remove the `Client` key from the registration file.
3. Remove the dedicated discovery assembly only if it is not also used as a ClientModule or dependency.
4. Retain the ClientModule registration on machines that use its user interface.
5. Verify discovery and role startup after the update.

Keep the Client assembly and its registration in packages that must still support Security Center 5.13.

## Windows registry registration

Use registry registration for Security Center 5.12 and earlier. Existing registry-based installers can also register components on later versions, which migrate the entries to XML.

Create a subkey named after the plugin under the registration location used by your installer:

```text
HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins\
HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Genetec\Security Center\Plugins\
```

Register server components on the server and Workspace modules on the machines that load them. Use the same component selection as the version-specific XML instructions.

| Value | Type | Purpose |
|-------|------|---------|
| `Enabled` | `REG_SZ` or `REG_DWORD` | `True` or `1` enables the registration; `False` or `0` disables it |
| `ServerModule` | `REG_SZ` | Absolute path to the plugin role assembly |
| `ClientModule` | `REG_SZ` | Absolute path to the Workspace module assembly |
| `Client` | `REG_SZ` | Absolute path to the .NET Framework discovery assembly for modern .NET plugins on 5.13 |
| `NetCore` | `REG_SZ` or `REG_DWORD` | `True` or `1` selects modern .NET hosting for the ServerModule |
| `AddFoldersToAssemblyProbe` | `REG_SZ` or `REG_DWORD` | `True` or `1` adds component directories to assembly probing |

For example, a .NET Framework server plugin uses these values:

```text
Key: HKEY_LOCAL_MACHINE\SOFTWARE\Genetec\Security Center\Plugins\MyPlugin

Enabled = True
ServerModule = C:\Program Files\Genetec\Plugins\MyPlugin\MyPlugin.dll
AddFoldersToAssemblyProbe = True
```

A .NET Framework assembly that contains both server logic and Workspace components can be registered as both `ServerModule` and `ClientModule` on a machine that uses both. Modern .NET server logic and .NET Framework Workspace components require separate outputs.

## Registry to XML migration

Starting with Security Center 5.13, Security Center converts registry registrations into XML files at startup and monitors new registry entries while running.

An existing XML file takes precedence over the corresponding registry entry. Update the XML file after migration; changing only the registry does not update the active configuration.

Deleting an XML registration while Security Center is running also removes its corresponding registry entry. If you delete only the XML file while Security Center is stopped, a remaining registry entry can recreate the file at startup.

## Assembly paths and dependencies

Use absolute paths, or supported path tokens that expand to absolute paths, for `ServerModule`, `ClientModule`, and `Client`. Security Center does not resolve relative paths against the plugin XML file location or the plugin installation folder. Supported tokens are `%CurrentPath%`, `%ExecPath%`, and .NET `Environment.SpecialFolder` names such as `%ProgramFiles%`, `%ProgramFilesX86%`, and `%CommonApplicationData%`. Example: `%ProgramFiles%\Genetec\Plugins\MyPlugin.dll`. Arbitrary Windows environment variables, such as `%TEMP%` or custom variables, are not expanded.

Set `AddFoldersToAssemblyProbe=True` to add the registered component directories to dependency probing. Keep non-SDK dependencies beside the component that uses them. See [About plugin assembly resolution](plugin-sdk-assembly-resolution) for dependency matching and custom resolver guidance.

An invalid `ServerModule` path prevents the role from loading. The role reports the failure in its diagnostics and retries. Server and client components load independently; successful loading of one does not prove that the other loaded.

## Verifying deployment

Security Center monitors XML registration changes. After creating or updating a registration file, allow time for discovery, and then reopen the role creation wizard to refresh its list.

To verify a server plugin:

1. Open the **Plugins** task in Config Tool.
2. Select **Add an entity** > **Plugin**.
3. Select the server where you installed the server components.
4. Select your plugin from the available types and complete role creation.
5. Check the role's diagnostics and plugin logs to confirm that it loaded and started.

If the plugin is missing, check the `.Plugin.xml` filename, `Enabled` value, assembly paths, and dependencies on the selected server. For modern .NET plugins on 5.13, also check the server's `Client` path. The plugin class must have a public parameterless constructor and a `[PluginProperty]` attribute identifying its descriptor.

To verify a Workspace module, open Config Tool or Security Desk on a workstation where the module is registered and check that its user interface appears. Check the module's `ClientModule` path and dependencies if it does not load.

Registration changes and assembly replacement are different operations. Release a loaded assembly before replacing its file, then restart the application or plugin host that loads it.

## Removing a plugin

Remove the integration's files and registration from each machine where it is deployed:

1. Stop use of the plugin role or close the client application that loads the module.
2. Delete the integration's XML registration file, if present.
3. Remove its registration subkeys from both registry locations, if present, so a remaining entry cannot recreate the XML file.
4. Remove the integration's assemblies, certificate, and dependencies after the host releases them.

Keep files shared with other installed components. Deleting a registration file does not delete the configured role entity in Security Center.

## See also

- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture and components.
- [Plugin SDK lifecycle](plugin-sdk-lifecycle): Plugin initialization, startup, and disposal.
