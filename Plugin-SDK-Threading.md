# About plugin threading

Plugins run on a dedicated engine thread. Understanding the threading model is essential for writing correct, performant plugin code.

## Threading Overview

```
Plugin starts on engine thread
    |
All lifecycle methods run on engine thread
    |
Engine write operations must run on engine thread
    |
External threads must queue work to engine thread
```

**Key principles:**
- Engine is **NOT thread-safe** for write operations
- All write operations (create, update, delete entities) must run on the engine thread
- Entity cache reads are thread-safe but have I/O considerations (see below)
- Queries (ReportManager) are I/O bound and should run on background threads, not the engine thread
- Lifecycle methods (OnPluginLoaded, OnQueryReceived, etc.) run on the engine thread
- External callbacks (System.Timers.Timer, Task continuations, ThreadPool work items) run on different threads

**GetEntity and I/O:**
- `GetEntity(guid)` or `GetEntity(guid, query: true)` - May query the server if entity is not cached (I/O operation)
- `GetEntity(guid, query: false)` - Returns only from cache, no I/O, returns null if not cached
- Use `query: false` when you need guaranteed non-blocking behavior on the engine thread

## The Engine Thread

Every plugin runs on a dedicated thread where Engine operations are performed. This thread:

- Executes all lifecycle methods (OnPluginLoaded, OnPluginStart, Dispose)
- Processes incoming events and queries
- Handles request callbacks
- Does not have a `SynchronizationContext`

**Engine thread constraints:**
- Avoid blocking I/O operations (network calls, file operations, database queries)
- Avoid long-running computations
- Use only for entity operations and configuration changes
- Perform I/O and heavy processing on background threads

## QueueUpdate Methods

Use these methods to marshal work from external threads to the engine thread.

| Method | Behavior | Returns |
|--------|----------|---------|
| `QueueUpdate(Action)` | Queues action to engine thread, returns immediately | `void` |
| `QueueUpdateAndWait(Action)` | Queues action and blocks until completed | `void` |

### QueueUpdate (Fire-and-Forget)

Use `QueueUpdate` when you do not need to wait for the result:

```csharp
private void OnHardwareEvent(HardwareEventData data)
{
    // Capture data from external thread
    var deviceId = data.DeviceId;
    var newState = data.State;

    // Queue to engine thread - returns immediately
    Engine.QueueUpdate(() =>
    {
        Engine.TransactionManager.ExecuteTransaction(() =>
        {
            var device = Engine.GetEntity<CustomEntity>(deviceId);
            device.RunningState = newState;
        });
    });

    // Execution continues immediately without waiting
}
```

**When to use:**
- Updating entity state from hardware callbacks
- Processing events where the caller does not need confirmation
- High-frequency updates where blocking would impact performance

### QueueUpdateAndWait (Synchronous)

Use `QueueUpdateAndWait` when you need to wait for completion or retrieve a result:

```csharp
private Entity GetEntitySafely(Guid entityId)
{
    Entity result = null;

    Engine.QueueUpdateAndWait(() =>
    {
        result = Engine.GetEntity(entityId);
    });

    return result;
}
```

**Retrieving results:**

```csharp
private bool TryUpdateDeviceState(Guid deviceId, DeviceState newState)
{
    bool success = false;

    Engine.QueueUpdateAndWait(() =>
    {
        try
        {
            Engine.TransactionManager.ExecuteTransaction(() =>
            {
                var device = Engine.GetEntity<CustomEntity>(deviceId);
                device.CustomFields["State"] = newState.ToString();
            });
            success = true;
        }
        catch (Exception ex)
        {
            Logger.TraceError(ex, "Failed to update device state");
        }
    });

    return success;
}
```

**When to use:**
- Request handlers that need to return entity data
- Operations that must complete before continuing
- Retrieving values from engine thread to external thread

## Checking Thread Context

Use the `IsEngineThread` property to determine if the current thread is the engine thread:

```csharp
private void ProcessData(ExternalData data)
{
    if (Engine.IsEngineThread)
    {
        // Already on engine thread - safe to modify entities
        UpdateEntity(data);
    }
    else
    {
        // On external thread - must queue write operations to engine thread
        Engine.QueueUpdate(() => UpdateEntity(data));
    }
}
```

