# About map extensions

The Workspace SDK provides components for extending Security Center maps with custom objects, panels, layers, and visualizations. Map extensions integrate with both geo-referenced and non-geo-referenced maps.

Use a map extension when the behavior belongs in the map itself, such as rendering custom map objects, adding map-specific side panels, or extending the Config Tool map designer.

## How map extensions work

Map extensions are registered as workspace components from a module's `Load` method and removed in `Unload()`. The host activates each component type at different points in the map workflow: providers and searchers respond to map context, view builders render objects already supplied to the map, and panels and layers extend the active map surface.

Register each component once in `Load` and scope it at runtime. `MapObjectProvider`, `MapLayerBuilder`, and `MapPanelBuilder` return `false` from `IsSupported` for a map they do not handle, and `MapImporter` returns `false` from `CanExecute`. `MapObjectViewBuilder` returns views only for the map objects it handles, and `MapSearcher` runs on every search, so filter inside `Search`. To withhold a component from an entire application, check `Workspace.ApplicationType` before registering it.

## Map component types

> [!NOTE]
> The map extension components on this page do not require an [SDK certificate](workspace-sdk-certificates).

Six component types extend maps:

| Component | Area | Purpose |
|-----------|------|---------|
| MapObjectProvider | Security Desk, Config Tool | Supplies custom objects to display on maps. |
| MapObjectViewBuilder | Security Desk, Config Tool | Creates visual representations of map objects. |
| MapLayerBuilder | Security Desk, Config Tool | Adds custom overlay layers to maps. |
| MapPanelBuilder | Security Desk, Config Tool | Adds dockable or floating panels beside the map. |
| MapSearcher | Security Desk, Config Tool | Returns map locations that match an operator's map search. |
| MapImporter | Config Tool | Adds a command to the map designer's Import menu that imports objects onto the open map. |

## Namespaces and assemblies

The types on this page are declared across several namespaces, and the namespace does not always follow from the type name. `MapLayerBuilder` is declared in `Genetec.Sdk.Workspace.Maps` beside `MapLayer`, while every other builder is declared in a namespace named after the component class it contains.

| Namespace | Contains |
|-----------|----------|
| `Genetec.Sdk` | `GeoCoordinate`, `GeoBounds`, `ApplicationType` |
| `Genetec.Sdk.Entities` | `Map`, `Area` |
| `Genetec.Sdk.Entities.Maps` | `MapObject`, `MapObjectAttribute`, `CameraMapObject` |
| `Genetec.Sdk.Workspace.Components` | `MapContext` |
| `Genetec.Sdk.Workspace.Components.MapObjectProvider` | `MapObjectProvider`, `MapObjectProviderContext` |
| `Genetec.Sdk.Workspace.Components.MapObjectViewBuilder` | `MapObjectViewBuilder` |
| `Genetec.Sdk.Workspace.Components.MapPanel` | `MapPanel`, `MapPanelBuilder`, `MapPanelContext` |
| `Genetec.Sdk.Workspace.Components.MapSearcher` | `MapSearcher`, `MapSearcherContext`, `MapSearcherResult` |
| `Genetec.Sdk.Workspace.Components.MapImporter` | `MapImporter`, `MapImporterContext`, `MapImporterResult` |
| `Genetec.Sdk.Workspace.Maps` | `MapLayer`, `ExternalMapLayer`, `MapLayerBuilder`, `MapObjectView`, `MapObjectVisual`, `IMapObjectView`, `IMapControl`, `MapDesignerAttribute`, `ModificationFlags`, `RelativeSizeMode` |
| `Genetec.Sdk.Workspace.Pages` | `Page` |
| `Genetec.Sdk.Workspace.Pages.Tiles` | `TileState` |

`Genetec.Sdk.dll` supplies the `Genetec.Sdk` and `Genetec.Sdk.Entities` namespaces, and `Genetec.Sdk.Workspace.dll` supplies the `Genetec.Sdk.Workspace` namespaces. The Workspace SDK targets the .NET Framework, so build map extensions for `net481` with `<UseWPF>true</UseWPF>`.

## MapObjectProvider

A `MapObjectProvider` supplies custom objects for display on maps. Objects are queried based on the current map context.

### Creating a provider

