# Migrating a Platform SDK application to modern .NET

Update the application's target framework, SDK references, dependencies, and runtime assembly resolution.

For server-side role plugins, see [Migrating from .NET Framework to .NET](plugin-sdk-net8#migrating-from-net-framework-to-net).

## Checking application dependencies

Review the target frameworks and dependencies of the projects referenced by your application. If the application uses the Media SDK, choose where its media operations will run before changing the application's target framework.

## Applications that use the Media SDK

The Media SDK requires .NET Framework. Changing assembly references or adding an assembly resolver does not enable modern .NET support.

Choose an approach based on the media operations your application needs:

| Requirement | Migration approach |
|-------------|--------------------|
| Keep Media SDK operations in the application's process | Keep the application on .NET Framework. |
| Move integration logic to modern .NET while retaining Media SDK operations | Move Media SDK operations into a separate .NET Framework application and exchange commands and results between the applications. |
| Display video inside a modern .NET desktop application | Evaluate Genetec Web Player (GWP) through WebView2 and Media Gateway, as described below. |

### Separating Media SDK operations into another process

Process separation requires changes to your application design. The modern .NET application manages integration logic and sends requests to a .NET Framework application that performs Media SDK operations.

Choose a communication mechanism for your deployment:

| Communication method | When to use it | What to implement |
|-----------|--------------|-------------------------------|
| Named pipes | Two applications on the same Windows machine that exchange commands and progress updates | Define request and response messages, restrict access to the pipe, and handle disconnections. |
| HTTP API | Applications on the same machine or different machines | Implement endpoints, authentication, timeouts, and a way to retrieve progress. Protect network connections with HTTPS. |
| Command-line helper | One operation per invocation, such as exporting a recording | Start the helper for the operation, read its output and exit code, and define cancellation behavior. |

For .NET pipe examples, see [Pipe operations in .NET](https://learn.microsoft.com/en-us/dotnet/standard/io/pipe-operations) on Microsoft Learn.

To separate the operations:

1. Move the Media SDK references and operations into a .NET Framework executable. For interactive playback, this application creates and displays the player window.
2. Define messages using data such as camera GUIDs, timestamps, operation IDs, and output paths. Keep `Engine`, entity instances, and Media SDK controls inside the process that creates them.
3. Configure the .NET Framework application to establish its own Security Center connection for operations that require one. Each process must log on separately. Keep credentials out of command-line arguments.
4. Implement requests, progress updates, completion results, errors, and cancellation. For example, an export request identifies a camera and time range; its result identifies the completed file or the reason for failure.
5. If the applications run on different machines, define how the requesting application retrieves exported files. An output path identifies a file on the machine that performs the export.
6. Define which application starts and stops the .NET Framework process. Decide whether to cancel or continue an operation if the requesting application exits or disconnects, and how to report failure if the .NET Framework process exits.
7. Test both applications together using the Windows accounts, SDK installations, and dependencies used in deployment. Test what happens when logon fails, an operation is canceled, or a process shuts down.

### Displaying video in a modern .NET application

The Media SDK `MediaPlayer` control requires .NET Framework. Hosting it directly as a control in a modern .NET application is not supported. A separate .NET Framework application can display the player and receive playback commands. Sending commands between processes does not embed the control in the modern .NET user interface.

For video within a modern .NET desktop window, evaluate Genetec Web Player in a WebView2 control. The [GWP desktop player sample](https://github.com/Genetec/DAP/tree/main/Samples/Genetec%20Web%20Player/GwpDesktopPlayerSample) targets `net8.0-windows`. It hosts an HTML player page in WebView2 and loads `gwp.js` from Media Gateway.

GWP displays video through Media Gateway and uses its own API. Before replacing `MediaPlayer`, check that GWP supports the playback features your application uses. Review the [GWP features](gwp-developer-guide#features), [prerequisites](gwp-developer-guide#prerequisites), and [limitations](gwp-developer-guide#limitations).

Implement the playback commands and user interface interactions with GWP, and test them with the Media Gateway used in deployment.

## Updating the application project

Make these changes in the application's `.csproj` file:

1. Set a Windows-specific target framework for the standalone application. For a .NET 10 application, use `net10.0-windows`.

2. Change the Genetec SDK references from the .NET Framework assemblies to the modern .NET assemblies. Use `$(GSC_SDK_CORE)` in the reference paths.

3. Keep `CopyLocal=False` for Genetec SDK assemblies.

4. Review the application's non-SDK package references. Update packages that cannot be used with the new application target, and resolve assembly-version conflict warnings.

   If `Genetec.Sdk.deps.json` in the installed `net10.0-windows` SDK folder lists `System.Runtime.Serialization.Formatters`, add a `PackageReference` for the listed version in the executable project's `.csproj` and publish the package with the application. In the same project, set `EnableUnsafeBinaryFormatterSerialization` to `true` for SDK compatibility. Do not use `BinaryFormatter` to deserialize application input. For the project XML, see [Starting an ASP.NET Core application](platform-sdk-aspnet-hosting#starting-an-aspnet-core-application).

   Even if the SDK folder contains the matching DLL, .NET can give the shared-framework copy precedence when the resolver loads by path. For more information, see [Default probing](https://learn.microsoft.com/en-us/dotnet/core/dependency-loading/default-probing) on Microsoft Learn.

5. Build the application and correct compilation errors before testing its connection to Security Center.

A `net10.0-windows` application can reference SDK assemblies built for `net8.0-windows`. Migrating the application does not require every referenced assembly to target .NET 10.

## Updating runtime assembly resolution

Replace the .NET Framework SDK resolver with the modern .NET sample resolver. For the resolver links, see [Runtime assembly resolution](platform-sdk-referencing-assemblies#runtime-assembly-resolution).

Initialize the resolver before executing code that references SDK types. Resolve Genetec SDK assemblies from the installation on the deployment machine, and deploy the application's non-SDK dependencies with the application.

## Validating the migrated application

Test the connection and integration operations after deployment:

1. Run the application on the deployment machine with the dependencies included in its installation package.

2. Confirm that `LogOnAsync` returns `ConnectionStateCode.Success`. Successful compilation or creation of an `Engine` instance does not establish that logon works.

3. Test the operations your integration performs, including entity reads, updates, and event subscriptions.

4. Verify logoff and application shutdown.

5. For a Windows service, repeat the tests with the service running under its configured Windows account. Verify that the service starts and stops.

If logon returns `LogonAborted`, check whether your application canceled the attempt. Inspect the preceding connection events and errors to identify what prevented connection.

For connection results and cancellation handling, see [Connecting to Security Center](platform-sdk-getting-started).