This check is required for write operations (create, update, delete entities) and when using the `TransactionManager`. Entity cache reads with `GetEntity(guid, query: false)` are thread-safe and do not require queueing. However, `GetEntity(guid)` with default behavior may trigger server I/O if the entity is not cached.

**When to use IsEngineThread:**
- Writing utility methods that may be called from multiple contexts
- Debugging threading issues
- Implementing conditional thread marshaling for write operations

## Exception Handling

Exceptions thrown inside `QueueUpdate` are logged but do not propagate to the caller:

```csharp
// Exception is logged but not propagated
Engine.QueueUpdate(() =>
{
    throw new InvalidOperationException("This won't reach the caller");
});
// Execution continues normally
```

Exceptions thrown inside `QueueUpdateAndWait` propagate to the caller:

```csharp
try
{
    Engine.QueueUpdateAndWait(() =>
    {
        throw new InvalidOperationException("This propagates to caller");
    });
}
catch (InvalidOperationException ex)
{
    // Exception caught here
    Logger.TraceError(ex, "Operation failed");
}
```

## Async/Await Considerations

The engine thread does not have a `SynchronizationContext`. This means that after an `await`, the continuation will never return to the engine thread automatically.

**Do not await directly on the engine thread.** Instead, offload async work to a background thread:

```csharp
// WRONG - awaiting on engine thread blocks it during I/O
private async void OnPluginLoaded()
{
    var data = await ExternalApi.GetDataAsync(); // Blocks engine thread!
    ProcessData(data);
}

// CORRECT - offload async work to background thread
protected override void OnPluginLoaded()
{
    Task.Run(async () =>
    {
        var data = await ExternalApi.GetDataAsync(); // Runs on thread pool
        Engine.QueueUpdate(() => ProcessData(data)); // Queue entity updates
    });
}
```

Blocking the engine thread with I/O operations prevents the plugin from processing events and queries. Always perform I/O on background threads and queue only the entity modifications back to the engine thread.

## Background Workers

For long-running background tasks, start them in `OnPluginStart` and cancel in `Dispose`:

```csharp
private CancellationTokenSource m_cancellation;
private Task m_backgroundTask;

protected override void OnPluginStart()
{
    m_cancellation = new CancellationTokenSource();
    m_backgroundTask = Task.Run(() => BackgroundWork(m_cancellation.Token));
}

private async Task BackgroundWork(CancellationToken cancel)
{
    while (!cancel.IsCancellationRequested)
    {
        try
        {
            var data = await FetchFromExternalSystemAsync(cancel);

            // Queue to engine thread for entity updates
            Engine.QueueUpdate(() =>
            {
                Engine.TransactionManager.ExecuteTransaction(() =>
                {
                    ProcessData(data);
                });
            });
        }
        catch (OperationCanceledException)
        {
            break;
        }
        catch (Exception ex)
        {
            Logger.TraceError(ex, "Background work failed");
        }

        await Task.Delay(TimeSpan.FromSeconds(30), cancel);
    }
}

protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        m_cancellation?.Cancel();

        // Optionally wait for background task to complete
        try
        {
            m_backgroundTask?.Wait(TimeSpan.FromSeconds(5));
        }
        catch (AggregateException)
        {
            // Task was cancelled or faulted
        }
    }
}
```

## Performance Considerations

### Minimize work in queued actions

Process data on background threads, queue only entity modifications:

```csharp
// PREFERRED - process data first, then queue only entity updates
private void ProcessExternalData(byte[] rawData)
{
    // Process on background thread
    var processedData = ParseAndValidate(rawData);
    var updates = CalculateEntityUpdates(processedData);

    // Queue only the entity modification
    Engine.QueueUpdate(() =>
    {
        Engine.TransactionManager.ExecuteTransaction(() =>
        {
            ApplyUpdates(updates);
        });
    });
}

// AVOID - doing heavy processing on engine thread
private void ProcessExternalDataBad(byte[] rawData)
{
    Engine.QueueUpdate(() =>
    {
        // This blocks the engine thread unnecessarily
        var processedData = ParseAndValidate(rawData);
        var updates = CalculateEntityUpdates(processedData);
        ApplyUpdates(updates);
    });
}
```

### Batch updates when possible

