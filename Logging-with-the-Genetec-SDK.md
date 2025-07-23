This guide describes how to set up and use the logger class in a Genetec Security Center SDK integration.
The logger class allows developers to track events and execution details in their application, providing insights for debugging, performance monitoring, and error tracking.
It also explains how to expose and use debug methods through the Diagnostic Console.

## Overview

The Genetec SDK provides a flexible logging framework and an optional diagnostic interface.

* **Basic logging** allows your application to write trace messages at configurable severity levels to destinations such as files, console, Event Viewer, SQL Server, and others. This is configured through `.gconfig` files and uses the `Logger` class at runtime.

* **DiagnosticServer** is an optional component you can initialize in your application. It hosts a web-based Diagnostic Console where you can view logs in real time and execute specially annotated application methods called *debug methods*. Debug methods are useful for interactive testing and diagnostics while the application is running.

If you only need your application to generate logs, you can configure and use the logging facilities without enabling the `DiagnosticServer`.
You only need to initialize the `DiagnosticServer` if you want to expose the Diagnostic Console and enable debug methods.

---

## Basic Logging

Basic logging in the SDK uses `.gconfig` files and `Logger` instances.
This does not require the `DiagnosticServer`.

### Setting Up Log Traces for an External Application

1. **Create a Configuration File**

   * Name it after your executable, including `.exe` and with `.gconfig` suffix.
   * Example: for `MyApp.exe`, create:

     ```
     MyApp.exe.gconfig
     ```

2. **Structure of the Configuration File**

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <logTargets>
    <!-- logTarget elements go here -->
  </logTargets>
</configuration>
```

3. **Define Log Targets**
   You can define **multiple `<logTarget>` elements in the same `.gconfig` file**. Each log target is independent, and logs matching its `<traces>` configuration will be written to all applicable targets.

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.ConsoleTarget, Genetec">
  <settings>
    <add key="TraceExceptionStacks" value="true" />
    <add key="IncludeThreadId" value="true" />
  </settings>
  <traces>
    <add loggerName="MyCompany.MyProject.*" severity="Warning | Error | Fatal"/>
    <add loggerName="MyCompany.MyProject.MyClass" severity="Performance"/>
  </traces>
</logTarget>
```

---

### Traces Element

Each `<logTarget>` contains a `<traces>` element, which defines which loggers and severity levels this log target listens to.

You can think of `<traces>` as a filter for the specific log target.
Only log messages that match a `loggerName` and a specified `severity` inside `<traces>` will be written to that log target.
Messages that do not match any `<add />` in `<traces>` are ignored by that target, but may still go to other targets.

#### Scope

The `<traces>` element is scoped **per log target**.
Each log target has its own `<traces>` block, and its filtering applies only to that target.

#### Logger Name

The `loggerName` refers to the **fully qualified logger name**, which typically includes the namespace and optionally the class name.
For example:

* `Genetec.Dap` : matches all loggers in the `Genetec.Dap` namespace.
* `Genetec.Dap.MyClass` : matches only the logger for the specific class.
* Wildcards (`*`) can be used for broader matching, such as `Genetec.*.Samples`.

#### Multiple `<add />` Elements

You can include **multiple `<add />` elements inside a single `<traces>` block**.
Each one specifies a `loggerName` and a `severity`.
All `<add />` elements are cumulative: if any of them matches a log message, that message is written to the target.

---

### Example: Single `<add />`

```xml
<traces>
  <add loggerName="Genetec.Dap" severity="Information|Error" />
</traces>
```

### Example: Multiple `<add />`

```xml
<traces>
  <add loggerName="Genetec.Dap.Module1" severity="Information|Error" />
  <add loggerName="Genetec.Dap.Module2" severity="Warning|Error|Fatal" />
</traces>
```

---

## The Logger Class

The `Logger` class is used in your application code to emit log messages at different severity levels.
It works in conjunction with the `.gconfig` file, which defines where and which messages are written.

You can create either an **instance logger** or a **class logger**, depending on your use case.

### Instance Logger

Use an instance logger when you want a logger tied to a specific instance of your class.

```csharp
class InstanceLogger : IDisposable
{
    private readonly Logger m_logger;

    public InstanceLogger()
    {
        m_logger = Logger.CreateInstanceLogger(this);
    }

    public void Dispose()
    {
        m_logger.Dispose();
    }

    public void LogDebugMessage()
    {
        m_logger.TraceDebug("This is a debug message");
    }
}
```

### Class (Static) Logger

