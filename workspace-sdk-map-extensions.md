# About map extensions

The Workspace SDK provides components for extending Security Center maps with custom objects, panels, layers, and visualizations. Map extensions integrate with both geo-referenced and non-geo-referenced maps.

Use a map extension when the behavior belongs in the map itself, such as rendering custom map objects, adding map-specific side panels, or extending the Config Tool map designer.

## How map extensions work

Map extensions are registered as workspace components from a module's `Load` method and removed in `Unload()`. The host activates each component type at different points in the map workflow: providers and searchers respond to map context, view builders render objects already supplied to the map, and panels and layers extend the active map surface.

Register only the map extensions that apply to the current application and scenario.

## Map component types

> [!NOTE]
> The public map extension components on this page do not require an [SDK certificate](workspace-sdk-certificates).

Map functionality is extended through several component types:

| Component | Area | Purpose |
|-----------|------|---------|
| MapObjectProvider | Security Desk, Config Tool | Supplies custom objects to display on maps. |
| MapObjectViewBuilder | Security Desk, Config Tool | Creates visual representations of map objects. |
| MapLayerBuilder | Security Desk, Config Tool | Adds custom overlay layers to maps. |
| MapPanelBuilder | Security Desk, Config Tool | Adds dockable or floating panels beside the map. |
| MapSearcher | Security Desk, Config Tool | Provides search results for map locations. |
| MapImporter | Security Desk, Config Tool | Imports external map data. |

## MapObjectProvider

A `MapObjectProvider` supplies custom objects for display on maps. Objects are queried based on the current map context.

### Creating a provider

Inherit from `MapObjectProvider` and implement the `Query` method:

```csharp
public sealed class VehicleProvider : MapObjectProvider
{
    public override string Name => "Vehicle Provider";
    public override Guid UniqueId => new Guid("33333333-3333-3333-3333-333333333333");

    public override IList<MapObject> Query(MapObjectProviderContext context)
    {
        var map = Workspace.Sdk.GetEntity(context.MapId) as Map;
        if (map?.IsGeoReferenced != true)
            return null;

        return new List<MapObject>();
    }
}
```

### MapObjectProviderContext

The context provides information about the map being queried:

| Property | Description |
|----------|-------------|
| `MapId` | The map entity GUID |
| `EditMode` | Whether the current map is in edit mode |
| `Page` | The current page when available |
| `TileState` | The current tile state when the map is displayed in a tile |
| `ViewArea` | The current visible map bounds |

### Registering the provider

```csharp
public class SampleModule : Module
{
    private VehicleProvider m_provider;

    public override void Load()
    {
        m_provider = new VehicleProvider();
        m_provider.Initialize(Workspace);
        Workspace.Components.Register(m_provider);
    }

    public override void Unload()
    {
        if (m_provider != null)
        {
            Workspace.Components.Unregister(m_provider);
            m_provider = null;
        }
    }
}
```

## MapLayerBuilder

A `MapLayerBuilder` creates custom overlay layers for maps, such as heat maps or data visualizations.

### Creating a layer builder

Inherit from `MapLayerBuilder`:

```csharp
public sealed class VehicleHeatMapBuilder : MapLayerBuilder
{
    private readonly VehicleProvider m_provider;

    public VehicleHeatMapBuilder(VehicleProvider provider)
    {
        m_provider = provider ?? throw new ArgumentNullException(nameof(provider));
    }

    public override string Name => "Heat Map Layer";
    public override Guid UniqueId => new Guid("44444444-4444-4444-4444-444444444444");

    public override bool IsSupported(MapContext context)
    {
        var map = Workspace.Sdk.GetEntity(context.MapId) as Map;
        return map?.IsGeoReferenced == true;
    }

    public override IList<MapLayer> CreateLayers(MapContext context)
    {
        return new List<MapLayer>();
    }
}
```

### IsSupported method

Override `IsSupported` to control when the layer is available. Check map properties to determine compatibility:

