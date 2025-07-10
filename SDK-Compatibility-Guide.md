## SDK Compatibility Guide

### Introduction

Understanding backward compatibility is essential for developing, deploying, and maintaining reliable integrations with Genetec Security Center. This guide clarifies foundational concepts, explains how versioning and compatibility interact in practice, and sets expectations for developers creating either external applications or internal integrations with the SDK.

### Compiled Version, Runtime Version, and Security Center Version

There are three distinct versioning concepts that every developer must understand when working with the Security Center SDK. The compiled version is the version of the SDK referenced by your application or plugin at development time. This determines which APIs your code can use and what signatures are enforced at compile time. The runtime version is the actual version of the SDK assemblies present and loaded when the application is executed. For external applications, this is the version installed on the machine where your application runs. For plugins and Workspace modules, this is the version present in the Security Center environment itself, since these components run in-process as part of the Security Center system. The Security Center version is the installed version of the Security Center platform, which ultimately determines the available SDK runtime and the set of supported features.

### Application Types and Deployment Scenarios

Integrations using the Security Center SDK fall into two categories: external applications and internal integrations. External applications are standalone programs, such as console apps, Windows Services, desktop clients, or web services, that connect to Security Center as external clients. These require the Security Center SDK to be installed on the client machine. The runtime SDK version used by these applications is determined by the installed SDK assemblies, not by the version used at compile time. External applications cannot extend or participate in Security Center’s internal interface extension points such as Workspace or plugins. Internal integrations refer to plugins and Workspace modules that are deployed directly onto the Security Center server or workstation. These run within the same process as Security Center itself, using the exact SDK assemblies bundled with the installed Security Center version. There is no requirement to install a separate SDK for these integrations, and there is no notion of client-server connection. Instead, internal integrations simply load against the runtime SDK provided by the Security Center environment.

### Backward Compatibility: Definition and Scope

In the context of the Security Center SDK, backward compatibility refers strictly to the ability of a Security Center server to accept client connections from external applications using earlier runtime SDK versions. This feature only applies to the scenario where an external application is connecting to Security Center as a client. It is not relevant to internal plugins or Workspace modules. Security Center typically allows backward compatibility for up to three major SDK runtime versions prior to the current system version, but this feature must be explicitly enabled in the Security Center Admin Console. If backward compatibility is not enabled, only clients using the exact same SDK version as the server will be allowed to connect.

### Managing Security Center SDK Assemblies in External Applications

External applications should never include or redistribute the Genetec.Sdk.*.dll files in their output or deployment folders. Instead, the Security Center SDK must be properly installed on every target machine using the official installer, which places all required SDK assemblies and dependencies under `C:\Program Files (x86)\Genetec Security Center 5.XX SDK`, where `XX` is the version. The installer sets the environment variables `GSC_SDK` for .NET Framework and `GSC_SDK_CORE` for .NET 8.0 or higher. The `GSC_SDK_CORE` variable specifically points to the `net8.0-windows` subfolder, such as `C:\Program Files (x86)\Genetec Security Center 5.13 SDK\net8.0-windows`.

The SDK installer also creates registry keys under `HKLM\SOFTWARE\Genetec\Security Center\{version}` and `HKLM\SOFTWARE\WOW6432Node\Genetec\Security Center\{version}` with values identifying the install location. Applications and build scripts can use these variables and registry keys for locating the correct SDK assemblies both at build time and runtime.

