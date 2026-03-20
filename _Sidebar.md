## Security Center SDK
- **Security Center SDK Developer Guide**
  Overview of the SDK framework and how to build integrations with Security Center.

  - **Platform SDK**
    - **[Overview](platform-sdk-overview)**
      Introduction to the Platform SDK and core concepts.
    - [Connecting to Security Center](platform-sdk-getting-started)
      Step-by-step guide for connecting and authenticating with the SDK.
    - [SDK Certificates](platform-sdk-certificates)
      Details certificates, licensing, and connection validation.
    - [Referencing SDK Assemblies](platform-sdk-referencing-assemblies)
      Best practices for referencing assemblies and resolving them at runtime.
    - [SDK Compatibility Guide](platform-sdk-compatibility)
      Understanding backward compatibility and versioning in the SDK.
    - [Entity Guide](platform-sdk-entities)
      Explains the core entity model, inheritance, and how to work with entities.
    - [Entity Cache Guide](platform-sdk-entity-cache)
      Describes the engine's local entity cache and synchronization.
    - [Transactions](platform-sdk-transactions)
      Covers batching operations for performance and consistency.
    - [Events](platform-sdk-events)
      Subscribing to real-time system events.
    - [Actions](platform-sdk-actions)
      Sending actions to Security Center.
    - [Security Desk](platform-sdk-security-desk)
      Displaying content on monitors, reading tiles, sending tasks, and messaging operators.
    - [Custom Events](platform-sdk-custom-events)
      Defining, raising, and subscribing to custom events.
    - [ReportManager](platform-sdk-report-manager)
      Querying entities and activity data from Security Center.
    - [ReportManager Query Reference](platform-sdk-report-manager-query-reference)
      Complete reference of query types, parameters, and response formats.
    - [Privileges](platform-sdk-privileges)
      Checking, querying, and setting user privileges.
    - [Partitions](platform-sdk-partitions)
      Entity organization and access control through partitions.
    - [Logging](platform-sdk-logging)
      How to configure logging, diagnostics, and debug methods.

  - **Plugin SDK**
    - **[Overview](plugin-sdk-overview)**
      Introduction to plugin architecture and capabilities.
    - [Certificates](plugin-sdk-certificates)
      SDK certificate requirements for plugin roles.
    - [Lifecycle](plugin-sdk-lifecycle)
      Initialization and disposal patterns.
    - [Threading](plugin-sdk-threading)
      Threading model, QueueUpdate, and async patterns.
    - [State Management](plugin-sdk-state-management)
      Reporting plugin health and diagnostics.
    - [Configuration](plugin-sdk-configuration)
      Configuration storage and monitoring.
    - [Restricted Configuration](plugin-sdk-restricted-configuration)
      Secure credential storage and admin-only configuration.
    - [Events](plugin-sdk-events)
      Event subscription and handling.
    - [Queries](plugin-sdk-queries)
      Query processing and response handling.
    - [Request Manager](plugin-sdk-request-manager)
      Request/response communication with clients.
    - [Database](plugin-sdk-database)
      Database integration and schema management.
    - [Entity Ownership](plugin-sdk-entity-ownership)
      Understanding plugin-owned entities, running state management, and ownership release.
    - [Entity Mappings](plugin-sdk-entity-mappings)
      Using EntityMappings for plugin-specific configuration and external system integration.
    - [Server Management](plugin-sdk-server-management)
      High availability and server failover.
    - [Custom Privileges](plugin-sdk-custom-privileges)
      Defining and enforcing custom privileges.
    - [Custom Entity Types](plugin-sdk-custom-entities)
      Defining and managing plugin-specific entity types.
    - [Resolving Non-SDK Assemblies](plugin-sdk-assembly-resolution)
      Handling third-party dependencies in plugins and workspace modules.
    - [Deploying Plugins](plugin-sdk-deployment)
      Registering and deploying plugins and workspace modules.
    - [.NET 8 Support](plugin-sdk-net8)
      Building plugins with .NET 8 and .NET Standard compatibility.

  - **Workspace SDK**
    - **[Overview](workspace-sdk-overview)**
      Introduction to client-side UI extensions for Security Desk and Config Tool.
    - [Certificates](workspace-sdk-certificates)
      SDK certificate requirements for workspace modules.
    - [Creating Modules](workspace-sdk-modules)
      Module lifecycle, registration patterns, and assembly resolution.
    - [Tasks](workspace-sdk-tasks)
      Executable actions, home page entries, and programmatic invocation.
    - [Pages](workspace-sdk-pages)
      Page content, lifecycle, descriptors, and navigation.
    - [Components](workspace-sdk-components)
      Dashboard widgets, tiles, maps, credentials, and content builders.
    - [Tile Extensions](workspace-sdk-tiles)
      Custom tile widgets, views, and properties panels.
    - [Services](workspace-sdk-services)
      Built-in services for dialogs, maps, alarms, badges, and more.
    - [Contextual Actions](workspace-sdk-contextual-actions)
      Right-click context menu extensions.
    - [Options Extensions](workspace-sdk-options)
      Custom settings pages in application preferences.
    - [Configuration Pages](workspace-sdk-config-pages)
      Entity configuration pages for Config Tool.
    - [Monitors](workspace-sdk-monitors)
      Multi-monitor support and shared components.
    - [Shared Components](workspace-sdk-shared-components)
      Using monitor and workspace shared UI components.
    - [Commands](workspace-sdk-commands)
      Command execution, evaluation, and interception.
    - [Extending Events](workspace-sdk-events)
      Adding custom fields to Security Center events.
    - [Map Extensions](workspace-sdk-map-extensions)
      Custom map objects, layers, and providers.
    - [Timeline Providers](workspace-sdk-timeline-providers)
      Custom timeline event sources for video playback.
    - [Image Extractors](workspace-sdk-image-extractors)
      Custom image sources for cardholder photos and custom fields.
    - [Credential Encoders](workspace-sdk-credential-encoders)
      Encoding credentials with custom encoder components.
    - [Cardholder Fields Extractors](workspace-sdk-cardholder-fields-extractors)
      Importing cardholder data from external sources.
    - [Content Builders](workspace-sdk-content-builders)
      Building and customizing tile content in Security Desk.

  - **Macro SDK**
    - **[Overview](macro-sdk-overview)**
      How macros work, creating and configuring macro entities, automation, and monitoring.
    - **[Developer Guide](macro-sdk-developer-guide)**
      Developing macro code with the UserMacro class and Security Center SDK.