```csharp
public override bool IsSupported(MapContext context)
{
    var map = Workspace.Sdk.GetEntity(context.MapId) as Map;
    return map != null && map.IsGeoReferenced;
}
```

### MapContext

The context provides map information:

| Property | Description |
|----------|-------------|
| `MapId` | The map entity GUID |
| `EditMode` | Whether the current map is in edit mode |
| `MapType` | The underlying map type identifier |

## MapPanelBuilder

`MapPanelBuilder` adds a dockable or floating panel to the map interface. Use a map panel when your extension needs persistent controls, status, or selection details beside the map instead of rendering directly on the map surface.

### MapPanelBuilder members

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string | Component display name. |
| `UniqueId` | Guid | Unique component identifier. |
| `Priority` | int | Display order. Lower values are preferred. |
| `CreateView()` | `MapPanel` | Creates the panel instance. |
| `IsSupported(MapPanelContext)` | bool | Return `true` when the panel should be available for the current map. |

### MapPanelContext

The builder receives a `MapPanelContext` that identifies the current map:

| Member | Type | Description |
|----------|------|-------------|
| `MapId` | Guid | Current map entity identifier. |
| `MapType` | Guid | Underlying map type identifier. |

```csharp
public sealed class MyMapPanelBuilder : MapPanelBuilder
{
    public override string Name => "My Map Panel";
    public override Guid UniqueId => new Guid("55555555-5555-5555-5555-555555555555");
    public override int Priority => 0;

    public override MapPanel CreateView() => new MyMapPanel();

    public override bool IsSupported(MapPanelContext context)
    {
        var map = Workspace.Sdk.GetEntity(context.MapId) as Map;
        return map?.IsGeoReferenced == true;
    }
}

public sealed class MyMapPanel : MapPanel
{
    public override Guid UniqueId => new Guid("66666666-6666-6666-6666-666666666666");
    public override Size MinDockedSize => new Size(250, 180);
    public override Size MaxDockedSize => new Size(500, 360);

    public override void Initialize(Workspace workspace)
    {
        Workspace = workspace;
        Title = "My Map Panel";
    }

    protected override ImageSource CreateIcon() => new DrawingImage();

    protected override UIElement CreateView()
    {
        return new TextBlock { Text = "My map panel" };
    }
}
```

### MapPanel

`MapPanel` defines the panel's UI and runtime behavior after the builder creates it.

| Member | Type | Description |
|--------|------|-------------|
| `Title` | string | Panel header text. |
| `View` | UIElement | Panel content shown when the panel opens. |
| `Icon` | ImageSource | Icon shown in the map interface. |
| `Count` | int | Notification badge count. |
| `Color` | Brush | Accent color used by the panel. |
| `DockPosition` | Dock | Current docked position. |
| `IsFloating` | bool | Whether the panel is floating or docked. |
| `IsOpen` | bool | Whether the panel is currently open. |
| `MapControl` | IMapControl | Current map control. Override `OnMapControlChanged()` to react when it changes. |
| `MinDockedSize` | Size | Minimum docked size. |
| `MaxDockedSize` | Size | Maximum docked size. |
| `SupportedDockPositions` | IList<Dock> | Allowed dock positions. Defaults to all sides. |
| `SupportsFloating` | bool | Whether floating mode is allowed. |
| `Initialize(Workspace)` | void | Initialize the panel after creation. |
| `OnPanelClicked()` | void | Called when the operator clicks the panel. |
| `OnMapControlChanged()` | void | Called when the active map control changes. |

## Combining providers and layers

Map extensions often combine multiple components. A provider supplies data while a layer visualizes it:

