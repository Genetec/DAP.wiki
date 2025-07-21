# Logging with the Genetec SDK

This document describes how to set up and use the logger class in a Genetec Security Center SDK integration. The logger class allows developers to track events and execution details in their application, providing insights for debugging, performance monitoring, and error tracking.

## Overview

Logging with the Genetec SDK enables your application to output traces at different severity levels to various destinations. You can configure log targets such as files, the Windows Event Viewer, console output, SQL Server, or XML files.

## Setting up Log Traces for an External Application

1. **Create a Configuration File**

   * The configuration file must be named after your application (including its `.exe` extension) and suffixed with `.gconfig`.
   * Example: for `MyApp.exe`, create `MyApp.exe.gconfig`.

2. **Structure of the Configuration File**

   * The file must be in XML format. A minimal structure looks like:

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <logTargets>
    <!-- logTarget elements go here -->
  </logTargets>
</configuration>
```

3. **Define Log Targets**

   * Each `<logTarget>` specifies a destination for log messages and includes `traces` defining which loggers and severities to capture.
   * Example:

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

## Log Severities

Available severity levels are:

* **Performance:** Tracks performance and resource usage.
* **Debug:** Detailed developer-oriented information.
* **Information:** General operational messages.
* **Warning:** Indicates potential problems.
* **Error:** Errors that prevent intended operation.
* **Fatal:** Critical errors causing termination.
* **Full:** All levels, including Performance and Debug.
* **All:** Information and above, excluding Debug and Performance.

Combine severities using `|`, for example: `Warning | Error | Fatal`.

## Available Log Targets

The SDK provides several log target types. Below are examples of their configuration.

### Application Console

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.ConsoleTarget, Genetec">
  <settings>
    <add key="TraceExceptionStacks" value="true" />
  </settings>
</logTarget>
```

### Visual Studio Debug Console

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.DebugTarget, Genetec">
  <settings>
    <add key="TraceWithoutDebugger" value="false" />
  </settings>
</logTarget>
```

### Event Tracing for Windows (ETW)

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.EtwLogTarget, Genetec">
  <settings>
    <add key="providerName" value="" />
  </settings>
</logTarget>
```

### Windows Event Viewer

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.EventLogTarget, Genetec">
  <settings>
    <add Key="EventViewerLoggerName" Value=""/>
  </settings>
</logTarget>
```

### File

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.LogFileTarget, Genetec">
  <settings>
    <add Key="logFolder" Value=""/>
    <add Key="deleteOlderThanNDays" Value="14"/>
  </settings>
</logTarget>
```

### SQL Server

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.SqlServerLogTarget, Genetec">
  <settings>
    <add Key="Server" Value=""/>
    <add Key="Database" Value=""/>
  </settings>
</logTarget>
```

### XML File

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.XmlLogTarget, Genetec">
  <settings>
    <add Key="logFolder" Value="Logs"/>
  </settings>
</logTarget>
```

## Logging Security Desk and Config Tool

To configure logging for built-in Security Center applications, modify:

* `SecurityDesk.exe.gconfig`
* `ConfigTool.exe.gconfig`

These files are located in the Security Center installation folder.

## Security Center Console for External Applications

You can also access the Security Center diagnostic console by initializing `DiagnosticServer` in your application:

```csharp
DiagnosticServer server = DiagnosticServer.Instance;
server.InitializeServer(diagnosticServerPort: 4523, webServerPort: 6023);
```

Then access the console at: `http://localhost:6023/console`.

For built-in consoles:

* Security Desk: `http://localhost:6020/Genetec/Overview`
* Config Tool: `http://localhost:6021/Genetec/Overview`