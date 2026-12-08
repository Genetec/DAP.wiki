# Synchronization and replication in Security Center

Use custom entity state when a page needs the **latest value**, including a value published before the page opened. The plugin role writes a string to an entity it owns. The client reads that entity. When Security Center notifies the client that the entity may have changed, the client reads it again. There is no request to the role and no reply to acknowledge.

For example, a role monitors an external device. Its configuration page displays **Connected** or **Disconnected**. The page needs the current status, not a list of past transitions.

```mermaid
sequenceDiagram
    participant R as Plugin role
    participant E as Custom entity
    participant C as Config Tool page
    R->>E: Set State to Connected
    C->>C: Start listening for changes
    C->>E: Read State and display Connected
    R->>E: Set State to Disconnected
    E-->>C: Entity may have changed
    C->>E: Read State and display Disconnected
```

## Minimal exchange

### Plugin role: write one string

Start with a custom entity that the role owns and can write. Reserve its `State` property for this status. In the role's device connection callback, `deviceEntity` is the writable `CustomEntity` for that device, obtained when the integration created or resolved the entity. `connected` is the result of the device connection check.

```csharp
deviceEntity.State = connected ? "Connected" : "Disconnected";
```

That assignment publishes the value. The role does not keep a list of pages. Give readers permission to view the entity; do not put private data in a property those readers can access.

### Config Tool page: read the selected entity and listen for changes

Use an existing registered `ConfigPage` for **this custom entity type**, not a page for its plugin role. Config Tool passes the selected entity's instance GUID to the page's `Entity` setter. It is the same GUID as `deviceEntity.Guid` on the role. Keep your existing type and visibility checks, public parameterless constructor, and view initialization. In this excerpt, `statusText` is the WPF text block in the initialized view.

```csharp
using System;
using Genetec.Sdk;
using Genetec.Sdk.Entities;

private Guid selectedEntityId;
private bool listening;

protected override Guid Entity
{
    set
    {
        selectedEntityId = value;
        DisplayCurrentStatus();
    }
}

protected override void Activate()
{
    if (listening)
        return;

    listening = true;
    Workspace.Sdk.EntitiesInvalidated += OnEntitiesInvalidated;
    try
    {
        DisplayCurrentStatus();
    }
    catch
    {
        Deactivate();
        throw;
    }
}

private void DisplayCurrentStatus()
{
    if (!listening)
        return;

    var deviceEntity = Workspace.Sdk.GetEntity(selectedEntityId) as CustomEntity;
    string status = deviceEntity?.State;
    statusText.Text = string.IsNullOrEmpty(status) ? "Unknown" : status;
}

private void OnEntitiesInvalidated(object sender, EntitiesInvalidatedEventArgs args)
{
    // Read the page selection and update the text on the WPF thread.
    statusText.Dispatcher.InvokeAsync(() =>
    {
        foreach (var change in args.Entities)
        {
            if (change.EntityGuid == selectedEntityId)
            {
                DisplayCurrentStatus();
                return;
            }
        }
    });
}

protected override void Deactivate()
{
    listening = false;
    Workspace.Sdk.EntitiesInvalidated -= OnEntitiesInvalidated;
}
```

Open the page after the role has written **Connected**. It displays **Connected** without waiting for another update because it listens first and reads immediately. When the role writes **Disconnected**, the page rereads the value. If the entity or value is unavailable, the page shows **Unknown**. Closing the tab removes the listener. A queued callback cannot update a closed page because `DisplayCurrentStatus` checks `listening`.

The [DAP Workspace map object sample](https://github.com/Genetec/DAP/blob/main/Samples/Workspace%20SDK/MapObjectSample/AedMapObjectView.xaml.cs#L187) shows the same listen, refresh, and detach sequence in a WPF view. It displays AED information, not the status string used here.

### Advanced example: publish related values together

Stop at the string example if the page needs only one status. If it also needs the revision of that status, serialize both values in **one** write. Both projects must use the same format. This replaces the plain-string contract; a client expecting plain text must not keep reading the property unchanged.

```csharp
public sealed class DeviceStatus
{
    public string Text { get; set; }
    public long Revision { get; set; }
}
```

In the role's update callback, `revision` is the sequence number assigned by the single writer for this update:

```csharp
var update = new DeviceStatus { Text = connected ? "Connected" : "Disconnected", Revision = revision };
deviceEntity.State = System.Text.Json.JsonSerializer.Serialize(update);
```

On the page, deserialize `deviceEntity.State` as `DeviceStatus` instead of displaying the JSON text. Clear the display on an empty value or invalid JSON. If updates can reach the UI out of order, keep the last applied revision for this entity and publisher lifetime. Apply a newer revision on the UI thread; clear the saved revision on selection change or publisher restart. Two separate reads of `State` and `StateExtra` do not guarantee that the values belong to the same update.

## Production considerations

The SDK can report the same change more than once or combine several changes in one notification. Reread the current value rather than counting notifications. After reconnecting, resolve the entity again, attach the listener, and reread. Runtime state is not persistent: the owner must publish it again when available. Use `StateExtra` instead if that is the property your integration reserves for this data. See [Storing entity data](plugin-sdk-custom-entities#storing-entity-data).

If every intermediate change matters, use an integration-managed change sequence instead. Send the client's last applied revision in a typed request or custom report filter. Return the missing changes in order, or return a fresh snapshot if that history is unavailable. Track the publisher lifetime as well as its revision if the counter can restart.

For a writable client copy, send proposed edits to the owner as typed requests with the revision the client edited. The owner checks that revision before applying the change. On a match, it advances the revision, publishes the new snapshot, and returns success. On a mismatch, it returns the current snapshot so the client can reconcile rather than overwrite another edit. Keep the owner responsible for writing the plugin-owned state property; do not have independent clients write it directly.

Use a durable change log if every transition must survive restart. Non-persistent state does not implement durable replication, delivery acknowledgments, or multi-writer conflict resolution.

## Federation considerations

On the host, read the current properties synchronized from the remote owner. Whether the host can read the current properties depends on the entity type’s Federation capability, the type’s availability on the host, permissions, and synchronization state. No write-back, atomic multi-property snapshot, or durable change log is implied. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-entities-read-the-synchronized-host-representation).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
