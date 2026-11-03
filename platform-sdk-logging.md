# About SDK logging

The Genetec SDK provides configurable logging and an optional diagnostic interface.

Basic logging writes trace messages from your application and SDK components at configurable severity levels. Log targets include files, console output, Windows Event Log, SQL Server, XML, debugging output, Event Tracing for Windows (ETW), and OpenTelemetry Protocol (OTLP). You configure logging through `.gconfig` files. Your application can create a `Logger` to emit its own messages, but it does not need to create one to capture messages emitted by the SDK.

`DiagnosticServer` is an optional component that hosts a web-based Diagnostic Console. Use the console to view logs while the application is running and execute annotated application methods called debug methods.

If you only need your application to generate logs, you can configure and use the logging facilities without enabling the `DiagnosticServer`.
You only need to initialize the `DiagnosticServer` if you want to expose the Diagnostic Console and enable debug methods.

In the C# examples on this page, these types are in `Genetec.Sdk.Diagnostics` (`DiagnosticServer`), `Genetec.Sdk.Diagnostics.Logging.Core` (`Logger`), and `Genetec.Sdk.Diagnostics.Logging` (`DebugMethodAttribute`, `UserCommandAttribute`).

## Basic logging

Basic logging uses `.gconfig` files to select messages emitted by logger instances and route them to log targets. This does not require the `DiagnosticServer`.

### Capture SDK logs without an application logger

The SDK creates and uses its own logger instances. Even if your integration does not create a `Logger`, you can add an executable-specific `.gconfig` file to capture messages that the SDK already emits. This is useful when troubleshooting an existing integration because you can collect SDK diagnostic traces without changing or recompiling the integration.

Select the SDK logger names for the operation being investigated. If you do not know which loggers to select, obtain the logger names and severity levels from Genetec Technical Support. Replace `LOGGER-NAME` in this example with a confirmed logger name before saving the configuration:

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.LogFileTarget, Genetec">
  <settings>
    <add key="prefix" value="SdkDiagnostics" />
    <add key="logFolder" value="C:\Logs\MyApp" />
  </settings>
  <traces>
    <add loggerName="LOGGER-NAME" severity="Warning|Error|Fatal" />
  </traces>
</logTarget>
```

The configuration captures messages emitted by the selected SDK logger, but it does not add logging for your integration's own application logic. Add one `<add>` element per selected logger. Start with Warning, Error, and Fatal messages, and enable Information, Debug, or Performance only when required for a diagnostic capture with a defined end time.

For classic ASP.NET applications, see [Enabling SDK logging in IIS](platform-sdk-aspnet-hosting#enabling-sdk-logging-in-iis) for configuration filenames, file placement, application identity permissions, and capture steps.

### Set up log traces for an external application

1. Create a configuration file named after the executable, including `.exe`, and add the `.gconfig` suffix. For example, for `MyApp.exe`, create:

    ```text
    MyApp.exe.gconfig
    ```

2. Add the configuration structure:

    ```xml
    <?xml version="1.0" encoding="utf-8"?>
    <configuration>
      <logTargets>
        <!-- logTarget elements go here -->
      </logTargets>
    </configuration>
    ```

3. Define one or more `<logTarget>` elements. Each target applies its own `<traces>` filter. A message that matches multiple targets is written to each matching target.

    ```xml
    <logTarget type="Genetec.Diagnostics.Logging.Targets.ConsoleTarget, Genetec">
      <settings>
        <add key="TraceExceptionStacks" value="true" />
        <add key="IncludeThreadId" value="true" />
      </settings>
      <traces>
        <add
          loggerName="MyCompany.MyProject.*"
          severity="Warning | Error | Fatal" />
        <add
          loggerName="MyCompany.MyProject.MyClass"
          severity="Performance" />
      </traces>
    </logTarget>
    ```

## Available log targets

The SDK provides the following log targets:

| Target | Type name | Description |
|--------|-----------|-------------|
| Console | `Genetec.Diagnostics.Logging.Targets.ConsoleTarget, Genetec` | Outputs to console window |
| Log File | `Genetec.Diagnostics.Logging.Targets.LogFileTarget, Genetec` | Writes to flat text files |
| Event Log | `Genetec.Diagnostics.Logging.Targets.EventLogTarget, Genetec` | Writes to Windows Event Log |
| SQL Server | `Genetec.Diagnostics.Logging.Targets.SqlServerLogTarget, Genetec` | Writes to SQL Server database |
| XML | `Genetec.Diagnostics.Logging.Targets.XmlLogTarget, Genetec` | Writes to XML files (.gtrace) |
| Debug | `Genetec.Diagnostics.Logging.Targets.DebugTarget, Genetec` | Outputs to debug window (Visual Studio) |
| ETW | `Genetec.Diagnostics.Logging.Targets.EtwLogTarget, Genetec` | Event Tracing for Windows |
| OTLP | `Genetec.Diagnostics.Logging.Targets.OtlpTarget, Genetec` | OpenTelemetry Protocol exporter |

### `ConsoleTarget`

Outputs log messages to the console window.

#### Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `TraceExceptionStacks` | `bool` | `true` | Include full exception stack traces |
| `IncludeThreadId` | `bool` | `true` | Include thread ID in output |

#### Example

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.ConsoleTarget, Genetec">
  <settings>
    <add key="TraceExceptionStacks" value="true" />
    <add key="IncludeThreadId" value="true" />
  </settings>
  <traces>
    <add loggerName="MyCompany.*" severity="All" />
  </traces>
</logTarget>
```

