# About the Plugin SDK

The Plugin SDK enables you to create advanced, fully embedded integrations that function as custom roles within Security Center.

## Understanding Roles in Security Center

Before diving into plugin development, it's important to understand the concept of Roles in Security Center, as plugins function as custom roles within the system.

### What are Roles?

In Security Center, Roles are components that perform specific tasks within the system. Each role is associated with one or more servers, which host and execute the role's functions. Roles are essential for various operations such as managing video units, archiving data, or synchronizing users with corporate directories.

### Core features of Roles

- **Role type**: Each role has a defined type that determines its specific functions. For example, a role could be responsible for managing video units and their associated archives.
- **Role settings**: These settings specify the parameters within which the role operates, such as data retention periods or database configurations.
- **Server assignment**: Roles can be assigned to one or multiple servers. This allows for load balancing and failover capabilities.
- **Failover support**: Roles support failover, meaning they can automatically switch to a secondary server if the primary server fails, ensuring continuous operation of critical system functions.

### Plugins as custom Roles

When you develop a plugin using the Plugin SDK, you're creating a custom role within Security Center. Your plugin inherits many of the core features of roles, including:

- The ability to define a specific role type with custom functionality
- Configurable settings for your plugin's operation
- Automatic server assignment and failover support
- Built-in health monitoring and database support

This architecture allows your plugin to seamlessly integrate with Security Center's existing infrastructure and benefit from its robust server-side capabilities.

### Server-side execution

Plugins execute on **Security Center servers**, not on client machines running Config Tool or Security Desk. This means:
- Plugins have access to server resources and file systems
- File paths in plugins refer to the server's file system
- The Engine is pre-authenticated, no login required

## Prerequisites

Before building plugins, you should be familiar with:

### Platform SDK Foundation
Plugins are built **on top of** the Platform SDK. The Plugin SDK provides the hosting infrastructure and lifecycle management, but all entity operations, queries, events, and transactions use the Platform SDK through the `Engine` property.

**Essential Platform SDK guides:**
- **[Entity Guide](platform-sdk-entities)** - Core entity model and operations
- **[Entity Cache Guide](platform-sdk-entity-cache)** - Understanding the Engine cache
- **[SDK Transactions](platform-sdk-transactions)** - Batching entity operations

**All Platform SDK concepts apply to plugins** - entities, transactions, queries, events, and caching all work the same way through the `Engine` property.

### Certificates and Licensing
Plugins require an SDK certificate to authenticate with Security Center. See:
- **[Plugin SDK Certificates](plugin-sdk-certificates)** - Certificate requirements for plugin roles
- **[SDK Certificates for Integrations](platform-sdk-certificates)** - General certificate and licensing information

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
- See [Plugin SDK Certificates](plugin-sdk-certificates) for details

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
- **[Lifecycle Management](plugin-sdk-lifecycle)** - Initialize, start, and clean up resources
- **[Query Processing](plugin-sdk-queries)** - Respond to report queries from clients
- **[Event Handling](platform-sdk-events-and-actions)** - Subscribe to and process system events
- **Entity Management** - Create and manage entities (see [Plugin SDK Entity Ownership](plugin-sdk-entity-ownership))

### Optional Capabilities
- **[Database Integration](plugin-sdk-database)** - Persistent storage with SQL Server
- **[Configuration Management](plugin-sdk-configuration)** - Store and manage plugin settings
- **[Restricted Configuration](plugin-sdk-restricted-configuration)** - Secure credential storage and admin-only configuration
- **[State Reporting](plugin-sdk-state-management)** - Report health and diagnostics
- **[Request Handling](plugin-sdk-request-manager)** - Handle custom client requests
- **[Server Management](plugin-sdk-server-management)** - Control high availability and failover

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

See [Deploying Plugins](plugin-sdk-deployment) for deployment details.

## Related Guides

### Plugin SDK Guides
- **[Plugin SDK Lifecycle](plugin-sdk-lifecycle)** - Initialization and disposal
- **[Plugin SDK Threading](plugin-sdk-threading)** - Threading model, QueueUpdate, async patterns
- **[Plugin SDK Events](plugin-sdk-events)** - Event subscription and handling
- **[Plugin SDK Queries](plugin-sdk-queries)** - Query processing model
- **[Plugin SDK Database](plugin-sdk-database)** - Database integration
- **[Plugin SDK Configuration](plugin-sdk-configuration)** - Configuration management
- **[Plugin SDK Restricted Configuration](plugin-sdk-restricted-configuration)** - Secure credentials and admin config
- **[Plugin SDK State Management](plugin-sdk-state-management)** - State reporting and diagnostics
- **[Plugin SDK Request Manager](plugin-sdk-request-manager)** - Request/response communication
- **[Plugin SDK Server Management](plugin-sdk-server-management)** - High availability and failover
- **[Plugin SDK Entity Ownership](plugin-sdk-entity-ownership)** - Entity ownership and management
- **[Deploying Plugins](plugin-sdk-deployment)** - Registration and deployment

### Platform SDK Guides
- **[Entity Guide](platform-sdk-entities)** - Working with entities
- **[Entity Cache Guide](platform-sdk-entity-cache)** - Cache management
- **[SDK Transactions](platform-sdk-transactions)** - Transaction patterns
- **[Logging](platform-sdk-logging)** - Diagnostics and logging

### Additional Resources
- **[Plugin SDK Entity Mappings](plugin-sdk-entity-mappings)** - External system integration
- **[Custom Privileges](plugin-sdk-custom-privileges)** - Access control
- **[Resolving Non-SDK Assemblies](plugin-sdk-assembly-resolution)** - Dependencies
