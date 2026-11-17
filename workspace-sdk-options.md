# About options extensions

Options extensions add custom settings pages to Security Desk and Config Tool preferences. Users configure your module's behavior on these pages.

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

| Member | Description |
|--------|-------------|
| `Register(OptionsExtension)` | Register extension |
| `Unregister(OptionsExtension)` | Unregister extension |
| `Contains(string)` | Check if registered by name |
| `Load()` | Load all options |
| `Save()` | Save all options |
| `Validate()` | Validate modified options |
| `this[string]` | Get extension by name |
| `Count` | Number of extensions |

## Reading built-in application options

Use `Workspace.Options` to retrieve a built-in options extension, and then read its settings through the property indexer. Built-in settings are read-only through the SDK. Operators change them in the application's *Options* dialog.

`OptionsExtension` and `OptionsExtensionNames` are in the `Genetec.Sdk.Workspace.Options` namespace.

### Built-in option groups

`OptionsExtensionNames` defines these group identifiers. The property keys shown are examples of readable settings in each group.

| Group identifier | Settings | Example property keys and types |
|---|---|---|
| `OptionsExtensionNames.Alarm` | Alarm notifications and display | `PlaySound`: `bool`; `BringApplicationToTop`: `bool` |
| `OptionsExtensionNames.ConfigTool` | Config Tool preferences | `HideToolbar`: `bool`; `HideToolbarWhenFullscreen`: `bool` |
| `OptionsExtensionNames.DateTime` | Time zones and timestamp display | `UseDeviceTimezones`: `bool`; `SpecificTimezone`: `string`; `DisplayTimezoneAbbreviation`: `bool` |
| `OptionsExtensionNames.General` | Security Desk preferences | `DisplayViewerLayoutOnStartup`: `bool`; `ShowInactiveDevicesOnMonitorTasks`: `bool` |
| `OptionsExtensionNames.Performance` | Report and entity browser limits | `MaxCameraPerReportsResult`: `int`; `MaxEntityBrowserResultCount`: `int` |
| `OptionsExtensionNames.UserInteraction` | Confirmation prompts and displayed information | `AskBeforeTaskDelete`: `bool`; `ShowLogicalId`: `bool` |
| `OptionsExtensionNames.Video` | Video display and playback | `StretchVideoToTile`: `bool`; `EventPlaybackDelay`: `int` |
| `OptionsExtensionNames.Visual` | Taskbar and tile appearance | `DisplayFullEntityName`: `bool`; `TaskbarAutoHide`: `bool` |

Read settings from your initialized `Workspace`. Use `Contains` to check whether a group is registered in the current application before retrieving it:

```csharp
if (Workspace.Options.Contains(OptionsExtensionNames.Visual))
{
    OptionsExtension visuals = Workspace.Options[OptionsExtensionNames.Visual];
    bool displayFullEntityName = (bool)visuals["DisplayFullEntityName"];
    bool taskbarAutoHide = (bool)visuals["TaskbarAutoHide"];
}
```

The group identifier and property key are separate values. For example, `OptionsExtensionNames.Visual` identifies the group, and `"DisplayFullEntityName"` identifies a setting within it. Cast the returned `object` to the setting's type.

### Following the application's time zone settings

Read the settings under **Options > Date and time** through `OptionsExtensionNames.DateTime`:

| Property key | Meaning |
|---|---|
| `UseDeviceTimezones` | `true` when each device's time zone is selected; `false` when a fixed time zone is selected. |
| `SpecificTimezone` | Windows time zone ID for the fixed selection. |
| `DisplayTimezoneAbbreviation` | Whether timestamps include a time zone abbreviation. |

For timestamps without an applicable device time zone, select the display time zone as follows:

```csharp
OptionsExtension options = Workspace.Options[OptionsExtensionNames.DateTime];
bool useDeviceTimezones = (bool)options["UseDeviceTimezones"];
bool displayTimezoneAbbreviation = (bool)options["DisplayTimezoneAbbreviation"];

TimeZoneInfo timeZone = useDeviceTimezones
    ? TimeZoneInfo.Local
    : TimeZoneInfo.FindSystemTimeZoneById((string)options["SpecificTimezone"]);
```

When device time zones are enabled, general timestamps use the Windows local time zone of the computer running Security Desk or Config Tool. `SpecificTimezone` retains the fixed selection while device mode is active, so read `UseDeviceTimezones` before selecting the time zone.

For a timestamp in UTC, pass the selected `timeZone` to `TimeZoneInfo.ConvertTimeFromUtc`. Use `displayTimezoneAbbreviation` when formatting the timestamp text.

## Property registration

Register properties in the constructor to track settings values in memory, each with a default value. Registration does not persist anything; to store the values across sessions, read and write them in `Load` and `Save`.

Prefix property names with an identifier for your module to avoid collisions with other options extensions in the same application. `RegisterProperty` returns `false` if the name is already registered, even by a different extension class; the existing registration keeps its type and default value.

```csharp
public class MyOptions : OptionsExtension
{
    public MyOptions()
    {
        RegisterProperty("MyModuleEnableFeature", typeof(bool), defaultValue: true);
        RegisterProperty("MyModuleRefreshInterval", typeof(int), defaultValue: 30);
    }
}
```

Access properties using the indexer:

```csharp
public bool EnableFeature
{
    get => (bool)this["MyModuleEnableFeature"];
    set => this["MyModuleEnableFeature"] = value;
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
    this["MyModuleEnableFeature"] = ReadSetting("EnableFeature", true);
    this["MyModuleRefreshInterval"] = ReadSetting("RefreshInterval", 30);
}
```

Implement `Save` to persist settings:

```csharp
protected override void Save()
{
    WriteSetting("EnableFeature", this["MyModuleEnableFeature"]);
    WriteSetting("RefreshInterval", this["MyModuleRefreshInterval"]);
}
```

The framework loads settings during Workspace initialization, reloads them when the operator cancels changes, and saves page values before extension values when the operator applies valid changes.

## Restoring defaults

Override `RestoreToDefault` to reset settings:

```csharp
protected override void RestoreToDefault()
{
    this["MyModuleEnableFeature"] = true;
    this["MyModuleRefreshInterval"] = 30;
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
