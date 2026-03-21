# Creating tile extensions

Tile extensions add custom functionality to Security Desk's tile-based monitoring interface. The Workspace SDK provides three complementary component types for extending tiles: widgets for the right-side controls panel, views for content inside tiles, and properties for configuration tabs.

## Understanding tiles

Security Desk displays content in tiles arranged on tile pages. Each tile has a `TileState` that contains the current `ContentGroup`, which in turn contains the active `Content`. Tile extensions respond to changes in this hierarchy through the shared `TilePluginContext`.

### TilePluginContext

All tile components receive a `TilePluginContext` that provides access to the current tile state:

| Property | Type | Description |
|----------|------|-------------|
| `Page` | TilePage | The active tile page |
| `TileState` | TileState | The selected tile's state |
| `ContentGroup` | ContentGroup | Content group displayed in the tile |
| `Content` | Content | Current content within the group |

Use these properties in your `IsSupported` method to determine whether your component applies to the current tile content.

## Tile widgets

Tile widgets appear in Security Desk's right-side controls panel, stacked below built-in widgets like camera playback controls, PTZ controls, or door status. When you select a tile, widgets registered for that content type appear in the controls panel. Use them to display supplementary information or controls related to the tile's content.

### TileWidgetBuilder

Create a builder class that inherits from `TileWidgetBuilder`:

```csharp
public class MyTileWidgetBuilder : TileWidgetBuilder
{
    public override string Name => "My Tile Widget";
    public override Guid UniqueId => new Guid("...");
    public override string Title => "Widget Title";
    public override int Priority => 100;

    public override bool IsSupported(TilePluginContext context)
    {
        return context.Content is VideoContent;
    }

    public override TileWidget CreateView()
    {
        return new MyTileWidget();
    }
}
```

### TileWidgetBuilder API

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string | Component display name |
| `UniqueId` | Guid | Unique component identifier |
| `Title` | string | Widget header displayed in the controls panel |
| `Priority` | int | Display order (lower values appear first) |
| `IsSupported(TilePluginContext)` | bool | Return true when the widget applies |
| `CreateView()` | TileWidget | Factory method to create the widget |

### TileWidget

Implement the widget view by inheriting from `TileWidget`:

```csharp
public class MyTileWidget : TileWidget
{
    private readonly MyWidgetControl m_control = new MyWidgetControl();

    public override UIElement View => m_control;

    protected override void OnContentChanged()
    {
        m_control.UpdateDisplay(Content);
    }
}
```

### TileWidget API

| Member | Type | Description |
|--------|------|-------------|
| `View` | UIElement | The widget's visual content |
| `Page` | TilePage | Current tile page (read-only) |
| `TileState` | TileState | Current tile state (read-only) |
| `ContentGroup` | ContentGroup | Current content group (read-only) |
| `Content` | Content | Current content (read-only) |
| `Update(TilePluginContext)` | void | Called by the framework to update the widget's context |

The `TileWidget` automatically synchronizes its properties when `Update` is called. The `TileState` property is set from the context, which triggers `ContentGroup` to update from `TileState.Content`, which in turn updates `Content` from `ContentGroup.Current`. This cascading update fires the corresponding lifecycle callbacks.

### TileWidget lifecycle

TileWidget provides virtual methods that fire when the tile context changes:

| Method | Invoked when |
|--------|--------------|
| `OnPageChanged()` | The tile page changes |
| `OnTileStateChanged()` | The tile state changes |
| `OnContentGroupChanged()` | The content group changes |
| `OnContentChanged()` | The content changes |

Override these methods to update your widget's display when the tile content changes.

## Tile views

Tile views render custom content directly inside the tile area itself. When you select a tile displaying supported content, tile views appear within the tile's visual space. Use them to display custom entity visualizations, overlays, or annotations on top of or instead of the default content.

### TileViewBuilder

Create a builder that inherits from `TileViewBuilder`:

```csharp
public class MyTileViewBuilder : TileViewBuilder
{
    public override string Name => "My Tile View";
    public override Guid UniqueId => new Guid("...");
    public override int Priority => 100;

    public override bool IsSupported(TilePluginContext context)
    {
        return context.Content is VideoContent;
    }

    public override TileView CreateView()
    {
        return new MyTileView();
    }
}
```