Combine multiple updates into a single queue call:

```csharp
// PREFERRED - single queue call for multiple updates
private void UpdateMultipleDevices(List<DeviceUpdate> updates)
{
    Engine.QueueUpdate(() =>
    {
        Engine.TransactionManager.ExecuteTransaction(() =>
        {
            foreach (var update in updates)
            {
                var device = Engine.GetEntity<CustomEntity>(update.DeviceId);
                device.CustomFields["Status"] = update.Status;
            }
        });
    });
}

// AVOID - multiple queue calls
private void UpdateMultipleDevicesBad(List<DeviceUpdate> updates)
{
    foreach (var update in updates)
    {
        Engine.QueueUpdate(() =>
        {
            Engine.TransactionManager.ExecuteTransaction(() =>
            {
                var device = Engine.GetEntity<CustomEntity>(update.DeviceId);
                device.CustomFields["Status"] = update.Status;
            });
        });
    }
}
```

## Complete Example

```csharp
public class DeviceMonitorPlugin : Plugin
{
    private CancellationTokenSource m_cancellation;
    private Task m_pollingTask;
    private readonly ConcurrentQueue<DeviceEvent> m_eventQueue = new();

    protected override void OnPluginStart()
    {
        m_cancellation = new CancellationTokenSource();

        // Start polling task
        m_pollingTask = Task.Run(() => PollDevicesAsync(m_cancellation.Token));

        // Start event processing task
        Task.Run(() => ProcessEventsAsync(m_cancellation.Token));
    }

    // Called from external hardware callback thread
    public void OnDeviceEvent(DeviceEvent evt)
    {
        // Queue for processing - don't block hardware callback
        m_eventQueue.Enqueue(evt);
    }

    private async Task PollDevicesAsync(CancellationToken cancel)
    {
        while (!cancel.IsCancellationRequested)
        {
            try
            {
                // I/O on background thread
                var statuses = await FetchDeviceStatusesAsync(cancel);

                // Batch update on engine thread
                Engine.QueueUpdate(() =>
                {
                    Engine.TransactionManager.ExecuteTransaction(() =>
                    {
                        foreach (var status in statuses)
                        {
                            UpdateDeviceEntity(status);
                        }
                    });
                });
            }
            catch (OperationCanceledException)
            {
                break;
            }
            catch (Exception ex)
            {
                Logger.TraceError(ex, "Polling failed");
            }

            await Task.Delay(TimeSpan.FromSeconds(10), cancel);
        }
    }

    private async Task ProcessEventsAsync(CancellationToken cancel)
    {
        while (!cancel.IsCancellationRequested)
        {
            if (m_eventQueue.TryDequeue(out var evt))
            {
                // Process event data on background thread
                var processedEvent = ProcessEventData(evt);

                // Update entity on engine thread
                Engine.QueueUpdate(() =>
                {
                    Engine.TransactionManager.ExecuteTransaction(() =>
                    {
                        HandleProcessedEvent(processedEvent);
                    });
                });
            }
            else
            {
                await Task.Delay(50, cancel);
            }
        }
    }

    private void UpdateDeviceEntity(DeviceStatus status)
    {
        var device = Engine.GetEntity<CustomEntity>(status.DeviceId);
        device.RunningState = status.IsOnline ? State.Running : State.NotRunning;
        device.CustomFields["LastSeen"] = status.Timestamp.ToString("O");
    }

    private void HandleProcessedEvent(ProcessedEvent evt)
    {
        var device = Engine.GetEntity<CustomEntity>(evt.DeviceId);
        device.CustomFields["LastEvent"] = evt.Description;
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            m_cancellation?.Cancel();

            try
            {
                m_pollingTask?.Wait(TimeSpan.FromSeconds(5));
            }
            catch (AggregateException)
            {
                // Expected when cancelled
            }
        }
    }
}
```

## Related Guides

- **[Plugin SDK Lifecycle](Plugin-SDK-Lifecycle)** - When lifecycle methods are called
- **[Plugin SDK Events](Plugin-SDK-Events)** - Event handler threading
- **[Plugin SDK Request Manager](Plugin-SDK-Request-Manager)** - Request handler threading
- **[SDK Transactions](SDK-Transactions)** - Transaction usage with threading
