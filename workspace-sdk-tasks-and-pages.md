# Creating tasks and pages

Tasks represent menu items in the Security Desk or Config Tool home page. Pages provide the UI content that displays when a task executes. Together, they form the primary navigation and content model for workspace extensions.

## Tasks

A task is an executable menu item that appears in the home page. Tasks can execute actions directly or open pages.

### Task base class

Create a task by inheriting from `Genetec.Sdk.Workspace.Tasks.Task`:

```csharp
public class MyTask : Task
{
    public override bool CanExecute() => true;

    public override void Execute()
    {
        // Perform action
    }
}
```

### Task API

| Member | Type | Description |
|--------|------|-------------|
| `Id` | Guid | Unique task identifier |
| `Name` | string | Display name |
| `Description` | string | Task description |
| `Icon` | ImageSource | 16x16 icon |
| `Thumbnail` | ImageSource | 256x256 thumbnail for home page |
| `CategoryId` | Guid | TaskGroup identifier for grouping |
| `PositionIndex` | int (virtual) | Position in menu (default 0) |
| `IsGroup` | bool (virtual) | Whether task is a group (default false) |
| `HideHomePageAfterExecution` | bool | Hide home page after execution (default true) |
| `Workspace` | Workspace | Workspace instance |

### Abstract methods

| Method | Description |
|--------|-------------|
| `CanExecute()` | Return true if the task can execute |
| `Execute()` | Perform the task action |

### Registering tasks

Initialize and register tasks in your module's `Load` method:

```csharp
public override void Load()
{
    var task = new MyTask();
    task.Initialize(Workspace);
    Workspace.Tasks.Register(task);
}
```

### Task hierarchy

Tasks support parent-child relationships. Register subtasks using the parent task's `Register` method:

```csharp
var parentTask = new MyParentTask();
parentTask.Initialize(Workspace);

var childTask = new MyChildTask();
childTask.Initialize(Workspace);
parentTask.Register(childTask);

Workspace.Tasks.Register(parentTask);
```

Use `Unregister(Task)` to remove a subtask.

### Task groups

Use `TaskGroup` to organize related tasks under a category:

```csharp
var group = new TaskGroup(
    uniqueId: new Guid("..."),
    parentCategoryId: Guid.Empty,
    name: "My Tasks",
    imageSource: myIcon,
    priority: 100);
group.Initialize(Workspace);
Workspace.Tasks.Register(group);
```

Set a task's `CategoryId` property to the group's ID to place it in that group.

## Pages

A page provides UI content displayed in a monitor. Pages are typically opened by tasks.

### Page base class

Create a page by inheriting from `Genetec.Sdk.Workspace.Pages.Page`:

```csharp
public class MyPage : Page
{
    public override void Initialize()
    {
        View = new MyPageView();
    }
}
```

### Page API

| Member | Type | Description |
|--------|------|-------------|
| `Id` | Guid | Unique page instance identifier |
| `Type` | Guid | Page type identifier |
| `Name` | string | Display name |
| `View` | UIElement | WPF content |
| `IsActive` | bool (readonly) | Whether page is currently active |
| `IsClosed` | bool | Whether page is closed |
| `Workspace` | Workspace | Workspace instance |

### Lifecycle methods

| Method | Description |
|--------|-------------|
| `Initialize()` | Set up the page and assign View (protected virtual) |
| `Initialize(Workspace)` | Called by framework with workspace reference |
| `OnActivated(Monitor)` | Called when page becomes active on a monitor |
| `OnDeactivated(Monitor)` | Called when page is deactivated |
| `Dispose()` | Clean up resources when the page is destroyed |

The framework catches exceptions during `Initialize()` and logs them. Implement `IDisposable` in your page class if you need to clean up resources like event subscriptions.

### Page serialization

Pages can persist state when the workspace saves. Override `Serialize` and `Deserialize`:

```csharp
public override byte[] Serialize()
{
    // Return state as byte array
}

public override void Deserialize(byte[] data)
{
    // Restore state from byte array
}
```

Override `CanSave()` to control whether the page appears in save dialogs (default true).

## Page descriptors

A `PageDescriptor` provides metadata about a page type. The descriptor defines properties like name, icon, and category without instantiating the page.

### PageDescriptor API

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string (abstract) | Default page name |
| `Type` | Guid (abstract) | Unique page type identifier |
| `Description` | string (virtual) | Page description |
| `CategoryId` | Guid (virtual) | Task group identifier |
| `Icon` | ImageSource (virtual) | 16x16 icon |
| `Thumbnail` | ImageSource (virtual) | 256x256 thumbnail |
| `PositionIndex` | int (virtual) | Menu position |
| `AllowOfflineExecution` | bool (virtual) | Visible when disconnected (default true) |
| `IconColor` | TaskIconColor (virtual) | Icon color on home page |

Override `HasPrivilege()` to check whether the current user can access this page type.

## CreatePageTask generic class

`CreatePageTask<T>` is a generic task that creates and opens a page of type T. This simplifies the common pattern of task-to-page navigation:

```csharp
public override void Load()
{
    var pageTask = new CreatePageTask<MyPage>();
    pageTask.Initialize(Workspace);
    Workspace.Tasks.Register(pageTask);
}
```

### Singleton pages

By default, executing a `CreatePageTask<T>` creates a new page instance each time. To allow only one instance:

```csharp
var pageTask = new CreatePageTask<MyPage>(isSingleton: true);
```

When `isSingleton` is true, executing the task activates the existing page instead of creating a new one.

### CreatePageTask behavior

The `CreatePageTask<T>` class:
- Calls `CanExecute()` to check privileges and connection status
- Creates the page using the parameterless constructor
- Initializes the page with the workspace
- For singleton pages, relocates existing instances from other monitors to the active monitor
- Adds the page to the active monitor's page collection
- Sets the page as the active page

## Page collections

Each `Monitor` has a `PageCollection` accessible through `Monitor.Pages`:

| Method | Description |
|--------|-------------|
| `Add(Page)` | Add a page to the monitor |
| `Remove(Page)` | Remove a page |
| `Contains(Page)` | Check if page exists |
| `Contains(PageDescriptor)` | Check by descriptor type |
| `Count` | Number of pages |
| `this[int]` | Get page by index |

To open a page programmatically:

```csharp
var page = new MyPage();
page.Initialize(Workspace);
Workspace.ActiveMonitor.Pages.Add(page);
Workspace.ActiveMonitor.ActivePage = page;
```

> For complete examples, see TaskSample and PageTaskSample in the SDK samples.