### `LogFileTarget`

Writes log messages to flat text files. Files are created in a `Logs` folder by default.

#### Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `prefix` | `string` | Empty string | Prefix for log file names |
| `logFolder` | `string` | `Logs` | Folder path for log files. Use `%EXE%` pattern for path relative to the current working directory |
| `deleteOlderThanNDays` | `int` | `14` | Delete log files older than this many days |
| `logMaxLine` | `int` | Unlimited | Maximum lines per file before creating a new file |
| `maxDiskUsage` | `string` | Unlimited | Maximum total disk usage (for example, `500MB`, `1GB`) |
| `minDiskSpace` | `string` | None | Minimum free disk space to maintain |
| `maxFileSize` | `string` | Unlimited | Maximum size per file (for example, `100MB`) |
| `zipFiles` | `bool` | `false` | Compress old log files |
| `detailedHeader` | `bool` | `true` | Write detailed header at file start |
| `format` | `string` | `Text` | Log format: `Text` or `Json` |
| `reuseFiles` | `bool` | `true` | Reuse existing log files (vs. always create new) |
| `prefixWithMachineName` | `bool` | `false` | Prefix file names with machine name |

#### Example

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.LogFileTarget, Genetec">
  <settings>
    <add key="prefix" value="MyApp" />
    <add key="logFolder" value="C:\Logs\MyApp" />
    <add key="deleteOlderThanNDays" value="30" />
    <add key="maxFileSize" value="50MB" />
  </settings>
  <traces>
    <add loggerName="MyCompany.*" severity="All" />
  </traces>
</logTarget>
```

### `EventLogTarget`

Writes log messages to the Windows Event Log.

#### Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `EventViewerLoggerName` | `string` | System default | Custom event log source name |

#### Severity mapping
- `Error`, `Fatal` map to Windows Event Log Error
- `Information`, `Performance`, `Debug` map to Windows Event Log Information
- `Warning` maps to Windows Event Log Warning

#### Example

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.EventLogTarget, Genetec">
  <settings>
    <add key="EventViewerLoggerName" value="MyApplication" />
  </settings>
  <traces>
    <add loggerName="MyCompany.*" severity="Error | Fatal" />
  </traces>
</logTarget>
```

### `SqlServerLogTarget`

Writes log messages to a SQL Server database. Automatically creates the required `LogEntry` table.

#### Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `Server` | `string` | Required | SQL Server instance name |
| `Database` | `string` | Required | Database name |
| `MaxLogEntries` | `int` | `10000` | Maximum entries to keep in database |
| `CleanupTime` | `TimeSpan` | `00:00` | Time of day to run cleanup, such as `02:30` for 2:30 am |
| `MaxNumberOfErrors` | `int` | `10` | Max connection errors before disabling target |
| `MaxWorkItems` | `int` | `2000` | Max queued log entries |

