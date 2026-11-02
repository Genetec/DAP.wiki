# Using SDK controls and styles

`Genetec.Sdk.Controls.dll` provides Windows Presentation Foundation (WPF) input controls, charts, maps, an embedded browser, and window and popup helpers for Security Center integrations. In views hosted by Security Desk or Config Tool, use its style helpers to apply Security Center styles to WPF controls.

## Choosing a control

The controls and window helpers below are available in Security Center SDK 5.14. Most are in the `Genetec.Sdk.Controls` namespace; charts and maps use the namespaces shown in the table.

| Control or helper | Purpose | Details |
|-------------------|---------|---------|
| `ColorPicker` | Select a color. | See [ColorPicker](#colorpicker). |
| `CustomWindow` | Display content in a window with a title bar and resize controls. | See [CustomWindow](#customwindow). |
| `DateTimePicker` | Select a date, a time, or both. | See [DateTimePicker](#datetimepicker). |
| `IPAddressTextBox` | Enter an IPv4 or IPv6 address. | See [IPAddressTextBox](#ipaddresstextbox). |
| `NumericUpDown` | Enter a number or adjust it with increment and decrement buttons. | See [NumericUpDown](#numericupdown). |
| `PinnablePopup` | Display content in a popup that the operator can pin to a monitor window. | See [PinnablePopup](#pinnablepopup). |
| `SliderTextBox` | Adjust a numeric value with a slider or text input. | See [SliderTextBox](#slidertextbox). |
| `WebBrowser` | Embed web content in a WPF view. | See [WebBrowser](#webbrowser). |
| `Genetec.Sdk.Controls.Charts.Chart` | Display data as a chart. | See [Chart](#chart). |
| `Genetec.Sdk.Controls.Maps.MapControl` | Display a Security Center map in a WPF view. | See [MapControl](#mapcontrol). |

## Referencing the assembly

The examples below use a WPF class library targeting .NET Framework 4.8.1 for a Workspace module or a plugin client module hosted by Security Desk or Config Tool. For module setup, see [About workspace modules](workspace-sdk-modules).

Add a reference to the controls assembly alongside the SDK references required by your module. Set **Copy Local** to `False`:

```xml
<ItemGroup>
  <Reference Include="Genetec.Sdk.Controls">
    <HintPath>$(GSC_SDK)\Genetec.Sdk.Controls.dll</HintPath>
    <Private>False</Private>
  </Reference>
</ItemGroup>
```

Use assemblies from the SDK version selected for your integration. For dependency loading and deployment, see [Referencing SDK assemblies](platform-sdk-referencing-assemblies).

## Input controls

Use the input control that matches the type of value your configuration stores. Bind the selected value to a property of the same .NET type. For two-way bindings, explicitly set `Mode=TwoWay`, as shown in the settings example below.

### ColorPicker

`ColorPicker` lets the operator select a color. Bind its `Color` property to a `System.Windows.Media.Color` property, or read `Color` when applying the configuration. The value represents a color, not a brush; use `SolidColorBrush` when another WPF property requires a brush.

For example, use a color picker to select the highlight color for objects displayed by your integration. Subscribe to `ColorChanged` when the view needs to react to a selection change.

### DateTimePicker

`DateTimePicker` edits a `System.DateTime` value through its `Value` property. Set `DisplayType` to `Date`, `Time`, or `DateTime` using `DateTimePicker.DateTimePickerDisplayType`. Set `Minimum` and `Maximum` when the selection must stay within a date range.

For example, use separate pickers for the start and end of a report period. Subscribe to `ValueChanged` to react to edits.

### IPAddressTextBox

`IPAddressTextBox` edits a `System.Net.IPAddress` through its `Value` property. Set `Mode` to `IPV4` or `IPV6` using `IPAddressTextBox.IPAddressTextBoxMode`. Match the address family of the initial value to the selected mode.

Use this control for an IP address field, such as a device connection setting. Store a hostname in a WPF `TextBox` instead. Subscribe to `ValueChanged` to react to address edits.

### NumericUpDown

`NumericUpDown` edits a `decimal` through its `Value` property. Set `Minimum` and `Maximum` to define the range, `Increment` to define each adjustment, and `NumberOfDecimalDigits` to control the displayed precision. Read `HasValidValue` to check whether the control currently contains a valid value.

For example, set `Minimum=1`, `Maximum=65535`, and `NumberOfDecimalDigits=0` for a TCP port. Subscribe to `ValueChanged` to react to edits.

### SliderTextBox

`SliderTextBox` combines a slider with numeric text input. Its `Value`, `Minimum`, `Maximum`, and `Increment` properties use `decimal`. Set `NumberOfDecimalDigits` for precision, `TickFrequency` for the spacing of slider ticks, and `Unit` for the unit label.

Use it for settings that operators can adjust across a bounded range, such as an opacity percentage from 0% to 100%. Subscribe to `ValueChanged` to react to adjustments.

## Binding controls to settings

This view edits an IP address and a TCP port. The address property uses `IPAddress`, and the port property uses `decimal` to match the types expected by the controls.

1. Add a WPF user control named `ConnectionSettingsView` to your module. Use this XAML, with your project namespace in `x:Class`:

   ```xml
   <UserControl x:Class="ControlsExample.ConnectionSettingsView"
       xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
       xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
       xmlns:sdk="clr-namespace:Genetec.Sdk.Controls;assembly=Genetec.Sdk.Controls"
       xmlns:styles="clr-namespace:Genetec.Sdk.Controls.Themes.Styles;assembly=Genetec.Sdk.Controls">
       <Grid Margin="16">
           <Grid.RowDefinitions>
               <RowDefinition Height="Auto" />
               <RowDefinition Height="Auto" />
           </Grid.RowDefinitions>
           <Grid.ColumnDefinitions>
               <ColumnDefinition Width="Auto" />
               <ColumnDefinition Width="*" />
           </Grid.ColumnDefinitions>

           <Label Grid.Row="0" Grid.Column="0" Margin="4" Content="IP address"
               Target="{Binding ElementName=AddressInput}"
               Style="{styles:Styles {x:Static styles:LabelStyles.Intro}}" />
           <sdk:IPAddressTextBox x:Name="AddressInput" Grid.Row="0" Grid.Column="1"
               Margin="4" HorizontalAlignment="Left" Mode="IPV4"
               Value="{Binding Address, Mode=TwoWay, UpdateSourceTrigger=PropertyChanged}" />

           <Label Grid.Row="1" Grid.Column="0" Margin="4" Content="TCP port"
               Target="{Binding ElementName=PortInput}"
               Style="{styles:Styles {x:Static styles:LabelStyles.Intro}}" />
           <sdk:NumericUpDown x:Name="PortInput" Grid.Row="1" Grid.Column="1"
               Margin="4" MinWidth="90" HorizontalAlignment="Left"
               Minimum="1" Maximum="65535" Increment="1" NumberOfDecimalDigits="0"
               Value="{Binding Port, Mode=TwoWay, UpdateSourceTrigger=PropertyChanged}" />
       </Grid>
   </UserControl>
   ```

2. Initialize the settings in the code-behind. Keep the namespace consistent with `x:Class`:

   ```csharp
   using System.Net;
   using System.Windows.Controls;

   namespace ControlsExample
   {
       public sealed class ConnectionSettings
       {
           public IPAddress Address { get; set; }
           public decimal Port { get; set; }
       }

       public partial class ConnectionSettingsView : UserControl
       {
           public ConnectionSettings Settings { get; }

           public ConnectionSettingsView()
           {
               Settings = new ConnectionSettings
               {
                   Address = IPAddress.Parse("192.0.2.10"),
                   Port = 443m
               };

               InitializeComponent();
               DataContext = Settings;
           }
       }
   }
   ```

3. Display the view in your Workspace page. For assigning a view to a configuration page, see [About configuration pages](workspace-sdk-config-pages#creating-the-view).

The controls initially display `192.0.2.10` and `443`. Edits update the `Settings` object through the two-way bindings. Read `Settings.Address` and `Settings.Port` when your page applies its configuration.

## Charts, maps, and web content

Use these controls to display data or content within a Workspace view. Charts are created from application data. Map controls use the application's Workspace instance, and browser controls navigate to web content.

### Chart

`Genetec.Sdk.Controls.Charts.Chart` displays data series. Create it through `ChartFactory.CreateChart`, and then assign the returned control to a WPF content container. `Chart` has no constructor that application code can call directly.

Supply a `ChartType`, an array of category labels, and a `Dictionary<string, ChartSeries>`. Each dictionary key names a series. Construct `ChartSeries` with an `int`, `double`, `int[]`, or `double[]`, and optionally a `Brush` for the series color. For example, a bar chart can compare event counts across three locations, with one label and one series value per location.

`ChartType` provides `Bar`, `Doughnut`, `StackedColumns`, `Line`, `Pie`, `Row`, and `StackedRows`. Configure `ShowLegend`, `ShowChartValue`, `ShowChartGrid`, and `DisableAnimations` to control presentation. Use `Update(xLabels, series)` to replace the labels and data on an existing chart. Create another chart to change `ChartType`, which is read-only.

### MapControl

`Genetec.Sdk.Controls.Maps.MapControl` displays a Security Center map. Call `Initialize(workspace)` with the host application's `Workspace` instance before using the map. Set `Map` to the GUID of the map entity to display, or call `LoadDefaultSystemMap()` or `LoadDefaultUserMap()` after initialization.

Use `Center` and `ViewArea` to position the map, and `ZoomIn()` and `ZoomOut()` to adjust the zoom. A locked map prevents changes to `Center`. Before initialization, set `IsNavigationControlVisible`, `IsPresetsControlVisible`, `IsSmartClickControlVisible`, `IsSendToTilesControlVisible`, and `IsZoomControlVisible` to choose which map controls are visible.

Use `Add`, `Remove`, and `GetMapObjects` to work with objects displayed on the map. To filter displayed objects, derive from `MapObjectFilter` and implement `Filter(MapObject)` to return `true` for objects to keep. `GeofenceMapObjectFilter` provides a filter based on a polygon supplied as an ordered list of `GeoCoordinate` values. Add a filter with `AddMapObjectFilter`, and remove it with `RemoveMapObjectFilter` or `ClearMapObjectFilters`.

Subscribe to `MapChanged`, `MapObjectsChanged`, `SelectionChanged`, and `ViewChanged` as needed. Call `Dispose()` when the view no longer uses the map control.

### WebBrowser

`Genetec.Sdk.Controls.WebBrowser` embeds a browser in a WPF view. Call `Navigate(address)` to load a URL. Read `Address` and `Title` for the current page, and `IsLoading` for its loading state. `Address` is read-only; use `Navigate` to change the displayed page.

Use `CanGoBack` and `CanGoForward` to enable navigation buttons, and then call `GoBack()` or `GoForward()` when the operator clicks them. Call `Reload()` to reload the page. `WebBrowserType` selects the browser engine; its initial value is `WebBrowserType.Default`.

The control raises `Navigating`, `Navigated`, and `LoadingStateChanged`. For script integration, `ExecuteScript` runs JavaScript, and `EvaluateScriptAsync` returns a `JavascriptResult` containing `Success`, `Result`, and `Message`. Call script methods after the browser is available; `EvaluateScriptAsync` throws an exception if the browser is not available. Call `Dispose()` when the view no longer uses the browser.

## Windows and popups

Use `CustomWindow` for a separate window and `PinnablePopup` for content that the operator can pin within a Security Center monitor window.

### CustomWindow

`CustomWindow` derives from WPF `Window` and provides a title bar, window buttons, and resize behavior. Assign your view to `Content`, set `Title` and `Owner`, and display it using `Show()` or `ShowDialog()`.

Configure `CanClose`, `CanMaximize`, `CanMinimize`, `IsTitleBarVisible`, `ResizeMode`, and `UseFullClientArea` for your window. Use `CenterInOwner()` to center it over its owner or `CenterInOwnerScreen()` to center it on the owner's screen. Set `Owner` before centering the window over its owner.

Close the window when it is no longer needed, and call `Dispose()` to release its event subscriptions.

### PinnablePopup

`PinnablePopup` displays a WPF `UserControl` in a popup that the operator can pin to a monitor window. Construct it with a unique `Guid`. An overload also accepts the host monitor window where the content is to be pinned.

Call `Initialize(workspace)` with the host application's `Workspace` instance. Assign `Header`, `PopupContent`, and `PlacementTarget`; the placement target is the element beside which the popup opens. Call `Show()` to display the popup and `Hide()` to hide it. `IsPinned` gets or sets the pinned state, and `IsPinnedChanged` notifies application code when that state changes.

Call `Hide()` and `Dispose()` when the view no longer uses the popup. `PinnablePopup` is created in code; it is not a WPF element that you add directly to a XAML layout.

## Applying styles

The `Genetec.Sdk.Controls.Themes.Styles` namespace provides the `Styles` markup extension and style enumerations. For example, the view above applies `LabelStyles.Intro` to its labels. The assembly also provides `ButtonStyles`, `ExpanderStyles`, `GroupBoxStyles`, `RadioButtonStyles`, `ScrollBarStyles`, and `ToggleButtonStyles`.

Apply a style through the control's `Style` property. For example, this button uses `ButtonStyles.Default`:

```xml
<Button xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
    xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
    xmlns:styles="clr-namespace:Genetec.Sdk.Controls.Themes.Styles;assembly=Genetec.Sdk.Controls"
    Content="Apply" Style="{styles:Styles {x:Static styles:ButtonStyles.Default}}" />
```

The styles use theme resources loaded by the application. Security Desk and Config Tool initialize those resources. In a Workspace module, use the host application's theme instead of assigning `Theme.Current`, because changing that property changes the theme for the application.

## Sample

See [ControlsSample on GitHub](https://github.com/Genetec/DAP/tree/main/Samples/Workspace%20SDK/ControlsSample) for a Workspace module with separate views for input controls, styles, charts, maps, and web browsing. Its controls view includes `ColorPicker`, `DateTimePicker`, `IPAddressTextBox`, `NumericUpDown`, and `SliderTextBox`.