### TileViewBuilder API

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string | Component display name |
| `UniqueId` | Guid | Unique component identifier |
| `Priority` | int | Display order (lower values appear first) |
| `IsSupported(TilePluginContext)` | bool | Return true when the view applies |
| `CreateView()` | TileView | Factory method to create the view |

### TileView

Implement the view by inheriting from `TileView`:

```csharp
public class MyTileView : TileView
{
    private readonly MyOverlayControl m_overlay = new MyOverlayControl();

    public MyTileView()
    {
        Placement = Placement.OverVideo;
    }

    public override UIElement View => m_overlay;

    public override void Update(TilePluginContext context)
    {
        m_overlay.UpdateOverlay(context.Content);
    }
}
```

### TileView API

| Member | Type | Description |
|--------|------|-------------|
| `View` | UIElement | The view's visual content |
| `Placement` | Placement | Where the view appears in the tile |
| `Update(TilePluginContext)` | void | Called when the tile context changes |

### Placement options

The `Placement` property controls where the view appears within the tile:

| Value | Description |
|-------|-------------|
| `Normal` | Constrained below the tile toolbar (default) |
| `Extended` | Full tile area below the toolbar |
| `OverVideo` | Overlaid on top of video content |

## Tile properties

Tile properties add custom tabs to the bottom of Security Desk's right-side controls panel, alongside the built-in "General" tab. When you select a tile displaying supported content, your custom tab appears and provides configuration options specific to that content type.

### TilePropertiesBuilder

Create a builder that inherits from `TilePropertiesBuilder`:

```csharp
public class MyTilePropertiesBuilder : TilePropertiesBuilder
{
    public override string Name => "My Tile Properties";
    public override Guid UniqueId => new Guid("...");
    public override string Title => "My Settings";
    public override int Priority => 100;

    public override bool IsSupported(TilePluginContext context)
    {
        return context.Content is VideoContent;
    }

    public override TileProperties CreateView()
    {
        return new MyTileProperties();
    }
}
```

### TilePropertiesBuilder API

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string | Component display name |
| `UniqueId` | Guid | Unique component identifier |
| `Title` | string | Tab title displayed at the bottom of the controls panel |
| `Priority` | int | Tab order (lower values appear first) |
| `IsSupported(TilePluginContext)` | bool | Return true when the properties apply |
| `CreateView()` | TileProperties | Factory method to create the view |

### TileProperties

Implement the properties view by inheriting from `TileProperties`:

```csharp
public class MyTileProperties : TileProperties
{
    private readonly MyPropertiesControl m_control = new MyPropertiesControl();

    public override UIElement View => m_control;
    public override bool AutoSelectTab => true;

    public override void Update(TilePluginContext context)
    {
        m_control.LoadSettings(context.Content);
    }
}
```

### TileProperties API

| Member | Type | Description |
|--------|------|-------------|
| `View` | UIElement | The properties panel content |
| `AutoSelectTab` | bool | Whether to auto-select this tab when supported |
| `Update(TilePluginContext)` | void | Called when the tile context changes |

## Registering tile components

> [!IMPORTANT]
> Tile components require a valid [SDK certificate](workspace-sdk-certificates).

Register tile components in your module's `Load` method and unregister them in `Unload`:

```csharp
public class SampleModule : Module
{
    private MyTileWidgetBuilder m_widgetBuilder;
    private MyTileViewBuilder m_viewBuilder;
    private MyTilePropertiesBuilder m_propertiesBuilder;

    public override void Load()
    {
        m_widgetBuilder = new MyTileWidgetBuilder();
        m_widgetBuilder.Initialize(Workspace);
        Workspace.Components.Register(m_widgetBuilder);

        m_viewBuilder = new MyTileViewBuilder();
        m_viewBuilder.Initialize(Workspace);
        Workspace.Components.Register(m_viewBuilder);

        m_propertiesBuilder = new MyTilePropertiesBuilder();
        m_propertiesBuilder.Initialize(Workspace);
        Workspace.Components.Register(m_propertiesBuilder);
    }

    public override void Unload()
    {
        if (m_widgetBuilder != null)
        {
            Workspace.Components.Unregister(m_widgetBuilder);
            m_widgetBuilder = null;
        }

        if (m_viewBuilder != null)
        {
            Workspace.Components.Unregister(m_viewBuilder);
            m_viewBuilder = null;
        }

        if (m_propertiesBuilder != null)
        {
            Workspace.Components.Unregister(m_propertiesBuilder);
            m_propertiesBuilder = null;
        }
    }
}
```