#### Example

```xml
<logTarget
  type="Genetec.Diagnostics.Logging.Targets.SqlServerLogTarget, Genetec">
  <settings>
    <add key="Server" value="localhost\SQLEXPRESS" />
    <add key="Database" value="ApplicationLogs" />
    <add key="MaxLogEntries" value="50000" />
    <add key="CleanupTime" value="03:00" />
  </settings>
  <traces>
    <add loggerName="MyCompany.*" severity="Warning | Error | Fatal" />
  </traces>
</logTarget>
```

### `XmlLogTarget`

Writes log messages to XML files with `.gtrace` extension.

#### Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `prefix` | `string` | Empty string | Prefix for file names |
| `logFolder` | `string` | `Logs` | Folder path for log files |
| `maximumFileSizeInMegabytes` | `int` | `100` | Maximum file size in MB before rotation |
| `totalMaximumFileSizeInMegabytes` | `int` | `1024` | Maximum total size of all log files |
| `retentionPeriodInDays` | `int` | `-1` (disabled) | Delete files older than this many days |

#### Example

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.XmlLogTarget, Genetec">
  <settings>
    <add key="prefix" value="MyApp" />
    <add key="logFolder" value="C:\Logs\Traces" />
    <add key="maximumFileSizeInMegabytes" value="50" />
    <add key="retentionPeriodInDays" value="7" />
  </settings>
  <traces>
    <add loggerName="MyCompany.*" severity="Full" />
  </traces>
</logTarget>
```

### `DebugTarget`

Outputs log messages to the debug output window (visible in Visual Studio when debugging).

#### Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `TraceWithoutDebugger` | `bool` | `false` | Output even when no debugger is attached |
| `HideExceptionStack` | `bool` | `false` | Show only exception messages without stack traces |

#### Example

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.DebugTarget, Genetec">
  <settings>
    <add key="TraceWithoutDebugger" value="false" />
    <add key="HideExceptionStack" value="false" />
  </settings>
  <traces>
    <add loggerName="MyCompany.*" severity="Full" />
  </traces>
</logTarget>
```

### `EtwLogTarget`

Writes log messages using Event Tracing for Windows (ETW).

#### Settings

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `providerName` | `string` | Required | ETW provider name |
| `autoRegisterEventLog` | `bool` | `false` | Automatically register the event log provider |
| `eventLogMaxSizeInMegabyte` | `int` | `100` | Maximum event log size in MB |

#### Example

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.EtwLogTarget, Genetec">
  <settings>
    <add key="providerName" value="MyCompany-MyApp" />
    <add key="autoRegisterEventLog" value="true" />
    <add key="eventLogMaxSizeInMegabyte" value="200" />
  </settings>
  <traces>
    <add loggerName="MyCompany.*" severity="All" />
  </traces>
</logTarget>
```

### `OtlpTarget`

Exports log messages using the OpenTelemetry Protocol (OTLP). Requires an OTLP-compatible collector endpoint.

#### Settings

This target uses OpenTelemetry OTLP exporter environment variables:

- `OTEL_EXPORTER_OTLP_ENDPOINT`: Specifies the OTLP collector endpoint.
- `OTEL_EXPORTER_OTLP_HEADERS`: Specifies authentication headers.

#### Example

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.OtlpTarget, Genetec">
  <traces>
    <add loggerName="MyCompany.*" severity="All" />
  </traces>
</logTarget>
```

## Common settings

These settings are available on all log targets and are configured in the `<settings>` element:

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `summarize` | `int` | Disabled | Summarize repeated messages within this time window (milliseconds) |
| `domainFilter` | `string` | All application domains | Wildcard filter to enable target only for specific application domain names |

### `summarize`

Repeated messages can consume excessive log space. The `summarize` setting writes one summary entry for matching messages received within the configured time window.

Set the value in milliseconds. For example, `5000` means repeated messages within 5 seconds are summarized.

### `domainFilter`

The `domainFilter` setting enables a log target only when the application domain name matches the wildcard pattern.

