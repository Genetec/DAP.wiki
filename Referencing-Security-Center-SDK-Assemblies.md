When building a .NET application that integrates with **Genetec Security Center**, it is important to reference the **Security Center SDK assemblies** properly at compile time and ensure they are correctly resolved at runtime. This section explains best practices for referencing the assemblies, why `CopyLocal` must be disabled, and how to configure your application to load the assemblies dynamically at runtime.

## Compile-Time References

At compile time, your project must reference the required `Genetec.Sdk.*.dll` assemblies to enable access to the SDK types and APIs. These assemblies are installed as part of the **Security Center SDK**, and the installer automatically creates two environment variables:

* `GSC_SDK`: points to the SDK installation directory for .NET Framework
* `GSC_SDK_CORE`: points to the SDK installation directory for .NET 8

Instead of hardcoding the paths, use these environment variables in your `.csproj` file. This ensures your project remains portable and does not break if a different version of the SDK is installed or if the SDK is installed in a different directory.

For example:

### .NET Framework 4.8.1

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

---

## Why `CopyLocal` Must Be Set to `False`

When you reference SDK assemblies, **you must not copy them to your application's output directory**. Setting `CopyLocal=False` (or `<Private>False</Private>`) ensures that these assemblies remain where the SDK installer placed them, and they are not redundantly included in your application's deployment.

### Why?

1. **Version Compatibility at Runtime**
   At runtime, your application should load those same assemblies from the SDK or Security Center installation directory on the target machine. This ensures the application uses the version of the SDK that is installed on that system.

2. **Smaller Deployment Footprint**
   Copying and shipping SDK assemblies increases your deployment size and creates maintenance overhead. Leaving CopyLocal=False ensures your deployment package remains lean and avoids including unnecessary files.

---

## Runtime Assembly Resolution

Because the SDK assemblies are not copied to the output directory, the .NET runtime needs a way to locate them when your application starts. By default, the runtime searches only the application base directory and the Global Assembly Cache (GAC). To ensure proper resolution, you need to handle the `AppDomain.AssemblyResolve` event and redirect it to the SDK installation path.

This is done using an **SDK Resolver** class. Below is an outline of how to implement it:

### Sample Resolver for .NET Framework (4.8.1)

```csharp
public static class SdkResolver
{
    private static readonly string s_probingPath = GetProbingPath();

    public static void Initialize()
    {
        AppDomain.CurrentDomain.AssemblyResolve += OnAssemblyResolve;
    }

    private static string GetProbingPath()
    {
        string sdkFolder = Environment.GetEnvironmentVariable("GSC_SDK");

        return Directory.Exists(sdkFolder)
            ? sdkFolder
            : GetInstallationFolders().OrderBy(tuple => tuple.Version).Select(tuple => tuple.Folder).Where(Directory.Exists).LastOrDefault();
    }

    private static IEnumerable<(Version Version, string Folder)> GetInstallationFolders()
    {
        foreach (string root in new[] { @"SOFTWARE\Genetec\Security Center\", @"SOFTWARE\Wow6432Node\Genetec\Security Center\" })
        {
            using RegistryKey key = Registry.LocalMachine.OpenSubKey(root);
            if (key is null)
            {
                continue;
            }

            foreach (string name in key.GetSubKeyNames())
            {
                if (Version.TryParse(name, out Version version))
                {
                    using RegistryKey subKey = key.OpenSubKey(name);
                    if (subKey is null)
                    {
                        continue;
                    }

                    if (subKey.GetValue("Installation Path") is string path) //SDK installation PATH
                    {
                        yield return (version, path);
                    }
                    else if (subKey.GetValue("InstallDir") is string dir) //Security Center installation PATH
                    {
                        yield return (version, dir);
                    }
                }
            }
        }
    }

    private static Assembly OnAssemblyResolve(object sender, ResolveEventArgs args)
    {
        foreach (var assemblyFile in GetAssemblyPaths(s_probingPath, args.Name).Where(File.Exists))
        {
            try
            {
                return Assembly.LoadFile(assemblyFile);
            }
            catch
            {
                // Continue to the next file if loading fails
            }
        }

        return null;
    }

    private static IEnumerable<string> GetAssemblyPaths(string probingPath, string assemblyName)
    {
        var parsedAssemblyName = new AssemblyName(assemblyName);
        yield return Path.Combine(probingPath, $"{parsedAssemblyName.Name}.dll");
        yield return Path.Combine(probingPath, $"{parsedAssemblyName.Name}.exe");
    }
}
```

### Sample Resolver for .NET 8

