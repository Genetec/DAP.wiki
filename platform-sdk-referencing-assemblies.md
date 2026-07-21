# Referencing SDK assemblies

Security Center SDK projects reference SDK assemblies from the installed SDK at compile time. External applications resolve those assemblies from an SDK or Security Center installation at runtime. This page explains how to configure project references, disable Copy Local, and initialize an assembly resolver for external applications.

## Compile-time references

At compile time, reference each documented SDK assembly that provides types used by your integration. The main Platform SDK assembly is `Genetec.Sdk.dll`. The same pattern applies to the other SDK assemblies, such as `Genetec.Sdk.Media.dll` for the Media SDK. These assemblies are installed as part of the **Security Center SDK**, and the installer automatically creates two environment variables:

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

The `<Private>False</Private>` setting sets the **Copy Local** reference property to `False` in Visual Studio.

The .NET 8 SDK assemblies are built for `net8.0-windows`, so reference them from a `net8.0-windows` project; a plain `net8.0` project cannot use them.

## Disable Copy Local

Setting Copy Local to `False` prevents MSBuild from copying the referenced SDK assemblies into the build output. External applications must load the SDK assemblies installed on the target machine instead of deploying the assemblies used at compile time. This also prevents SDK binaries from being included in the application's deployment package.

## Runtime assembly resolution

External applications must **not include or redistribute the `Genetec.Sdk.*.dll` files** in their output or deployment folders. Instead, the **Security Center SDK must be properly installed on every target machine using the official installer**, or your application can use the SDK assemblies already included with the Security Center installation if Security Center is present.

On a machine where Security Center is already installed, there is no need to also install the separate SDK package just to run an integration. Your application can resolve and load the SDK assemblies directly from the Security Center installation folder if needed.

The SDK installer places all required SDK assemblies and dependencies under:  
`C:\Program Files (x86)\Genetec Security Center 5.XX SDK` (where `XX` is the version).

The SDK installer also sets these environment variables:

- `GSC_SDK` for .NET Framework
- `GSC_SDK_CORE` for .NET 8, pointing to the `net8.0-windows` subfolder

The SDK and Security Center installers write version keys under these registry paths:

- `HKLM\SOFTWARE\Genetec\Security Center\{version}`
- `HKLM\SOFTWARE\WOW6432Node\Genetec\Security Center\{version}`

Under each `{version}` key, read `Installation Path` to locate the SDK folder. If that value is not present, read `InstallDir` to locate the Security Center installation folder. Check both registry paths because some installations write the version keys only under `WOW6432Node`.

Because the SDK assemblies are not copied into your application's output directory, the .NET runtime will not find them by default. To ensure the assemblies are located and loaded properly at runtime, your application must implement a **custom assembly resolver**.

Your assembly resolver should use the environment variables and registry keys set by the SDK installer (or by the Security Center installer) to determine the correct SDK path at runtime. The sample resolvers first use the framework-specific environment variable when it points to an existing directory. If that directory is unavailable, they inspect both registry locations in descending version order and use the newest installation that contains a compatible SDK folder.

Genetec provides sample implementations of these resolvers for both supported frameworks:

- [.NET Framework sample resolver](https://github.com/Genetec/DAP/blob/main/Samples/Shared/SdkResolverNetFramework.cs): Uses `AppDomain.CurrentDomain.AssemblyResolve`
- [.NET 8 sample resolver](https://github.com/Genetec/DAP/blob/main/Samples/Shared/SdkResolverNetCoreApp.cs): Uses `AssemblyLoadContext.Default.Resolving`

The .NET Framework sample resolver sets `Environment.CurrentDirectory` to the resolved SDK folder. After initialization, use `AppContext.BaseDirectory` when constructing paths relative to the application directory.

For .NET 8 applications, use the .NET 8 sample resolver as the starting point. It does more than load the SDK assemblies by name: it reads the `.deps.json` files beside the SDK assemblies, resolves dependency assemblies from the SDK folder first, and then checks the NuGet package cache when needed. Deploy your application's non-SDK dependencies with your application; only the Genetec SDK assemblies should remain `CopyLocal=False`.

Initialize the resolver from startup code that does not reference SDK types, before constructing or invoking any type that does. This ensures that the resolver is registered before the runtime attempts to load an SDK assembly.

> [!NOTE]
> Plugins are hosted by Security Center's server-side plugin host, and Workspace modules are hosted by Security Desk or Config Tool. In both cases the host loads the SDK assemblies already included with Security Center, so they do not require a separate SDK installation or a custom assembly resolver for SDK assemblies.

## Runtime version compatibility

The SDK assemblies loaded at runtime can be newer than those used at compile time. Test the integration with every target Security Center version. For the distinction between assembly compatibility and Security Center client-server backward compatibility, see [About SDK compatibility](platform-sdk-compatibility).

## Assembly reference checklist

For all integrations:

1. Reference only the documented SDK assemblies required by the integration.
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
