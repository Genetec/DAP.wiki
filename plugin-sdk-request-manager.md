# About plugin request handling

Plugins can handle custom requests from client applications, such as custom tasks and other plugins, using the `RequestManager`.

For a local role, use a typed handler when you need `RequestManagerContext` to authorize the caller or observe cancellation. To use the **same** operation locally and across systems through the Federation™ feature, use the federated action API at both endpoints: the handler receives a string and request ID, not the authenticated original user or a cancellation token. Address the remote plugin through its federated entity. See [local and federated request contracts](plugin-sdk-messaging-federation#choose-a-local-typed-handler-or-a-shared-envelope).

## Request/response architecture

```mermaid
sequenceDiagram
    participant Client as Client application
    participant ClientRM as SDK RequestManager (client)
    participant Directory
    participant PluginRM as SDK RequestManager (plugin)
    participant Handler as Request handler

    Client->>ClientRM: SendRequest TRequest to TResponse
    ClientRM->>ClientRM: Resolve recipient to role owner
    ClientRM->>Directory: Send request
    Directory->>PluginRM: Dispatch request to role
    PluginRM->>Handler: Invoke registered handler
    Handler-->>PluginRM: RequestCompletion TResponse
    PluginRM-->>Directory: Send response
    Directory-->>ClientRM: Return response
    ClientRM-->>Client: TResponse
```

Key concepts:
- Request/response communication in the style of a remote procedure call
- Type-safe request and response classes
- Requests target a recipient entity GUID
- Multiple handlers for different request types
- Synchronous, asynchronous, and completion-based handlers

## Use cases

In a custom task, the request and response follow this sequence:

1. A user starts the task in Security Desk.
2. The task sends a command to the plugin.
3. The plugin executes the operation.
4. The plugin returns the result to the task.

Inter-plugin communication:
- One plugin requests data from another
- Plugins coordinate actions
- Plugins share state or resources

Diagnostics and testing:
- Test connections.
- Query plugin state.
- Trigger operations.
- Get statistics.

## Request handler types

Choose a handler according to when the operation can return a response.

### Synchronous handler

A synchronous handler returns its response directly:

```csharp
protected override void OnPluginLoaded()
{
    // Use Plugin's protected helper method
    AddRequestHandler<GetStatusRequest, StatusResponse>(HandleGetStatus);
}

private StatusResponse HandleGetStatus(GetStatusRequest request)
{
    return new StatusResponse
    {
        IsConnected = m_isConnected,
        DeviceCount = m_devices.Count,
        Uptime = DateTime.UtcNow - m_startTime
    };
}
```

Use a synchronous handler when the role can return a result directly without waiting for I/O. In this example, the role reads its connection status and device count from memory.

### Asynchronous handler (Task-based)

A task-based handler can await an operation before returning its response:

```csharp
protected override void OnPluginLoaded()
{
    // Use Plugin's protected helper method
    AddAsyncRequestHandler<TestConnectionRequest, TestConnectionResponse>(
        HandleTestConnectionAsync);
}

private async Task<TestConnectionResponse> HandleTestConnectionAsync(
    TestConnectionRequest request,
    RequestManagerContext context)
{
    var startTime = DateTime.UtcNow;

    // A failed or timed-out connection throws; the exception propagates to the caller.
    await TestConnectionToExternalSystemAsync(
        request.Timeout,
        context.RequestCancellationToken);

    return new TestConnectionResponse
    {
        ResponseTime = DateTime.UtcNow - startTime
    };
}
```

Use a task-based handler when the role must await an operation, such as a database query or the external connection test shown here. Use the request context when the handler needs the caller's identity or cancellation token.

### Completion-based handler

Use the completion object to report the result or an error:

```csharp
protected override void OnPluginLoaded()
{
    // Use Plugin's protected helper method
    AddRequestHandler<ComplexRequest, ComplexResponse>(HandleComplexRequest);
}

private void HandleComplexRequest(
    ComplexRequest request,
    RequestCompletion<ComplexResponse> completion)
{
    // Process in background
    Task.Run(async () =>
    {
        try
        {
            var result = await ProcessComplexOperationAsync(request);
            completion.SetResponse(new ComplexResponse { Result = result });
        }
        catch (Exception ex)
        {
            completion.SetError(ex);
        }
    });
}
```

When to use:
- Need manual control over completion
- Complex error handling
- Legacy async patterns

## RequestManagerContext

The `RequestManagerContext` parameter provides information about the request origin and supports cancellation:

### Properties

These properties belong to the SDK. Do not define this class in your integration.

```csharp
public class RequestManagerContext
{
    // Cancellation support
    public CancellationToken RequestCancellationToken { get; }
    public TimeSpan RequestTimeout { get; }
    
    // Request source information
    public Guid SourceApplication { get; }     // Application that sent request
    public Guid SourceUser { get; }            // User who initiated request
    public string SourceUsername { get; }      // Username of requester
    
    // Request metadata
    public DateTime ReceptionTimestamp { get; }              // When request was received (UTC)
    public IReadOnlyCollection<Guid> DestinationEntities { get; } // Target entities
}
```

### Usage examples

Cancellation support:
```csharp
private async Task<Response> HandleRequestAsync(
    Request request,
    RequestManagerContext context)
{
    // Pass the cancellation token to async work; if the caller cancels, the await
    // throws OperationCanceledException, which propagates to the caller.
    var data = await FetchDataAsync(context.RequestCancellationToken);

    return new Response { Data = data };
}
```

User-specific logic:
```csharp
private async Task<Response> HandleRequestAsync(Request request, RequestManagerContext context)
{
    var user = Engine.GetEntity<User>(context.SourceUser);

    Logger.TraceInformation($"Request from {context.SourceUsername} received at {context.ReceptionTimestamp}");

    return await ProcessRequestAsync(request);
}
```

Timeout handling:
```csharp
private async Task<Response> HandleRequestAsync(
    Request request,
    RequestManagerContext context)
{
    Logger.TraceDebug($"Request timeout: {context.RequestTimeout}");

    // Enforce the caller's timeout; on expiry the await throws
    // OperationCanceledException, which propagates to the caller.
    using var cts = CancellationTokenSource.CreateLinkedTokenSource(
        context.RequestCancellationToken);
    cts.CancelAfter(context.RequestTimeout);

    return await ProcessWithTimeoutAsync(request, cts.Token);
}
```

## Registering handlers

Pair each handler registration with its removal during disposal.

### Register in OnPluginLoaded

```csharp
protected override void OnPluginLoaded()
{
    // Register multiple handlers using Plugin's protected helper methods
    AddRequestHandler<GetStatusRequest, StatusResponse>(HandleGetStatus);
    AddAsyncRequestHandler<TestConnectionRequest, TestConnectionResponse>(
        HandleTestConnectionAsync);
}
```

### Remove in Dispose

```csharp
protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        // Remove handlers using Plugin's protected helper methods
        RemoveRequestHandler<GetStatusRequest, StatusResponse>(HandleGetStatus);
        RemoveAsyncRequestHandler<TestConnectionRequest, TestConnectionResponse>(
            HandleTestConnectionAsync);
    }
}
```

> [!IMPORTANT]
> * Register handlers in `OnPluginLoaded()`
> * Remove handlers in `Dispose()`
> * Match the handler type when removing it: synchronous or asynchronous

## Request routing

Identify the recipient before choosing a send method.

### How routing works

Request routing depends on three inputs:

- **Request type:** The generic type `TRequest`.
- **Recipient entity:** The GUID passed to `SendRequest`.
- **Handler registration:** The plugin must register a handler for the request type.

If a plugin role owns the recipient entity, the request manager routes the request to that role.
Multiple plugins can handle the same request type as long as the recipient entity differs.

### Sending a request

A client issues a request through the engine's request manager, targeting the recipient entity GUID:

```csharp
var response = engine.RequestManager.SendRequest<GetStatusRequest, StatusResponse>(
    pluginRoleEntityGuid,
    new GetStatusRequest());
```

`SendRequestAsync<TRequest, TResponse>(recipientId, request)` is the asynchronous form. Both send methods have an overload that takes a `TimeSpan timeout`. `recipientId` is the GUID of the entity the plugin role owns, often the plugin role itself.

`SendRequest` and `SendRequestAsync` throw an `SdkException` when the recipient is a federated entity. To reach a plugin on a federated system, use `SendFederatedRequestAsync`. For more information, see [Federated action requests](#federated-action-requests).

### Request classes

Define request and response classes:

```csharp
[Serializable]
public class GetDeviceListRequest
{
    public bool IncludeOffline { get; set; }
    public DateTime Since { get; set; }
}

[Serializable]
public class DeviceListResponse
{
    public List<DeviceInfo> Devices { get; set; }
    public int TotalCount { get; set; }
}

[Serializable]
public class DeviceInfo
{
    public Guid DeviceGuid { get; set; }
    public string Name { get; set; }
    public bool IsOnline { get; set; }
}
```

Requirements:
- Request and response types must be public and serializable. Use `[Serializable]`, or use `[DataContract]` with `[DataMember]` on each member that must be sent.
- The sender and handler must use matching request and response types. Prefer sharing the same classes in a common assembly. If the client and plugin define the classes separately, use the same class name, namespace, and serialized members on both sides.
- Use simple member types, such as primitive values, strings, GUIDs, dates, lists, dictionaries, and other public serializable classes.

## Common request patterns

The following examples test a connection, execute a device command, and query device state.

### Test connection

```csharp
AddAsyncRequestHandler<TestConnectionRequest, TestConnectionResponse>(
    async (request, context) =>
    {
        var sw = Stopwatch.StartNew();

        // A connection failure or timeout throws; the exception propagates to the caller.
        await ConnectToExternalSystemAsync(
            request.Timeout,
            context.RequestCancellationToken);

        return new TestConnectionResponse
        {
            ResponseTime = sw.Elapsed
        };
    });
```

### Execute command

The integration method below must authorize the authenticated user for the target device and requested command before operating the hardware. Logging a user name or checking privileges only in the UI is not authorization.

```csharp
AddAsyncRequestHandler<ExecuteCommandRequest, CommandResponse>(
    async (request, context) =>
    {
        try
        {
            var result = await ExecuteCommandOnHardwareAsync(
                context.SourceUser,
                request.DeviceGuid,
                request.Command,
                request.Parameters,
                context.RequestCancellationToken);

            return new CommandResponse { Result = result };
        }
        catch (Exception ex)
        {
            // Log on the plugin side, then let the exception propagate to the caller.
            Logger.TraceError(ex, "Command execution failed");
            throw;
        }
    });
```

### Query state

```csharp
AddRequestHandler<GetDeviceStateRequest, DeviceStateResponse>(request =>
{
    var device = m_devices.FirstOrDefault(d => d.Guid == request.DeviceGuid);

    if (device == null)
    {
        return new DeviceStateResponse { Found = false };
    }

    return new DeviceStateResponse
    {
        Found = true,
        State = device.State,
        LastUpdate = device.LastUpdate,
        Properties = device.GetProperties()
    };
});
```

## Error handling

When a handler throws, the RequestManager captures the exception and delivers it to the caller, where `SendRequest` and `SendRequestAsync` rethrow it as an `SdkException`.

### Throw from the handler

```csharp
private StatusResponse HandleGetStatus(GetStatusRequest request)
{
    if (!m_initialized)
    {
        throw new InvalidOperationException("Plugin not initialized");
    }

    return new StatusResponse { IsConnected = m_isConnected };
}
```

For a completion-based handler, report failure with `completion.SetError(ex)` instead of throwing; it reaches the caller the same way.

### Catch on the caller

```csharp
try
{
    var status = engine.RequestManager.SendRequest<GetStatusRequest, StatusResponse>(
        pluginRoleEntityGuid,
        new GetStatusRequest());
}
catch (SdkException ex)
{
    Logger.TraceError(ex, "Status request failed");
}
```

Guidance:
- A handler that fails should throw, or call `completion.SetError`; the failure reaches the caller as an `SdkException`.
- To record a failure on the plugin side without swallowing it, catch it, log, and rethrow.
- Model a legitimate not-found or empty outcome as a value on the response, such as `DeviceStateResponse.Found`, rather than as an error.

## Federated action requests

Use the same federated action API locally or across Security Center Federation. The plugin receives a string and a request ID, not an authenticated caller context.

### Overview

A client application on a Federation host can send a request to a plugin role on a federated system. The client calls `SendFederatedRequestAsync`, and the plugin handles the request in `OnSdkFederationActionRequestReceived()`. The request and response carry serialized string payloads.

```csharp
protected virtual SdkFederationActionResponse OnSdkFederationActionRequestReceived(
    SdkFederationActionRequest request)
```

The default override returns null. This does not send a reply. For an unsupported operation, return an explicit rejection in your application contract rather than leaving the caller waiting.

### SdkFederationActionRequest

| Property | Type | Description |
|----------|------|-------------|
| `Request` | `string` | Serialized request payload |
| `RequestId` | `Guid` | Unique identifier for this request |

### SdkFederationActionResponse

| Property | Type | Description |
|----------|------|-------------|
| `Response` | `string` | Serialized response payload |

### Implementation example

The [export capacity example](plugin-sdk-messaging-federation#example-check-the-owners-available-export-space) allows one read-only operation, `CheckExportCapacity`. The role disables it by default. Enable it only if site policy allows **every caller that can reach the handler** to read this measurement. The role chooses its volume from local configuration. It accepts no path, user ID, or generic command parameters from the client.

In the registered role's override, check whether the role permits this operation **before** reading the volume. This excerpt uses the configured `capacityVolume` field from the linked example:

```csharp
System.IO.DriveInfo volume = capacityVolume;
if (request.Request != "CheckExportCapacity" || volume == null)
    return new SdkFederationActionResponse("Unavailable");
```

The full override returns the available byte count as an invariant-format string, or `Unavailable` if it cannot take the measurement. No typed handler registration is required. A UI privilege check or a user ID inside the string cannot authorize a privileged remote command. For a per-user decision, use a local typed handler with authenticated caller context or require independently verifiable authorization at the receiving role.

### Sending a federated request

On the Federation host, pass the host-visible GUID of an entity owned by the remote plugin. Roles are not federated. On the same system, pass the local role GUID or the GUID of an entity it owns. In both cases, the client sends the same operation string:

```csharp
using System;
using System.Globalization;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.Requests;

public static async Task<long?> ReadExportCapacityAsync(IEngine engine, Guid recipient)
{
    var request = new SdkFederationActionRequest("CheckExportCapacity", Guid.NewGuid());
    SdkFederationActionResponse reply = await engine.RequestManager.SendFederatedRequestAsync(
        recipient, request, TimeSpan.FromSeconds(10));

    if (long.TryParse(reply?.Response, NumberStyles.None, CultureInfo.InvariantCulture, out long bytes))
        return bytes;
    return null;
}
```

Null means no valid measurement, not zero free bytes. A dispatch or timeout failure faults the task. The synchronous `SendFederatedRequest` also has a timeout overload. The timeout limits how long the caller waits; the override receives no cancellation token. See [Federation request addressing and authorization](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

## See also

- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture, lifecycle, and components.
- [Plugin SDK threading](plugin-sdk-threading): Engine thread, QueueUpdate, and async patterns for plugins.
- [Plugin SDK lifecycle](plugin-sdk-lifecycle): Plugin initialization, startup, and disposal phases.
- [About logging](platform-sdk-logging): SDK logging severity levels and targets.