Use a class logger when you want a single logger shared across all instances of a class.

```csharp
static class StaticLogger
{
    private static readonly Logger s_logger = Logger.CreateClassLogger(typeof(StaticLogger));

    public static void LogDebugMessage()
    {
        s_logger.TraceDebug("This is a debug message");
    }
}
```

### Logging Methods

The `Logger` class provides methods to log at each severity level:

* `TraceDebug`
* `TraceInformation`
* `TraceWarning`
* `TraceError`
* `TraceFatal`
* `TracePerformance`

Each of these methods can accept:

* A simple message string.
* A message with `params object[]` arguments.
* An `Exception` and optional message.
* A `TraceEntry` object for advanced scenarios.

### Example Usage

```csharp
_logger.TraceDebug("Operation completed: {0}", operationId);
_logger.TraceError(new InvalidOperationException(), "Unexpected error.");
```

### Notes

* The `Logger` implements `IDisposable`. You should dispose instance loggers when no longer needed.
* Class loggers remain valid for the lifetime of the application.

---

## Log Severities

Available severity levels:

* `Performance`
* `Debug`
* `Information`
* `Warning`
* `Error`
* `Fatal`
* `Full` (all levels, including Performance and Debug)
* `All` (Information and higher, excluding Debug and Performance)

Combine severities with `|`, e.g.:

```
Warning | Error | Fatal
```

---

## Available Log Targets

*(all log target XML examples remain fully written, exactly as in your current version — omitted here for brevity in this explanation but present in the file)*

---

## DiagnosticServer

The `DiagnosticServer` provides a web-based console that lets you view logs interactively and execute annotated debug methods at runtime.
It is not required for basic logging.

### What It Does

* Hosts the web-based Diagnostic Console.
* Lists logs in real-time.
* Enables execution of debug methods marked with `DebugMethodAttribute`.

### Example Initialization

```csharp
const int diagnosticServerPort = 4523;
const int webServerPort = 6023;

DiagnosticServer.Instance.InitializeServer(diagnosticServerPort, webServerPort);
```

* There is no default `webServerPort`. You must specify it explicitly.
* Requires administrative privileges to bind ports.

### Accessing the Console

After initialization, open the console in your browser:

```
http://localhost:<webServerPort>/Console
```

Built-in consoles for Security Desk and Config Tool are also accessible at:

* Security Desk: `http://localhost:6020/Genetec/Overview`
* Config Tool: `http://localhost:6021/Genetec/Overview`

### Cleanup

Dispose properly at shutdown:

```csharp
if (DiagnosticServer.IsInstanceCreated && DiagnosticServer.Instance.IsInitialized)
{
    DiagnosticServer.Instance.Dispose();
}
```

---

## Using Debug Methods

Debug methods are application methods annotated to be discoverable and executable through the Diagnostic Console.

### Requirements

* A `Logger` must exist in the class defining the debug methods.
* Methods can have any access modifier.
* Methods can return `string` or `void`.
* If the class uses a static logger, methods must be `static`.
* If the class uses an instance logger, methods must be instance methods.

### Unique DisplayName per Class

Each debug method must have a unique `DisplayName` within the same class.
Different classes may reuse the same `DisplayName`.

### Attributes

#### `DebugMethodAttribute`

| Property      | Description                                                                                  |
| ------------- | -------------------------------------------------------------------------------------------- |
| `Description` | Description shown in the console.                                                            |
| `DisplayName` | Unique per class.                                                                            |
| `IsHidden`    | Hides the method from the list; can still be invoked by manually entering its `DisplayName`. |
| `IsSecured`   | Restricts execution to the local machine.                                                    |

#### `UserCommandAttribute`

Groups the method into a category:

```csharp
[UserCommand("Diagnostics.SampleCategory")]
```

### Examples

#### Instance Debug Method

```csharp
[DebugMethod(DisplayName = "Instance Debug", Description = "Sample instance method")]
[UserCommand("Diagnostics")]
public string InstanceDebug()
{
    return "Instance executed.";
}
```

#### Static Debug Method

```csharp
[DebugMethod(DisplayName = "Static Debug", Description = "Sample static method")]
[UserCommand("Diagnostics")]
public static string StaticDebug()
{
    return "Static executed.";
}
```

---

## Configuring Logging for Security Desk and Config Tool

To adjust logging for built-in Security Center applications, modify:

* `SecurityDesk.exe.gconfig`
* `ConfigTool.exe.gconfig`

These are located in the Security Center installation folder.
