# About custom actions

Custom actions can use three independent components:

- A registered `CustomActionTypeDescriptor` that defines the action's metadata and supported usage contexts.
- A Workspace SDK module that registers a matching `CustomActionBuilder` and provides the configuration interface.
- An SDK application that subscribes to `Engine.ActionReceived` and performs the action.

For a custom action to appear in Security Desk or Config Tool, the client must load a Workspace SDK module that registers a `CustomActionBuilder`. The builder's `CustomActionType` must match the registered descriptor's `Id`, and the descriptor's `SupportedActionUsage` must include the current configuration context. A registered descriptor without a loaded matching builder does not appear in the action picker.

The descriptor remains registered when the application that created it stops. This does not keep the builder or action handler running. When the action executes, a connected SDK application at a routed destination must handle it through `Engine.ActionReceived`.

A Plugin SDK role is a common choice for a handler that must remain available on a Security Center server, but the custom-action API does not require a plugin.

> [!NOTE]
> For operator-driven actions triggered by right-clicking an entity, tile, or map object, use a contextual action. Contextual actions run client-side and do not require a server plugin.

## How custom actions work

Custom action configuration has five stages: builder selection, view initialization, editing, serialization, and disposal.

### Configuration

1. The module registers a `CustomActionBuilder` with the workspace during `Load`.
2. When an operator configures an automation rule, the system calls `IsSupported()` with a `CustomActionContext` containing the action type and usage context.
3. If supported, the system calls `CreateView()` to obtain a `CustomActionView`. The builder's `CreateView()` implementation must call `Initialize(Workspace)` on the view before returning it.
4. The system sets the view's `Usage`, `SourceEntityType`, and `TriggerEvent` properties, replaces `Recipients` with any saved recipients, and calls `Deserialize()` with the stored payload string.
5. The system calls `OnInternalInitializationDone()` on the view. At this point, the current context properties and deserialized state are available. Steps 4 and 5 can repeat on the same view when the configured action is updated.
6. The operator configures the action through the view's interface, setting the `Recipients` and any custom parameters.
7. When the configuration changes, the view calls `OnModified()` to notify the system.
8. The system calls `Serialize()` whenever it retrieves the configured action, including during validation, after modifications, and when the operator saves. Each call must return a payload representing the view's current state.
9. When the operator selects another action or closes the configuration dialog, the system calls `Dispose()` on the view.

> [!IMPORTANT]
> During `Initialize()`, `Usage`, `SourceEntityType`, and `TriggerEvent` still contain their default values (`ActionUsage.All`, `EntityType.None`, and `EventType.None`), and `Recipients` initially contains no entries. Use `OnInternalInitializationDone()` when setup depends on the actual configuration context, saved recipients, or deserialized state. Calls to `OnModified()` are suppressed while the system populates these values and calls `Deserialize()`.

The system can internally initialize the same view more than once. Implement `Deserialize()` and `OnInternalInitializationDone()` so repeated calls replace state derived from the payload and context instead of accumulating it.

If the view subscribes to external events or owns disposable resources, override `Dispose()`, release those resources, and call `base.Dispose()`. The base implementation detaches the `Recipients` change handler.

### Execution

When the action triggers, Security Center sends the action to the recipients specified in the view's `Recipients` collection. The destination SDK application receives the action through the `Engine.ActionReceived` event. The `ActionReceivedEventArgs` provides:

| Member | Type | Description |
|----------|------|-------------|
| `ActionType` | ActionType | The type of action received. Filter for `ActionType.CustomAction`. |
| `Action` | Action | The action object. Cast to `CustomAction` to access custom action properties. |
| `Timestamp` | DateTime | The action timestamp in UTC. |

The `CustomAction` object exposes:

| Member | Type | Description |
|----------|------|-------------|
| `CustomActionType` | Guid | The custom action type identifier. Match this against your descriptor's GUID. |
| `Payload` | string | The string returned by `Serialize()` in the view. |
| `Recipient` | Guid | The first GUID in `AllRecipients`. |
| `AllRecipients` | IEnumerable&lt;Guid&gt; | All recipient GUIDs associated with the received action. This collection also contains the recipient for a single-recipient action. |
| `SourceEvent` | Event | The event that triggered the action. Contains the event type, source entity, and timestamp. |

