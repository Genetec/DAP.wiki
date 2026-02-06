# Creating components

Components are pluggable UI elements that extend Security Desk and Config Tool functionality. The Workspace SDK provides specialized component types for dashboards, tiles, maps, credentials, and content rendering.

## Component base class

All components inherit from `Genetec.Sdk.Workspace.Components.Component`:

```csharp
public class MyComponent : Component
{
    public override string Name => "My Component";
    public override Guid Type => new Guid("...");
    public override Guid UniqueId => new Guid("...");
}
```

### Component API

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string (abstract) | Component display name |
| `Type` | Guid (abstract) | Component type identifier |
| `UniqueId` | Guid (abstract) | Unique instance identifier |
| `IsAvailable` | bool | Whether component is available |
| `Workspace` | Workspace | Workspace instance |
| `Initialize(Workspace)` | void | Initialize with workspace |
| `Initialize()` | void (protected virtual) | Called after Workspace is set |

## ComponentCollection

Register and retrieve components through `Workspace.Components`:

| Method | Description |
|--------|-------------|
| `Register(Component)` | Register a component |
| `Unregister(Component)` | Unregister a component |
| `this[Guid type]` | Get all components of a type |
| `this[Guid type, Guid id]` | Get specific component by type and ID |
| `Count` | Number of registered components |

### Registering components

```csharp
public override void Load()
{
    var component = new MyComponent();
    component.Initialize(Workspace);
    Workspace.Components.Register(component);
}
```

## Dashboard widgets

Dashboard widgets appear in Security Desk dashboards. Create a widget by inheriting from `DashboardWidgetBuilder`:

### DashboardWidgetBuilder API

| Member | Type | Description |
|--------|------|-------------|
| `WidgetTypeId` | Guid | Unique widget type identifier |
| `WidgetName` | string | Display name in widget picker |
| `WidgetSize` | Size | Default dimensions |
| `MinWidgetSize` | Size | Minimum dimensions |
| `MaxWidgetSize` | Size | Maximum dimensions |
| `IsResizableHorizontally` | bool | Allow horizontal resize |
| `IsResizableVertically` | bool | Allow vertical resize |
| `IsRefreshable` | bool | Support refresh |
| `DefaultShowTitle` | bool | Show title by default |
| `DefaultTitle` | string | Default title text |
| `DefaultRefreshAutomatically` | bool | Auto-refresh by default |
| `DefaultRefreshInterval` | TimeSpan | Default refresh interval |
| `DefaultBackgroundColor` | Color | Default background |

Override `CreateWidget(DashboardWidgetBuilderContext)` to create and return a `DashboardWidget` instance. The `DashboardWidget` class provides the visual content through its `CreateView()` and `CreateOptionsView()` methods.

> For a complete example, see DashboardWidgetSample in the SDK samples.

## Tile extensions

Tile components integrate with Security Desk's tile-based layout system. The SDK provides three component types for extending tiles:

| Component | Purpose |
|-----------|---------|
| `TileWidgetBuilder` | Collapsible panels below tile content |
| `TileViewBuilder` | Overlays and visualizations within tiles |
| `TilePropertiesBuilder` | Configuration tabs in tile properties |

For detailed implementation guidance, see [Creating tile extensions](workspace-sdk-tiles).

## Map components

Several component types extend Security Center's mapping capabilities.

### MapPanel

Provides map panel functionality. Inherit from `MapPanelBuilder`.

### MapSearcher

Implements map search capabilities. Inherit from `MapSearcher` and implement:

| Method | Description |
|--------|-------------|
| `Search(MapSearcherContext)` | Perform search and return results. Context provides search text, map ID, and view area. |

Returns `IList<MapSearcherResult>` with matching locations.

### MapImporter

Imports external map data. Inherit from `MapImporter` and implement import logic. Returns `MapImporterResult`.

### MapObjectProvider

Provides custom map objects. Inherit from `MapObjectProvider` to supply objects for map display.

### MapObjectViewBuilder

Builds visual representations of map objects. Inherit from `MapObjectViewBuilder`.

### MapDesignerTool

Adds tools to the map designer. Inherit from `MapDesignerTool`.

### MapDesignerWidget

Adds widgets to the map designer. Inherit from `MapDesignerWidget`.

## Credential components

Components for credential and badge operations.

### BadgePrinter

Implements badge printing. Inherit from `BadgePrinter` and implement printing logic. Use `IBadgeService` for print operations.

### CredentialEncoder

Encodes credentials to cards. Inherit from `CredentialEncoder`.

### CredentialReader

Reads credential data. Inherit from `CredentialReader` or `CardholderCredentialReader`.

### CardholderFieldsExtractor

Imports cardholder data from external sources. Inherit from `CardholderFieldsExtractor` to extract fields like name, email, photo, credentials, and group assignments from HR systems, vCard files, or custom integrations.

> For implementation details, see [About cardholder fields extractors](workspace-sdk-cardholder-fields-extractors).

## Content components

Components for building and rendering content.

### ContentBuilder

Builds content from input objects. Inherit from `ContentBuilder` and override these methods:

| Method | Description |
|--------|-------------|
| `BuildContentGroup(ContentBuilderContext)` | Build a content group from the context |
| `BuildContent(ContentBuilderContext)` | Build a single content item from the context |

Override `BuildContentGroup` to create content groups for tile display. Override `BuildContent` when building sub-content that other builders may use. The context provides the input fields and content type filters.

### PinnableContentBuilder

Extends `ContentBuilder` with pinnable content support for persistent display.

### ImageExtractor

Captures images from external sources for use in cardholder photos, custom fields, and entity thumbnails. Inherit from `ImageExtractor` to integrate custom image sources such as hardware devices, network locations, or specialized capture workflows.

For implementation details, see [About image extractors](workspace-sdk-image-extractors).

## Timeline components

### TimelineProvider

Provides data for timeline visualizations. `TimelineProvider` inherits from `DependencyObject` (not `Component`). Use `TimelineProviderBuilder` to register providers with the component system.

> For a complete example, see TimelineProviderSample in the SDK samples.

## Other components

### LogonProvider

Customizes logon behavior. Inherit from `LogonProvider`.

### CustomAction

Builds custom action UI. Use `CustomActionBuilder`, `CustomActionContainer`, and `CustomActionView`.

### Incident

Builds incident UI. Use `IncidentBuilder`, `IncidentContainer`, and `IncidentView`.
