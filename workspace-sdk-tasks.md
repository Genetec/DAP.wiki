# About tasks

A task represents a user-executable action in a client application. Tasks form the primary entry points for functionality in Security Desk and Config Tool: they appear on the home page and can be invoked programmatically through `ITaskService`.

Tasks serve several roles:

- **Home page entries** - Tasks appear as clickable items on the application home page, organized into categories with icons and thumbnails
- **Page launchers** - The `CreatePageTask<T>` class links a task to a page type, creating and displaying the page when the task executes
- **Programmatic actions** - Modules execute tasks by ID through `ITaskService`, without requiring user interaction

Tasks do not require an SDK certificate. A `CreatePageTask<T>` opens a page, and that page requires a certificate unless it is a `ConfigPage` or a `ReportPage`. For the full list of types that require certificates, see [About Workspace SDK certificates](workspace-sdk-certificates).

## How tasks work

Register tasks from your module's `Load` method after setting their display metadata and calling `Initialize(Workspace)`. Security Center places the task on the home page according to its `CategoryId` and uses `CanExecute()` to decide whether it should be available.

When an operator launches the task, or when code runs it through `ITaskService`, the SDK calls `Execute()`. Use `CreatePageTask<T>` when the task should open a page, and use a custom `Task` implementation when it should run an action directly.

## Task

Create a task by inheriting from `Genetec.Sdk.Workspace.Tasks.Task`:

```csharp
public class MyTask : Genetec.Sdk.Workspace.Tasks.Task
{
    public override bool CanExecute() => true;

    public override void Execute()
    {
        // Perform action
    }
}
```

## Task members

| Member | Type | Description |
|--------|------|-------------|
| `Id` | Guid | Unique task identifier. If you do not assign one, the framework uses a generated identifier that is not exposed on the task. Assign `Id` explicitly when you plan to run the task later with `ITaskService`. |
| `Name` | string | Display name shown on the home page. |
| `Description` | string | Task description shown as tooltip text. |
| `Icon` | ImageSource | 16x16 icon shown in tab headers and task lists. The SDK provides a default icon if not set. |
| `Thumbnail` | ImageSource | 256x256 image shown on the home page tile. The SDK provides a default thumbnail if not set. |
| `CategoryId` | Guid | Determines where the task appears on the home page. Use `new Guid(TaskCategories.<Name>)` to place the task under a built-in category header, or use a `TaskGroup` ID to nest it under a custom group. The default value is `Guid.Empty`, which places the task at the root level outside any category. |
| `PositionIndex` | int (virtual) | Sort priority on the home page. Defaults to 0. Higher values appear first. Tasks with the same value are sorted alphabetically by name. |
| `HideHomePageAfterExecution` | bool | Whether the home page closes after the task executes. Defaults to true. When false, the home page remains visible, which is useful for tasks that perform a quick action without opening a page. Operators can override this by holding **Ctrl** or clicking with the middle mouse button. |
| `Workspace` | Workspace | Workspace instance. Available after `Initialize` is called. |

## CanExecute and Execute

| Method | Description |
|--------|-------------|
| `CanExecute()` | Return true if the task can execute. Controls both executability and visibility on the home page. Tasks that return false are hidden. This method is called frequently and can return different values over time based on connection state, privileges, or other conditions. |
| `Execute()` | Perform the task action |

To restrict a task based on user privileges, override `CanExecute()` and check privileges through the SDK engine:

```csharp
public override bool CanExecute()
{
    return Workspace.Sdk.SecurityManager.IsPrivilegeGranted(MY_PRIVILEGE_ID);
}
```

## Registering tasks

Initialize and register tasks in your module's `Load` method. Set properties like `Name`, `Icon`, `Thumbnail`, and `CategoryId` before calling `Initialize`:

```csharp
public class SampleModule : Module
{
    private MyTask m_task;

    public override void Load()
    {
        m_task = new MyTask();
        m_task.Name = "My Task";
        m_task.Thumbnail = new BitmapImage(new Uri(@"pack://application:,,,/MY-ASSEMBLY;Component/Resources/MY-THUMBNAIL.png", UriKind.RelativeOrAbsolute));
        m_task.CategoryId = new Guid(TaskCategories.Operation);
        m_task.Initialize(Workspace);
        Workspace.Tasks.Register(m_task);
    }

    public override void Unload()
    {
        Workspace.Tasks.Unregister(m_task);
    }
}
```

