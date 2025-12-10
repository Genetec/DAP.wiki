# About the Plugin SDK

The Plugin SDK enables you to create **server-side extensions** for Genetec Security Center called **plugins**. Plugins are custom roles that run on Security Center servers and can integrate external systems, implement business logic, manage custom entities, and respond to queries and events.

## What is a Plugin?

A **plugin** is a server-side role that:
- Runs as part of the Security Center infrastructure on servers
- Has full access to the Platform SDK through the `Engine` property
- Can create and manage entities
- Responds to queries from clients (Security Desk, Config Tool, Web SDK)
- Receives and processes events from the system
- Can integrate with external systems and databases

**Key characteristics:**
- **Server-hosted**: Runs on Security Center servers, not client machines
- **Always-on**: Runs continuously as a background service
- **Managed lifecycle**: Security Center handles starting, stopping, and failover
- **Role-based**: Plugins are roles that can be assigned to multiple servers for high availability
- **Licensed**: Requires a plugin SDK license and certificate

**Important: Server-Side Execution**

Plugins execute on **Security Center servers**, not on client machines running Config Tool or Security Desk. This means:
- Plugins have access to server resources and file systems
- File paths in plugins refer to the server's file system
- The Engine is pre-authenticated, no login required

## Prerequisites

Before building plugins, you should be familiar with:

### Platform SDK Foundation
Plugins are built **on top of** the Platform SDK. The Plugin SDK provides the hosting infrastructure and lifecycle management, but all entity operations, queries, events, and transactions use the Platform SDK through the `Engine` property.

**Essential Platform SDK guides:**
- **[Entity Guide](SDK-Entity-Guide)** - Core entity model and operations
- **[Entity Cache Guide](SDK-Engine-Entity-Cache-Guide)** - Understanding the Engine cache
- **[SDK Transactions](SDK-Transactions)** - Batching entity operations

**All Platform SDK concepts apply to plugins** - entities, transactions, queries, events, and caching all work the same way through the `Engine` property.

### Certificates and Licensing
Plugins require an SDK certificate to authenticate with Security Center. See:
- **[Plugin SDK Certificates](Plugin-SDK-Certificates)** - Certificate requirements for plugin roles
- **[SDK Certificates for Integrations](SDK-Certificates-for-Security-Center-Integrations)** - General certificate and licensing information

### Development Requirements
- **Security Center SDK** installed
- **Visual Studio** 2022 or later
- **.NET Framework 4.8** or **.NET 8** (5.12.2+)
- **Plugin certificate** from Genetec (development or production)
- **License** with Plugin SDK part number

## Plugin Architecture

### How Plugins are Hosted

Unlike client applications that create their own `Engine` and call `LogOnAsync()`, plugins are **hosted by Security Center's plugin infrastructure**:

```
┌─────────────────────────────────────────────────┐
│          Security Center Server                 │
│                                                 │
│  ┌───────────────────────────────────────────┐ │
│  │         Plugin Host Service               │ │
│  │                                           │ │
│  │  1. Loads Plugin DLL                      │ │
│  │  2. Validates Certificate                 │ │
│  │  3. Creates Engine instance               │ │
│  │  4. Instantiates Plugin class             │ │
│  │  5. Calls Initialize(engine)              │ │
│  │  6. Manages lifecycle                     │ │
│  │                                           │ │
│  │  ┌─────────────────────────────────────┐ │ │
│  │  │      Your Plugin                    │ │ │
│  │  │                                     │ │ │
│  │  │  protected IEngine Engine { get; }  │ │ │
│  │  │                                     │ │ │
│  │  │  - Uses Engine to interact with     │ │ │
│  │  │    Security Center                  │ │ │
│  │  │  - Processes queries and events     │ │ │
│  │  │  - Creates/manages entities         │ │ │
│  │  └─────────────────────────────────────┘ │ │
│  └───────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

**The plugin host handles:**
- Certificate validation against license
- Engine creation and authentication
- Plugin instantiation and initialization
- Lifecycle management (start, stop, restart)
- Database initialization (if supported)
- Server failover and high availability
- State reporting to Config Tool

### Plugin Components

A plugin consists of three essential parts:

**1. Plugin Class** - Your implementation inheriting from `Genetec.Sdk.Plugin.Plugin`
- Receives a fully-initialized `Engine` instance
- Implements abstract `OnQueryReceived()` method
- Implements abstract `Dispose()` method
- Overrides lifecycle methods (`OnPluginLoaded()`, `OnPluginStart()`)

**2. PluginDescriptor Class** - Metadata and registration information
- Defines plugin name, description, and unique GUID
- Specifies default configuration
- Optional: Defines images for UI representation
- Optional: Specifies if plugin is single-instance

**3. Certificate File** - Authentication and licensing
- Must be named `{Namespace}.{ClassName}.cert` (e.g., `Genetec.Dap.MyPlugin.cert`)
- Placed in a `Certificates` folder next to the plugin DLL
- Contains ApplicationId that validates against license
- See [Plugin SDK Certificates](Plugin-SDK-Certificates) for details

## Understanding Plugin GUIDs and Role Instances

**This is a critical concept:** There are TWO different GUIDs to understand:

### PluginDescriptor.PluginGuid - The Plugin Type ID

```csharp
public class MyPluginDescriptor : PluginDescriptor
{
    public override Guid PluginGuid => new Guid("{12345678-1234-1234-1234-123456789012}");
    public override string Name => "My Plugin";
}
```

**This GUID identifies:**
- The **type** of plugin (like a class definition)
- The plugin DLL and its capabilities
- What appears in Config Tool when adding a new role
- **Hardcoded in your PluginDescriptor** - same for all instances

**Analogy:** Like a product SKU - identifies WHAT the plugin is.

### Plugin.PluginGuid - The Role Instance ID

```csharp
public class MyPlugin : Plugin
{
    protected override void OnPluginLoaded()
    {
        // This is the ROLE INSTANCE GUID - different for each instance!
        Logger.TraceInformation($"My role instance GUID: {PluginGuid}");
        
        // Access the Role entity
        var role = Engine.GetEntity<Role>(PluginGuid);
        Logger.TraceInformation($"Role name: {role.Name}");
    }
}
```

**This GUID identifies:**
- A **specific instance** of the plugin type (like an object instance)
- The **Role entity** in the Security Center database
- **Unique for each role** - even if same plugin type
- **Generated by Security Center** when administrator adds the role

**Analogy:** Like a serial number - identifies THIS specific instance.

### The Relationship

```
PluginDescriptor.PluginGuid = {AAAA-AAAA...}  (Plugin Type)
    ↓
