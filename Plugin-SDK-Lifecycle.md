# About plugin lifecycle

Understanding the plugin lifecycle is crucial for proper initialization, operation, and cleanup.

## Lifecycle Overview

```
Plugin starts
    ↓
1. Constructor called
   ⚠️ Engine, Logger, PluginGuid are NULL
   • Initialize member variables only
    ↓
2. Initialize(engine, roleGuid, culture) called
   • Engine property populated
   • PluginGuid property populated  
   • Logger property populated
   • Culture property populated
   • Report filters applied automatically
   • Event handlers registered automatically (for queries, events)
    ↓
3. Database initialization (if IPluginDatabaseSupport)
   • DatabaseManager.GetSpecificCreationScript() called if database doesn't exist
   • DatabaseManager.SetDatabaseInformation() called with connection string
   • Database state notifications begin
    ↓
4. OnPluginLoaded() called
   • First opportunity to use Engine
   • Set up event filters with SetEventFilter()
   • Subscribe to Engine events (EventReceived, ActionReceived)
   • Register request handlers
   • Initialize services and connections
   • Report initial state with ModifyPluginState()
    ↓
5. OnPluginStart() called (after all interfaces initialized)
   • Database is connected (if applicable)
   • All services ready
   • Start background workers
   • Begin processing data
    ↓
6. Plugin runs
   • Process queries via OnQueryReceived()
   • Handle events via EventReceived handler
   • Handle actions via ActionReceived handler
   • Update entity states
   • Report state changes
    ↓
7. Plugin shutdown initiated
    ↓
8. Dispose(disposing = true) called
   • Unsubscribe from all events
   • Stop background workers
   • Dispose managed resources
   • Close external connections
    ↓
9. Plugin instance destroyed
```

## Lifecycle Methods

| Method | When Called | Purpose |
|--------|-------------|---------|
| `Constructor` | Plugin instantiation | Initialize member variables only |
| `Initialize()` | After construction | Receives Engine, PluginGuid, Culture - called by base class |
| `OnPluginLoaded()` | After Initialize() | Set up event handlers, filters, services |
| `OnPluginStart()` | After all interfaces ready | Start background work, final initialization |
| `Dispose()` | Plugin shutdown | Clean up resources, unsubscribe events |

## Constructor

**What's Available:**
- ❌ Engine - NULL
- ❌ Logger - NULL
- ❌ PluginGuid - Empty
- ❌ Culture - NULL

**What to Do:**
```csharp
public MyPlugin()
{
    // ✅ Initialize member variables
    m_httpClient = new HttpClient();
    m_cancellation = new CancellationTokenSource();
    
    // ❌ DON'T access Engine, Logger, or PluginGuid
}
```

## Initialize()

Called automatically by the Plugin base class. You don't override this method - it sets up the base class properties.

**What Happens:**
- Engine property is set
- PluginGuid property is set
- Logger property is set
- Culture property is set
- Query filters are registered based on `SupportedQueries`
- Event subscriptions are set up internally

**You don't need to do anything** - this is handled by the base Plugin class.

## OnPluginLoaded()

First lifecycle method where you can use the Engine.

**What's Available:**
- ✅ Engine - Fully initialized
- ✅ Logger - Ready to use
- ✅ PluginGuid - Your role GUID
- ✅ Culture - Current culture
- ⚠️ Database - May not be ready yet (if using database support)

**What to Do:**
```csharp
protected override void OnPluginLoaded()
{
    // Set up event filters
    Engine.SetEventFilter(new List<EventType> 
    { 
        EventType.AccessGranted,
        EventType.DoorOpenedTooLong 
    });
    
    // Subscribe to events
    Engine.EventReceived += OnEventReceived;
    Engine.ActionReceived += OnActionReceived;
    Engine.EntitiesInvalidated += OnEntitiesInvalidated;
    
    // Register request handlers using Plugin's protected helper methods
    AddRequestHandler<MyRequest, MyResponse>(HandleRequest);
    
    // Initialize services (but don't start long-running work yet)
    InitializeExternalConnection();
    
    // Report initial state
    ModifyPluginState(new PluginStateEntry("Startup", "Plugin loaded"));
}
```