Use wildcard characters: `*` matches any number of characters, and `?` matches one character.

### Example

```xml
<logTarget type="Genetec.Diagnostics.Logging.Targets.LogFileTarget, Genetec">
  <settings>
    <add key="summarize" value="5000" />
    <add key="domainFilter" value="MyPlugin*" />
  </settings>
  <traces>
    <add loggerName="MyCompany.*" severity="All" />
  </traces>
</logTarget>
```

This configuration:

- Summarizes repeated log messages that occur within 5 seconds.
- Writes logs only from application domains whose names start with `MyPlugin`.

## Traces element

Each `<logTarget>` contains a `<traces>` element that selects logger names and severity levels for that target.

The `<traces>` element filters messages for its log target. The target writes only messages that match the `loggerName` and `severity` of an `<add />` element. A message that does not match one target can still match another target.

### Scope

The `<traces>` element is scoped **per log target**. Each log target has its own `<traces>` block, and its filtering applies only to that target.

### Logger name

The `loggerName` refers to the **fully qualified logger name**, which typically includes the namespace and optionally the class name.
For example:

- `Genetec.Dap`: Matches all loggers in the `Genetec.Dap` namespace.
- `Genetec.Dap.MyClass`: Matches only the logger for the specified class.
- Wildcards (`*`) can be used for broader matching, such as `Genetec.*.Samples`.

### Multiple `<add />` elements

You can include **multiple `<add />` elements inside a single `<traces>` block**. Each one specifies a `loggerName` and a `severity`. All `<add />` elements are cumulative: if any of them matches a log message, that message is written to the target.

### Example: single `<add />`

```xml
<traces>
  <add loggerName="Genetec.Dap" severity="Information|Error" />
</traces>
```

### Example: multiple `<add />`

```xml
<traces>
  <add loggerName="Genetec.Dap.Module1" severity="Information|Error" />
  <add loggerName="Genetec.Dap.Module2" severity="Warning|Error|Fatal" />
</traces>
```

## The `Logger` class

The `Logger` class is used in your application code to emit log messages at different severity levels. It works in conjunction with the `.gconfig` file, which defines where and which messages are written.

You can create either an **instance logger** or a **class logger**, depending on your use case.

### Instance logger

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

Dispose an instance logger when its owning object is no longer needed.

### Class (static) logger

Use a class logger when you want a single logger shared across all instances of a class.

```csharp
static class StaticLogger
{
    private static readonly Logger s_logger =
        Logger.CreateClassLogger(typeof(StaticLogger));

    public static void LogDebugMessage()
    {
        s_logger.TraceDebug("This is a debug message");
    }
}
```

A class logger remains valid for the lifetime of the application.

### Logging methods

The `Logger` class provides methods to log at each severity level:

- `TraceDebug`
- `TraceInformation`
- `TraceWarning`
- `TraceError`
- `TraceFatal`
- `TracePerformance`

Each of these methods can accept:

- A message string.
- A message with `params object[]` arguments.
- An `Exception` and optional message.
- A `TraceEntry` object for advanced scenarios.

### Example usage

```csharp
public void LogOperation(Logger logger, string operationId)
{
    logger.TraceDebug(
        "Operation completed: {0}",
        operationId);
    logger.TraceError(
        new InvalidOperationException(),
        "Unexpected error.");
}
```

## Log severities

Available severity levels:

- `Performance`
- `Debug`
- `Information`
- `Warning`
- `Error`
- `Fatal`
- `Full` (all levels, including Performance and Debug)
- `All` (Information and higher, excluding Debug and Performance)

Combine severities with `|`, for example:

```text
Warning | Error | Fatal
```

## `DiagnosticServer`

The `DiagnosticServer` provides a web-based Diagnostic Console that enables you to subscribe to logs and execute annotated debug methods while an application is running. It can display the same trace messages as `.gconfig` targets, but it is an independent destination and is not required for basic logging.

### How `DiagnosticServer` relates to basic logging

The two logging mechanisms serve different purposes:

