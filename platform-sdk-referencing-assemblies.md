# Referencing SDK assemblies

When building a .NET application that integrates with **Genetec Security Center**, it is important to reference the **Security Center SDK assemblies** properly at compile time and ensure they are correctly resolved at runtime. This section explains best practices for referencing the assemblies, why `CopyLocal` must be disabled, and how to configure your application to load the assemblies dynamically at runtime.

## Compile-time references

At compile time, your project must reference the required `Genetec.Sdk.*.dll` assemblies to enable access to the SDK types and APIs. These assemblies are installed as part of the **Security Center SDK**, and the installer automatically creates two environment variables:

- `GSC_SDK`: points to the SDK installation directory for .NET Framework
- `GSC_SDK_CORE`: points to the SDK installation directory for .NET 8

Instead of hardcoding the paths, use these environment variables in your `.csproj` file. This ensures your project remains portable and does not break if a different version of the SDK is installed or if the SDK is installed in a different directory.

For example:

### .NET Framework

```xml
<ItemGroup>
  <Reference Include="Genetec.Sdk">
    <HintPath>$(GSC_SDK)\Genetec.Sdk.dll</HintPath>
    <Private>False</Private>
  </Reference>
</ItemGroup>
```

### .NET 8

```xml
<ItemGroup>
  <Reference Include="Genetec.Sdk">
    <HintPath>$(GSC_SDK_CORE)\Genetec.Sdk.dll</HintPath>
    <Private>False</Private>
  </Reference>
</ItemGroup>
```

The `<Private>False</Private>` setting corresponds to `CopyLocal=False` in Visual Studio.

The .NET 8 SDK assemblies are built for `net8.0-windows`, so reference them from a `net8.0-windows` project; a plain `net8.0` project cannot use them.

## Why `CopyLocal` must be set to `False`

When you reference SDK assemblies, **you must not copy them to your application's output directory**. Setting `CopyLocal=False` (or `<Private>False</Private>`) ensures that these assemblies remain where the SDK installer placed them, and they are not redundantly included in your application's deployment.

### Why?

1. **Version compatibility at runtime.** At runtime, your application should load the assemblies from the SDK or Security Center installation directory on the target machine. This ensures the application uses the version of the SDK that is installed on that system.
2. **Smaller deployment footprint.** Copying and shipping SDK assemblies increases your deployment size and creates maintenance overhead. Leaving `CopyLocal=False` ensures your deployment package remains lean and avoids including unnecessary files.

## Runtime assembly resolution

External applications must **not include or redistribute the `Genetec.Sdk.*.dll` files** in their output or deployment folders. Instead, the **Security Center SDK must be properly installed on every target machine using the official installer**, or your application can use the SDK assemblies already included with the Security Center installation if Security Center is present.

On a machine where Security Center is already installed, there is no need to also install the separate SDK package just to run an integration. Your application can resolve and load the SDK assemblies directly from the Security Center installation folder if needed.

The SDK installer places all required SDK assemblies and dependencies under:  
`C:\Program Files (x86)\Genetec Security Center 5.XX SDK` (where `XX` is the version).

It also sets:
- `GSC_SDK` for .NET Framework
- `GSC_SDK_CORE` for .NET 8 (points specifically to the `net8.0-windows` subfolder)

And writes registry keys identifying the installation path:
- `HKLM\SOFTWARE\Genetec\Security Center\{version}`
- `HKLM\SOFTWARE\WOW6432Node\Genetec\Security Center\{version}`

Under each `{version}` key, read `Installation Path` to locate the SDK folder. If that value is not present, read `InstallDir` to locate the Security Center installation folder. Check both registry paths because some installations write the version keys only under `WOW6432Node`.

Because the SDK assemblies are not copied into your application's output directory, the .NET runtime will not find them by default. To ensure the assemblies are located and loaded properly at runtime, your application must implement a **custom assembly resolver**.

Your assembly resolver should use the environment variables and registry keys set by the SDK installer (or by the Security Center installer) to determine the correct SDK path at runtime.

Genetec provides sample implementations of these resolvers for both supported frameworks:
- [.NET Framework sample resolver](https://github.com/Genetec/DAP/blob/main/Samples/Shared/SdkResolverNetFramework.cs) : uses `AppDomain.CurrentDomain.AssemblyResolve`
- [.NET 8 sample resolver](https://github.com/Genetec/DAP/blob/main/Samples/Shared/SdkResolverNetCoreApp.cs) : uses `AssemblyLoadContext.Default.Resolving`

For .NET 8 applications, use the .NET 8 sample resolver as the starting point. It does more than load the SDK assemblies by name: it reads the `.deps.json` files beside the SDK assemblies, resolves dependency assemblies from the SDK folder first, and then checks the NuGet package cache when needed. Deploy your application's non-SDK dependencies with your application; only the Genetec SDK assemblies should remain `CopyLocal=False`.

You must call the appropriate `Initialize()` method early in your application's startup sequence, **before any SDK APIs are used**, to ensure the correct assemblies are loaded.

> [!NOTE]
> Plugins are hosted by Security Center's server-side plugin host, and Workspace modules are hosted by Security Desk or Config Tool. In both cases the host loads the SDK assemblies already included with Security Center, so they do not require a separate SDK installation or a custom assembly resolver for SDK assemblies.

## Important notes

- **Reference only SDK assemblies.** You must only reference assemblies that are explicitly part of the SDK (`Genetec.Sdk.*.dll`) as documented. Do not reference other DLLs you may find in the Security Center SDK or installation directories. Those DLLs are not part of the supported external SDK surface.
- **Runtime and compile-time versions may differ.** It is expected that the version of the SDK assemblies present on the machine at runtime may be newer than the version you compiled against. The SDK is designed to maintain backward compatibility, so your application continues to work as long as no breaking changes have been introduced in the newer version.
- **Environment variables.** The `GSC_SDK` and `GSC_SDK_CORE` environment variables are automatically created by the SDK installer. You should never hardcode paths.
- **SDK assemblies already included with Security Center.** The Security Center installation itself already includes the SDK assemblies, placed in its installation directory. On a machine where Security Center is installed, there is no need to also install the separate SDK package just to run an integration. Your application can resolve and load the SDK assemblies directly from the Security Center installation folder if needed. The registry keys created by the Security Center installer can also be used by your assembly resolver to locate the correct installation path.
- **Internal integrations.** Plugins are hosted by Security Center's server-side plugin host; Workspace modules are hosted by Security Desk or Config Tool. In both cases the host loads the SDK assemblies bundled with Security Center, so they do not require a separate SDK installation or a custom assembly resolver for SDK assemblies.

## Assembly reference checklist

For all integrations:

1. Reference only documented `Genetec.Sdk.*.dll` assemblies at compile time.
2. Set `CopyLocal=False` so SDK assemblies are not copied to your output directory.
3. Do not reference non-SDK assemblies from the Security Center installation folder.

For external applications:

1. Initialize an assembly resolver early in application startup.
2. Resolve SDK assemblies from the installed SDK path or the Security Center installation path.
3. Expect the runtime SDK version to come from the target machine, not from the version used at compile time.

For plugins and Workspace modules:

1. Do not add a custom resolver for SDK assemblies.
2. Let Security Center load the SDK assemblies bundled with the installed Security Center version.

## See also

- [About SDK compatibility](platform-sdk-compatibility): Backward-compatibility rules between client and server SDK versions.
- [SDK certificates](platform-sdk-certificates): SDK certificate fundamentals shared across all SDK families.
- [About the Platform SDK](platform-sdk-overview): SDK assemblies and the `Engine` class.