Custom actions can also be triggered programmatically through `Engine.ActionManager.SendCustomAction()`. See [Triggering custom actions programmatically](#triggering-custom-actions-programmatically) for the call pattern and parameters.

### Recipients

The `Recipients` collection determines where Security Center delivers the action when it triggers. At least one recipient is required for the action configuration to be valid.

Choose the recipient according to where the handler runs:

- For a Plugin SDK role, use the plugin role GUID. You can also use an entity owned by the role when that entity type routes actions to its owner. From a Workspace SDK module, you can obtain the role GUID by loading an entity owned by the plugin and reading its `OwnerRole` property.
- For a connected Platform SDK application or Workspace SDK module, use the application's `Engine.ClientGuid`. To target the connected applications where a particular user is logged on, use the user GUID.

A GUID is not routable merely because it identifies an entity. Security Center does not deliver the action when the recipient type does not support action routing, the entity does not exist, or no resolved destination application is connected. The sender receives no delivery error for that recipient.

## CustomActionBuilder

Inherit from `CustomActionBuilder` and implement the abstract members:

```csharp
public class MyActionBuilder : CustomActionBuilder
{
    public override Guid CustomActionType => new Guid("A1B2C3D4-E5F6-7890-ABCD-EF1234567890");

    public override string Name => "My Custom Action";

    public override CustomActionView CreateView()
    {
        var view = new MyActionView();
        view.Initialize(Workspace);
        return view;
    }
}
```

### CustomActionBuilder members

| Member | Type | Description |
|--------|------|-------------|
| `CustomActionType` | Property (abstract) | Unique identifier for this custom action type. Also used as the component's `UniqueId`. |
| `Name` | Property (virtual) | The initial `ActionName` assigned to the view. Defaults to the builder's class name. |
| `Priority` | Property (virtual) | Display order when multiple custom actions are available. Lower values appear first. Defaults to `int.MaxValue`. |
| `IsSupported(CustomActionContext)` | Method (virtual) | Return `true` when the action is available in the given context. The default implementation queries the system configuration for the custom action type descriptor and returns `true` if the descriptor exists and its `SupportedActionUsage` includes the requested usage. |
| `CreateView()` | Method (abstract) | Create and return a new `CustomActionView` instance for configuring the action. |

### CustomActionContext

The context passed to `IsSupported` provides:

| Member | Type | Description |
|----------|------|-------------|
| `ActionType` | Guid | The custom action's type identifier. |
| `Usage` | ActionUsage | Where the action is being configured. |

### ActionUsage

The `ActionUsage` flags enum indicates where the action is used:

| Value | Description |
|-------|-------------|
| `None` | No specific context. |
| `Event2Action` | Event-to-action rules. |
| `HotAction` | Hot actions triggered by operators. |
| `ScheduledTasks` | Scheduled task automation. |
| `ThreatLevel` | Threat level responses. |
| `FusionRecordAutomationRule` | Fusion record automation rules. |
| `AreaThreatLevel` | Area threat level responses. |
| `Automation` | Automation actions. |
| `All` | All contexts. |

### Registering the builder

> [!NOTE]
> The `CustomActionBuilder` component does not require an [SDK certificate](workspace-sdk-certificates). If a Plugin SDK role registers the descriptor or handles the action, the plugin requires a plugin certificate.

Register the builder in your module's `Load` method:

```csharp
public class SampleModule : Module
{
    private MyActionBuilder m_actionBuilder;

    public override void Load()
    {
        m_actionBuilder = new MyActionBuilder();
        m_actionBuilder.Initialize(Workspace);
        Workspace.Components.Register(m_actionBuilder);
    }

    public override void Unload()
    {
        if (m_actionBuilder != null)
        {
            Workspace.Components.Unregister(m_actionBuilder);
        }
    }
}
```

## CustomActionView

`CustomActionView` inherits from `UserControl`. The following syntax shows the required root element and namespace declaration for the view's XAML file:

```xml
<customAction:CustomActionView x:Class="MyPlugin.Views.MyActionView"
    xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
    xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
    xmlns:customAction="clr-namespace:Genetec.Sdk.Workspace.Components.CustomAction;assembly=Genetec.Sdk.Workspace" />
```

Implement the configuration view using the controls and data supplied by your integration:

- When a control changes action-specific state, update that state and call `OnModified()`.
- Populate `Recipients` with routable GUIDs selected by the operator or resolved by the integration. Changes to `Recipients` call `OnModified()` automatically.
- Override `IsStateValid` when action-specific values are required, and return `false` until those values are valid.
- In `Deserialize()`, replace all payload-derived state on every call. If the payload is empty or invalid, reset the corresponding state or mark the view invalid instead of retaining values from a previous internal initialization.
- Use `OnInternalInitializationDone()` for setup that depends on the current context, saved recipients, or deserialized state.

`Serialize()` can be called multiple times while the configuration interface is open. Return a snapshot of the current view state without modifying the view or performing one-time work.

### CustomActionView members

| Member | Type | Description |
|--------|------|-------------|
| `ActionName` | Property | The name stored with the configured action. The system initializes it from `CustomActionBuilder.Name` after `CreateView()` returns, so values assigned in the view constructor or `Initialize()` are overwritten. |
| `ActionDescription` | Property | Description text for the action in the user interface. |
| `IsStateValid` | Property (virtual) | Whether the action's configuration is complete and valid. The system also requires at least one entry in `Recipients` before the action is saveable. Defaults to `true`. |
| `Recipients` | Property | The entity GUIDs that receive the action when it triggers, as an `ObservableCollection<Guid>`. The collection starts empty and is populated with saved recipients during internal initialization. At least one recipient is required. Typically, add the GUID of the plugin role that handles the action. Modifying this collection automatically calls `OnModified()`. |
| `SourceEntityType` | Property | The source entity type that triggers the action. Defaults to `EntityType.None` until the system sets the configuration value during internal initialization. |
| `TriggerEvent` | Property | The event type that triggers the action. Defaults to `EventType.None` until the system sets the configuration value during internal initialization. |
| `Usage` | Property | The `ActionUsage` context in which the action is being configured. Defaults to `ActionUsage.All` until the system sets the configuration value during internal initialization. |
| `Workspace` | Property | The workspace instance. Available after `Initialize` is called. |
| `Initialize(Workspace)` | Method (virtual) | Initialize the view with the workspace. Call `base.Initialize` first. The builder must call this in `CreateView()` before returning the view. At this point, the context properties still contain their defaults and `Recipients` has not been populated from saved configuration. |
| `OnInternalInitializationDone()` | Method (protected virtual) | Called after each internal initialization, after the system sets the context properties, populates saved recipients, and calls `Deserialize()`. This method can run multiple times on the same view. Override it to perform setup that depends on `Usage`, `SourceEntityType`, `TriggerEvent`, saved recipients, or deserialized state. |
| `Serialize()` | Method (protected virtual) | Return a string that represents the action's current configuration. This string becomes the `CustomAction.Payload` that the action handler receives. The system can call this method multiple times while the configuration interface is open. |
| `Deserialize(string)` | Method (protected virtual) | Restore the action's configuration from a payload string that was previously returned by `Serialize()`. Called during each internal initialization before `OnInternalInitializationDone()`. This method can run multiple times on the same view. |
| `OnModified()` | Method (protected) | Call this when the action's configuration changes to notify the system. The system calls this automatically when `Recipients` changes. Calls are ignored while internal initialization is in progress. |
| `Dispose()` | Method (virtual) | Called when the view is removed, including when the operator selects another action or closes the configuration dialog. Override this method to release resources owned by the view, and call `base.Dispose()`. |

## Register and handle custom actions in a plugin

Use a Plugin SDK role when the action handler must remain available on a Security Center server. The plugin can register the descriptor when it starts and handle the action at runtime.

### Registering the descriptor

In the plugin's `OnPluginLoaded` method, create a complete `CustomActionTypeDescriptor` and pass it to `AddOrUpdateCustomActionType()`. The method adds a missing descriptor or replaces all metadata of an existing descriptor with the supplied values.

Only an administrator can add, update, or remove a custom-action descriptor. Otherwise, the operation throws `SdkException` with `SdkError.UnsufficientPrivilege`.

```csharp
private static readonly Guid CustomActionTypeId =
    new Guid("A1B2C3D4-E5F6-7890-ABCD-EF1234567890");

protected override void OnPluginLoaded()
{
    SystemConfiguration systemConfiguration =
        Engine.GetEntity<SystemConfiguration>(
            SystemConfiguration.SystemConfigurationGuid);

    CustomActionTypeDescriptor descriptor = new(
        CustomActionTypeId,
        "My Custom Action")
    {
        SupportedActionUsage = ActionUsage.All,
    };

    systemConfiguration.AddOrUpdateCustomActionType(descriptor);
    Engine.ActionReceived += OnActionReceived;
}
```

The `CustomActionTypeDescriptor` defines the action type's metadata:

| Property | Description |
|----------|-------------|
| `Id` | The unique identifier for the custom action type. |
| `Name` | The display name for the custom action type in the action picker. |
| `SupportedActionUsage` | The `ActionUsage` flags that control where the action is available. |
| `Privilege` | The privilege required for an operator to access the action in the action picker and for the current SDK user to send it with `ActionManager.SendCustomAction()`. Defaults to administrator-only. Security Center does not re-evaluate this privilege when it executes a configured event-to-action. |
| `HandleByServer` | Controls whether the Directory resolves the recipients of configured custom actions before delivery. Defaults to `true`. |
| `Icon` | The icon displayed for the action in the user interface. |
| `Description` | Description text for the action type. |
| `NameKey` | Resource key for the localized action name. Use with `ResourceManagerTypeName` to localize the display name. |
| `ResourceManagerTypeName` | Assembly-qualified type name of the `ResourceManager` that contains localized strings for this action type. The assembly must be loaded on the client machine. If the resource assembly is not available, the system falls back to the `Name` property. |

#### Choose a `HandleByServer` value

Choose the value based on where the action handler runs:

- Keep `HandleByServer = true` when a Plugin SDK role handles the action. Use the plugin role GUID, or the GUID of an entity owned by the role, as the recipient. Security Center resolves the recipient to the active role application, then delivers the action through `Engine.ActionReceived`.
- Set `HandleByServer = false` when a connected Platform SDK application or Workspace SDK module handles the action. Use the application's `Engine.ClientGuid` or the GUID of a logged-on user as the recipient. The client that generates the configured action can resolve the destination before forwarding it. If the client cannot resolve the destination, the Directory resolves it instead.

In both cases, the receiving SDK application performs the custom logic in its `Engine.ActionReceived` handler. The Directory does not execute your custom code.

`HandleByServer` does not change how `Engine.ActionManager.SendCustomAction()` resolves recipients. That method uses the Directory to resolve the destination regardless of the descriptor value.

### Handling action execution

`Engine.ActionReceived` can report built-in and custom actions delivered to the SDK application. First check `ActionReceivedEventArgs.ActionType` for `ActionType.CustomAction`. Then cast `Action` to `CustomAction` and compare `CustomAction.CustomActionType` with the descriptor ID so the handler processes only your custom action:

```csharp
protected override void Dispose(bool disposing)
{
    Engine.ActionReceived -= OnActionReceived;
}

private void OnActionReceived(object sender, ActionReceivedEventArgs e)
{
    if (e.ActionType != ActionType.CustomAction ||
        e.Action is not CustomAction customAction ||
        customAction.CustomActionType != CustomActionTypeId)
    {
        return;
    }

    Logger.TraceInformation(
        new TraceEntry(
            "Custom action received",
            customAction.Payload));
}
```

The logging call gives the example a concrete, observable outcome. An integration can replace it with the operation represented by its custom action.

If no handler is subscribed for a custom action type, the action is delivered and discarded without error.

### Removing the descriptor

Call `RemoveCustomActionType()` to remove the descriptor from the system configuration. The custom action type is then unavailable when configuring new actions, and `SendCustomAction()` throws `SdkException` if it is called with that descriptor GUID.

Removing the descriptor does not delete existing event-to-action rules. Those rules retain their saved payload and recipients. When their triggering event occurs, Security Center still executes the rule and attempts to route the stored custom action. Remove or update the rules separately if they must no longer execute.

```csharp
systemConfiguration.RemoveCustomActionType(CustomActionTypeId);
```

## Triggering custom actions programmatically

Custom actions can be triggered programmatically through the SDK without event-to-action rules. Call `Engine.ActionManager.SendCustomAction()` with the descriptor GUID, a list of recipient entity GUIDs, and the payload string. The following plugin method receives the plugin role GUID and payload from its caller:

```csharp
private void SendToPluginRole(Guid pluginRoleGuid, string payload)
{
    List<Guid> recipients = new() { pluginRoleGuid };
    Engine.ActionManager.SendCustomAction(
        CustomActionTypeId,
        recipients,
        payload);
}
```

`SendCustomAction()` verifies that the descriptor exists, the current user has its required privilege, the recipient list contains at least one GUID, and the payload is not null, empty, or whitespace. Each of these failures throws `SdkException`.

The method returns `void`. Returning normally means that validation passed and the action was submitted for routing. It does not confirm that Security Center resolved a destination, delivered the action, or that a handler processed it.

## See also

- [About the Workspace SDK](workspace-sdk-overview): Workspace SDK architecture and module lifecycle.
- [About components](workspace-sdk-components): The component registry and registration lifecycle.
- [About contextual actions](workspace-sdk-contextual-actions): Right-click contextual actions and action groups.
- [About workspace modules](workspace-sdk-modules): Workspace module class and Load/Unload lifecycle.