To ensure correct assembly binding, external applications must implement dynamic assembly resolution. For .NET Framework, register an event handler for `AppDomain.CurrentDomain.AssemblyResolve`. For .NET 8, use `AssemblyLoadContext.Default.Resolving`. Genetec provides sample implementations of these resolvers, and you can reference these samples for your own applications:  
[View SdkResolver samples on DAP GitHub](https://github.com/Genetec/DAP/tree/main/Samples/Common/SdkResolver)  
This ensures your application will always load the correct, supported SDK assemblies at runtime.

For project file configuration, reference SDK assemblies using MSBuild conditions and hint paths pointing to these environment variables. Here is the recommended configuration:

```
<ItemGroup Condition="'$(TargetFramework)' == 'net481'">
    <Reference Include="Genetec.Sdk">
        <HintPath>$(GSC_SDK)\Genetec.Sdk.dll</HintPath>
        <Private>False</Private>
    </Reference>
</ItemGroup>

<ItemGroup Condition="'$(TargetFramework)' == 'net8.0-windows'">
    <Reference Include="Genetec.Sdk">
        <HintPath>$(GSC_SDK_CORE)\Genetec.Sdk.dll</HintPath>
        <Private>False</Private>
    </Reference>
</ItemGroup>
```

This approach guarantees that the correct SDK version is used for each target framework and that assemblies are never copied locally or deployed with your application.

Multiple SDK versions can be installed on the same machine, including different major versions. For reliability and supportability, always ensure that the correct SDK version is used to build and run each application, and avoid mixing references to different major versions within the same project.

These requirements and assembly resolution patterns apply only to external applications. For plugins and Workspace modules, no separate SDK installation or assembly resolution is necessary, as all dependencies are managed by Security Center itself.

Copying SDK DLLs into your application’s output folder or deployment package is not supported and may result in failures or unpredictable behavior. Always use the installer-based deployment model.

### Practical Example: External Application

Consider an external application that was compiled using SDK 5.8. The compatibility with a Security Center 5.13 server does not depend on the version used at compile time, but entirely on the SDK version available at runtime when the application is executed. If the application is run with the 5.8 runtime SDK assemblies, Security Center 5.13 will recognize the application as a 5.8 client. Security Center 5.13 only supports client connections from runtime SDK versions up to three major releases prior, for example, 5.10 and later, if backward compatibility is enabled. A client using the 5.8 runtime SDK will be refused. If you update the application’s environment so that it runs with SDK 5.13 assemblies, then the application, even though originally compiled with SDK 5.8, will connect as a 5.13 client. As long as there are no breaking changes affecting the APIs used, the application will function correctly with Security Center 5.13. For external applications, it is always the runtime SDK version that determines compatibility, not the compile-time version.

### Practical Example: Workspace Module or Backend Plugin

If a Workspace module or backend plugin is compiled with an older SDK version and then deployed to a Security Center 5.13 system, it is loaded with the SDK assemblies provided by Security Center 5.13. There is no backward compatibility feature or toggle for plugins or Workspace modules. As long as the APIs relied upon by the plugin or module remain present and unchanged in the newer SDK, the integration will run successfully. If there are breaking changes in the SDK, such as removed or modified methods or classes, the plugin or module may fail to load or produce runtime errors. This behavior is governed entirely by the .NET assembly binding model and is not subject to Security Center’s backward compatibility window, which applies only to external client connections.

### Frequently Asked Questions (FAQ)

**Do I need to recompile my external application every time Security Center is upgraded?**  
Not necessarily. If there are no breaking changes in the APIs your application uses and if the application is executed with a compatible runtime SDK version (within the backward compatibility window), it can continue to work. However, thorough testing after each Security Center upgrade is always recommended.

**What determines if my external application can connect to Security Center?**  
Compatibility is determined by the runtime SDK version used when the application runs, not by the version of the SDK used to compile the application. Security Center checks the SDK version of the connecting client at runtime.

**How do I check which runtime SDK version my application is using?**  
The runtime SDK version is determined by the SDK assemblies present on the machine where your application runs. You can inspect the file version of Genetec SDK DLLs in your application's bin directory or use reflection in your code to log the loaded assembly versions.

**Does backward compatibility apply to plugins or Workspace modules?**  
No. The backward compatibility feature in Security Center applies only to external applications that connect as clients. Plugins and Workspace modules are loaded using the SDK assemblies provided by the Security Center installation and must be compatible with the version installed on the system.

**What happens if there are breaking changes between SDK versions?**  
If your code relies on SDK methods, properties, or behaviors that have been removed or changed, your application or plugin may fail to load, throw runtime errors, or behave unexpectedly. Review SDK release notes and test your integrations thoroughly when upgrading.

**How do I enable backward compatibility in Security Center?**  
Backward compatibility must be explicitly enabled by an administrator using the Security Center Admin Console. Only then will the server accept client connections from runtime SDKs up to three major versions behind the current system version.

**Can I use the same plugin or Workspace binary across different Security Center versions?**  
You can, as long as there are no breaking changes in the SDK APIs your code relies on. There is no enforced backward compatibility window for plugins or Workspace modules, so testing on each target version is essential.

**Can I copy the SDK DLLs with my application or integration?**  
No. Copying SDK DLLs with your application is not supported and may not work. You must install the official Security Center SDK on each target machine, use the provided environment variables and registry keys for resolution, and load the assemblies dynamically at runtime as described above.

**What should I do after a Security Center upgrade to ensure my integrations still work?**  
Confirm the runtime SDK versions, review the Security Center release notes for breaking changes, test all integration features, and, for external applications, ensure backward compatibility is enabled if you are using a supported older runtime SDK.

### Key Takeaways

Backward compatibility in Security Center is a runtime feature for external SDK applications, allowing connection from clients up to three major versions behind, provided the feature is enabled in the Admin Console. Compatibility is determined by the runtime SDK version, not the version used at compile time. For plugins and Workspace modules, there is no backward compatibility window. Your integration will work as long as there are no breaking changes in the SDK features your code uses. If a Security Center update introduces breaking changes to those features, your integration may stop working.
Careful version management, verification of runtime environments, and thorough testing remain essential for reliable Security Center integrations.