# Config Tool subscriptions and role availability

When an operator opens a configuration tab, Config Tool supplies the selected entity's GUID. Listen only while the tab is active. If the operator selects a different entity, stop displaying updates for the old one. Closing the tab must not leave a handler on the shared Workspace engine.

## Subscribe while a Config Tool configuration page is active

Choose by what the tab must display:

| What should appear? | What the page does on activation | Does the role need a subscriber list? |
| --- | --- | --- |
| New announcements for the selected role | Load the event source and attach a local custom event handler. No earlier notice is replayed. | No. Use the page below. |
| The current value, then changes | If the owner already publishes on a known, accessible custom entity, attach to entity changes and read `State` immediately. | No. Use the [state page](plugin-sdk-messaging-synchronization-replication#minimal-exchange) unchanged. Its selection is the custom entity, not the plugin role. |
| Updates that the role must authorize and send to individual subscribers | Wait for the selected role to be online, install the receiver, then send a subscribe request. | Yes. Use the [advanced role-managed example](#subscribe-and-receive-the-current-payload). |

### Listen for custom events

For example, a role raises **External connection lost**. Use the [broadcast sender](plugin-sdk-messaging-broadcast#minimal-exchange), with two changes: raise the event on the publishing role's instance GUID (`PluginGuid`), and use a [custom event definition](platform-sdk-custom-events#create-custom-events) configured for **Role** sources. Replace the example ID `1002` on both ends with that definition's numeric ID. This example uses plain `Message` text on two connections to the same Directory.

### Page: listen only while visible

Put this class in the Config Tool module. Config Tool can create fresh page instances, so keep the **public parameterless constructor** and create the view in `Initialize`. The `Entity` setter receives the selected **role instance** GUID. The example shows the tab for plugin roles; to restrict it to one plugin type, also compare the selected role's `SubType` with your plugin type GUID.

```csharp
using System;
using System.Windows.Controls;
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Events;
using Genetec.Sdk.Workspace.Pages;

public sealed class RoleNoticePage : ConfigPage, IDisposable
{
    private const int NoticeEventId = 1002;
    private readonly TextBlock noticeText = new TextBlock();
    private Guid selectedRoleId;
    private bool active;
    private long listenerVersion;
    private EventHandler<EventReceivedEventArgs> listener;

    public RoleNoticePage() { }

    protected override void Initialize()
    {
        View = new UserControl { Content = noticeText };
    }

    protected override EntityType EntityType => EntityType.Role;

    protected override Guid Entity
    {
        set
        {
            if (selectedRoleId == value)
                return;

            selectedRoleId = value;
            UpdateListener();
        }
    }

    protected override void Activate()
    {
        if (active)
            return;
        active = true;
        UpdateListener();
    }

    protected override void Deactivate()
    {
        active = false;
        StopListening();
    }

    private void StopListening()
    {
        listenerVersion++;
        if (listener != null)
        {
            Workspace.Sdk.EventReceived -= listener;
            listener = null;
        }

        noticeText.Text = "";
    }

    private void UpdateListener()
    {
        StopListening();
        Guid source = selectedRoleId;
        Role role = source == Guid.Empty ? null : Workspace.Sdk.GetEntity<Role>(source);
        IsVisible = role != null && role.Type == RoleType.Plugin;
        if (!active || !IsVisible)
            return;

        long version = listenerVersion;
        Workspace.Sdk.AddToEventFilter(EventType.CustomEvent);
        listener = (sender, args) =>
        {
            if (args is CustomEventReceivedEventArgs notice &&
                notice.CustomEventId == NoticeEventId && notice.SourceGuid == source)
            {
                string text = notice.Message;
                noticeText.Dispatcher.InvokeAsync(() =>
                {
                    if (version == listenerVersion)
                        noticeText.Text = text;
                });
            }
        };
        Workspace.Sdk.EventReceived += listener;
    }

    public void Dispose() => Deactivate();
}
```

**Expected result:** An active page for role A displays A's next matching notice. Switching to B clears the text and detaches A's receiver. The version check is only for work already queued on the WPF thread: an old update cannot overwrite the new selection, even if the operator switches back to A. Repeated activation does not attach twice. Do not clear the shared engine's event filter on close.

The selected role can be **offline** when the tab opens. If its entity is accessible, the page can attach locally without sending the role a request. It has nothing to display until a matching event arrives. If the operator needs a current value on open, listening alone is not sufficient.

### Module: construct, initialize, and register the page

Register the page in the Workspace module's `Load` method. The [DAP configuration page sample](https://github.com/Genetec/DAP/blob/85006602e6b693314765c01df9f308b53dacf2d8/Samples/Workspace%20SDK/ConfigPageSample/SampleModule.cs#L17) shows page creation, initialization, and registration. It is a registration example, not an implementation of the subscription above.

Keep the registered instance so you can unregister it when the module unloads. The page receives its workspace during initialization; it does not take an engine, event handler, or view in its constructor.

```csharp
using Genetec.Sdk;
using Genetec.Sdk.Workspace.Modules;
using Genetec.Sdk.Workspace.Services;

public sealed class MessagingModule : Module
{
    private RoleNoticePage page;

    public override void Load()
    {
        if (Workspace.ApplicationType != ApplicationType.ConfigTool)
            return;

        page = new RoleNoticePage();
        page.Initialize(Workspace);
        Workspace.Services.Get<IConfigurationService>().Register(page);
    }

    public override void Unload()
    {
        if (page == null)
            return;

        Workspace.Services.Get<IConfigurationService>().Unregister(page);
        page.Dispose();
        page = null;
    }
}
```

That is the complete event example. For an entity-state display, use the same module registration with the state page instead. When the engine reconnects, resolve the source again and restore the active listener. A Security Desk task has a different lifetime: tie its subscription to the [page instance](workspace-sdk-pages), not to every tab switch.

## Subscribe and receive the current payload

**Advanced: role-managed subscription.** Use the rest of this guide only if the role itself must approve membership, address clients individually, or return the current payload in the subscription reply. Use `MessagingConfigPage` **instead of** `RoleNoticePage` in the module registration above. Do not install the event listener as a second delivery path.

1. On activation, [watch the selected role](#request-manager-wait-for-the-selected-role-to-come-online). If it is offline, wait without sending a request.
2. Once online, install the client's notification handler **before** subscribing. The role checks permission, records the caller, and returns the current value if there is one.
3. On loss of the role, stop the old subscription locally. If it comes back online while the page is active, subscribe again for a fresh value.
4. On deactivation or a selection change, stop the old watch, remove the receiver, and request unsubscription if the old role is online.

This protocol uses same-system application addresses. Across Federation™, use a [forwarded notification or synchronized property](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint), or have the host initiate the next read. A host client's GUID is not a reverse delivery address for the remote plugin.

```mermaid
sequenceDiagram
    participant P as Page
    participant R as Publishing role
    P->>P: Register notification handler
    P->>R: Subscribe
    R->>R: Record caller and read current payload
    R-->>P: Accepted and current payload, if any
    R->>P: Updated payload
    P-->>R: Empty response
    P->>P: Remove notification handler
    opt Role is online
        P->>R: Unsubscribe
        R-->>P: Empty response
    end
```

### Define the shared messages

For one topic per publishing role, the requests need no topic field. A subscription reply distinguishes a denied subscription from an accepted subscription with no published value. Use the same payload type for the initial value and every update.

```csharp
using System;
using System.Runtime.Serialization;

[DataContract]
public sealed class Subscribe
{
    [DataMember] public Guid SubscriptionId { get; set; }
}
[DataContract]
public sealed class Unsubscribe
{
    [DataMember] public Guid SubscriptionId { get; set; }
}
[DataContract]
public sealed class EmptyResponse { }

[DataContract]
public sealed class Payload
{
    [DataMember] public long Revision { get; set; }
    [DataMember] public string Text { get; set; }
}

[DataContract]
public sealed class Notification
{
    [DataMember] public Guid SubscriptionId { get; set; }
    [DataMember] public Payload Value { get; set; }
}

[DataContract]
public sealed class SubscriptionReply
{
    [DataMember] public bool Accepted { get; set; }
    [DataMember] public Guid PublisherApplication { get; set; }
    [DataMember] public Payload Current { get; set; }
}
```

### Client: listen first, then subscribe

Attach the handler **before** sending the subscribe request to the role instance GUID. This example listens until the page signals that it has closed. Supply the page's asynchronous display method and a task that completes on close. The addressed role returns its connected application GUID in an accepted reply. Match incoming request context against that GUID, not an address in the notification payload. This identifies a connection, not an individual role when multiple roles share that connection. Keep and observe the returned task; do not block the UI thread.

```csharp
using System;
using System.Threading.Tasks;

public static partial class PageSubscription
{
    public static async Task ListenWhileOpenAsync(Genetec.Sdk.IEngine engine, Guid role, Task closed,
        Func<Payload, Task> show)
    {
        if (closed.IsCompleted)
            return;

        Guid subscriptionId = Guid.NewGuid();
        var publisher = new TaskCompletionSource<Guid?>(TaskCreationOptions.RunContinuationsAsynchronously);
        async Task<EmptyResponse> Receive(Notification notice, Genetec.Sdk.Workflows.RequestManagerContext caller)
        {
            if (notice == null || notice.SubscriptionId != subscriptionId)
                return new EmptyResponse();
            await Task.WhenAny(publisher.Task, closed);
            if (closed.IsCompleted || caller.RequestCancellationToken.IsCancellationRequested)
                return new EmptyResponse();
            Guid? expected = await publisher.Task;
            if (!closed.IsCompleted && expected == caller.SourceApplication && notice.Value != null)
                await show(notice.Value);
            return new EmptyResponse();
        }

        engine.RequestManager.AddAsyncRequestHandler<Notification, EmptyResponse>(Receive);
        try
        {
            SubscriptionReply reply = await engine.RequestManager.SendRequestAsync<Subscribe, SubscriptionReply>(
                role, new Subscribe { SubscriptionId = subscriptionId }, TimeSpan.FromSeconds(10));
            if (!reply.Accepted || reply.PublisherApplication == Guid.Empty || closed.IsCompleted)
                return;
            publisher.TrySetResult(reply.PublisherApplication);
            if (reply.Current != null)
                await show(reply.Current);
            await closed;
        }
        finally
        {
            // Release early notifications even if the subscribe request timed out or was denied.
            publisher.TrySetResult(null);
            engine.RequestManager.RemoveAsyncRequestHandler<Notification, EmptyResponse>(Receive);
            try
            {
                if (engine.GetEntity(role) is Genetec.Sdk.Entities.Role target && target.IsOnline)
                    await engine.RequestManager.SendRequestAsync<Unsubscribe, EmptyResponse>(
                        role, new Unsubscribe { SubscriptionId = subscriptionId }, TimeSpan.FromSeconds(10));
            }
            catch (Genetec.Sdk.SdkException error)
            {
                System.Diagnostics.Trace.TraceWarning($"Could not unsubscribe from {role}: {error.Message}");
            }
        }
    }
}
```

A notification that arrives early waits for the subscribe reply or page closure. The role checks the user’s topic permission. The client separately checks the subscription ID and the publishing application identified by the addressed role; neither field replaces the role’s permission check.

Do not display the data if the role denies the subscription, the request times out, or the page closes. In this protocol, an empty notification reply only means the handler returned. It can return that reply for a stale notification it ignored; the publisher cannot use it as proof that the page displayed the value.

If `Accepted` is false, do not display a value for this subscription. If `Accepted` is true but `Current` is null, there is no current value yet. Otherwise, use `Current` as the initial value. The initial reply and later notifications can arrive out of order. Keep the payload with the newest revision for the active subscription, as shown in the [page's role watcher](#request-manager-wait-for-the-selected-role-to-come-online). Validate the publisher of incoming notifications before displaying them. See [Push](plugin-sdk-messaging-push) for the difference between acceptance and completion.

On close, remove the local handler first. If the role is online, send the unsubscribe request. A failed unsubscribe cannot leave the page listening locally.

Complete each open or close operation before starting the next one for the same subscription. A timeout does not establish that remote cleanup ran. Each activation uses a fresh subscription ID. A late notification does not belong to the new activation, and a delayed unsubscribe removes only the old membership. Expire abandoned memberships at the role. Ignore results queued for a page that has already closed. If several views share one engine, let the module own one notification handler: subscribe on the first open and unsubscribe on the last close for that role and topic. After reconnect or role restart, subscribe again and start with the new snapshot.

For a Security Desk task, tie the subscription to the [page instance](workspace-sdk-pages), not to a tab switch. For a Config Tool configuration tab that needs data only while visible, use [Activate and Deactivate](#subscribe-while-a-config-tool-configuration-page-is-active).

### Role: record the subscriber and return the latest value

Keep one topic instance per role. Pass the integration's permission check as `canRead`. Record the application GUID from the request context, not a destination supplied in the request body. Recording the subscriber and reading the current value under one lock prevents a change from falling between those operations.

```csharp
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.Workflows;

public sealed partial class Topic
{
    private readonly object sync = new object();
    private readonly Dictionary<(Guid App, Guid Id), Guid> subscribers = new Dictionary<(Guid App, Guid Id), Guid>();
    private readonly Func<Guid, bool> canRead;
    private Payload current;
    private Guid publisherApplication;

    public Topic(Func<Guid, bool> canRead) => this.canRead = canRead;

    public Task<SubscriptionReply> Join(Subscribe request, RequestManagerContext caller)
    {
        if (request.SubscriptionId == Guid.Empty || caller.SourceUser == Guid.Empty ||
            caller.SourceApplication == Guid.Empty || !canRead(caller.SourceUser))
            return Task.FromResult(new SubscriptionReply { Accepted = false });

        lock (sync)
        {
            subscribers[(caller.SourceApplication, request.SubscriptionId)] = caller.SourceUser;
            return Task.FromResult(new SubscriptionReply { Accepted = true, PublisherApplication = publisherApplication, Current = current });
        }
    }

    public Task<EmptyResponse> Leave(Unsubscribe request, RequestManagerContext caller)
    {
        lock (sync)
            subscribers.Remove((caller.SourceApplication, request.SubscriptionId));
        return Task.FromResult(new EmptyResponse());
    }
}
```

Register the topic's two handlers in `OnPluginLoaded`. Remove the same handlers on disposal. Both methods belong to the topic instance that holds the subscriptions:

```csharp
public sealed partial class Topic
{
    public void Register(Genetec.Sdk.IEngine engine)
    {
        publisherApplication = engine.ClientGuid;
        engine.RequestManager.AddAsyncRequestHandler<Subscribe, SubscriptionReply>(Join);
        try
        {
            engine.RequestManager.AddAsyncRequestHandler<Unsubscribe, EmptyResponse>(Leave);
        }
        catch
        {
            engine.RequestManager.RemoveAsyncRequestHandler<Subscribe, SubscriptionReply>(Join);
            throw;
        }
    }

    public void Unregister(Genetec.Sdk.IEngine engine)
    {
        engine.RequestManager.RemoveAsyncRequestHandler<Subscribe, SubscriptionReply>(Join);
        engine.RequestManager.RemoveAsyncRequestHandler<Unsubscribe, EmptyResponse>(Leave);
        lock (sync)
            subscribers.Clear();
    }
}
```

Use the same role engine to register and publish. Send the subscribe reply before waiting for any notification reply. To publish, store the value even when nobody has subscribed. Copy the subscriber addresses under the lock, then send outside the lock. For each subscriber who still has permission, the role attempts a separate request. A failed send does not confirm delivery. On shutdown, stop producing updates before unregistering and releasing the topic.

```csharp
public sealed partial class Topic
{
    public async Task PublishAsync(Genetec.Sdk.IEngine engine, string text)
    {
        Payload update;
        KeyValuePair<(Guid App, Guid Id), Guid>[] recipients;
        lock (sync)
        {
            update = new Payload { Revision = (current?.Revision ?? 0) + 1, Text = text };
            current = update;
            recipients = subscribers.ToArray();
        }

        foreach (KeyValuePair<(Guid App, Guid Id), Guid> recipient in recipients)
        {
            if (!canRead(recipient.Value))
                continue;

            try
            {
                var notice = new Notification { SubscriptionId = recipient.Key.Id, Value = update };
                await engine.RequestManager.SendRequestAsync<Notification, EmptyResponse>(
                    recipient.Key.App, notice, TimeSpan.FromSeconds(10));
            }
            catch (Genetec.Sdk.SdkException error)
            {
                System.Diagnostics.Trace.TraceWarning($"Delivery to {recipient.Key.App} failed: {error.Message}");
            }
        }
    }
}
```

Expire stale subscriptions if a client disconnects without unsubscribing. For multiple topics, include the topic in the request, permission check, and subscription key.

### Connect the topic to the plugin role

Put these members on the existing `Plugin` role. This example configures one permitted Security Center **user instance GUID**. Replace the example GUID with the approved user for your deployment. If permission can change while the role runs, pass your integration's current permission check to `Topic` instead of using a fixed user. The topic calls that check both on join and before delivery.

```csharp
private static readonly Guid PermittedReaderId = new Guid("039e93f2-c239-4cb9-b30d-60866f1a6bd9");
private Topic topic;

protected override void OnPluginLoaded()
{
    var newTopic = new Topic(userId => userId == PermittedReaderId);
    newTopic.Register(Engine);
    topic = newTopic;
}

private async Task OnExternalConnectionChangedAsync(bool connected)
{
    await topic.PublishAsync(Engine, connected ? "Connected" : "Disconnected");
}

protected override void Dispose(bool disposing)
{
    if (disposing && topic != null)
    {
        topic.Unregister(Engine);
        topic = null;
    }
}
```

Start the integration's update source **after** registration. Await `OnExternalConnectionChangedAsync` from that source, including for its initial known value. Stop the source and finish any outstanding publish before releasing the topic; setting the field to null does not cancel an in-flight send. Merge the shown operations into your existing load and shutdown paths. If the second registration fails, `Register` removes the first and the role never assigns the new topic.

**Shared-engine limit:** Register one handler for a request type at a given recipient. Two pages sharing `Workspace.Sdk` must not each register a `Notification` handler or remove a handler the other page still needs. For concurrent pages, let the Workspace module own one handler and dispatch locally by subscription ID. Likewise, if multiple topics use the same role recipient and request types, register the membership handlers once and select the topic in the handler. Distinct addressed roles are not the same recipient.

### Request manager: wait for the selected role to come online

The custom event option above attaches a **local** handler. It can start listening while the role is offline. A request manager subscription is different: it sends a request to a **running role**. If the role is offline when the tab opens, keep the tab active and watch the selected role. Do not send a subscribe request until it is online.

| While the tab is active | Custom event listener | Request manager subscription |
| --- | --- | --- |
| Role is already online | Attach the event handler | Register the notification handler and subscribe immediately |
| Role is offline at activation | Attach the event handler; no remote request is needed | Wait for the role to come online |
| Role goes offline and returns | Keep listening to the same event source | End the old subscription locally. Subscribe again and display the new snapshot |
| Tab hides or the selected role changes | Detach the old event handler | Stop watching the old role, remove its notification handler, and unsubscribe remotely if it is online |

```mermaid
sequenceDiagram
    participant P as Config Tool page
    participant R as Selected role
    P->>P: Activate, attach IsOnlineChanged, read IsOnline
    alt Already online
        P->>R: Subscribe
    else Offline at activation
        P->>P: Wait for IsOnline to become true
        P->>R: Subscribe
    end
    R-->>P: Current payload
    P->>P: Role goes offline, end local subscription
    P->>P: Role comes online again
    P->>R: Subscribe again
    R-->>P: Fresh current payload
```

Watch before checking the current state. The [role online-state event](platform-sdk-entity-change-event-reference) has no new-state argument. Read `role.IsOnline` in the handler. Attach the handler before the first read so that a transition during activation is not missed. This helper stops waiting if the page closes or selects another role:

```csharp
using System;
using System.Threading.Tasks;
using Genetec.Sdk.Entities;

public static partial class PageSubscription
{
    public static async Task WaitForStateAsync(Role role, bool online, Task closed)
    {
        var reached = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);

        void Check(object sender, EventArgs args)
        {
            if (role.IsOnline == online)
                reached.TrySetResult(true);
        }

        role.IsOnlineChanged += Check;
        try
        {
            Check(role, EventArgs.Empty);
            await Task.WhenAny(reached.Task, closed);
        }
        finally
        {
            role.IsOnlineChanged -= Check;
        }
    }
}
```

Add this page to the Workspace module. Config Tool supplies the selected role GUID through `Entity`. The page uses `Workspace.Sdk` for requests and clears the old value when the selection changes. The view is initialized separately for each page instance. To restrict the tab to your own plugin, also compare the selected role's `SubType` with your plugin type GUID.

`UpdateListener` starts the watch only for an active, visible page. `WatchRequests` starts one task and returns an action that signals closure. The next task waits for the previous one to remove its handler before installing another for the same message type.

```csharp
using System;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Workspace.Pages;

public sealed class MessagingConfigPage : ConfigPage, IDisposable
{
    private readonly System.Windows.Controls.TextBlock statusText = new System.Windows.Controls.TextBlock();
    private Payload current;

    public Payload Current
    {
        get => current;
        private set
        {
            current = value;
            statusText.Text = value?.Text ?? "No current value";
        }
    }

    protected override void Initialize()
    {
        View = new System.Windows.Controls.UserControl { Content = statusText };
    }

    private Guid source;
    private bool active;
    private Action stopListening;

    public MessagingConfigPage() { }

    protected override EntityType EntityType => EntityType.Role;

    protected override Guid Entity
    {
        set
        {
            if (source == value)
                return;

            source = value;
            Role role = value == Guid.Empty ? null : Workspace.Sdk.GetEntity<Role>(value);
            IsVisible = role != null && role.Type == RoleType.Plugin;
            UpdateListener();
        }
    }

    protected override void Activate()
    {
        if (active)
            return;
        active = true;
        UpdateListener();
    }
    protected override void Deactivate() { active = false; UpdateListener(); }
    public void Dispose() => Deactivate();

    private void UpdateListener()
    {
        stopListening?.Invoke();
        stopListening = null;
        Current = null;

        if (!active || !IsVisible || source == Guid.Empty || !(Workspace.Sdk.GetEntity(source) is Role role))
            return;

        stopListening = WatchRequests(role);
    }

    private Task requestLifetime = Task.CompletedTask;

    private Action WatchRequests(Role role)
    {
        var closed = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
        Task previous = requestLifetime;
        requestLifetime = ObserveAsync();

        async Task ObserveAsync()
        {
            try
            {
                await FollowRoleAsync(previous, role, closed.Task);
            }
            catch (Exception error)
            {
                // Observe even the last task if no other role is selected.
                System.Diagnostics.Trace.TraceError(error.ToString());
                if (!closed.Task.IsCompleted)
                    Current = null;
            }
            finally
            {
                closed.TrySetResult(true);
            }
        }

        return () => closed.TrySetResult(true);
    }

    private async Task FollowRoleAsync(Task previous, Role role, Task closed)
    {
        var dispatcher = System.Windows.Threading.Dispatcher.CurrentDispatcher;
        await previous;
        while (!closed.IsCompleted)
        {
            await PageSubscription.WaitForStateAsync(role, true, closed);
            if (closed.IsCompleted)
                return;

            var stopWatch = new TaskCompletionSource<bool>(TaskCreationOptions.RunContinuationsAsynchronously);
            Task offlineOrClosed = PageSubscription.WaitForStateAsync(role, false, Task.WhenAny(closed, stopWatch.Task));
            try
            {
                if (!offlineOrClosed.IsCompleted)
                {
                    Task StoreIfNewer(Payload payload) => dispatcher.InvokeAsync(() =>
                    {
                        if (!closed.IsCompleted && !offlineOrClosed.IsCompleted &&
                            payload != null && (Current == null || payload.Revision > Current.Revision))
                            Current = payload;
                    }).Task;

                    try
                    {
                        await PageSubscription.ListenWhileOpenAsync(Workspace.Sdk, role.Guid,
                            offlineOrClosed, StoreIfNewer);
                    }
                    catch (Genetec.Sdk.SdkException error)
                    {
                        if (!closed.IsCompleted && !offlineOrClosed.IsCompleted)
                            System.Diagnostics.Trace.TraceWarning(error.Message);
                    }
                }

                await offlineOrClosed;
            }
            finally
            {
                // A fault can end the subscription before an offline event or tab closure.
                stopWatch.TrySetResult(true);
                await offlineOrClosed;
            }
            if (!closed.IsCompleted)
                Current = null;
        }
    }
}
```

Start this code from the page’s UI callbacks. The observer logs a failed lifetime and completes its close signal in `finally`, so cleanup does not depend on another tab activation. Watching `Role.IsOnlineChanged` handles role transitions on a connected engine, not Directory logon transitions. If the engine reconnects, stop the old watch, reacquire the role by GUID, and start a new watch.

The page clears the previous payload between online sessions and ignores queued updates from an earlier session. An online role can still reject or fail a request. Do not repeatedly subscribe on every state notification while it remains online. After a failed attempt, this example waits for the next offline-to-online transition or a new activation.

For a module-wide subscription, subscribe once for the module rather than once per tab. On engine reconnect, stop the old watch, reacquire the selected role and check its online state again. For a page-specific subscription, ignore queued updates after the page closes.
