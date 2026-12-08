# Bidirectional streaming in Security Center

On the same Security Center system, **the client can start a request to the role, and the role can start a different request to the client**. Neither endpoint has to wait for an incoming request before starting its own. A reply finishes one request; it does not start the reverse exchange.

## Minimal exchange

Start with two existing implementations. They can run in the same integration without a stream class or a file:

| Who starts? | What happens? | Code to use unchanged |
| --- | --- | --- |
| Config Tool client | The operator checks export capacity. The client addresses the selected role instance; the role measures free space and returns bytes. | [Request/response: shared request, role handler and Workspace call](plugin-sdk-messaging-request-response#minimal-exchange) |
| Plugin role | An external connection drops. The role addresses an authorized Workspace connection; that client's handler checks the publishing connection before acknowledging the notice. | [Push: client registration and addressed role request](plugin-sdk-messaging-push#addressed-push-with-a-reply) |

Install each handler on its **receiving** engine before using it. The role registers the capacity handler on load and removes it on disposal. The Workspace module registers the notice handler in `Load` and removes it in `Unload`. Use the role instance GUID for the first direction and the approved client's current application GUID for the second. Do not use a user GUID or assume a capacity request authorizes notices back to its sender.

```mermaid
sequenceDiagram
    participant C as Workspace client
    participant R as Plugin role
    par Operator requests a measurement
        C->>R: CheckExportCapacity
        R-->>C: Available bytes
    and Role detects connection loss
        R->>C: ConnectionLostNotice
        C-->>R: EmptyResponse
    end
```

**Expected result:** The operator can check capacity even when there is no notice to deliver. The role can send a notice even when the operator has not requested a measurement. Each endpoint handles the incoming request without waiting for its outgoing request to finish.

## From individual messages to a stream

Two unrelated requests demonstrate **direction**, not streaming. For a logical stream, each sender has a sequence of related messages. For example, each endpoint can send the next part of its own data as a request and advance when the other endpoint accepts that part. The role can send its first part while the client is still sending its sequence. Run each sender independently; never start a send-and-wait loop inside the handler that must answer the other side.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Role
    par Client has two updates ready
        C->>R: Client update 1
        R-->>C: Accepted
        C->>R: Client update 2
        R-->>C: Accepted
    and Role has one update ready
        R->>C: Role update 1
        C-->>R: Accepted
    end
```

The role's update is a new request with its own reply. It is not the acknowledgment of client update 1. Each sender can finish its sequence without waiting for the other sender to produce the same number of updates.

The request manager still delivers individual messages and replies. It does not provide a native full-duplex stream, automatic ordering across the two sequences, or a shared end-of-stream signal. If a receiver only needs report rows in one direction, use [custom report streaming](plugin-sdk-messaging-streaming#minimal-exchange). For independent announcements use custom events. For only the latest value in each direction, consider published entity state instead.

## Production considerations

- **Ordered parts:** Track the next expected part and completion separately in each direction. A slow reader in one direction must not block the other direction's handler. Bound the payload and the number of outstanding requests.
- **Transfer identity and recovery:** If multiple transfers share a handler, identify the transfer and authorize its caller on every message. On a timeout, do not assume nothing was written. Accept a retry only if it matches a part already processed, or resume from a confirmed position. Finalize each direction separately and expire abandoned work. See [acknowledged chunks and resumable transfers](plugin-sdk-messaging-streaming#alternative-paced-or-resumable-payloads).
- **Choice of transport:** For continuous traffic, large transfers, or a strict latency or throughput target, evaluate a dedicated streaming transport such as WebSockets or bidirectional gRPC. Measure with the intended message size and concurrency. Per-message SDK acknowledgments do not establish a performance guarantee.

## Federation considerations

One host-initiated exchange has a return path, not two independent senders. The two independent local request sequences cannot be carried across one Federation link unchanged. Host polling and remote event hints are an alternative design, not a full-duplex stream. See [Federation requirements and limitations](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
