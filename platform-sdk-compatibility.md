# About SDK compatibility

Understanding backward compatibility is essential for developing, deploying, and maintaining reliable integrations with Genetec Security Center. This guide clarifies foundational concepts, explains how versioning and compatibility interact in practice, and sets expectations for developers creating either external applications or internal integrations with the SDK.

## Compiled version, runtime version, and Security Center version

Three distinct versioning concepts apply when you work with the Security Center SDK.

The compiled version is the version of the SDK referenced by your integration at development time. This determines which APIs your code can use and what signatures are enforced at compile time.

The runtime version is the actual version of the SDK assemblies that are present and loaded when the integration is executed. This is the version installed on the server or workstation where your integration runs.

The Security Center version is the installed version of the Security Center platform, which ultimately determines the available SDK runtime and the set of supported features.

## Application types and deployment scenarios

Integrations using the Security Center SDK fall into two categories: external integrations and internal integrations. 

External applications are standalone programs, such as console applications, Windows Services, desktop clients (WPF or Windows Forms), or web applications (ASP.NET), that connect to Security Center as external clients.

These require the Security Center SDK to be installed on the server running the integration. The runtime SDK version used by these integrations is determined by the installed SDK assemblies, not by the version used at compile time.

Internal integrations are plugins (custom Roles) and workspace modules. Plugins are deployed on the Security Center server and hosted by its server-side plugin host; workspace modules are deployed on client workstations and hosted by Security Desk or Config Tool. Either way, the integration uses the SDK assemblies bundled with the installed Security Center version, so you do not need to install a separate SDK. It loads against the runtime SDK provided by its host.

## .NET framework and hosting compatibility

The framework your integration can target depends on where it runs. A standalone application uses its own runtime. A Workspace module uses the runtime of Security Desk or Config Tool.

| Integration component | Runs in | Framework guidance |
|-----------------------|---------|--------------------|
| Standalone Platform SDK application or service | Its own process | Use the .NET Framework SDK assemblies for a .NET Framework application. Use the modern SDK assemblies for a Windows-specific .NET application. |
| Server-side role plugin | Security Center's plugin host | Follow the [server-side role plugin compatibility table](plugin-sdk-net8#server-side-role-plugin-compatibility). |
| Workspace module | Security Desk or Config Tool | Must target .NET Framework. This includes the `ClientModule` assembly that adds pages, tasks, or other client UI extensions. |
| Media SDK application | Its own process | Must target .NET Framework. The Media SDK does not support modern .NET. |

The application target and SDK assembly target do not need to match exactly. A `net10.0-windows` application can reference SDK assemblies built for `net8.0-windows`.

A standalone service can therefore target modern .NET while its accompanying Workspace module retains its .NET Framework target.

Framework compatibility and client-server compatibility are separate requirements. Choosing a compatible .NET target does not change which runtime SDK versions the Security Center server accepts.

For project references and package dependencies, see [Referencing SDK assemblies](platform-sdk-referencing-assemblies).

## Backward compatibility definition and scope

In the context of the Security Center SDK, backward compatibility refers strictly to the ability of a Security Center server to accept client connections from external applications using earlier runtime SDK versions. This feature applies only when an external application connects to Security Center as a client. It is not relevant to plugins or workspace modules. Security Center allows backward compatibility for up to three major SDK runtime versions before the current system version, and backward compatibility is enabled by default. For stronger security, an administrator can restrict or disable it in Server Admin, under the Secure communication section, using the Allow applications starting from version (backward compatibility) list. If the allowed version is set to the server's current version, only clients running the same major version as the server can connect.

Backward-compatible connections reduce Directory performance and are intended only as a temporary measure while you finish upgrading every server and workstation. No part of the system can be more than three major versions apart. To upgrade a system that is four to six major versions behind, upgrade in two stages so that each step stays within the three-version window.

### External application example

Consider an external application that was compiled using SDK 5.8. The compatibility with a Security Center 5.13 server does not depend on the version used at compile time, but entirely on the SDK version available at runtime when the application is executed. 

If the application is run with the 5.8 runtime SDK assemblies, Security Center 5.13 recognizes the application as a 5.8 client. Security Center 5.13 only supports client connections from runtime SDK versions up to three major releases prior, for example, 5.10 and later, if backward compatibility is enabled.

A client using the 5.8 runtime SDK is refused. If you update the application's environment so that it runs with SDK 5.13 assemblies, then the application, even though originally compiled with SDK 5.8, connects as a 5.13 client.

As long as no breaking changes affect the APIs used, the application functions correctly with Security Center 5.13. For external applications, it is always the runtime SDK version that determines compatibility, not the compile-time version.

### Workspace module or plugin example

