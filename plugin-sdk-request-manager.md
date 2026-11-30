# About plugin request handling

Plugins can handle custom requests from client applications, such as custom tasks and other plugins, using the `RequestManager`.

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
- Request/response communication pattern (RPC-style)
- Type-safe request and response classes
- Requests target a recipient entity GUID
- Multiple handlers for different request types
- Synchronous, asynchronous, and completion-based handlers

## Use cases

Custom tasks:
- User triggers task in Security Desk
- Task sends command to plugin
- Plugin executes operation
- Returns result to task

Inter-plugin communication:
- One plugin requests data from another
- Plugins coordinate actions
- Share state or resources

Diagnostics and testing:
- Test connections
- Query plugin state
- Trigger operations
- Get statistics

## Request handler types

### Synchronous handler

A simple function that returns a response immediately:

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

When to use:
- Fast operations (< 100 ms)
- No I/O required
- Simple data retrieval
- Immediate results available

### Asynchronous handler (Task-based)

Async method that can await operations:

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

When to use:
- Slow operations (> 100 ms)
- I/O operations, such as database or network access
- Long-running tasks
- Need async/await
- Need cancellation support or user context

### Completion-based handler

Callback pattern for complex scenarios:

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
- Progress reporting scenarios
- Legacy async patterns

## RequestManagerContext

The `RequestManagerContext` parameter provides information about the request origin and supports cancellation:

### Properties

```csharp
public class RequestManagerContext
{
    // Cancellation support
    CancellationToken RequestCancellationToken { get; }
    TimeSpan RequestTimeout { get; }
    
    // Request source information
    Guid SourceApplication { get; }     // Application that sent request
    Guid SourceUser { get; }            // User who initiated request
    string SourceUsername { get; }      // Username of requester
    
    // Request metadata
    DateTime ReceptionTimestamp { get; }              // When request was received (UTC)
    IReadOnlyCollection<Guid> DestinationEntities { get; } // Target entities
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

### How routing works

Requests are routed by:
1. **Request type** - The generic type `TRequest`
2. **Recipient entity** - The GUID passed to `SendRequest`
3. **Handler registration** - The plugin must register a handler for the request type

If the recipient entity is owned by a plugin role, the RequestManager routes the request to the owner role.
Multiple plugins can handle the same request type as long as the recipient entity differs.

### Sending a request

A client issues a request through the engine's request manager, targeting the recipient entity GUID:

```csharp
var response = engine.RequestManager.SendRequest<GetStatusRequest, StatusResponse>(
    pluginRoleEntityGuid,
    new GetStatusRequest());
```

`SendRequestAsync<TRequest, TResponse>(recipientId, request)` is the async form, and both have an overload that takes a `TimeSpan timeout`. `recipientId` is the GUID of the entity the plugin role owns, often the plugin role itself.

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

```csharp
AddAsyncRequestHandler<ExecuteCommandRequest, CommandResponse>(
    async (request, context) =>
    {
        try
        {
            var result = await ExecuteCommandOnHardwareAsync(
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

    return new StatusResponse { ... };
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

Plugins can receive requests that cross Security Center federation boundaries using `OnSdkFederationActionRequestReceived()`.

### Overview

A client application on a Federation™ host can send a request to a plugin role on a federated system. The client calls `SendFederatedRequestAsync`, and the plugin handles the request in `OnSdkFederationActionRequestReceived()`. The request and response carry serialized string payloads.

```csharp
protected virtual SdkFederationActionResponse OnSdkFederationActionRequestReceived(
    SdkFederationActionRequest request)
```

Returns: `null` by default. Override to handle requests.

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

```csharp
[Serializable]
public class MyFederatedRequest
{
    public string Command { get; set; }
    public Dictionary<string, string> Parameters { get; set; }
}

[Serializable]
public class MyFederatedResponse
{
    public string Result { get; set; }
}

public class MyPlugin : Plugin
{
    protected override SdkFederationActionResponse OnSdkFederationActionRequestReceived(
        SdkFederationActionRequest request)
    {
        try
        {
            // Deserialize the request
            var federatedRequest = JsonConvert.DeserializeObject<MyFederatedRequest>(
                request.Request);

            Logger.TraceInformation(
                $"Received federated request {request.RequestId}: {federatedRequest.Command}");

            // Process the request
            string result = ProcessCommand(federatedRequest.Command, federatedRequest.Parameters);

            // Serialize the result payload
            var response = new MyFederatedResponse { Result = result };

            return new SdkFederationActionResponse(JsonConvert.SerializeObject(response));
        }
        catch (Exception ex)
        {
            // Log on the plugin side, then let the exception propagate to the caller.
            Logger.TraceError(ex, "Failed to process federated request");
            throw;
        }
    }

    private string ProcessCommand(string command, Dictionary<string, string> parameters)
    {
        // Implement command processing logic
        return $"Processed: {command}";
    }
}
```

Usage notes:
- Use JSON or another serialization format for request/response payloads
- Return `null` if your plugin doesn't handle federated requests
- Let a failure throw; the RequestManager delivers it to the caller, so you don't serialize an error into the response payload
- Works for both federated and non-federated Security Center deployments

### Sending a federated request

On the Federation host, call `RequestManager.SendFederatedRequestAsync` or `SendFederatedRequest` with the GUID of a federated entity that the plugin role owns on the federated system, such as a federated custom entity. The Security Center Federation role forwards the request to the federated system, and the request is delivered to the plugin role that owns the entity. Roles aren't federated, so target an entity that the plugin role owns instead of the plugin role itself.

This method sends a command to the plugin role and returns the plugin's response. It uses the `MyFederatedRequest` and `MyFederatedResponse` classes from the implementation example:

```csharp
public async Task<MyFederatedResponse> SendCommandAsync(Engine engine, Guid recipientId, MyFederatedRequest command)
{
    var request = new SdkFederationActionRequest(JsonConvert.SerializeObject(command), Guid.NewGuid());

    SdkFederationActionResponse response = await engine.RequestManager.SendFederatedRequestAsync(recipientId, request);

    return JsonConvert.DeserializeObject<MyFederatedResponse>(response.Response);
}
```

Both methods have an overload that takes a `TimeSpan timeout`. They also accept a local recipient, such as the plugin role or an entity it owns on the same system, so a Security Desk or Config Tool module can use the same call on the Federation host and on the federated system.

The plugin receives only the request payload and the request ID. To restrict an action to authorized users, check the user's privileges in the client before you send the request.

## See also

- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture, lifecycle, and components.
- [Plugin SDK threading](plugin-sdk-threading): Engine thread, QueueUpdate, and async patterns for plugins.
- [Plugin SDK lifecycle](plugin-sdk-lifecycle): Plugin initialization, startup, and disposal phases.
- [About logging](platform-sdk-logging): SDK logging severity levels and targets.
