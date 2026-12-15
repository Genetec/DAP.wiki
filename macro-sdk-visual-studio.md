# Writing and compiling Security Center macros in Visual Studio

Build your macro as a C# class library in Visual Studio to check the syntax and assembly references. To deploy the macro, import the C# file into Config Tool. Security Center compiles the file using the assembly references configured on the target system.

## Requirements

To build a macro in Visual Studio, install the following components:

- Visual Studio with the **.NET desktop development** workload
- The .NET Framework 4.8 targeting pack
- The Security Center software development kit (SDK) for the version you target

You can build the class library offline. To create the macro entity in Config Tool, log on as an administrator to a Security Center system with the Macro SDK license.

## .NET Framework and C# compatibility

The target framework determines which .NET libraries you can reference. Visual Studio and Security Center can use different versions of the C# compiler for the same target framework.

| Security Center SDK | Target framework for the class library | Default C# version of the SDK macro compiler |
|---|---|---|
| 5.10, 5.11, and 5.12 | .NET Framework 4.8 | 7.0 |
| 5.13 and 5.14 | .NET Framework 4.8 | 12.0 |

Visual Studio defaults to C# 7.3 for .NET Framework projects. For Security Center 5.10, 5.11, or 5.12, set the project's C# language version to `7.0` so that Visual Studio flags incompatible syntax. For example, C# 7.0 requires `default(Guid)` instead of the `default` literal introduced in C# 7.1.

The macro compiler in Security Center 5.13 and 5.14 accepts C# 12 syntax. Use only language features compatible with .NET Framework 4.8. If you maintain one macro for several releases, use syntax and SDK members available in each release.

For more information about Visual Studio defaults, see [C# language versioning](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/language-versioning) on Microsoft Learn.

## Creating the class library

Use the .NET Framework project template to build the macro without an application entry point.

1. In Visual Studio, click **Create a new project**.
2. Select the C# **Class Library (.NET Framework)** template and click **Next**.
3. Enter a project name and select **.NET Framework 4.8**.
4. Click **Create**.

### Adding SDK references

Select both assemblies from the same SDK installation. If you have multiple versions installed, verify that `GSC_SDK` points to the .NET Framework folder for the SDK version you target.

1. In *Solution Explorer*, right-click **References** and select **Add Reference**.
2. Click **Browse** and open the SDK installation folder.
3. Select `Genetec.Sdk.dll` and `Genetec.Sdk.Scripting.Interfaces.dll`.
4. Click **Add**, and then click **OK**.

`Genetec.Sdk.dll` contains `UserMacro` and the Platform SDK types. `Genetec.Sdk.Scripting.Interfaces.dll` contains the base macro contracts and the `MacroParameters` attribute.

### Setting the C# language version

To restrict the project to C# 7.0:

1. In *Solution Explorer*, right-click the project and select **Unload Project**.
2. Right-click the unloaded project and select **Edit** to open the project file.
3. Add the following element to the first `PropertyGroup` that has no `Condition` attribute:

   ```xml
   <LangVersion>7.0</LangVersion>
   ```

4. Save the project file.
5. Right-click the project and select **Reload Project**.

This setting applies to the Visual Studio build. Config Tool imports the C# file without the project settings.

## Writing the macro class

Keep the macro class and its helper types in one C# file. To add an existing macro file to the project, select **Add** > **Existing Item**.

1. Rename `Class1.cs` or open your existing macro file.
2. Define one public, nonabstract class that derives from `Genetec.Sdk.Scripting.UserMacro`. Give the class a descriptive name. Use the implicit constructor or provide a public parameterless constructor.
3. Implement `public override void Execute()`. Use the inherited `Sdk` property for Security Center operations. The Macro Agent supplies an authenticated connection.
4. If the macro accepts inputs, declare them as public properties with public setters. For supported types, see [Macro parameters](macro-sdk-developer-guide#macro-parameters).
5. If the macro subscribes to events or allocates resources, implement `protected override void CleanUp()` to unsubscribe and release those resources.

> [!WARNING]
> The macro compiler can instantiate the class to inspect its parameters. Keep operations that open files, connect to services, or modify entities out of constructors and field initializers.

For details about the entry point and lifecycle, see [UserMacro base class](macro-sdk-developer-guide#usermacro-base-class).

## Building in Visual Studio

Build the project to check C# syntax and resolve references before importing the file.

1. Save the macro file.
2. In *Solution Explorer*, right-click the project and select **Build**.
3. If the build fails, open **View** > **Error List**, correct the errors, and rebuild.

A successful build produces a DLL. Visual Studio compiles all the files in the project together. Security Center compiles only the C# file you import into Config Tool.

## Importing and compiling in Config Tool

Import the saved C# file, not the DLL.

1. In Config Tool, open the *System* task and select **Macros**.
2. Select an existing macro or click **Macro** and enter a name to create one.
3. On the **Properties** tab, click **Import from file**.
4. Select the C# file and click **Open**.
5. If the **Draft** option is available, leave it off to compile the macro when you save it.
6. Click **Apply**.

After the macro compiles, you can configure its inputs on the **Default execution context** tab.

If Security Center reports a missing type after a successful Visual Studio build, check where the project defines the type. Include helper types in the imported C# file. For types defined in a library, verify that the target system references the required assembly. See [Available assemblies](macro-sdk-developer-guide#available-assemblies).

If you edit the macro to correct a compilation error, save the C# file in Visual Studio and import it again.