If a workspace module or plugin is compiled with version 5.8 and then deployed to a Security Center 5.13 system, it is loaded with the SDK assemblies provided by Security Center 5.13. As long as the APIs relied upon by the plugin or module remain present and unchanged in the newer SDK, the integration runs successfully. If the SDK has breaking changes, such as removed or modified methods or classes, the plugin or module may fail to load or produce runtime errors. This behavior is governed entirely by the .NET assembly binding model and is not subject to Security Center's backward compatibility window, which applies only to external client connections.

## API compatibility across SDK versions

The backward compatibility window above governs which client connections a server accepts. A separate question is what happens to your code when it is compiled or loaded with a newer SDK version. Genetec aims to keep the following usage patterns compatible across SDK versions:

- Using documented SDK types and members.
- Creating instances of SDK types.
- Deriving from SDK classes, including abstract classes, and calling or overriding their protected and virtual members.
- Implementing SDK interfaces, with the exception below.

New releases add types and members, so compatibility means that your existing calls keep compiling and behaving the same, not that the assemblies are unchanged.

The exception: do not implement an SDK interface that the SDK itself implements, such as `IEngine` (which `Engine` implements). A new version can add a member to the interface, and your implementing class would then fail to compile.

The following patterns are outside the compatibility aim and can break in any release:

- Reading or invoking members through reflection when the member is not public.
- Extension methods on SDK types. When a later SDK version adds a member with the same signature, your recompiled code calls the SDK member instead of your extension method, without an error. Give extension methods on SDK types a distinctive prefix or suffix to keep their signatures from colliding.

When a member is marked obsolete, the compiler warns when you use it. Migrate off obsolete members, because they can be removed in a later release. Recompiling against a new SDK version surfaces these warnings, together with any compile errors, before you deploy.

## Common questions

Use these questions and answers to validate compatibility decisions during upgrades.

### Do I need to recompile my external application every time Security Center is upgraded?
Not necessarily. If no breaking changes affect the APIs your application uses and if the application is executed with a compatible runtime SDK version (within the backward compatibility window), it can continue to work. However, thorough testing after each Security Center upgrade is always recommended.

### What determines if my external application can connect to Security Center?
Compatibility is determined by the runtime SDK version used when the application runs, not by the version of the SDK used to compile the application. Security Center checks the SDK version of the connecting client at runtime.

### How do I check which runtime SDK version my application is using?
The runtime SDK version is the version of the Genetec SDK assemblies loaded from the installed Security Center SDK on the machine where your application runs. Because the SDK is installed separately and resolved at runtime rather than copied next to your application, read the version from the loaded assembly at runtime through reflection, or check the file version of the resolved SDK assembly. The assembly version reports only the major and minor numbers (for example, `5.14.0.0`), while the file version carries the full build number (for example, `5.14.178.8`). Use the file version when you need the exact patch level.

### Does backward compatibility apply to plugins or workspace modules?
No. The backward compatibility feature in Security Center applies only to external applications that connect as clients. Plugins and workspace modules are loaded using the SDK assemblies provided by the Security Center installation and must be compatible with the version installed on the system.

### What happens if breaking changes occur between SDK versions?
If your code relies on SDK methods, properties, or behaviors that have been removed or changed, your application or plugin may fail to load, throw runtime errors, or behave unexpectedly. Review SDK release notes and test your integrations thoroughly when upgrading.

### How do I configure backward compatibility in Security Center?

Backward compatibility is enabled by default, so no action is required for clients within the supported window to connect. To restrict or change which earlier versions are accepted, an administrator connects to Server Admin on the main server, opens the main server, and in the Secure communication section sets the Allow applications starting from version (backward compatibility) list, then saves. Selecting the server's current version disables backward compatibility; older clients then receive a `Client-server versions are incompatible` error.

### Can I use the same plugin or workspace binary across different Security Center versions?
You can, as long as no breaking changes affect the SDK APIs your code relies on. No enforced backward compatibility window applies to plugins or workspace modules, so testing on each target version is essential.

### Can I copy the SDK DLLs with my application or integration?
No. Copying SDK DLLs with your application is not supported and may not work. You must install the official Security Center SDK on each target machine, use the provided environment variables and registry keys for resolution, and load the assemblies dynamically at runtime as described above.

### What should I do after a Security Center upgrade to ensure my integrations still work?
Confirm the runtime SDK versions, review the Security Center release notes for breaking changes, and test all integration features. For external applications running an older but supported runtime SDK, verify that backward compatibility has not been disabled in Server Admin. After all clients and servers are upgraded, disable backward compatibility for stronger security.

## See also

- [Referencing SDK assemblies](platform-sdk-referencing-assemblies): Referencing SDK assemblies and runtime resolution.
- [SDK certificates](platform-sdk-certificates): SDK certificate fundamentals shared across all SDK families.