```csharp
public static class SdkResolver
{
    private static readonly string s_probingPath = GetProbingPath();
    private static readonly AssemblyDependencyResolver s_dependencyResolver = new(Path.Combine(s_probingPath, "Genetec.Sdk.dll"));
    private static readonly ConcurrentDictionary<string, Assembly> s_loadedAssemblies = new();
    private static readonly HashSet<string> s_assemblyResolutionInProgress = new();

    public static void Initialize()
    {
        AssemblyLoadContext.Default.Resolving += OnAssemblyResolve;
    }

    private static Assembly OnAssemblyResolve(AssemblyLoadContext context, AssemblyName assemblyName)
    {
        if (s_loadedAssemblies.TryGetValue(assemblyName.Name, out Assembly loadedAssembly))
        {
            return loadedAssembly; // Assembly already loaded
        }

        if (!s_assemblyResolutionInProgress.Add(assemblyName.Name))
        {
            return null; // Recursive resolution detected
        }

        try
        {
            string assemblyPath = s_dependencyResolver.ResolveAssemblyToPath(assemblyName);
            if (File.Exists(assemblyPath) && TryLoadAssembly(assemblyPath, out Assembly resolveAssembly))
            {
                return resolveAssembly;
            }

            foreach (string assemblyFile in GetAssemblyPaths(s_probingPath, assemblyName).Where(File.Exists))
            {
                if (TryLoadAssembly(assemblyFile, out resolveAssembly))
                {
                    return resolveAssembly;
                }
            }
        }
        finally
        {
            s_assemblyResolutionInProgress.Remove(assemblyName.Name);
        }

        return null;

        bool TryLoadAssembly(string assemblyPath, out Assembly resolveAssembly)
        {
            try
            {
                resolveAssembly = AssemblyLoadContext.Default.LoadFromAssemblyPath(assemblyPath);
                s_loadedAssemblies[assemblyName.Name] = resolveAssembly;
                return true;
            }
            catch (Exception)
            {
            }

            resolveAssembly = default;
            return false;
        }

        static IEnumerable<string> GetAssemblyPaths(string probingPath, AssemblyName assemblyName)
        {
            yield return Path.Combine(probingPath, $"{assemblyName.Name}.dll");
            yield return Path.Combine(probingPath, $"{assemblyName.Name}.exe");
        }
    }

    private static string GetProbingPath()
    {
        string sdkFolder = Environment.GetEnvironmentVariable("GSC_SDK_CORE");

        if (Directory.Exists(sdkFolder))
        {
            return sdkFolder;
        }

        // Get installation folders ordered by version
        var orderedFolders = GetInstallationFolders()
            .OrderByDescending(tuple => tuple.Version)
            .ToList();

        // Try to find folders in order of preference
        foreach (var (_, folder) in orderedFolders)
        {
            // Check for net8.0-windows first
            string net8Path = Path.Combine(folder, "net8.0-windows");
            if (Directory.Exists(net8Path))
            {
                return net8Path;
            }

            // Then check for net6.0-windows
            string net6Path = Path.Combine(folder, "net6.0-windows");
            if (Directory.Exists(net6Path))
            {
                return net6Path;
            }
        }

        // If neither is found, return null or a default path
        return null;
    }

    private static IEnumerable<(Version Version, string Folder)> GetInstallationFolders()
    {
        foreach (string root in new[] { @"SOFTWARE\Genetec\Security Center\", @"SOFTWARE\Wow6432Node\Genetec\Security Center\" })
        {
            using RegistryKey key = Registry.LocalMachine.OpenSubKey(root);
            if (key is null)
            {
                continue;
            }

            foreach (string name in key.GetSubKeyNames())
            {
                if (Version.TryParse(name, out Version version))
                {
                    using RegistryKey subKey = key.OpenSubKey(name);
                    if (subKey is null)
                    {
                        continue;
                    }

                    if (subKey.GetValue("Installation Path") is string path)
                    {
                        yield return (version, path);
                    }
                    else if (subKey.GetValue("InstallDir") is string dir)
                    {
                        yield return (version, dir);
                    }
                }
            }
        }
    }
}
```

You must invoke the appropriate `Initialize()` method early in your application’s startup sequence, before any SDK APIs are used. This ensures that the correct version of the assemblies is loaded at runtime from the SDK directory.

---

## Important Notes

* **Reference Only SDK Assemblies:**
  You must only reference assemblies that are explicitly part of the SDK (`Genetec.Sdk.*.dll`) as documented. Do not reference other DLLs you may find in the Security Center SDK installation directory. These are internal assemblies not intended for external use.

* **Runtime and Compile-Time Versions May Differ:**
  It is expected that the version of the SDK assemblies present on the machine at runtime may be newer than the version you compiled against. The SDK is designed to maintain backward compatibility, so your application continues to work as long as no breaking changes have been introduced in the newer version.

* **Environment Variables:**
  The `GSC_SDK` and `GSC_SDK_CORE` environment variables are automatically created by the SDK installer. You should never hardcode paths.

* **SDK Assemblies Already Included with Security Center:**
  The Security Center installation itself already includes the SDK assemblies, placed in its installation directory. This means that on a machine where Security Center is already installed, there is no need to also install the separate SDK package just to run an integration. Your application can resolve and load the SDK assemblies directly from the Security Center installation folder if needed.

  The Security Center installer also creates registry keys under
  `HKLM\SOFTWARE\Genetec\Security Center\{version}` and
  `HKLM\SOFTWARE\WOW6432Node\Genetec\Security Center\{version}`
  which stores the installation path. Your .NET assembly resolver can use these registry keys as a fallback mechanism to locate the SDK assemblies on machines without the SDK developer package.

---

## Summary

1. At compile time, reference only the `Genetec.Sdk.*.dll` assemblies from the appropriate SDK path using the provided environment variables.
2. Always set `CopyLocal=False` to avoid copying SDK assemblies to your output directory.
3. At runtime, use an assembly resolver to load the SDK assemblies from the installed SDK or Security Center directory.
4. Do not reference non-SDK assemblies from the Security Center installation folder.
5. The runtime may load a higher version of the SDK assemblies than the one you compiled against. This is expected and supported.
