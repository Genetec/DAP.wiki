# Config Tool subscriptions and role availability

A Config Tool page can open while its selected plugin role is offline. The page must not wait for a reply from an offline role or keep listening after the operator closes the tab. For a page that needs a subscription, use this sequence:

1. On [page activation](#subscribe-while-a-config-tool-configuration-page-is-active), resolve the selected role. [Watch its online state](#request-manager-wait-for-the-selected-role-to-come-online) before reading it. If the role is offline, wait while the page remains active.
2. When the role is online, [register the notification handler and subscribe](#client-listen-first-then-subscribe). The role checks the caller's permission and returns the latest payload in the subscription reply. Display that value if present, then apply newer updates.
3. If the role goes offline, stop the old subscription locally. If it comes back online while the page is still active, subscribe again for a fresh snapshot.
4. On deactivation or a change of selected role, stop listening for the previous role. Remove the local notification handler and request unsubscription if that role is online.

Use the request manager when the role must track subscribers or return the snapshot in its reply. For announcements alone, use the [custom event listener](#listen-for-custom-events) instead. If the page only displays published entity state, use the [state observer](plugin-sdk-messaging-publish-subscribe#choose-the-mechanism); no publisher-managed membership is needed.

This worked example uses same-system application addresses. When using the Federation™ feature in Security Center, do not register a host client GUID as a reverse delivery address at the remote plugin. Use [forwarded event hints or synchronized state](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint), or let the host initiate the next read.

The [module registration example](#module-construct-initialize-and-register-the-page) shows how Config Tool creates and initializes the page. The request-based example below also handles publisher identity, revisions on the UI thread, and role changes.

The contracts and code excerpts below belong together. Use `System`, `System.Linq`, `System.Threading.Tasks`, `System.Collections.Generic`, `System.Text.Json`, `Genetec.Sdk`, `Genetec.Sdk.Entities`, and `Genetec.Sdk.Workflows` as needed. Supply the integration's user permission check to the role. Registration on an engine is not authorization.

## Subscribe and receive the current payload

Use this pattern for a page that needs the **current value on open** and **later updates until close**. The client sends a subscribe request. The role records the caller and returns its latest payload in the same exchange. The page does not wait for the next change.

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
    P->>R: Unsubscribe
    R-->>P: Empty response
    P->>P: Remove notification handler
```

### Define the shared messages

For one topic per publishing role, the requests need no topic field. A subscription reply distinguishes a denied subscription from an accepted subscription with no published value. Use the same payload type for the initial value and every update.

```csharp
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
                bool offline = engine.GetEntity(role) is Genetec.Sdk.Entities.Role target && !target.IsOnline;
                if (!offline)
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

Do not display the data if the role denies the subscription, the request times out, or the page closes. An empty notification reply carries no business result; do not interpret it as proof that an operator saw the value.

If `Accepted` is false, do not display a value for this subscription. If `Accepted` is true but `Current` is null, there is no current value yet. Otherwise display `Current` immediately. Route both that value and later notifications through the same revision check on the UI thread:

```csharp
public static partial class PageSubscription
{
    public static long ApplyIfNewer(Payload incoming, long displayedRevision, Action<string> display)
    {
        if (incoming == null || incoming.Revision <= displayedRevision)
            return displayedRevision;

        display(incoming.Text);
        return incoming.Revision;
    }
}
```

Keep the returned revision for the next call. Start at zero for each new subscription. If update 2 arrives before the subscribe reply containing revision 1, the page keeps update 2. Validate the publisher of incoming notifications before displaying them. See [Push](plugin-sdk-messaging-push) for the difference between acceptance and completion.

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

## Subscribe while a Config Tool configuration page is active

A concrete `ConfigPage` must have a **public parameterless constructor**. Config Tool can create a fresh page instance after registration. Create the view in `Initialize` on each instance. Config Tool supplies the selected GUID through the `Entity` setter. Attach the listener in `Activate` and detach it in `Deactivate` to receive updates only while the tab is visible.

```mermaid
sequenceDiagram
    participant M as Config Tool module
    participant P as Configuration page
    participant E as Workspace engine
    M->>P: Construct and initialize
    M->>M: Register page
    P->>E: On activation, listen for the selected source
    E-->>P: Matching custom event and JSON payload
    P->>E: On source change, replace the listener
    P->>E: On deactivation, remove the listener
```

### Listen for custom events

```csharp
using System.Text.Json;

public static class CustomEventMessages
{
    public static Action Listen(IEngine engine, Guid source, int eventId, Action<Payload> receive)
    {
        void OnEventReceived(object sender, EventReceivedEventArgs args)
        {
            if (!(args is CustomEventReceivedEventArgs message) ||
                message.SourceGuid != source || message.CustomEventId != eventId ||
                string.IsNullOrWhiteSpace(message.ExtraHiddenPayload))
                return;

            Payload payload;
            try
            {
                payload = JsonSerializer.Deserialize<Payload>(message.ExtraHiddenPayload);
            }
            catch (JsonException error)
            {
                System.Diagnostics.Trace.TraceWarning($"Invalid payload from {message.SourceGuid}: {error.Message}");
                return;
            }
            if (payload != null)
                receive(payload);
        }

        engine.AddToEventFilter(EventType.CustomEvent);
        engine.EventReceived += OnEventReceived;
        return () => engine.EventReceived -= OnEventReceived;
    }
}
```

When the page opens, load the source with `engine.GetEntity(source)`. Once it is available, call `Listen` and keep the returned action. Invoke that action when the page closes. Do not clear the shared engine's event filter. The listener ignores malformed JSON. Validate the deserialized fields before using them for a privileged operation. Listening for new events does not retrieve the current payload. See [Raise custom events](platform-sdk-custom-events#raise-custom-events) and [Subscribe to custom events](platform-sdk-custom-events#subscribe-to-custom-events) for the SDK examples.

### Page: listen only while visible

This page displays the text from [the custom event listener](#listen-for-custom-events). It targets plugin roles, uses the selected role instance as the event source, and assumes the integration has configured custom event ID 1001. Replace 1001 with the ID used by your sender. To restrict the tab to your own plugin, also compare the selected role's `SubType` with your plugin type GUID, as in [Configuring plugin roles](workspace-sdk-config-pages#configuring-plugin-roles).

```csharp
using System;
using System.Windows.Controls;
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Workspace.Pages;

public sealed partial class MessagingConfigPage : ConfigPage, IDisposable
{
    private const int MessageEventId = 1001;
    private readonly TextBlock text = new TextBlock();
    private Guid source;
    private bool active;
    private int generation;
    private Action stopListening;

    public MessagingConfigPage() { }

    protected override EntityType EntityType => EntityType.Role;
    protected override void Initialize() => View = text;

    protected override Guid Entity
    {
        set
        {
            if (source == value)
                return;

            source = value;
            Role role = Workspace.Sdk.GetEntity(value) as Role;
            IsVisible = role != null && role.Type == RoleType.Plugin;
            UpdateListener();
        }
    }

    protected override void Activate() { active = true; UpdateListener(); }
    protected override void Deactivate() { active = false; UpdateListener(); }
    public void Dispose() => Deactivate();

    private void UpdateListener()
    {
        int selection = ++generation;
        stopListening?.Invoke();
        stopListening = null;
        text.Text = string.Empty;

        if (!active || !IsVisible || source == Guid.Empty || !(Workspace.Sdk.GetEntity(source) is Role role))
            return;

        stopListening = CustomEventMessages.Listen(Workspace.Sdk, role.Guid, MessageEventId,
            message => text.Dispatcher.InvokeAsync(() =>
            {
                if (selection == generation)
                    text.Text = message.Text;
            }));
    }
}
```

The selection check prevents an update already queued for the previous tab or role from appearing in the current view. This page listens for events; opening it does not request a snapshot. For a page that must display the latest value immediately, use [Subscribe and receive the current payload](#subscribe-and-receive-the-current-payload).

### Request manager: wait for the selected role to come online

The custom event page above attaches a **local** handler. It can start listening while the role is offline. A request manager subscription is different: it sends a request to a **running role**. If the role is offline when the tab opens, keep the tab active and watch the selected role. Do not send a subscribe request until it is online.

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

Use the same page lifecycle for either pattern. For request-based delivery, keep the public parameterless constructor, `Entity` setter, `Activate`, `Deactivate`, and cleanup in `MessagingConfigPage`. In `UpdateListener`, replace the call to `CustomEventMessages.Listen` with `stopListening = WatchRequests(role);`. `UpdateListener` has already resolved `role` and checked that the tab is active and visible. The publisher connection is identified by the role’s subscribe reply. Use one delivery pattern for the page.

The following members belong to the same page class. Keep the previous subscription task on the page: if the operator changes roles quickly, finish removing the previous handler before registering another for the same request type.

```csharp
using Genetec.Sdk.Workflows;

public sealed partial class MessagingConfigPage
{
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
                    text.Text = "Subscription stopped.";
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
                    long revision = 0;
                    Task Show(Payload payload) => text.Dispatcher.InvokeAsync(() =>
                    {
                        if (!closed.IsCompleted && !offlineOrClosed.IsCompleted)
                            revision = PageSubscription.ApplyIfNewer(payload, revision, value => text.Text = value);
                    }).Task;

                    try
                    {
                        await PageSubscription.ListenWhileOpenAsync(Workspace.Sdk, role.Guid,
                            offlineOrClosed, Show);
                    }
                    catch (Genetec.Sdk.SdkException error)
                    {
                        if (!closed.IsCompleted && !offlineOrClosed.IsCompleted)
                            text.Text = error.Message;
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
                text.Text = string.Empty;
        }
    }
}
```

Start this code from the page’s UI callbacks. The observer logs a failed lifetime and completes its close signal in `finally`, so cleanup does not depend on another tab activation. Watching `Role.IsOnlineChanged` handles role transitions on a connected engine, not Directory logon transitions. If the engine reconnects, stop the old watch, reacquire the role by GUID, and start a new watch.

The page resets the displayed revision for each online session and ignores queued updates from an earlier session. An online role can still reject or fail a request. Do not repeatedly subscribe on every state notification while it remains online. After a failed attempt, this example waits for the next offline-to-online transition or a new activation.

### Module: construct, initialize, and register the page

Keep the registered instance so you can unregister it when the module unloads. The page receives its workspace during initialization; it does not take an engine, event handler, or view in its constructor.

```csharp
using Genetec.Sdk;
using Genetec.Sdk.Workspace.Modules;
using Genetec.Sdk.Workspace.Services;

public sealed class MessagingModule : Module
{
    private MessagingConfigPage page;

    public override void Load()
    {
        if (Workspace.ApplicationType != ApplicationType.ConfigTool)
            return;

        page = new MessagingConfigPage();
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

For a module-wide subscription, subscribe once for the module rather than once per tab. For a page-specific subscription, ignore queued updates for a page that has closed. When an engine reconnects, reacquire the selected role, detach the old observer, and apply the same online-state check to the new entity. See the [messaging overview](plugin-sdk-messaging-patterns).