An overload accepts a priority value that overrides `PositionIndex`:

For example:

```csharp
var task = new MyTask();
task.Initialize(workspace, priority: 50);
```

## Task categories

The home page displays tasks grouped under category headers. Each built-in category appears as a labeled section with its tasks arranged beneath it. Categories that contain no visible tasks are hidden.

The `TaskCategories` static class defines the built-in categories:

| Constant | Description |
|----------|-------------|
| `TaskCategories.Operation` | Operational monitoring tasks |
| `TaskCategories.Investigation` | Investigation and forensic tasks |
| `TaskCategories.Maintenance` | System maintenance tasks |
| `TaskCategories.Administration` | Administrative tasks |
| `TaskCategories.Diagnosis` | Diagnostic tasks |

Set a task's `CategoryId` to place it under a built-in category:

For example:

```csharp
var task = new MyTask();
task.CategoryId = new Guid(TaskCategories.Operation);
task.Initialize(workspace);
workspace.Tasks.Register(task);
```

## Custom task groups

Use `TaskGroup` to create a custom category. Set `parentCategoryId` to nest it under a built-in category, or use `Guid.Empty` to place it at the root level.

For example:

```csharp
ImageSource icon = new DrawingImage();
var group = new TaskGroup(
    uniqueId: new Guid("00000000-0000-0000-0000-000000000001"),
    parentCategoryId: new Guid(TaskCategories.Operation),
    name: "My Tasks",
    imageSource: icon,
    priority: 100);
group.Initialize(workspace);
workspace.Tasks.Register(group);
```

Register the group before registering its tasks. For each task, set `CategoryId` to the group's `Id` before calling `Initialize(workspace)`, and then register the task with `workspace.Tasks.Register(task)`.

## Task hierarchy

Tasks support parent-child nesting through the `Register` method. This is different from categories: `CategoryId` determines which category header a task appears under on the home page, while `Register` creates a direct parent-child relationship within the task tree.

For example:

```csharp
var parentTask = new MyParentTask();
parentTask.Initialize(workspace);

var childTask = new MyChildTask();
childTask.Initialize(workspace);
parentTask.Register(childTask);

workspace.Tasks.Register(parentTask);
```

Use `Unregister(Task)` to remove and dispose a subtask. Unregister child tasks before their parent. For the example above, call `parentTask.Unregister(childTask)` before `workspace.Tasks.Unregister(parentTask)`.

## Disposing tasks

`Task` implements `Dispose()`. The framework disposes tasks automatically when they are unregistered through `Unregister(Task)`. Override `Dispose(bool)` to clean up resources such as event subscriptions:

```csharp
public class DisposableTask : Genetec.Sdk.Workspace.Tasks.Task
{
    public override bool CanExecute() => true;

    public override void Execute()
    {
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
        {
            // Clean up managed resources
        }

        base.Dispose(disposing);
    }
}
```

## Executing tasks programmatically

Use `ITaskService` to execute a registered task by its identifier:

For example:

```csharp
var taskService = workspace.Services.Get<ITaskService>();
taskService.Execute(taskId);
```

To retrieve the page created by a task:

For example:

```csharp
var taskService = workspace.Services.Get<ITaskService>();
taskService.Execute(taskId, out Page page);
```

Both `Execute` overloads return a Boolean. For a page task, `true` can indicate either a newly created page or an existing page reused by a task that permits only one instance. For a direct action task, successful execution returns the task's `HideHomePageAfterExecution` value, so `false` does not necessarily mean that the action failed.

Inside an async method, await the asynchronous overload:

```csharp
var taskService = workspace.Services.Get<ITaskService>();
Page page = await taskService.ExecuteAsync(taskId, cancellationToken);
```

`ITaskService` first attempts to create the page associated with the task. If the task does not create a page, it executes the task directly.

## Opening pages from tasks

To create a task that opens a page, see [About pages](workspace-sdk-pages).

## See also

- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About pages](workspace-sdk-pages): Custom pages displayed in monitor windows.
- [About workspace modules](workspace-sdk-modules): Workspace module class and its `Load` and `Unload` methods.
- [About workspace services](workspace-sdk-services): Built-in workspace services and how to consume them.
