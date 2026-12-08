# Pull and polling in Security Center

With **pull**, the client decides when to ask for a value. With **polling**, the client asks again at intervals. The role answers each request; it does not start the exchange.

For example, a Config Tool page shows the free space on a role's export drive. An operator can check once before an export, or leave the page open to take fresh measurements. Both use the same request on the same Security Center system.

## Minimal exchange

### Check once from the client

Use the [request/response implementation](plugin-sdk-messaging-request-response#minimal-exchange) unchanged. The shared type is `CheckExportCapacity`. The role's registered handler checks the configured drive when asked and returns a byte count. The example assumes that the caller is authorized to read it. There is no polling code in the role.

This is the SDK call inside the Workspace page's asynchronous `CheckExportSpaceAsync` method. Config Tool supplies `selectedRoleId` through the role configuration page's `Entity` setter:

```csharp
long availableBytes = await Workspace.Sdk.RequestManager
    .SendRequestAsync<CheckExportCapacity, long>(
        selectedRoleId, new CheckExportCapacity(), TimeSpan.FromSeconds(10));
```

The page displays the returned number of bytes, or a failure message if the SDK call fails. **Stop here for a manual check.** There is no need to listen for changes or start a timer.

### Repeat the check while the page is open

```mermaid
sequenceDiagram
    participant C as Config Tool page
    participant R as Plugin role
    loop While active
        C->>R: CheckExportCapacity
        R-->>C: Available bytes
        C->>C: Show result, then wait five seconds
    end
```

Use the same registered `ConfigPage`, its `selectedRoleId` field and its `CheckExportSpaceAsync` method. Replace the simple `Entity` setter with the one below, preserving any existing type and visibility checks. Here `resultText` is the text block in the initialized view.

If the page also has a **Check now** button, replace its original click handler with the one below. Here `checkNowButton` is that button in the initialized view. Both the button and the timer call the same handler on the WPF thread. A click during a check does not send another request. For automatic checks only, omit the two lines that attach and detach the button handler. No button is otherwise required.

```csharp
using System;
using System.Diagnostics;
using System.Windows.Threading;

private DispatcherTimer pollTimer;
private bool checkInProgress;
private long selectionVersion;

protected override Guid Entity
{
    set
    {
        if (selectedRoleId == value)
            return;

        selectedRoleId = value;
        selectionVersion++;
        if (pollTimer != null)
            resultText.Text = "No measurement for this selection.";
    }
}

protected override void Activate()
{
    if (pollTimer != null)
        return;

    resultText.Text = "Waiting for a measurement.";
    pollTimer = new DispatcherTimer { Interval = TimeSpan.FromSeconds(5) };
    pollTimer.Tick += OnCheckDue;
    checkNowButton.Click += OnCheckDue;
    OnCheckDue(pollTimer, EventArgs.Empty);
}

private async void OnCheckDue(object sender, EventArgs args)
{
    DispatcherTimer activeTimer = pollTimer;
    if (activeTimer == null || checkInProgress || (sender is DispatcherTimer && sender != activeTimer))
        return;

    activeTimer.Stop();
    checkInProgress = true;
    long originalSelection = selectionVersion;
    try
    {
        if (selectedRoleId == Guid.Empty)
        {
            resultText.Text = "Select a role.";
            return;
        }

        resultText.Text = "Checking...";
        string result = await CheckExportSpaceAsync();
        if (pollTimer == activeTimer && selectionVersion == originalSelection)
            resultText.Text = $"Last check at {DateTime.Now:T}: {result}";
    }
    catch (Exception error)
    {
        // A WPF event handler cannot return a faulted task to its caller.
        Trace.TraceError(error.ToString());
        if (pollTimer == activeTimer && selectionVersion == originalSelection)
            resultText.Text = "Capacity check failed.";
    }
    finally
    {
        checkInProgress = false;
        pollTimer?.Start();
    }
}

protected override void Deactivate()
{
    if (pollTimer == null)
        return;

    pollTimer.Stop();
    pollTimer.Tick -= OnCheckDue;
    checkNowButton.Click -= OnCheckDue;
    pollTimer = null;
}
```

**Expected result:** The first activation starts a check immediately. The next automatic check waits five seconds after completion. A selection change clears the old measurement, even if the operator switches away and back before the reply arrives. Closing the tab stops the timer, not a request already sent. If the tab reopens during that request, its old reply is ignored and a new check is scheduled.

### When not to poll

If the role **already publishes** the required value on an accessible custom entity, [observe the entity's state](plugin-sdk-messaging-synchronization-replication#minimal-exchange). The page listens first, reads the current value immediately, and rereads after a change notification. It does not ask the role to measure again. A custom event can prompt a read, but does not supply an initial value.

For rows, time ranges, or data from several contributors, use a [custom report](plugin-sdk-messaging-scatter-gather). Check the overall and source results before accepting the data. Repeat the query only if the client needs periodic refreshes.

## Production considerations

Choose a positive interval appropriate to the cost of the operation and the number of open clients. For an offline role, show the failed check rather than reporting zero bytes or leaving an old result labeled as current. Decide whether to wait for reconnection instead of continuing periodic failed reads.

For a diagnostics page that measures response time, use a lightweight request and reply instead of a drive measurement. Start a `Stopwatch` on the client immediately before sending and stop it on reply. This measures the whole round trip, including routing, scheduling, and handler execution, not just network latency. No clock synchronization is needed. Record a missing reply as a failed check, not a duration of zero.

### Let subscribers retrieve pending messages

Use this alternative only when the role retains messages for each subscriber. It is separate from polling a single value.

For plugin-to-client delivery with explicit subscriber membership, one pattern is to let each client retrieve its messages through the request manager. This does not require the plugin to open a new connection to the client. Define the following request types in your integration:

| Exchange | Client | Plugin role |
| --- | --- | --- |
| Subscribe | Send the topic to each role of interest. Keep each returned subscription ID with the role GUID. | Authorize the caller. For the subscription, record the topic, subscription ID, caller identity, expiry, and initial read position. Distinguish two sessions of the same user. |
| Read | Send the subscription ID, last processed sequence, and maximum count. | Verify ownership and return only this subscriber's pending messages, in sequence, plus a continuation position. An empty page means no messages are available now. |
| Acknowledge | After processing, send the last contiguous processed sequence, either separately or with the next read. | Advance that subscriber's acknowledged position. Repeat delivery must be safe if the acknowledgment is lost. |
| Unsubscribe | Renew the subscription while the client remains active. Release it when the client closes. | Remove it on unsubscribe or expiry; do not rely on a clean disconnect. Define whether subscribers must start again after role restart. |

This pattern delivers role-originated **data** in a client-initiated **response**. One role can serve many clients without broadcasting private content. To relay a private client-to-client message, the sending client posts it to the role; the role checks who may send to the destination and makes it available only through the recipient's authorized read. If clients need only an indication to read sooner, publish a custom event without the private body. Receiving that event is not a prerequisite for the next read.

## Federation considerations

The host requests a value or report rows from the remote system. Use a federated read-only operation for a fresh answer, a federated report for rows, or the host copy for latest state. A state read is not a round trip to the remote device. See [Federation requirements and limitations](plugin-sdk-messaging-federation#request-manager-address-a-remote-plugin).

See [Communication patterns in the Security Center SDK](plugin-sdk-messaging-patterns) for the other patterns.