```csharp
public class SampleModule : Module
{
    private VehicleProvider m_provider;
    private VehicleHeatMapBuilder m_layerBuilder;

    public override void Load()
    {
        // Register the data provider
        m_provider = new VehicleProvider();
        m_provider.Initialize(Workspace);
        Workspace.Components.Register(m_provider);

        // Register the layer builder with provider reference
        m_layerBuilder = new VehicleHeatMapBuilder(m_provider);
        m_layerBuilder.Initialize(Workspace);
        Workspace.Components.Register(m_layerBuilder);
    }

    public override void Unload()
    {
        if (m_provider != null)
        {
            Workspace.Components.Unregister(m_provider);
            m_provider = null;
        }

        if (m_layerBuilder != null)
        {
            Workspace.Components.Unregister(m_layerBuilder);
            m_layerBuilder = null;
        }
    }
}
```

## Custom map objects

Create custom map objects by inheriting from `MapObject`. The base class provides `Latitude` and `Longitude` properties that you can override:

```csharp
public class VehicleMapObject : MapObject
{
    private static readonly Guid VehicleMapObjectTypeId = new Guid("99999999-9999-9999-9999-999999999999");

    public VehicleMapObject()
        : base(VehicleMapObjectTypeId)
    {
    }

    public string VehicleId { get; set; }

    // Latitude and Longitude are inherited from MapObject
    // Override them if you need custom behavior
}
```

### Animating map objects

Update object positions dynamically to create animations:

```csharp
public sealed class VehicleTracker
{
    private readonly VehicleMapObject m_vehicle;

    public VehicleTracker(VehicleMapObject vehicle)
    {
        m_vehicle = vehicle;
    }

    public void UpdatePosition(GeoCoordinate newPosition)
    {
        m_vehicle.Latitude = newPosition.Latitude;
        m_vehicle.Longitude = newPosition.Longitude;
    }
}
```

## MapObjectViewBuilder

`MapObjectViewBuilder` creates the visual representation for one or more `MapObject` instances that are already on the map. Use it when you want to change how custom or built-in map objects render without changing how those objects are queried.

### MapObjectViewBuilder members

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string | Component display name. |
| `UniqueId` | Guid | Unique component identifier. |
| `Priority` | int | Build order. Lower values are preferred. |
| `CreateViews(IEnumerable<MapObject>, MapContext)` | `IEnumerable<IMapObjectView>` | Creates views for the supplied map objects. |
| `CreateView(MapObject)` | `MapObjectView` | Obsolete single-object overload kept for backward compatibility. |

The builder receives the current `MapContext`, which lets you inspect the active map while deciding how to render the supplied objects.

```csharp
public sealed class VehicleMapObjectViewBuilder : MapObjectViewBuilder
{
    public override string Name => "Vehicle MapObjectView Builder";
    public override Guid UniqueId => new Guid("77777777-7777-7777-7777-777777777777");
    public override int Priority => -10;

    public override IEnumerable<IMapObjectView> CreateViews(IEnumerable<MapObject> mapObjects, MapContext context)
    {
        foreach (var mapObject in mapObjects)
        {
            if (mapObject is VehicleMapObject)
            {
                var view = new VehicleMapObjectView();
                view.Initialize(mapObject);
                yield return view;
            }
        }
    }
}

public sealed class VehicleMapObjectView : MapObjectView
{
    public VehicleMapObjectView()
    {
        Content = new TextBlock { Text = "Vehicle" };
    }
}
```

### MapObjectView

`MapObjectView` is the standard WPF base class for views returned by map object view builders. It handles selection state, relative sizing, coordinate conversion, and access to the current map control.

| Member | Type | Description |
|--------|------|-------------|
| `MapObject` | MapObject | Map object associated with the view. |
| `MapControl` | IMapControl | Current map control for coordinate conversion and interaction. |
| `IsSelected` | bool | Whether the view is currently selected. |
| `RelativeSizeMode` | RelativeSizeMode | Controls whether the view scales with zoom. |
| `RelativeWidth` | double | Width relative to map scale. |
| `RelativeHeight` | double | Height relative to map scale. |
| `Initialize(MapObject)` | void | Associates the view with a map object. |
| `CreateMapObject()` | MapObject | Creates a map object from the view. This is also the mechanism used by map designer tools when placing items. |

### MapObjectVisual