Administrator adds plugin role in Config Tool
    ↓
Security Center creates Role entity
    ↓
Role.Guid = {BBBB-BBBB...}  (Instance 1)
    ↓
Plugin host creates Plugin instance
    ↓
Calls Initialize(engine, roleGuid=BBBB-BBBB, culture)
    ↓
Plugin.PluginGuid = {BBBB-BBBB...}  (Role instance GUID)

Administrator adds ANOTHER instance of SAME plugin
    ↓
Security Center creates ANOTHER Role entity
    ↓
Role.Guid = {CCCC-CCCC...}  (Instance 2)
    ↓
Plugin host creates ANOTHER Plugin instance
    ↓
Plugin.PluginGuid = {CCCC-CCCC...}  (Different role instance GUID)
```

### Practical Usage

**Use Plugin.PluginGuid (role instance GUID) for:**
- Accessing your role's configuration
- Checking entity ownership
- Identifying your specific instance
- Inter-role communication

```csharp
protected override void OnPluginLoaded()
{
    // ✅ CORRECT - Access THIS role instance's configuration
    var role = Engine.GetEntity<Role>(PluginGuid);
    var config = role.SpecificConfiguration;
    
    // ✅ CORRECT - Check if entity belongs to THIS instance
    var entity = Engine.GetEntity(entityGuid);
    if (entity.OwnerRole == PluginGuid)
    {
        // This entity belongs to THIS plugin instance
    }
}
```

**Use PluginDescriptor.PluginGuid (plugin type ID) for:**
- Finding ALL instances of your plugin type
- Type-level operations  
- Rarely used in plugin code

```csharp
// Find all instances of this plugin type
// Note: This requires the GUID from your PluginDescriptor class
var myPluginTypeGuid = new Guid("{12345678-1234-1234-1234-123456789012}");
// This is NOT directly accessible from Plugin.PluginGuid - that's the role instance GUID
```

### Key Takeaways

1. **Plugin.PluginGuid is a ROLE instance GUID** - it's different for each instance
2. **PluginDescriptor.PluginGuid is a PLUGIN TYPE GUID** - same for all instances
3. **Role entity GUID == Plugin.PluginGuid** - they're the same thing
4. **Multiple instances of the same plugin** have different Plugin.PluginGuid but same PluginDescriptor.PluginGuid
5. **Use Plugin.PluginGuid for 99% of operations** - it identifies YOUR specific instance

### Plugin Discovery and Loading

When Security Center starts or reloads roles:

1. **Discovery** - Security Center scans registry/XML for registered plugins
2. **Certificate Validation** - Verifies certificate exists and matches license
3. **Assembly Loading** - Loads plugin DLL and dependencies
4. **Descriptor Instantiation** - Creates PluginDescriptor to read metadata
5. **Role Creation** - Administrator can add plugin role in Config Tool
6. **Plugin Instantiation** - When role starts, plugin host creates Plugin instance
7. **Initialization** - Calls `Initialize()` with Engine, PluginGuid, Culture
8. **Database Setup** - If `IPluginDatabaseSupport`, initializes database
9. **Plugin Start** - Calls `OnPluginLoaded()`, then `OnPluginStart()`

**Key Points:**
- Plugin runs on a dedicated engine thread
- Engine is pre-authenticated - no `LogOnAsync()` needed
- Multiple instances of the same plugin can run if `IsSingleInstance = false`
- Each plugin role instance gets its own Engine and Plugin instance

### The Engine Property

Your plugin receives a fully-initialized `IEngine` instance through the `Initialize()` method:

```csharp
protected internal IEngine Engine { get; private set; }
```

**This Engine provides access to all Platform SDK functionality:**
- Entity operations (`CreateEntity`, `GetEntity`, `DeleteEntity`)
- Transaction management (`TransactionManager`)
- Query processing (`ReportManager`)
- Event subscriptions (`SetEventFilter`, `EventReceived`)
- Action handling (`ActionReceived`)
- Request/response communication (`RequestManager`)
- Entity change notifications (`EntitiesInvalidated`)

**Critical difference from client applications:**
- **No login required** - Engine is already authenticated
- **Server context** - Runs under admin account

For all entity operations, queries, events, and transactions, refer to the Platform SDK guides. The Plugin SDK adds hosting and lifecycle management on top of the Platform SDK foundation.

## Plugin Capabilities

Plugins can implement various capabilities by overriding methods and implementing interfaces:

### Core Capabilities
- **[Lifecycle Management](Plugin-SDK-Lifecycle)** - Initialize, start, and clean up resources
- **[Query Processing](Plugin-SDK-Queries)** - Respond to report queries from clients
- **[Event Handling](Platform-SDK-Events-and-Actions)** - Subscribe to and process system events
- **Entity Management** - Create and manage entities (see [Plugin SDK Entity Ownership](Plugin-SDK-Entity-Ownership))

### Optional Capabilities
- **[Database Integration](Plugin-SDK-Database)** - Persistent storage with SQL Server
- **[Configuration Management](Plugin-SDK-Configuration)** - Store and manage plugin settings
- **[Restricted Configuration](Plugin-SDK-Restricted-Configuration)** - Secure credential storage and admin-only configuration
- **[State Reporting](Plugin-SDK-State-Management)** - Report health and diagnostics
- **[Request Handling](Plugin-SDK-Request-Manager)** - Handle custom client requests
- **[Server Management](Plugin-SDK-Server-Management)** - Control high availability and failover

Each capability is covered in detail in its dedicated guide.

## Development Workflow

1. **Create Plugin Class** - Inherit from `Plugin`, implement abstract methods
2. **Create PluginDescriptor** - Define metadata and default configuration
3. **Implement Lifecycle** - Override `OnPluginLoaded()` for initialization
4. **Register Plugin** - Add registry entries or XML configuration
5. **Deploy Certificate** - Place `.cert` file in Certificates folder
6. **Test in Development** - Add plugin role in Config Tool
7. **Handle Queries/Events** - Implement business logic
8. **Deploy to Production** - Register on production servers with production certificate

See [Deploying Plugins](Deploying-Plugins-and-Workspace-Modules-in-Security-Center) for deployment details.

## Related Guides

### Plugin SDK Guides
- **[Plugin SDK Lifecycle](Plugin-SDK-Lifecycle)** - Initialization and disposal
- **[Plugin SDK Threading](Plugin-SDK-Threading)** - Threading model, QueueUpdate, async patterns
- **[Plugin SDK Events](Plugin-SDK-Events)** - Event subscription and handling
- **[Plugin SDK Queries](Plugin-SDK-Queries)** - Query processing model
- **[Plugin SDK Database](Plugin-SDK-Database)** - Database integration
- **[Plugin SDK Configuration](Plugin-SDK-Configuration)** - Configuration management
- **[Plugin SDK Restricted Configuration](Plugin-SDK-Restricted-Configuration)** - Secure credentials and admin config
- **[Plugin SDK State Management](Plugin-SDK-State-Management)** - State reporting and diagnostics
- **[Plugin SDK Request Manager](Plugin-SDK-Request-Manager)** - Request/response communication
- **[Plugin SDK Server Management](Plugin-SDK-Server-Management)** - High availability and failover
- **[Plugin SDK Entity Ownership](Plugin-SDK-Entity-Ownership)** - Entity ownership and management
- **[Deploying Plugins](Deploying-Plugins-and-Workspace-Modules-in-Security-Center)** - Registration and deployment

### Platform SDK Guides
- **[Entity Guide](SDK-Entity-Guide)** - Working with entities
- **[Entity Cache Guide](SDK-Engine-Entity-Cache-Guide)** - Cache management
- **[SDK Transactions](SDK-Transactions)** - Transaction patterns
- **[Logging](Logging-with-the-Genetec-SDK)** - Diagnostics and logging

### Additional Resources
- **[Plugin SDK Entity Mappings](Plugin-SDK-Entity-Mappings)** - External system integration
- **[Custom Privileges](Implementing-Custom-Privileges-using-the-SDK)** - Access control
- **[Resolving Non-SDK Assemblies](Resolving-Non‐SDK-Assemblies-in-Plugins-and-Workspace-Modules)** - Dependencies
