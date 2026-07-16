# About plugin assembly resolution

Plugins and workspace modules often rely on additional assemblies beyond the official Genetec SDK libraries. These include third-party libraries or custom-built dependencies that are not part of the Security Center installation.

When the runtime identifies the assembly that requested a missing managed dependency, Security Center searches that assembly's directory for a DLL with the requested simple name. Through this resolution path, an adjacent DLL can load even when its version differs from the requested version. Some assembly requests do not identify the requesting assembly.

Set `AddFoldersToAssemblyProbe` to `True` in the module registration. This setting adds the directories of the registered `ClientModule` and `ServerModule` assemblies to an additional probe that does not depend on identifying the requesting assembly. This additional probe loads a DLL only when its complete assembly identity matches the requested identity.

Register a custom assembly resolver when you need custom search or matching behavior, such as loading dependencies from another directory or excluding selected assembly names. The resolver determines how assemblies are matched and where they are searched. For an example, see the [AssemblyResolver sample](https://github.com/Genetec/DAP/blob/main/Samples/Shared/AssemblyResolver.cs) in the DAP repository on GitHub. The sample searches the directory containing it, loads `<name>.dll` by simple name, and skips generated `*.XmlSerializers` assemblies. Register the resolver early in the plugin or module lifecycle, before any dependent types are referenced; a static constructor is the typical place, and calling `AssemblyResolver.Initialize()` there ensures the static constructor runs.

## Avoid dependency conflicts in workspace modules

Security Desk and Config Tool load workspace modules into the same process and AppDomain. Multiple strong-named versions of an assembly can coexist in one AppDomain, but the shared assembly-loading environment can still cause a module to bind to an unexpected version or fail to load.

Align shared dependency versions across deployed workspace modules. Security Center does not provide a separate AppDomain for each workspace module.

## Common questions

Use these answers to resolve common assembly-resolution questions.

### How do plugins and workspace modules load third-party or custom assemblies?

When the runtime identifies the assembly that requested a missing managed dependency, Security Center searches that assembly's directory for a DLL with the requested simple name.

Set `AddFoldersToAssemblyProbe` to `True` in the module registration. This setting adds the directories of the registered `ClientModule` and `ServerModule` assemblies to an additional probe that requires the complete assembly identity to match.

Use a custom resolver when you need another search location or custom matching and exclusion behavior.

### Does this apply to Genetec SDK assemblies?

No. Security Center provides and loads the `Genetec.Sdk.*.dll` assemblies required by plugins and workspace modules. Do not load or override these assemblies manually. This guidance applies only to additional dependencies.

### Where should I place third-party or custom assemblies?

Place non-SDK dependencies in the same directory as the plugin DLL for role integrations or the workspace module DLL for UI integrations.

Set `AddFoldersToAssemblyProbe` to `True` to add that directory to the additional exact-identity probe. A custom resolver searches the locations defined by its implementation.

### Where should I initialize a custom assembly resolver?

When you use the `AssemblyResolver` sample, call its `Initialize()` method from a static constructor in the plugin or workspace module class. This registers the resolver when that class is initialized.

Ensure initialization occurs before code first accesses a dependency that relies on the resolver.

### Can I copy assemblies into the Security Center installation directory?

No. The Genetec installer manages the Security Center installation directory. Files placed there can be deleted or replaced during upgrades, and modifying the directory can result in an unsupported configuration.

### What happens if workspace modules depend on different versions of the same assembly?

Security Desk and Config Tool load workspace modules into the same process and AppDomain. Multiple strong-named versions of an assembly can coexist, but the shared assembly-loading environment can still cause a module to bind to an unexpected version or fail to load.

Align shared dependency versions and test the deployed workspace modules together.

### Does Security Center isolate workspace module dependencies?

Security Center does not provide a separate AppDomain for each workspace module. Coordinate shared dependency versions and test deployed workspace modules together to identify conflicts.

## See also

- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture, lifecycle, and components.
- [Deploying plugins](plugin-sdk-deployment): Plugin packaging, registration, and deployment.
- [Referencing SDK assemblies](platform-sdk-referencing-assemblies): Referencing SDK assemblies and runtime resolution.