`MapObjectVisual` is a lower-level alternative to `MapObjectView`. It implements `IMapObjectView` on top of `DrawingVisual` instead of `UserControl`.

Use `MapObjectVisual` when you want lightweight custom drawing without a WPF control tree. It is intended for non-interactive visuals. If you need normal WPF input handling, use `MapObjectView` instead.

| Member | Type | Description |
|--------|------|-------------|
| `MapObject` | MapObject | Associated map object. |
| `MapControl` | IMapControl | Current map control. |
| `LayerId` | Guid | Layer where the visual should appear. |
| `IsSelected` | bool | Whether the visual is currently selected. |
| `Initialize(MapObject)` | void | Associates the visual with a map object. |
| `Render()` | void | Override to draw the visual contents. |
| `Reposition()` | void | Override to update the visual's placement when the map changes. |
| `DisplayBubbleContent(...)` | void | Shows a popup anchored to the visual. |
| `DisplayTile(ContentGroup)` | void | Opens content in a tile from the map visual. |

### Map designer behavior

Apply `MapDesignerAttribute` to a custom `MapObjectView` class when the object can be created or edited in the map designer.

| Property | Type | Description |
|----------|------|-------------|
| `CanRotate` | `bool` | Whether the designer allows rotation. |
| `IsFixedRatio` | `bool` | Whether the designer keeps the same width-to-height ratio while resizing. |
| `IsSelectable` | `bool` | Whether the object can be selected in the designer. |

```csharp
[MapDesigner(CanRotate = true, IsFixedRatio = true, IsSelectable = true)]
public sealed class VehicleMapObjectView : MapObjectView
{
}
```

### ExternalMapLayer

`ExternalMapLayer` inherits `MapLayer` and adds a single abstract method, `CreateLayer()`, for cases where the rendered layer is backed by an external map implementation rather than the default SDK layer behavior.

### ModificationFlags

Map invalidation and designer updates use `ModificationFlags` to describe what changed on a map object.

| Value | Description |
|-------|-------------|
| `None` | No change. |
| `Position` | The object position changed. |
| `Size` | The object size changed. |
| `File` | The attached file changed. |
| `Link` | The linked entity changed. |
| `Custom` | A custom change occurred. |
| `All` | Treat all fields as changed. |

## MapSearcher

Implements map search functionality. When users search on maps, your searcher can return matching locations.

### Creating a searcher

```csharp
public class LocationSearcher : MapSearcher
{
    public override string Name => "Location Searcher";
    public override Guid UniqueId => new Guid("88888888-8888-8888-8888-888888888888");

    public override IList<MapSearcherResult> Search(MapSearcherContext context)
    {
        // context.Text contains the search query
        // context.MapId is the current map
        // context.ViewArea is the visible map bounds
        return new List<MapSearcherResult>();
    }
}
```

## MapImporter

Imports external map data into Security Center. Implement for integrations with external mapping systems.

## Geo-referenced maps

Many map extensions only support geo-referenced maps. Check the `IsGeoReferenced` property:

```csharp
public bool SupportsGeoReferencedMap(Workspace workspace, Guid mapId)
{
    var map = workspace.Sdk.GetEntity(mapId) as Map;
    return map?.IsGeoReferenced == true;
}
```

> See the [MapControl sample in ControlsSample](https://github.com/Genetec/DAP/tree/main/Samples/Workspace%20SDK/ControlsSample/MapControl) and the [MapObjectsSample](https://github.com/Genetec/DAP/tree/main/Samples/Platform%20SDK/MapObjectsSample) for related examples.

## See also

- [About maps](platform-sdk-maps): The `Map` entity, the `MapObject` model, and the shipped concrete map object types.
- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About components](workspace-sdk-components): The component registry and registration lifecycle.
- [About workspace modules](workspace-sdk-modules): Workspace module class and Load/Unload lifecycle.
- [About Workspace SDK certificates](workspace-sdk-certificates): Certificate requirements for workspace components.
- [About workspace services](workspace-sdk-services): Built-in workspace services and how to consume them.