**What NOT to Do:**
- ❌ Don't start background workers yet
- ❌ Don't access database yet (if using database support)
- ❌ Don't perform long-running initialization

## OnPluginStart()

Called after all interfaces are initialized and database is connected (if applicable).

**What's Available:**
- ✅ Engine - Fully initialized
- ✅ Database - Connected (if IPluginDatabaseSupport)
- ✅ All services - Ready

**What to Do:**
```csharp
protected override void OnPluginStart()
{
    // Start background workers
    m_backgroundWorker = Task.Run(() => BackgroundWork(m_cancellation.Token));
    
    // Begin data processing
    StartDataProcessing();
    
    // Report ready state
    ModifyPluginState(new PluginStateEntry("Running", "Plugin started"));
}
```

**This is the right place to:**
- Start background workers
- Begin periodic tasks
- Start data processing
- Perform database-dependent initialization

## Dispose()

Called when plugin is shutting down. **Always called**, even if exceptions occur during initialization.

**What to Do:**
```csharp
protected override void Dispose(bool disposing)
{
    if (disposing)
    {
        // Unsubscribe from all events
        Engine.EventReceived -= OnEventReceived;
        Engine.ActionReceived -= OnActionReceived;
        Engine.EntitiesInvalidated -= OnEntitiesInvalidated;
        
        // Stop background workers
        m_cancellation?.Cancel();
        
        // Remove request handlers
        RemoveRequestHandler<MyRequest, MyResponse>(HandleRequest);
        
        // Dispose managed resources
        m_httpClient?.Dispose();
        m_databaseConnection?.Dispose();
    }
}
```

**Critical Rules:**
- ✅ Always unsubscribe from events
- ✅ Always stop background workers
- ✅ Always dispose managed resources
- ⚠️ May be called from different thread
- ⚠️ Must handle partially initialized state (if constructor/OnPluginLoaded threw exception)

## Database Lifecycle Integration

When plugin implements `IPluginDatabaseSupport`, initialization happens in this order:

1. Constructor
2. Initialize() - base initialization
3. **DatabaseManager.GetSpecificCreationScript()** - if database doesn't exist
4. **DatabaseManager.SetDatabaseInformation()** - connection string provided
5. OnPluginLoaded() - ⚠️ database may be connecting
6. **Database state transitions** - Creating → Upgrading → Connected
7. OnPluginStart() - ✅ database is Connected

**This means:**
- In `OnPluginLoaded()`, database may not be ready
- Use `OnPluginStart()` for operations requiring database
- Database state changes trigger `DatabaseManager.OnDatabaseStateChanged()` notifications

See [Plugin SDK Database](Plugin-SDK-Database) for details.

## Threading Considerations

All lifecycle methods run on the plugin's dedicated engine thread. The Engine is not thread-safe for write operations.

**Key points:**
- Lifecycle methods (OnPluginLoaded, OnPluginStart, Dispose) run on the engine thread
- Write operations (create, update, delete entities) must run on the engine thread
- External callbacks (System.Timers.Timer, Task continuations, ThreadPool work items) run on different threads
- Use `Engine.QueueUpdate()` to marshal work from external threads to the engine thread

```csharp
// External thread callback - queue work to engine thread
private void OnHardwareEvent(HardwareEventData data)
{
    Engine.QueueUpdate(() =>
    {
        Engine.TransactionManager.ExecuteTransaction(() =>
        {
            var device = Engine.GetEntity<CustomEntity>(data.DeviceId);
            device.RunningState = data.State;
        });
    });
}
```

See [Plugin SDK Threading](Plugin-SDK-Threading) for detailed threading patterns, QueueUpdate usage, async/await considerations, and background worker examples.

## Related Guides

- **[Plugin SDK Overview](Plugin-SDK-Overview)** - Plugin architecture and components
- **[Plugin SDK Threading](Plugin-SDK-Threading)** - Threading model, QueueUpdate, async patterns
- **[Plugin SDK Events](Plugin-SDK-Events)** - Event subscription and handling
- **[Plugin SDK Queries](Plugin-SDK-Queries)** - Query processing called during runtime
- **[Plugin SDK Database](Plugin-SDK-Database)** - Database initialization timing
- **[Plugin SDK State Management](Plugin-SDK-State-Management)** - Reporting state during lifecycle