Inherit from `MapObjectProvider`, override `IsSupported` to return `false` for maps your provider does not handle, and override `Query` to return the objects to display. Security Center calls `IsSupported` before `Query`, so put the map test there rather than returning `null` from `Query`.

```csharp
public sealed class VehicleProvider : MapObjectProvider
{
    private readonly IVehicleFeed m_feed;

    public VehicleProvider(IVehicleFeed feed) => m_feed = feed;

    public override string Name => "Vehicle Provider";
    public override Guid UniqueId => new Guid("33333333-3333-3333-3333-333333333333");

    public override bool IsSupported(MapObjectProviderContext context)
    {
        var map = Workspace.Sdk.GetEntity(context.MapId) as Map;
        return map?.IsGeoReferenced == true;
    }

    public override IList<MapObject> Query(MapObjectProviderContext context)
    {
        var results = new List<MapObject>();

        foreach (var vehicle in m_feed.GetVehiclesWithin(context.ViewArea))
        {
            results.Add(new VehicleMapObject
            {
                VehicleId = vehicle.VehicleId,
                Latitude = vehicle.Latitude,
                Longitude = vehicle.Longitude
            });
        }

        return results;
    }
}
```

`Query` runs on a background thread, so do not access user interface elements from it. To add, remove, or redraw objects after the initial query, call the protected `Invalidate(Guid mapId, IList<MapObject> addedItems, IList<MapObject> removedItems, IList<MapObject> invalidatedItems)` method. Pass `null` for any list that does not apply.

### MapObjectProviderContext

The context provides information about the map being queried:

| Property | Description |
|----------|-------------|
| `MapId` | The map entity GUID |
| `EditMode` | Whether the current map is in edit mode |
| `Page` | The current page when available. Read it only on the workspace UI thread |
| `TileState` | The current tile state when the map is displayed in a tile. Read it only on the workspace UI thread |
| `ViewArea` | The current visible map bounds |

Security Center calls `IsSupported` and `Query` on a background thread, so reading `Page` or `TileState` directly in either one throws `InvalidOperationException`. Read them through `Workspace.Dispatcher.Invoke`.

### Registering the provider

Pass your own `IVehicleFeed` implementation to the provider, then initialize it before registering it.

