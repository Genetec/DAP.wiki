# Extending maps

The Workspace SDK provides components for extending Security Center maps with custom objects, layers, and visualizations. Map extensions integrate with both geo-referenced and non-geo-referenced maps.

## Map extension components

> [!NOTE]
> Map components do not require an [SDK certificate](workspace-sdk-certificates).

Map functionality is extended through several component types:

| Component | Purpose |
|-----------|---------|
| MapObjectProvider | Supplies custom objects to display on maps |
| MapObjectViewBuilder | Creates visual representations of map objects |
| MapLayerBuilder | Adds custom overlay layers to maps |
| MapSearcher | Provides search results for map locations |
| MapImporter | Imports external map data |

## MapObjectProvider

A `MapObjectProvider` supplies custom objects for display on maps. Objects are queried based on the current map context.

### Creating a provider

Inherit from `MapObjectProvider` and implement the `Query` method:

```csharp
public sealed class VehicleProvider : MapObjectProvider
{
    public override string Name => "Vehicle Provider";
    public override Guid UniqueId => new Guid("...");

    public override IList<MapObject> Query(MapObjectProviderContext context)
    {
        var map = Workspace.Sdk.GetEntity(context.MapId) as Map;
        if (map?.IsGeoReferenced != true)
            return null;

        return GetVehicleObjects();
    }
}
```

### MapObjectProviderContext

The context provides information about the map being queried:

| Property | Description |
|----------|-------------|
| `MapId` | The map entity GUID |

### Registering the provider

```csharp
public override void Load()
{
    _provider = new VehicleProvider();
    _provider.Initialize(Workspace);
    Workspace.Components.Register(_provider);
}
```

## MapLayerBuilder

A `MapLayerBuilder` creates custom overlay layers for maps, such as heat maps or data visualizations.

### Creating a layer builder

Inherit from `MapLayerBuilder`:

```csharp
public sealed class HeatMapLayerBuilder : MapLayerBuilder
{
    public override string Name => "Heat Map Layer";
    public override Guid UniqueId => new Guid("...");

    public override bool IsSupported(MapContext context)
    {
        var map = Workspace.Sdk.GetEntity(context.MapId) as Map;
        return map?.IsGeoReferenced == true;
    }

    public override IList<MapLayer> CreateLayers(MapContext context)
    {
        return new List<MapLayer> { new MyHeatMapLayer(Workspace) };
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

## Combining providers and layers

Map extensions often combine multiple components. A provider supplies data while a layer visualizes it:

```csharp
public override void Load()
{
    // Register the data provider
    _provider = new VehicleProvider();
    _provider.Initialize(Workspace);
    Workspace.Components.Register(_provider);

    // Register the layer builder with provider reference
    _layerBuilder = new VehicleHeatMapBuilder();
    _layerBuilder.Initialize(Workspace, _provider);
    Workspace.Components.Register(_layerBuilder);
}

public override void Unload()
{
    if (_provider != null)
    {
        Workspace.Components.Unregister(_provider);
        _provider.Dispose();
        _provider = null;
    }

    if (_layerBuilder != null)
    {
        Workspace.Components.Unregister(_layerBuilder);
        _layerBuilder = null;
    }
}
```

## Custom map objects

Create custom map objects by inheriting from `MapObject`. The base class provides `Latitude` and `Longitude` properties that you can override:

```csharp
public class VehicleMapObject : MapObject
{
    public string VehicleId { get; set; }

    // Latitude and Longitude are inherited from MapObject
    // Override them if you need custom behavior
}
```

### Animating map objects

Update object positions dynamically to create animations:

```csharp
public void UpdatePosition(GeoCoordinate newPosition)
{
    _vehicle.Latitude = newPosition.Latitude;
    _vehicle.Longitude = newPosition.Longitude;
    OnPositionChanged?.Invoke(this, newPosition);
}
```

## MapObjectViewBuilder

Creates visual representations for custom map objects. Register view builders to control how objects appear on maps.

## MapSearcher

Implements map search functionality. When users search on maps, your searcher can return matching locations.

### Creating a searcher

```csharp
public class LocationSearcher : MapSearcher
{
    public override string Name => "Location Searcher";
    public override Guid UniqueId => new Guid("...");

    public override IList<MapSearcherResult> Search(MapSearcherContext context)
    {
        // context.Text contains the search query
        // context.MapId is the current map
        // context.ViewArea is the visible map bounds
        return FindMatchingLocations(context.Text);
    }
}
```

## MapImporter

Imports external map data into Security Center. Implement for integrations with external mapping systems.

## Geo-referenced maps

Many map extensions only support geo-referenced maps. Check the `IsGeoReferenced` property:

```csharp
var map = Workspace.Sdk.GetEntity(mapId) as Map;
if (map?.IsGeoReferenced == true)
{
    // Map supports geographic coordinates
}
```

> For complete examples, see HeatMapLayer and DronesTracker in the SDK samples.