---

## Web SDK Developer Guide
- **[Getting Started](web-sdk-getting-started)**
  Setup, authentication, and basic configuration for the Web SDK.
- **[Referencing Entities](web-sdk-referencing-entities)**
  Entity discovery, search capabilities, and parameter formats.
- **[Entity Operations](web-sdk-entity-operations)**
  CRUD operations, multi-value fields, and method execution.
- **[About access control in the Web SDK](web-sdk-access-control)**
  Concepts, relationships, and common access-control operations.
- **[About video in the Web SDK](web-sdk-video)**
  Concepts, relationships, configuration, and common video operations.
- **[Users and user groups](web-sdk-users)**
  Creating users, managing group membership, and assigning privileges.
- **[Partitions](web-sdk-partitions)**
  Managing partitions, entity membership, and user access control.
- **[Custom Fields](web-sdk-custom-fields)**
  Creating, reading, writing, and filtering custom entity fields.
- **[Custom Card Formats](web-sdk-custom-card-formats)**
  Managing custom credential card format definitions.
- **[Actions](web-sdk-actions)**
  Control operations for doors, cameras, macros, and notifications.
- **[Events and Alarms](web-sdk-events-and-alarms)**
  Real-time event monitoring, alarm monitoring, and custom events.
- **[Incidents](web-sdk-incidents)**
  Incident management, creation, and attachment handling.
- **[Reports](web-sdk-reports)**
  Activity reports, entity queries, and historical data retrieval.
- **[Tasks](web-sdk-tasks)**
  Listing and executing saved report tasks.
- **[Macros](web-sdk-macros)**
  Monitoring currently running macros.
- **[Custom Entity Types](web-sdk-custom-entity-types)**
  Listing, retrieving, and deleting custom entity type descriptors.
- **[System Endpoints](web-sdk-system-endpoints)**
  License usage, web tokens, and exception handling.
- **[Performance Guide](web-sdk-performance-guide)**
  Optimization tips and best practices for efficient API usage.
- **[Reference](web-sdk-reference)**
  Entity GUIDs, EntityType enumeration, and EventType enumeration.
- **[Under the Hood](web-sdk-under-the-hood)**
  Technical architecture, query reflection, and SDK internals.
- **[Troubleshooting](web-sdk-troubleshooting)**
  Common error resolution and debugging techniques.

---

## Media Gateway Developer Guide
- **[Media Gateway Guide](media-gateway-developer-guide)**
  Setup and configuration of the Media Gateway role for video streaming.

---

## Web Player Developer Guide
- **[Developer Guide](gwp-developer-guide)**
  Complete guide to integrating GWP for live and playback video streaming.
- **[API Reference](gwp-api-reference)**
  Full API documentation with interfaces, methods, properties, and events.
- **[Sample Application](gwp-sample-application)**
  Comprehensive demo showcasing all GWP features with timeline and PTZ controls.
- **[Multiplexing Sample](gwp-multiplexing-sample)**
  Multi-camera grid demo using a shared WebSocket connection.