```csharp
public class SampleModule : Module
{
    private VehicleProvider m_provider;

    public override void Load()
    {
        m_provider = new VehicleProvider(new FleetServiceFeed());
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

A `MapLayerBuilder` creates custom overlay layers for maps, such as heat maps, data visualizations, and interactive drawing surfaces. Security Center calls `CreateLayers()` for each supported map surface.

### MapLayerBuilder members

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string | Component display name. Abstract; you must override it. |
| `UniqueId` | Guid | Unique component identifier. Abstract; you must override it. |
| `Priority` | int | Order in which Security Center invokes the builders, ascending. Defaults to `int.MaxValue`, so a builder that does not override it runs last. Every supported builder contributes its layers; this value does not select between them. |
| `CreateLayers(MapContext)` | `IList<MapLayer>` | Creates the layers for a map surface. Abstract; you must override it. Return at least one layer when `IsSupported()` returns `true`. |
| `IsSupported(MapContext)` | bool | Returns `true` when the builder supports the supplied context. Abstract; you must override it. |

Return `false` from `IsSupported()` for a map your builder does not handle. Security Center then does not call `CreateLayers()` for that map.

Do not branch on `MapContext.EditMode`. Security Center supplies `false` in every context it passes to a `MapLayerBuilder`, including in the Config Tool map designer, so a test for `true` never runs. To keep an overlay out of the map designer, check `Workspace.ApplicationType` in the module's `Load` method and register the builder only in Security Desk.

### MapContext

The context provides map information:

| Property | Description |
|----------|-------------|
| `MapId` | The map entity GUID |
| `EditMode` | Whether the map designer requested the work. Security Center supplies `false` in every `MapContext` a map extension receives, so do not branch on it |
| `MapType` | The underlying map type identifier |

### MapLayer

A `MapLayer` supplies the Windows Presentation Foundation (WPF) element that Security Center renders over a map. Override `CreatePanel()` to return the element that draws the overlay and receives pointer input. Security Center can reuse the layer when the displayed map changes, so use the layer's current `Map` value and respond to `Update(MapContext)` instead of retaining the map from the first context.

| Member | Type | Description |
|--------|------|-------------|
| `Id` | Guid | Layer identifier. Use a unique value for each layer. |
| `Name` | string | Layer display name. |
| `InitialPriority` | int | Initial layer order. Use a high value for an interaction surface that must appear above map-object visuals. |
| `Map` | Guid | Identifier of the map currently displayed by the layer. |
| `IsDisplayed` | bool | Whether the layer is displayed. |
| `CreatePanel()` | UIElement | Creates the element rendered over the map. Protected, so declare the override as `protected override UIElement CreatePanel()`. |
| `ViewArea` | GeoBounds | Current visible bounds of the layer. |
| `Size` | Size | Current size of the layer. |
| `CoordinateToPixel(GeoCoordinate)` | Point | Converts a map coordinate to a position in the layer. |
| `PixelToCoordinate(Point)` | GeoCoordinate | Converts a layer position to a map coordinate. |
| `Update(MapContext)` | void | Called when Security Center re-attaches an existing layer to a map view. It is not called on pan, zoom, or resize. |
| `OnViewAreaChanged()` | void | Override to redraw when the operator pans or zooms. |
| `OnSizeChanged()` | void | Override to redraw when the layer is resized. |
| `OnMapChanged()` | void | Override to react when the displayed map changes. |
| `OnIsDisplayedChanged()` | void | Override to react when the layer is shown or hidden. |

Keep an interactive overlay's `IsHitTestVisible` property set to `false` while its tool is inactive. When the operator activates the tool, set a non-null background, such as `Brushes.Transparent`, and enable hit testing so that the element can capture pointer input. Disable hit testing again when the gesture ends so that normal map interaction resumes.

`MapLayer.EnableHitTest` enables custom map-object hit testing and the layer's map mouse-down callbacks. It does not enable WPF pointer input on the element returned by `CreatePanel()`.

## MapPanelBuilder

`MapPanelBuilder` adds a dockable or floating panel to the map interface. Use a map panel when your extension needs persistent controls, status, or selection details beside the map instead of rendering directly on the map surface.

### MapPanelBuilder members

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string | Component display name. |
| `UniqueId` | Guid | Unique component identifier. |
| `Priority` | int | Display order. Lower values are preferred. |
| `CreateView()` | `MapPanel` | Creates the panel instance. Public and abstract. Do not confuse it with `MapPanel.CreateView()`, which is protected and returns a `UIElement`. |
| `IsSupported(MapPanelContext)` | bool | Returns `true` when the panel is available for the current map. The base implementation returns `true`, so a builder that does not override it makes the panel available on every map. |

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

    protected override ImageSource CreateIcon()
    {
        var geometry = new EllipseGeometry(new Point(8, 8), 6, 6);
        var drawing = new GeometryDrawing(Brushes.SteelBlue, null, geometry);
        return new DrawingImage(drawing);
    }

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
| `MinDockedSize` | Size | Minimum docked size. Abstract; you must override it. |
| `MaxDockedSize` | Size | Maximum docked size. Abstract; you must override it. |
| `SupportedDockPositions` | `IList<Dock>` | Allowed dock positions. Defaults to all sides. |
| `SupportsFloating` | bool | Whether floating mode is allowed. |
| `Workspace` | Workspace | Workspace the panel was initialized with. |
| `IsEnabled` | bool | Whether the panel is enabled. |
| `UniqueId` | Guid | Panel identifier. Abstract; you must override it. |
| `Initialize(Workspace)` | void | Initialize the panel after creation. Abstract; you must override it. |
| `CreateIcon()` | ImageSource | Creates the icon shown in the map interface. Protected and abstract; you must override it. |
| `CreateView()` | UIElement | Creates the panel content. Protected and abstract; you must override it. |
| `OnPanelClicked()` | void | Called when the operator clicks the panel. |
| `OnMapControlChanged()` | void | Called when the active map control changes. |

## Combining a layer with a panel

A map layer owns content rendered over the map. A map panel owns controls and status displayed beside the map. Use both components when an operator needs panel controls to change the behavior or appearance of an overlay.

`MapLayer` does not expose `IMapControl`. It provides its own map identifier and coordinate-conversion methods. When a layer needs an operation defined by `IMapControl`, use a companion `MapPanel`. Security Center assigns the current control to `MapPanel.MapControl` and then calls `OnMapControlChanged()`.

Create shared state in the workspace module and pass it to the layer and panel builders. In `OnMapControlChanged()`, provide the current `IMapControl` to that shared state. Associate interaction state with the map control instead of only the map identifier because more than one Maps task can display the same map.

Disable overlay input when an interaction is inactive, and remove event subscriptions when the layer is disposed or the module unloads. These lifecycle boundaries prevent an overlay from blocking normal map input or retaining a closed Maps task.

## Custom map objects

Create a custom map object by inheriting from `MapObject`. Its constructor is protected and takes the map object type identifier, so pass that identifier from your own constructor.

Apply `MapObjectAttribute` to every custom map object class. Security Center reads the type identifier, the view type, and the serialization flag from that attribute on the concrete class, and it does not inherit the attribute from a base class. A class without it throws `NullReferenceException` as soon as the map reads the object's type.

Pass the view type. The overload that omits it leaves the object with no view of its own, so Security Center renders it only where a `MapObjectViewBuilder` supplies one. That builder does not run in the Config Tool map designer, so an object declared without a view type renders nothing there.

`Latitude` and `Longitude` are declared `virtual`, so you can override them.

```csharp
[MapObject(VehicleMapObject.TypeId, typeof(VehicleMapObjectView), false)]
public class VehicleMapObject : MapObject
{
    public const string TypeId = "99999999-9999-9999-9999-999999999999";

