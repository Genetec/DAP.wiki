## Security Center SDK
- **Security Center SDK Developer Guide**  
  Overview of the SDK framework and how to build integrations with Security Center.

  - **Platform SDK**
    - [Entity Guide](SDK-Entity-Guide)  
      Explains the core entity model, inheritance, and how to work with entities.  
    - [Entity Cache Guide](SDK-Engine-Entity-Cache-Guide)  
      Describes the engine’s local entity cache and synchronization.  
    - [ReportManager](Platform-SDK-ReportManager)  
      Querying entities and activity data from Security Center.  
    - [Events and Actions](Platform-SDK-Events-and-Actions)  
      Subscribing to events and handling actions.  
    - [SDK Transactions](SDK-Transactions)  
      Covers batching operations for performance and consistency.  
    - [SDK Certificates](SDK-Certificates-for-Security-Center-Integrations)  
      Details certificates, licensing, and connection validation.  
    - [Logging with the Genetec SDK](Logging-with-the-Genetec-SDK)  
      How to configure logging, diagnostics, and debug methods.  
    - [Referencing SDK Assemblies](Referencing-Security-Center-SDK-Assemblies)  
      Best practices for referencing assemblies and resolving them at runtime.  
    - [SDK Compatibility Guide](SDK-Compatibility-Guide)  
      Understanding backward compatibility and versioning in the SDK.  

  - **Plugin SDK**
    - **[Plugin SDK Overview](Plugin-SDK-Overview)**
      Introduction to plugin architecture and capabilities.
    - [Plugin SDK Certificates](Plugin-SDK-Certificates)
      SDK certificate requirements for plugin roles.
    - [Plugin SDK Lifecycle](Plugin-SDK-Lifecycle)
      Initialization and disposal patterns.
    - [Plugin SDK Threading](Plugin-SDK-Threading)
      Threading model, QueueUpdate, and async patterns.
    - [Plugin SDK Events](Plugin-SDK-Events)
      Event subscription and handling.
    - [Plugin SDK Queries](Plugin-SDK-Queries)
      Query processing and response handling.
    - [Plugin SDK Database](Plugin-SDK-Database)
      Database integration and state management.
    - [Plugin SDK Configuration](Plugin-SDK-Configuration)
      Configuration storage and monitoring.
    - [Plugin SDK Restricted Configuration](Plugin-SDK-Restricted-Configuration)
      Secure credential storage and admin-only configuration.
    - [Plugin SDK State Management](Plugin-SDK-State-Management)
      Reporting plugin health and diagnostics.
    - [Plugin SDK Request Manager](Plugin-SDK-Request-Manager)
      Request/response communication with clients.
    - [Plugin SDK Server Management](Plugin-SDK-Server-Management)
      High availability and server failover.
    - [Deploying Plugins](Deploying-Plugins-and-Workspace-Modules-in-Security-Center)
      How to register and deploy plugins and workspace modules.
    - [Plugin SDK Entity Ownership](Plugin-SDK-Entity-Ownership)
      Understanding plugin-owned entities, running state management, and ownership release.
    - [Plugin SDK Entity Mappings](Plugin-SDK-Entity-Mappings)
      Guide to using `EntityMappings` on Role entities for plugin-specific configuration and external system integration.
    - [Custom Privileges](Implementing-Custom-Privileges-using-the-SDK)
      Guide to defining and enforcing custom privileges.
    - [Resolving Non-SDK Assemblies](Resolving-Non‐SDK-Assemblies-in-Plugins-and-Workspace-Modules)
      Handling third-party dependencies in plugins and workspace modules.
---

## Macro SDK Developer Guide
- **[Macro SDK Developer Guide](Macro-SDK-Developer-Guide)**  
  Complete guide to creating server-side automation scripts in Security Center using C#.

---

## Web SDK Developer Guide
- **[Getting Started](Web-SDK-Getting-Started)**
  Setup, authentication, and basic configuration for the Web SDK.
- **[Referencing Entities](Web-SDK-Referencing-Entities)**
  Entity discovery, search capabilities, and parameter formats.
- **[Entity Operations](Web-SDK-Entity-Operations)**
  CRUD operations, multi-value fields, and method execution.
- **[Partitions](Web-SDK-Partitions)**
  Managing partitions, entity membership, and user access control.
- **[Custom Fields](Web-SDK-Custom-Fields)**
  Creating, reading, writing, and filtering custom entity fields.
- **[Custom Card Formats](Web-SDK-Custom-Card-Formats)**
  Managing custom credential card format definitions.
- **[Actions](Web-SDK-Actions)**
  Control operations for doors, cameras, macros, and notifications.
- **[Events and Alarms](Web-SDK-Events-and-Alarms)**
  Real-time event monitoring, alarm monitoring, and custom events.
- **[Incidents](Web-SDK-Incidents)**
  Incident management, creation, and attachment handling.
- **[Reports](Web-SDK-Reports)**
  Activity reports, entity queries, and historical data retrieval.
- **[Performance Guide](Web-SDK-Performance-Guide)**
  Optimization tips and best practices for efficient API usage.
- **[Reference](Web-SDK-Reference)**
  Entity GUIDs, EntityType enumeration, and EventType enumeration.
- **[Under the Hood](Web-SDK-Under-the-Hood)**
  Technical architecture, query reflection, and SDK internals.
- **[Troubleshooting](Web-SDK-Troubleshooting)**
  Common error resolution and debugging techniques.

---

## Media Gateway Developer Guide
- **[Media Gateway Guide](Media-Gateway-Developer-Guide)**
  Setup and configuration of the Media Gateway role for video streaming.

---

## Web Player Developer Guide
- **[Web Player Guide](Genetec-Web-Player-Developer-Guide)**
  Complete guide to integrating GWP for live and playback video streaming.
- **[Web Player API Reference](GWP-API-Reference)**
  Full API documentation with interfaces, methods, properties, and events.
- **[Web Player Sample Application](GWP-Sample-Application)**
  Comprehensive demo showcasing all GWP features with timeline and PTZ controls.
- **[Web Player Multiplexing Sample](GWP-Multiplexing-Sample)**
  Multi-camera grid demo using a shared WebSocket connection.

