# Working with monitors

Security Desk supports multi-monitor configurations where each physical display hosts its own set of pages and content. The Workspace SDK provides APIs for working with monitors, managing pages across displays, and sharing components between monitors.

## Monitor class

The `Monitor` class represents a display screen in Security Desk:

| Member | Type | Description |
|--------|------|-------------|
| `ActivePage` | Page | Currently displayed page |
| `Pages` | PageCollection | Pages on this monitor |
| `Notifications` | NotificationCollection | Monitor notifications |
| `SharedComponents` | SharedComponentCollection | Shared components |
| `LogicalId` | int | Screen identifier |
| `Window` | Window | WPF window reference |
| `IsActive` | bool (readonly) | Whether monitor is active |
| `IsDefault` | bool | Whether primary monitor |

### Monitor events

| Event | Description |
|-------|-------------|
| `Activated` | Fires when monitor becomes active |
| `ActivePageChanged` | Fires when active page changes |

## MonitorCollection

Access monitors through `Workspace.Monitors`:

| Member | Description |
|--------|-------------|
| `this[int]` | Get monitor by logical ID |
| `Count` | Number of monitors |
| `GetEnumerator()` | Enumerate all monitors |

```csharp
foreach (var monitor in Workspace.Monitors)
{
    // Process each monitor
}
```

## Active and default monitors

The workspace tracks the currently active monitor:

| Property | Description |
|----------|-------------|
| `Workspace.ActiveMonitor` | Currently focused monitor |
| `Workspace.DefaultMonitor` | Primary monitor |
| `Workspace.IsMultipleMonitor` | Multi-monitor mode enabled |

### Active monitor events

Subscribe to monitor changes:

```csharp
Workspace.ActiveMonitorChanged += (sender, args) =>
{
    var previousMonitor = args.PreviousMonitor;
    var currentMonitor = Workspace.ActiveMonitor;
};
```

## Managing pages on monitors

Each monitor has its own page collection:

```csharp
// Add page to active monitor
var page = new MyPage();
page.Initialize(Workspace);
Workspace.ActiveMonitor.Pages.Add(page);
Workspace.ActiveMonitor.ActivePage = page;
```

```csharp
// Add page to specific monitor
var monitor = Workspace.Monitors[1];
monitor.Pages.Add(page);
monitor.ActivePage = page;
```

## Shared components

Shared components can appear on multiple monitors or persist across the workspace. Access them through `Monitor.SharedComponents` or `Workspace.SharedComponents`.

### SharedComponent class

| Method | Description |
|--------|-------------|
| `Connect()` | Connect component to display |
| `Disconnect()` | Disconnect from display |

### SharedComponentCollection

| Member | Description |
|--------|-------------|
| `this[Guid type]` | Get components by type |
| `this[Guid type, Guid id]` | Get specific component |
| `Count` | Number of components |

## Multi-monitor considerations

When developing for multi-monitor configurations:

**Page placement**: Pages belong to specific monitors. Use `Workspace.ActiveMonitor` for the current context or explicitly target a monitor by ID.

**Component sharing**: Use shared components for UI elements that should appear across monitors.

**Event handling**: Monitor-specific events fire only for that monitor. Subscribe to workspace-level events for global notifications.

**Window references**: Access `Monitor.Window` for WPF window operations, but avoid assumptions about window state in multi-monitor scenarios.

### Checking multi-monitor mode

```csharp
if (Workspace.IsMultipleMonitor)
{
    // Handle multi-monitor scenario
    foreach (var monitor in Workspace.Monitors)
    {
        InitializeMonitor(monitor);
    }
}
else
{
    // Single monitor
    InitializeMonitor(Workspace.DefaultMonitor);
}
```

### Multi-monitor mode changes

```csharp
Workspace.IsMultipleMonitorChanged += (sender, args) =>
{
    // Respond to mode change
};
```