## Understanding tile content

The `IsSupported` method determines when your tile component appears. To implement this method effectively, you need to understand how Security Desk organizes content within tiles.

### Content hierarchy

Tiles organize content in a hierarchy:

```
TilePage
└── TileState (one per tile)
    └── ContentGroup (what the tile displays)
        └── Content[] (one or more content items)
            └── Current (the active content)
```

| Class | Description |
|-------|-------------|
| `TileState` | Represents a tile's state, including selection and content |
| `ContentGroup` | A collection of content items displayed in a tile |
| `Content` | A single displayable item within a content group |

### ContentGroup

A `ContentGroup` contains one or more `Content` objects. When a content group has multiple items, Security Desk can cycle through them automatically (content rotation).

| Property | Type | Description |
|----------|------|-------------|
| `Contents` | ObservableCollection&lt;Content&gt; | All content items in the group |
| `Current` | Content | The currently visible content |
| `Title` | string | Display title for the group |
| `Icon` | ImageSource | Display icon for the group |

| Event | Description |
|-------|-------------|
| `CurrentChanged` | Fires when the active content changes (cycling) |

### Content types

`Content` is the base class for all displayable tile content. Security Center provides several derived types:

| Type | Base | Description |
|------|------|-------------|
| `EntityContent` | Content | Generic entity display (has `EntityId`) |
| `VideoContent` | EntityContent | Camera video with playback controls |
| `MapContent` | EntityContent | Map display with zoom and center |
| `WebContent` | Content | Web page display (has `Url`) |
| `AlarmContent` | SourceContent | Alarm display with instance info |
| `EventContent` | SourceContent | Event display |

### VideoContent properties

`VideoContent` is the most common content type. It provides rich video control:

| Property | Type | Description |
|----------|------|-------------|
| `EntityId` | Guid | The camera's entity identifier |
| `VideoMode` | VideoMode | Live or Playback mode |
| `State` | VideoState | Current video state (Playing, Paused, etc.) |
| `VideoTime` | DateTime | Current playback timestamp |
| `CurrentTime` | DateTime | Timeline position |

### EntityContentGroup

`EntityContentGroup` is a specialized content group for displaying entities:

```csharp
var group = new EntityContentGroup(cameraGuid);
group.Initialize(Workspace);
```

## Implementing IsSupported

The `IsSupported` method receives a `TilePluginContext` and returns whether your component should appear. Check both the `ContentGroup` and its `Current` content.

### Checking content type

```csharp
public override bool IsSupported(TilePluginContext context)
{
    // Check if displaying video content
    return context.Content is VideoContent;
}
```

### Checking entity type

```csharp
public override bool IsSupported(TilePluginContext context)
{
    if (context.Content is VideoContent video)
    {
        var camera = Workspace.Sdk.GetEntity(video.EntityId) as Camera;
        return camera?.IsOnline == true;
    }
    return false;
}
```

### Checking content group

When you need to know about all content in the tile, not just the current item:

```csharp
public override bool IsSupported(TilePluginContext context)
{
    var group = context.ContentGroup;
    if (group == null) return false;

    // Check if any content in the group is video
    return group.Contents.Any(c => c is VideoContent);
}
```

### Supporting multiple content types

```csharp
public override bool IsSupported(TilePluginContext context)
{
    return context.Content is VideoContent
        || context.Content is MapContent
        || context.Content is AlarmContent;
}
```

### Responding to content changes

Tile widgets receive lifecycle callbacks when the content hierarchy changes:

| Method | When called |
|--------|-------------|
| `OnContentChanged()` | The current `Content` changes |
| `OnContentGroupChanged()` | The entire `ContentGroup` changes |
| `OnTileStateChanged()` | The `TileState` changes |
| `OnPageChanged()` | The `TilePage` changes |

Override these methods to update your widget when the user switches content or navigates to a different tile:

```csharp
protected override void OnContentChanged()
{
    if (Content is VideoContent video)
    {
        m_control.ShowVideoInfo(video.EntityId, video.VideoMode);
    }
    else
    {
        m_control.ClearDisplay();
    }
}
```
