# Synchronization and replication in Security Center

Use synchronization when readers need a current copy, not a record of every change. For a plugin-owned custom entity, the owner writes a snapshot to a non-persistent state property. A connected client reads it immediately and rereads it on invalidation.

The role writes the state and the client reads it on the same Security Center system. A client on a Federation™ host reads the synchronized entity on the host rather than writing to the remote entity. See [Federation considerations](#federation-considerations).

```mermaid
sequenceDiagram
    participant R as Owning role
    participant E as Custom entity
    participant C as Client
    C->>C: Attach invalidation handler
    C->>E: Read current State
    R->>E: Write next snapshot
    E-->>C: Entity invalidated
    C->>E: Reread State
```

## Minimal exchange

Prefer entity runtime state for an accessible, single-writer latest value. Use a custom report for a retained change range, a typed request for a conditional edit or explicit resynchronization, and a custom event only as a refresh hint. None of these replaces conflict resolution or durable history.

**Shared contract.** Both endpoints agree on the entity instance GUID, the `State` property, and the JSON format. Use `StateExtra` instead if that is the property reserved by your integration. Store values that must be read together in one snapshot.

```csharp
using System;
using System.Linq;
using System.Text.Json;
using Genetec.Sdk;
using Genetec.Sdk.Entities;

public sealed class Payload
{
    public long Revision { get; set; }
    public string Text { get; set; }
}
```

**Sender.** Write through the connected engine that owns the writable custom entity. `State` and `StateExtra` are runtime strings, not persistent custom fields or hidden event payloads.

```csharp
public static void Publish(CustomEntity entity, Payload current)
{
    entity.State = JsonSerializer.Serialize(current);
}
```

**Receiver.** Load the custom entity by GUID on the client. This receiver reads the initial state and reports subsequent values. A missing value clears the display instead of reusing the old one.

```csharp
public sealed class StateReader
{
    private readonly CustomEntity entity;

    public StateReader(CustomEntity entity) => this.entity = entity;

    public Payload Current { get; private set; }

    public void Read()
    {
        string json = entity.State;
        try
        {
            Current = string.IsNullOrEmpty(json) ? null : JsonSerializer.Deserialize<Payload>(json);
        }
        catch (JsonException error)
        {
            Current = null;
            System.Diagnostics.Trace.TraceWarning($"Cannot read current state: {error.Message}");
        }
    }

    public void OnInvalidated(object sender, EntitiesInvalidatedEventArgs args)
    {
        if (args.Entities.Any(update => update.EntityGuid == entity.Guid))
            Read();
    }
}
```

## Registration and cleanup

After resolving the custom entity by its instance GUID, attach before reading. If the initial read fails, detach before returning control to the caller. Keep the reader instance and detach on close.

```csharp
public static StateReader Start(IEngine client, CustomEntity entity)
{
    var reader = new StateReader(entity);
    client.EntitiesInvalidated += reader.OnInvalidated;
    try
    {
        reader.Read();
        return reader;
    }
    catch
    {
        client.EntitiesInvalidated -= reader.OnInvalidated;
        throw;
    }
}

public static void Stop(IEngine client, StateReader reader)
{
    client.EntitiesInvalidated -= reader.OnInvalidated;
}
```

### Use the exchange

In the owning role’s status-change callback, pass its writable `ownedEntity` and the new revision. No client address is needed:

```csharp
var latest = new Payload { Revision = revision, Text = "Connected" };
Publish(ownedEntity, latest);
```

## Production considerations

Invalidations can repeat or combine updates. Compare revisions on the thread that owns the view and handle malformed JSON if more than one producer can write the property. Reset the revision and clear missing state after a publisher restart. On reconnect, resolve the entity again, attach the handler, and reread. The owner must republish runtime state when available. Separate reads of `State` and `StateExtra` are not an atomic snapshot. See [Storing entity data](plugin-sdk-custom-entities#storing-entity-data).

If every intermediate change matters, use an integration-managed change sequence instead. Send the client's last applied revision in a typed request or custom report filter. Return the missing changes in order, or return a fresh snapshot if that history is unavailable. Track the publisher lifetime as well as its revision if the counter can restart.

For a writable client copy, send proposed edits to the owner as typed requests with the revision the client edited. The owner checks that revision before applying the change. On a match, it advances the revision, publishes the new snapshot, and returns success. On a mismatch, it returns the current snapshot so the client can reconcile rather than overwrite another edit. Keep the owner responsible for writing the plugin-owned state property; do not have independent clients write it directly.

Use a durable change log if every transition must survive restart. Non-persistent state does not implement durable replication, delivery acknowledgements, or multi-writer conflict resolution.

## Federation considerations

Remote owner to host representation. Observe synchronized current properties on the host. Whether the host can read the current properties depends on the entity type’s Federation capability, the type’s availability on the host, permissions, and synchronization state. No write-back, atomic multi-property snapshot, or durable change log is implied. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-entities-read-the-synchronized-host-representation).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
