# About options extensions

Options extensions add custom settings pages to Security Desk and Config Tool preferences. They allow users to configure your module's behavior through the standard options interface.

Use an options extension when your module needs persistent user-facing settings that belong in the application's preferences dialog instead of in a task, page, or configuration pane.

## How options extensions work

1. Your module creates an `OptionsExtension`, calls `Initialize(Workspace)`, and registers it with `Workspace.Options`.
2. Security Desk or Config Tool displays the extension in the options dialog using its `Title`, `PageTitle`, and `Icon` properties.
3. The framework calls `Load()` when it needs the current settings values.
4. The operator edits the option page UI.
5. The framework calls `Save()` when the operator applies the changes.
6. If implemented, `RestoreToDefault()` resets the values to the extension's defaults.

## OptionsExtension

Create an options extension by inheriting from `Genetec.Sdk.Workspace.Options.OptionsExtension`:

```csharp
public class MyOptions : OptionsExtension
{
    public override string Name => "MyModule";
    public override string Title => "My Module Settings";
    public override ImageSource Icon => m_icon;

    protected override void Load() { /* Load settings */ }
    protected override void Save() { /* Save settings */ }
}
```

### OptionsExtension members

| Member | Type | Description |
|--------|------|-------------|
| `Name` | string (abstract) | Extension identifier. Must be unique among extensions registered in `Workspace.Options`; registering a duplicate name throws `SdkException` with `SdkError.AlreadyExist`. |
| `Title` | string (abstract) | Display title |
| `Icon` | ImageSource (abstract) | Extension icon |
| `PageTitle` | string (virtual) | Page title. Defaults to `null` unless you override it. |
| `Priority` | uint (virtual) | Sort priority. Defaults to 0. |
| `IsInitialized` | bool | Initialization status |
| `Workspace` | Workspace | Workspace instance |

### Abstract methods

| Method | Description |
|--------|-------------|
| `Load()` | Load settings from storage |
| `Save()` | Save settings to storage |

### Virtual methods

| Method | Description |
|--------|-------------|
| `Initialize()` | Called after Workspace is set |
| `RestoreToDefault()` | Reset to default values |

## Registering options extensions

Register options extensions in your module's `Load` method:

```csharp
public class SampleModule : Module
{
    private MyOptions m_options;

    public override void Load()
    {
        if (Workspace.ApplicationType == ApplicationType.SecurityDesk)
        {
            m_options = new MyOptions();
            m_options.Initialize(Workspace);
            Workspace.Options.Register(m_options);
        }
    }

    public override void Unload()
    {
        if (m_options != null)
        {
            Workspace.Options.Unregister(m_options);
            m_options = null;
        }
    }
}
```

## OptionsCollection

The `Workspace.Options` collection manages registered extensions:

| Method | Description |
|--------|-------------|
| `Register(OptionsExtension)` | Register extension |
| `Unregister(OptionsExtension)` | Unregister extension |
| `Contains(string)` | Check if registered by name |
| `Load()` | Load all options |
| `Save()` | Save all options |
| `Validate()` | Validate modified options |
| `this[string]` | Get extension by name |
| `Count` | Number of extensions |

## Property registration

Register properties in the constructor to track settings values in memory, each with a default value. Registration does not persist anything; to store the values across sessions, read and write them in `Load` and `Save`:

Prefix property names with an identifier for your module to avoid collisions with other options extensions in the same application. `RegisterProperty` returns `false` if the name is already registered, even by a different extension class; the existing registration keeps its type and default value.

```csharp
public class MyOptions : OptionsExtension
{
    public MyOptions()
    {
        RegisterProperty("EnableFeature", typeof(bool), defaultValue: true);
        RegisterProperty("RefreshInterval", typeof(int), defaultValue: 30);
    }
}
```

Access properties using the indexer:

```csharp
public bool EnableFeature
{
    get => (bool)this["EnableFeature"];
    set => this["EnableFeature"] = value;
}
```

## Option pages

Add a visual UI page by creating a class that inherits from `OptionPage`. In this example, `MyOptions` is your `OptionsExtension` subclass.

```csharp
public class MyOptionsPage : OptionPage
{
    private readonly MyOptions m_extension;

    public MyOptionsPage(MyOptions extension)
    {
        m_extension = extension;
        View = new MyOptionsPageView(this);
    }

    public override UIElement View { get; }

    public override void Load()
    {
        // Copy current values from the extension into the page.
    }

    public override void Save()
    {
        // Copy edited values from the page back into the extension.
    }

    public override bool Validate() => true;
}
```

Register your option page in the extension's `Initialize` method:

```csharp
protected override void Initialize()
{
    var page = new MyOptionsPage(this);
    AddOptionPage(page);
}
```

Add option pages in the `Initialize()` override. Calling `AddOptionPage` before the extension is initialized throws `SdkException` with `SdkError.InvalidOperation`.

Most custom option pages should use `AddOptionPage(page)`. Use `AddOptionPage(page, extensionName)` only when the page is owned by the current `OptionsExtension` but must be displayed under another registered options extension. The `extensionName` value must match that extension's `Name` value, not the page name.

### OptionPage members

| Member | Type | Description |
|--------|------|-------------|
| `View` | UIElement (abstract) | The WPF element to display |
| `Load()` | void (abstract) | Copy current values from the extension into the page |
| `Save()` | void (abstract) | Copy edited values from the page back into the extension |
| `Validate()` | bool (abstract) | Return `true` when the page values are valid to save |

## Loading and saving

For settings that belong to the current operator, save the values in the logged-on user's settings. `Workspace.Sdk.LoggedUser.Settings[...]` stores a string value under a `Guid`.

Implement `Load` to read settings from your storage mechanism:

```csharp
protected override void Load()
{
    // Read from file, registry, or other storage
    this["EnableFeature"] = ReadSetting("EnableFeature", true);
    this["RefreshInterval"] = ReadSetting("RefreshInterval", 30);
}
```

Implement `Save` to persist settings:

```csharp
protected override void Save()
{
    WriteSetting("EnableFeature", this["EnableFeature"]);
    WriteSetting("RefreshInterval", this["RefreshInterval"]);
}
```

The framework loads settings during Workspace initialization, reloads them when the operator cancels changes, and saves page values before extension values when the operator applies valid changes.

## Restoring defaults

Override `RestoreToDefault` to reset settings:

```csharp
protected override void RestoreToDefault()
{
    this["EnableFeature"] = true;
    this["RefreshInterval"] = 30;
}
```

## Data binding

Bind the view to the `OptionPage`. Keep edited values on the page until the operator applies the changes.

When a value changes, update the page value, raise its property-change notification, and call `OnModified()`. Implement `Load()` to copy values from the extension to the page, `Validate()` to validate the page values, and `Save()` to copy the validated values back to the extension.

```xml
<CheckBox IsChecked="{Binding EnableFeature, Mode=TwoWay}"
          Content="Enable feature" />
<Slider Value="{Binding RefreshInterval, Mode=TwoWay}"
        Minimum="10" Maximum="120" />
```

Set the view's `DataContext` to the page.

## See also

- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About workspace modules](workspace-sdk-modules): Workspace module class and its `Load` and `Unload` methods.
- [About configuration pages](workspace-sdk-config-pages): Adding configuration pages to Config Tool.
- [About workspace services](workspace-sdk-services): Built-in workspace services and how to consume them.
