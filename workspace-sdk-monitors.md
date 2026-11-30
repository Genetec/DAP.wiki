# About monitors

Security Desk supports multi-monitor configurations where each physical display hosts its own set of pages and content. The Workspace SDK provides APIs for working with monitors, managing pages across displays, and sharing components between monitors.

Use the monitor APIs when your extension needs to open pages on a specific display, react to monitor focus changes, or coordinate content across multiple Security Desk windows.

## How monitors work

When developing for multi-monitor configurations:

**Page placement**: Pages belong to specific monitors. Use `Workspace.ActiveMonitor` for the current context, or use a monitor identifier with the `Workspace.Monitors` indexer. To select a monitor by position, enumerate `Workspace.Monitors`.

**Component sharing**: Use shared components for UI elements that should appear across monitors.

**Event handling**: Monitor-specific events are raised only for that monitor. Subscribe to workspace-level events for global notifications.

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

## Monitor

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
| `IsDefault` | bool (readonly) | Whether this is the primary monitor |

### Monitor events

| Event | Description |
|-------|-------------|
| `Activated` | Raised when monitor becomes active |
| `ActivePageChanged` | Raised when active page changes |

## MonitorCollection

Access monitors through `Workspace.Monitors`:

| Member | Description |
|--------|-------------|
| `this[int]` | Get a monitor by its monitor identifier. This is not a positional index. To select a monitor by position, enumerate `Workspace.Monitors`. Use `ActiveMonitor` or `DefaultMonitor` when those roles fit. |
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
    var oldMonitor = args.OldMonitor;
    var newMonitor = args.NewMonitor;
};
```

## Managing pages on monitors

Each monitor has its own page collection:

In the example, `MyPage` is a custom class that derives from `Page`. To create a custom page, see [About pages](workspace-sdk-pages). Initialize the page with the `Workspace` instance before adding it to a monitor.

```csharp
// Add page to active monitor
var page = new MyPage();
page.Initialize(Workspace);
Workspace.ActiveMonitor.Pages.Add(page);
Workspace.ActiveMonitor.ActivePage = page;
```

```csharp
// Add a separate page to the second monitor, if one exists
var monitor = Workspace.Monitors.Count > 1
    ? Workspace.Monitors.Skip(1).FirstOrDefault()
    : null;

monitor ??= Workspace.DefaultMonitor;

if (monitor == null)
    return;

var secondPage = new MyPage();
secondPage.Initialize(Workspace);
monitor.Pages.Add(secondPage);

if (monitor.Pages.Contains(secondPage))
    monitor.ActivePage = secondPage;
```

## Monitor notifications

`Monitor.Notifications` exposes monitor-scoped notifications. This API is separate from `IBackgroundProcessNotificationService`, which manages background task progress for the workspace. Use monitor notifications when you want a custom notification UI tied to a specific monitor.

### Notification

`Genetec.Sdk.Workspace.Monitors.Notifications.Notification` is the abstract base class for monitor notifications.

| Member | Type | Description |
|--------|------|-------------|
| `Name` | `string` | Notification name shown by the monitor notification system. |
| `View` | `UIElement` | WPF visual shown for the notification. |
| `Priority` | `int` | Priority value used by the notification tray. |
| `IsVisible` | `bool` | Whether the notification is currently visible. |
| `Workspace` | `Workspace` | Workspace reference available after initialization. |
| `Initialize(Workspace)` | Method | Initialize the notification before adding it to a monitor. |
| `Dispose()` | Method | Release any resources held by the notification. |

The following fragment assumes `notification` is a concrete `Notification` instance that your extension created:

```csharp
notification.Initialize(Workspace);

var notifications = Workspace.ActiveMonitor.Notifications;
notifications.Add(notification);

// Later, when the notification is no longer needed:
notifications.Remove(notification);
notification.Dispose();
```

### NotificationCollection

`Monitor.Notifications` returns a `NotificationCollection`.

| Member | Type | Description |
|--------|------|-------------|
| `this[int]` | `Notification` | Get a notification by index. |
| `Count` | `int` | Number of monitor notifications. |
| `Add(Notification)` | Method | Add a notification to the monitor. |
| `Remove(Notification)` | Method | Remove a notification from the monitor. |
| `Contains(Notification)` | Method | Check whether the collection already contains a notification. |
| `GetEnumerator()` | Method | Enumerate the notifications on the monitor. |

### NotificationTrayBehavior

The notification namespace also exposes the `NotificationTrayBehavior` enum:

| Value | Description |
|-------|-------------|
| `Hide` | Hide the notification tray. |
| `Show` | Show the notification tray. |
| `ShowNotificationsOnly` | Show the tray only when notifications are present. |

For a custom notification that uses `ShowNotificationsOnly`, override the protected `HasNotifications` property to report whether it has notifications; the default is `false`. Call `RefreshVisibility()` when that state changes. In this mode, the notification is visible only when both `HasNotifications` and `HasPrivileges` return `true`.

## Shared components

Shared components can appear on multiple monitors or persist across the workspace. Access them through `Monitor.SharedComponents` or `Workspace.SharedComponents`.

See [About shared components](workspace-sdk-shared-components) for shared component APIs, type identifiers, and connection lifecycle examples.

## See also

- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About pages](workspace-sdk-pages): Custom pages displayed in monitor windows.
- [About shared components](workspace-sdk-shared-components): Components shared across monitors and the workspace.
- [About workspace services](workspace-sdk-services): Built-in workspace services and how to consume them.