    public VehicleMapObject()
        : base(new Guid(TypeId))
    {
    }

    public string VehicleId { get; set; }
}
```

### Updating map object positions

Assigning `Latitude` or `Longitude` on a map object that is already displayed repositions it without a call to `Invalidate()`. Security Center discards a change of `1E-06` degrees or less, so accumulate small movements rather than applying each one.

```csharp
public sealed class VehicleTracker
{
    private const double MinimumChange = 1E-06;

    private readonly VehicleMapObject m_vehicle;

    public VehicleTracker(VehicleMapObject vehicle) => m_vehicle = vehicle;

    public void UpdatePosition(GeoCoordinate newPosition)
    {
        if (Math.Abs(m_vehicle.Latitude - newPosition.Latitude) <= MinimumChange &&
            Math.Abs(m_vehicle.Longitude - newPosition.Longitude) <= MinimumChange)
        {
            return;
        }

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

The builder receives the current `MapContext`, which lets you inspect the active map while deciding how to render the supplied objects.

Call `Initialize(mapObject)` on every view you return. Security Center discards any view whose `MapObject` is null, and any `MapObjectView` whose `MapObject.Id` does not match one of the objects supplied in the `mapObjects` parameter of `CreateViews`. Discarded views produce no error, so a view that never appears on the map usually means the association is missing.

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

`MapObjectView` derives from `UserControl`. It handles selection state, relative sizing, coordinate conversion, and access to the current map control.

| Member | Type | Description |
|--------|------|-------------|
| `MapObject` | MapObject | Map object associated with the view. |
| `MapControl` | IMapControl | Current map control for coordinate conversion and interaction. |
| `IsSelected` | bool | Whether the view is currently selected. |
| `RelativeSizeMode` | RelativeSizeMode | Controls whether the view scales with zoom. Defaults to `Auto`. |
| `RelativeWidth` | double | Width relative to map scale. |
| `RelativeHeight` | double | Height relative to map scale. |
| `Initialize(MapObject)` | void | Associates the view with a map object. |
| `CreateMapObject()` | MapObject | Creates a map object from the view when a designer tool places an item. Returns `null` unless you override it. |
| `FillMapObject()` | void | Writes the view's current state back into its map object. Override it to persist custom properties from the designer. |

`RelativeSizeMode` has five values:

| Value | Description |
|-------|-------------|
| `Auto` | Size comes from the map object when it implements `ISizableMapObject`. |
| `Degrees` | `RelativeWidth` and `RelativeHeight` are in degrees. |
| `Meters` | `RelativeWidth` and `RelativeHeight` are in meters. |
| `Feet` | `RelativeWidth` and `RelativeHeight` are in feet. |
| `Pixels` | The view keeps a fixed pixel size at every zoom level. |

### MapObjectVisual

`MapObjectVisual` is a lower-level alternative to `MapObjectView`. It implements `IMapObjectView` on top of `DrawingVisual` instead of `UserControl`.

Use `MapObjectVisual` when you want lightweight custom drawing without a WPF control tree. It does not receive routed WPF input events. Its pointer callbacks run only for a visual that Security Center hit tests through a `MapLayer` whose `EnableHitTest` override returns `true`; `EnableHitTest` returns `false` unless you override it, and the layers Security Center supplies are not hit tested. Use `MapObjectView` when you need normal WPF input handling.

| Member | Type | Description |
|--------|------|-------------|
| `MapObject` | MapObject | Associated map object. |
| `MapControl` | IMapControl | Current map control. |
| `LayerId` | Guid | Layer where the visual should appear. When left at its default value, the layer comes from `MapObject.LayerId`. |
| `IsSelected` | bool | Whether the visual is currently selected. |
| `Initialize(MapObject)` | void | Associates the visual with a map object. |
| `Render()` | void | Override to draw the visual contents. |
| `Reposition()` | void | Override to update the visual's placement when the map changes. |
| `OnPreviewMouseDown(MouseButtonEventArgs)` | void | Override to handle a pointer press before the map does. |
| `OnMouseDown(MouseButtonEventArgs)` | void | Override to handle a pointer press. |
| `OnMouseMove(MouseEventArgs)` | void | Override to handle pointer movement. |
| `OnMouseEnter(MouseEventArgs)` | void | Override to react when the pointer enters the visual. |
| `OnMouseLeave(MouseEventArgs)` | void | Override to react when the pointer leaves the visual. |
| `DisplayBubbleContent(FrameworkElement)` | void | Shows a popup anchored to the visual. |
| `DisplayTile(ContentGroup)` | void | Opens content in a tile from the map visual. |

### Map designer behavior

Apply `MapDesignerAttribute` to a custom `MapObjectView` class when the object can be created or edited in the map designer.

| Property | Type | Description |
|----------|------|-------------|
| `CanRotate` | `bool` | Whether the designer allows rotation. Defaults to `false`. |
| `IsFixedRatio` | `bool` | Whether the designer keeps the same width-to-height ratio while resizing. Defaults to `false`. |
| `IsSelectable` | `bool` | Whether the object can be selected in the designer. Defaults to `false`. |

All three default to `false`, so a bare `[MapDesigner]` produces an object that cannot be selected or rotated. Set the properties you need:

```csharp
[MapDesigner(CanRotate = true, IsFixedRatio = true, IsSelectable = true)]
public sealed class ChargingStationMapObjectView : MapObjectView
{
    public ChargingStationMapObjectView()
    {
        Content = new TextBlock { Text = "Charging station" };
    }
}
```

## ModificationFlags

`InvalidatedEventArgs.Flags` uses `ModificationFlags` to describe what changed on a map object. The type carries `FlagsAttribute`, so test it with `HasFlag`.

| Value | Numeric value | Description |
|-------|---------------|-------------|
| `None` | 0 | No change. |
| `Position` | 1 | The object position changed. |
| `Size` | 2 | The object size changed. |
| `File` | 4 | The attached file changed. |
| `Link` | 8 | The linked entity changed. |
| `Custom` | 16 | A custom change occurred. |
| `All` | 2147483647 | Treat all fields as changed. |

In a `MapObjectView`, call `base.OnInvalidated(e)` first. The base implementation copies `RelativeWidth` and `RelativeHeight` from the map object only when `Size` is set on `e.Flags`, `RelativeSizeMode` is `Auto`, and the object implements `ISizableMapObject`.

## ExternalMapLayer

`ExternalMapLayer` derives from `MapLayer` and adds one abstract method, `CreateLayer()`, for a layer backed by an external map implementation. `CreateLayer()` returns `object`: return the native layer instance that the underlying map engine expects.

## MapSearcher

`MapSearcher` returns the locations that match the text an operator types in the map search box. Security Center calls `Search()` on every registered searcher and lists the merged results.

### MapSearcherContext

| Property | Type | Description |
|----------|------|-------------|
| `Text` | string | Search text entered by the operator. |
| `MapId` | Guid | Currently displayed map entity identifier. |
| `ViewArea` | GeoBounds | Current visible map bounds. |

### MapSearcherResult

`MapSearcherResult` has no parameterless constructor, and `Id` has no public setter. Create each result with one of the three constructors, then set the optional properties.

| Constructor | Description |
|-------------|-------------|
| `MapSearcherResult(Guid id, GeoCoordinate location, string title)` | Creates a result at a coordinate. |
| `MapSearcherResult(Guid id, GeoBounds viewArea, string title)` | Creates a result for an area. |
| `MapSearcherResult(MapObject mapObject, string title)` | Creates a result for a map object, taking `Id` and `Location` from it. |

| Member | Type | Description |
|--------|------|-------------|
| `Id` | Guid | Result identifier, supplied through the constructor. |
| `Title` | string | Result text shown in the search list. |
| `Location` | GeoCoordinate | Coordinate of the result. |
| `ViewArea` | GeoBounds | Bounds used to display the result. |
| `MapObject` | MapObject | Map object associated with the result, when one exists. |
| `Icon` | ImageSource | Icon shown with the result. |
| `IsExactMatch` | bool | Whether the result is an exact match. |
| `Priority` | int | Result order, ascending. Defaults to `int.MaxValue`. |
| `OnSelected(IMapControl, CancelEventArgs)` | void | Override to run code when the operator selects the result. Set `e.Cancel` to `true` when your result must position the map itself. |

### Creating a searcher

Supply the searchable data to the searcher and return one result per match. Return an empty list when nothing matches.

```csharp
public class LocationSearcher : MapSearcher
{
    private readonly IReadOnlyCollection<NamedLocation> m_locations;

    public LocationSearcher(IReadOnlyCollection<NamedLocation> locations) => m_locations = locations;

    public override string Name => "Location Searcher";
    public override Guid UniqueId => new Guid("88888888-8888-8888-8888-888888888888");

    public override IList<MapSearcherResult> Search(MapSearcherContext context)
    {
        var results = new List<MapSearcherResult>();

        foreach (var location in m_locations)
        {
            if (location.Name.IndexOf(context.Text, StringComparison.OrdinalIgnoreCase) < 0)
                continue;

            results.Add(new MapSearcherResult(location.Id, location.Coordinate, location.Name)
            {
                IsExactMatch = string.Equals(location.Name, context.Text, StringComparison.OrdinalIgnoreCase),
                Priority = 0
            });
        }

        return results;
    }
}
```

## MapImporter

`MapImporter` adds a command to the Import menu of the Config Tool map designer. The command imports objects onto the map that is already open; it does not import a map into Security Center. Security Center hides the menu when no registered importer can execute.

`MapImporterContext` supplies `MapId`, `AreaId` (the area that owns the map), and `ViewArea` (the current bounds). Override the abstract `Title` property to label the menu command, and implement the abstract `ExecuteAsync(MapImporterContext)` to perform the import. Override `CanExecute(MapImporterContext)` when the command must not always appear; it returns `true` when you do not override it. `MapImporterResult` reports success, in `Selection` the identifiers of the objects to select, and in `ViewArea` the bounds to display on completion.

## Geo-referenced maps

A map extension that converts coordinates or places objects by latitude and longitude requires a geo-referenced map. Check the `IsGeoReferenced` property before you rely on it:

```csharp
public bool SupportsGeoReferencedMap(Workspace workspace, Guid mapId)
{
    var map = workspace.Sdk.GetEntity(mapId) as Map;
    return map?.IsGeoReferenced == true;
}
```

> See the [MapControl sample in ControlsSample](https://github.com/Genetec/DAP/tree/main/Samples/Workspace%20SDK/ControlsSample/MapControl) and [MapSample](https://github.com/Genetec/DAP/tree/main/Samples/Platform%20SDK/MapSample) in the DAP repository on GitHub for related examples.

## See also

- [About maps](platform-sdk-maps): The `Map` entity, the `MapObject` model, and the shipped concrete map object types.
- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About components](workspace-sdk-components): The component registry and registration lifecycle.
- [About workspace modules](workspace-sdk-modules): Workspace module class and Load/Unload lifecycle.
- [About Workspace SDK certificates](workspace-sdk-certificates): Certificate requirements for workspace components.
- [About workspace services](workspace-sdk-services): Built-in workspace services and how to consume them.
