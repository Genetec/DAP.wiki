# Fire-and-forget in Security Center

Use fire-and-forget when the sender can continue without a reply from the receiving application. For example, a plugin role announces **External connection lost**. It does not need a Config Tool page to confirm that it received, displayed, or acted on the notice.

```mermaid
sequenceDiagram
    participant R as Plugin role
    participant S as Security Center
    participant C as Listening client
    R->>S: Raise the connection-loss event
    S-->>C: Notify an eligible listener
    Note over R,C: No reply to the role
```

## Minimal exchange

Use the [connection-loss event example](plugin-sdk-messaging-broadcast#minimal-exchange) unchanged. On a separate logged-on client, the page loads the source and attaches its handler on activation. In the role, `Engine.ActionManager.RaiseEvent(notice)` sends the announcement. There is no response type, reply handler, or list of outstanding requests. The page removes its handler on deactivation.

**Expected result:** An eligible page listening at the time of the event can record the notice. If the page is closed, the role makes the same call. From that call alone, the role cannot tell the two cases apart.

“No reply” does not mean “cannot fail.” If raising the event fails, handle that failure on the role. If the call succeeds, it still does not confirm that a listener received or processed the event.

The same code demonstrates two patterns because they answer different questions. **Broadcast** describes who can receive the event: all eligible listeners. **Fire-and-forget** describes what the sender expects back: no application reply. Even if only one page is listening, the exchange still has no reply.

## Production considerations

Do not put credentials or private content in a custom event. If a page needs the latest value when it opens, read published entity state; listening for events does not replay the previous value. A report query has a completion status. A typed request has a reply even if you discard the task. Discarding it hides a failure; it does not make the operation fire-and-forget.

If one particular client must confirm acceptance, use [addressed push with a reply](plugin-sdk-messaging-push#addressed-push-with-a-reply) instead.

## Federation considerations

A forwarded remote event can carry operator-facing text to a Federation™ host without an application reply. Use a source visible on the host and the host's event ID, not the local example's system configuration GUID and event ID. A host-to-remote federated action is a request with a reply, even when the caller ignores it. See [Federation requirements and limitations](plugin-sdk-messaging-federation#custom-events-use-a-forwarded-notification-as-a-hint).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
