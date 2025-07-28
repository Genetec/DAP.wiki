Plugins and workspace modules often rely on additional assemblies beyond the official Genetec SDK libraries. These include third-party libraries or custom-built dependencies that are not part of the Security Center installation.

However, when Security Center loads a plugin or workspace module, it does not automatically scan the module’s directory for these non-SDK assemblies. The .NET runtime will fail to load them unless explicit resolution logic is in place. This is because Security Center does not configure private probing paths for each plugin or module and does not load assemblies unless they are found in predefined locations or manually resolved.

To solve this, you must register an assembly resolver that intercepts load failures and locates the required DLLs manually. The resolver looks for the missing assemblies in the same directory as the plugin or workspace module and loads them dynamically.

If your module depends on such libraries, you must ensure that the resolver is registered early in the module or plugin lifecycle, before any of the dependent types are referenced. A static constructor is typically used to register the resolver class when the plugin or module is first loaded.

Genetec provides a sample implementation of an assembly resolver here:

[https://github.com/Genetec/DAP/blob/main/Samples/Shared/AssemblyResolver.cs](https://github.com/Genetec/DAP/blob/main/Samples/Shared/AssemblyResolver.cs)

### Important Note for Workspace Modules

Security Desk and Config Tool load all workspace modules into the same process. This means all modules share the same AppDomain, and only one version of a given assembly can be loaded. If multiple modules depend on the same DLL but use different versions, this can result in type mismatches or runtime failures. Plugins, on the other hand, each run in a dedicated process and do not share dependencies.

Workspace developers must therefore align versions of shared libraries across all deployed modules to avoid conflicts. There is no isolation at the module level for external dependencies.