| Capability | `.gconfig` logging | `DiagnosticServer` |
|------------|--------------------|--------------------|
| Capture SDK-generated traces without an application `Logger` | Yes | Yes |
| Persist traces to configured targets | Yes | No, unless you also call `AddFileTracing` |
| View and filter traces interactively | No | Yes |
| Execute debug methods | No | Yes |
| Require open network ports | No | Yes |

The console can subscribe to SDK logger instances even when the integration does not create a `Logger`. Creating an application `Logger` is necessary only when your application emits its own messages or exposes debug methods.

When you initialize the server in code, it starts with `Warning`, `Error`, and `Fatal` traces from the `root` logger. This default is independent of the `<traces>` filters used by `.gconfig` log targets.

### Prerequisites

Before you initialize the `DiagnosticServer`, complete these requirements:

- Select unused ports for the diagnostic service and web interface.
- Run the process with sufficient privileges to bind the HTTP endpoint. On Windows, run the process as an administrator or reserve the HTTP URL before initializing the server.
- Initialize the server before creating a `Logger` for any class that defines SDK debug methods.

> [!WARNING]
> The Diagnostic Console exposes application diagnostics and can execute application code. Restrict it to the local computer, require a non-empty password, and disable it when troubleshooting is complete.

### Version compatibility

> [!NOTE]
> For Security Center 5.14, host `DiagnosticServer` in a .NET Framework 4.8.1 application. The installed .NET 8 SDK files do not include a matching Diagnostic Console runtime.

### Ports and connection settings

`InitializeServer` accepts these connection settings:

| Setting | Purpose |
|---------|---------|
| `diagnosticServerPort` | Hosts the non-HTTP diagnostic service. Do not open this port in a browser. |
| `webServerPort` | Hosts the HTTP Diagnostic Console at `/Console`. |
| `secureWebPort` | Adds an HTTPS endpoint when you also provide an X.509 certificate. Use `-1` when you do not configure HTTPS. |
| `password` | Sets the password required to access the Diagnostic Console. |
| `localOnly` | Restricts diagnostic access to the local computer. |
| `x509Certificate2` | Supplies the certificate for the HTTPS endpoint. |

The two-argument overload uses an empty password and sets `localOnly` to `false`. Use the full overload for an integration so that you can provide a password and explicitly restrict access.

### Initialize the server and register a debug method

The following class owns the server lifecycle and creates its instance logger only after initialization. This order is required for its debug method to appear in the Diagnostic Console.

```csharp
public sealed class DiagnosticHost : IDisposable
{
    private Logger m_logger;

    public void Start()
    {
        const int diagnosticPort = 4523;
        const int webPort = 6023;

        string password = Environment.GetEnvironmentVariable(
            "DIAGNOSTIC_CONSOLE_PASSWORD")
            ?? throw new InvalidOperationException(
                "Set DIAGNOSTIC_CONSOLE_PASSWORD.");

        DiagnosticServer.Instance.InitializeServer(
            diagnosticPort,
            webPort,
            -1,
            password,
            true,
            null);

        m_logger = Logger.CreateInstanceLogger(this);
    }

    [DebugMethod(
        DisplayName = "Get integration status",
        Description = "Returns the current integration status.",
        IsSecured = true)]
    [UserCommand("Integration diagnostics")]
    private string GetStatus()
    {
        return "Running";
    }

    public void Dispose()
    {
        m_logger?.Dispose();
        m_logger = null;

        if (DiagnosticServer.IsInstanceCreated)
        {
            DiagnosticServer.Instance.Dispose();
        }
    }
}
```

`DiagnosticServer` is a process-wide singleton. Calling `InitializeServer` more than once on the same instance throws `InvalidOperationException`. After you dispose the server, `IsInstanceCreated` returns `false`, and a later call to `DiagnosticServer.Instance` returns a new instance.

### Access the console

For the preceding example, open this address on the computer running the integration:

```text
http://localhost:6023/Console/
```

`IsInitialized` confirms that the diagnostic services are initialized. Verify that the console URL responds before reporting that the web interface is ready. If it does not respond, check whether the web port is occupied, confirm that the process can bind the HTTP endpoint, and review the application logs.

The diagnostic service port does not serve a webpage. Opening `http://localhost:4523` does not test the diagnostic service. Browse to the configured `webServerPort` instead.

### Security considerations

Apply these controls whenever you enable the console:

- Set `localOnly` to `true` unless remote diagnostics are explicitly required.
- Supply a non-empty password. The two-argument overload does not provide one.
- Treat the HTTP endpoint as cleartext. The certificate overload adds HTTPS, but it does not remove the HTTP endpoint configured by `webServerPort`.
- Set `IsSecured = true` on sensitive debug methods. This property restricts invocation to a local diagnostic context; it does not enable transport encryption.
- Do not expose credentials, tokens, personal information, or cryptographic material through debug methods.
- Do not add state-changing debug methods unless the diagnostic workflow requires them. When required, verify authorization and validate all inputs before changing state.

### Add file tracing programmatically

`AddFileTracing` creates a file target independently of `.gconfig`. The following example records warning, error, and fatal messages from all loggers:

```csharp
using Genetec.Sdk.Diagnostics;
using Genetec.Sdk.Diagnostics.Logging.Core;

var traces = new LoggerTraces(
    "root",
    LogSeverity.Warning |
    LogSeverity.Error |
    LogSeverity.Fatal);

DiagnosticServer.Instance.AddFileTracing(
    new[] { traces });
```

Call `AddFileTracing` again to add subscriptions to the existing file target. Passing `null` throws `ArgumentNullException`. Use `.gconfig` instead when you need explicit control over the target folder, file prefix, retention, or other file settings.

### Configure the built-in client consoles

Security Desk and Config Tool use the `gNetServer` section in their application `.gconfig` files instead of calling `DiagnosticServer.InitializeServer` from integration code. Their shipped ports are:

- Security Desk: `http://localhost:6020/Console`
- Config Tool: `http://localhost:6021/Console`

The shipped configuration disables these consoles and uses this structure:

```xml
<gNetServer
  enabled="false"
  gNetServerPort="4521"
  webServerPort="6021"
  LocalOnly="true">
  <password password="" encrypted="false" />
  <defaultTraces>
    <add
      loggerName="root"
      severity="Error|Fatal|Warning" />
  </defaultTraces>
</gNetServer>
```

This example shows the Config Tool ports. Security Desk uses diagnostic port `4520` and web port `6020`. Enabling a built-in console with an empty password is suitable only for temporary, local troubleshooting on a protected computer.

## Using debug methods

Debug methods are application methods annotated to be discoverable and executable through the Diagnostic Console.

### Debug-method lifecycle

Follow this order:

1. Initialize `DiagnosticServer`.
2. Create a class or instance `Logger` for the type that defines the debug methods.
3. Keep that logger alive while the debug methods must remain available.

If the logger exists before `DiagnosticServer` is initialized, the debug methods for that class do not appear in the console. If a method is still missing after you follow this order, confirm that a logger exists for its class and that `IsHidden` is not `true`. This ordering requirement does not affect capturing SDK-generated traces.

### Method requirements

- Create a `Logger` for the class that defines the methods.
- Use any access modifier.
- Return `string` or `void` for the documented SDK contract.
- Use static methods with a class logger.
- Use instance methods with an instance logger.
- Give every debug method a unique display name within its class hierarchy.

### Debug-method attributes

Use these attributes to expose debug methods in the Diagnostic Console and control how they appear.

#### `DebugMethodAttribute`

| Property      | Description                                                                                  |
| ------------- | -------------------------------------------------------------------------------------------- |
| `Description` | Description shown in the console.                                                            |
| `DisplayName` | Name shown in the console. The method name is used when this value is omitted.                |
| `IsHidden`    | Hides the method from the list; can still be invoked by manually entering its `DisplayName`. |
| `IsSecured`   | Restricts execution to a local diagnostic context.                                           |

#### `UserCommandAttribute`

`UserCommandAttribute` is optional. It groups the method into a command category:

```csharp
[UserCommand("Integration diagnostics")]
```

## See also

- [About the Platform SDK](platform-sdk-overview): SDK assemblies and the `Engine` class.
- [Connecting to Security Center](platform-sdk-getting-started): Engine setup, authentication, and logging on to Security Center.
