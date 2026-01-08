# Guide to Macros in Genetec Security Center 5.13

## 1. What are Macros? (Definition & Purpose)

A **macro** in Genetec Security Center 5.13 is a custom script (written
in C#) that extends the system's functionality. In Security Center, a
macro is treated as an **entity** that encapsulates a C#
program.
Macros allow administrators to implement custom logic or automation that
is not available through standard configuration. They can be executed
**manually** (on-demand by an operator) or **automatically** when
certain conditions or events
occur.
In automatic mode, the macro runs as a **background process** waiting
for its trigger conditions to be
met.

**Purpose of macros:** The primary goal is to add custom functionalities
to Security Center beyond built-in
features.
For example, macros can automate repetitive tasks, enforce custom
business rules, integrate with external systems (via SDK calls or API
requests), or react to complex event conditions. In essence, macros
empower administrators to tailor the system's behavior through
scripting, providing flexibility for site-specific workflows and
automation.

## 2. Creating a Macro in Config Tool (Steps & Scripting Environment)

Macros are created and configured using the **Config Tool**
(Administration client of Security Center). Below are the steps to
create a new macro and key details about the scripting environment:

**Steps to Create a Macro:**\
1. **Open the Macros view:** In Config Tool, go to the **System** task
and select the **Macros**
view.
(Only users with administrative rights can access this section.)\
2. **Add a new macro:** Click the **Add Macro** button (the "+" icon)
and enter a name for the
macro.
This creates a new macro entity in the system.\
3. **Write or import code:** In the **Properties** tab of the macro, you
have two options to provide the C# code:\
- *Import from file:* Click **Import from file**, then select a `.cs`
source file containing your C# code to load
it.\
- *Use built-in editor:* Alternatively, directly type or paste your C#
code into the text field provided in the Properties
tab.
The Config Tool offers a basic text editor for code.\
4. **Check syntax (optional):** Use the **Check syntax** function to
validate the C# code for compilation
errors.
If errors are present, a dialog will list the error details (line
number, column, etc.) so you can correct
them.\
5. **Draft vs. published macro:** If the macro is still a
work-in-progress or contains errors, you can toggle **Draft** mode
before
saving.
Saving as a draft preserves the code but prevents execution until it's
ready (draft macros cannot be
run).
This effectively acts as versioning for the macro script - allowing you
to save an incomplete version. If you attempt to save a macro with
errors without draft mode, the system will prompt to save it as a
draft.\
6. **Save (Apply):** Click **Apply** to save the macro. Once saved (and
not in draft), the macro is compiled and stored in the Directory (the
Security Center database). It becomes available as a system entity that
can be executed (assuming no compilation errors).

**Scripting Environment & Language:** Macros are written in **C#** and
run on the Security Center .NET SDK
runtime.
C# is the only supported scripting language for macros (leveraging the
.NET framework and Genetec Security Center SDK libraries). You can use
any external C# code editor or IDE (e.g., Visual Studio or a text
editor) to develop the code, then import it into Config
Tool.
The built-in editor is convenient for minor edits, but it's a basic
editor - many developers prefer writing and testing the code in an IDE
for better IntelliSense and debugging, then copying it into the macro.
Keep in mind that the macro code runs within the Security Center server
context, so you have access to the Security Center SDK (namespaces for
entities like cameras, doors, alarms, etc.) to interact with system
objects. External .NET libraries are not typically referenced in macros
unless they are part of the .NET base class library or the Security
Center SDK.

**Macro Scope (Global vs. Local):** In Security Center, macros are
inherently **system-wide (global) entities**. Once created, a macro is
stored on the Security Center Directory and can be accessed or executed
from any Security Desk or client that has permissions. There isn't a
concept of a "local-only" macro tied to a single workstation - all
macros reside in the system database and are available globally (subject
to security rights). However, you can control scope via **partitions**
and permissions: a macro can be placed in a specific partition so that
only users with access to that partition see or execute it, effectively
making it "local" to certain departments or sites. By default, though,
macros are global system objects. Also note that macros run on the
server (Directory role) by default, not on the local Security Desk
machine - meaning they have access to the entire system's data and can
affect any part of the system (hence the need for permission control,
see below).

**Permissions to Create & Edit Macros:** Only users with administrative
privileges (or a custom role that includes macro management rights) can
create, modify, or delete macros in Config Tool. Typically, this is
restricted to system administrators. There is no separate "Macro
Developer" role out-of-the-box. Instead, admins handle macro creation.
Changes to macro code should be done carefully, as an error could
prevent the macro from running or even cause runtime issues if not
caught in testing.

**Versioning Considerations:** Aside from the Draft mode (which acts as
a single revision save), macros do not have a built-in version history
or rollback mechanism. If versioning is important, consider maintaining
the source code in an external version control system (e.g., Git)
outside of Security Center. Always update documentation/comments within
the macro code to reflect changes and keep backups of previous code if
needed, since once you overwrite the macro's code and save, the previous
code is lost (unless it was saved separately).

## 3. Macro Input Parameters and Execution Context

Macros can accept **input parameters**, allowing the same script to be
reused with different contexts or values. To define input parameters in
a macro, you declare **public properties (mutators)** in the C# code.
These properties must be of one of the supported data types:

- `System.Boolean` (true/false flag)
- `System.String` (text string)
- `System.Int32` (integer number)
- `System.Guid` (GUID, often used for entity IDs)

Only the above basic types are supported as macro
parameters.
For each public property of these types in your code, Security Center
will expose a parameter in the macro's execution context. These
parameters can be set in the **Default execution context** tab of the
macro configuration, or overridden at runtime when the macro is
triggered.

**Default Execution Context:** The **Default execution context** tab in
Config Tool shows all the input parameters (context variables) that your
macro
defines.
Here, an administrator can configure default values for each parameter.
This default context is used whenever the macro runs without explicitly
specifying a
context.
For instance, if you simply start the macro manually from the Config
Tool's toolbar or System task, it will use the default parameter
values.

**Overriding Context at Runtime:** You are not limited to the default
values - when triggering a macro via certain methods (such as
event-to-action or scheduled tasks), you can provide a custom context.
For example, if a macro takes a camera GUID as a parameter, an
event-to-action can pass the specific camera's GUID that triggered the
event. In the event-to-action configuration or scheduled task
configuration, you'll see an option to specify **Context** or **Override
context** where you can enter values for the macro's
parameters.
Similarly, if a macro is placed on a map, you can override its context
for that map object (so the macro runs with a pre-defined parameter when
clicked on that
map).
This flexibility allows one macro to be reused in different scenarios by
supplying different inputs.

**Example:** Suppose you write a macro that unlocks all doors in a given
area during an emergency. You might define a `public Guid AreaId`
parameter in the code. In the Default execution context, you could set
AreaId = (GUID of "Building A"). But you could place the macro on
multiple maps or triggers with different AreaId values (Building B,
Building C, etc.) by overriding the context. The macro code would then
use whichever AreaId is passed in to unlock doors in that area.

**Important:** If no context is provided at runtime, **the default
context values are
used**.
Ensure the default values are set to something safe. If a macro requires
a parameter and you forget to set it (and it has no meaningful default),
it could lead to null references or no-op behavior. As a best practice,
initialize your public properties with default values in code (or check
for null) to avoid runtime errors if the context isn't configured.

## 4. Automating Macros: Triggers, Event-to-Actions, and Schedules

One of the strengths of macros is the ability to tie them into Security
Center's event-driven automation. Macros can be launched automatically
in response to system events or on schedules. There are a few methods to
achieve this:

- **Event-to-Action (E2A) - Running a Macro on an Event:** In the
 Security Center Config Tool, under **System \> Actions** (or in the
 new **Automation** task's Actions view in 5.13), you can create an
 event-to-action rule that links an event (the trigger) to an action.
 One of the available action types is **"Run a macro."** When
 configuring an event-to-action, select the desired **When** event
 (e.g., "Door forced open" or any custom event) and set the
 **Action** to \"Run a
 macro\".
 You will be prompted to choose which macro to run and to configure
 its context parameters if
 needed.
 Once this is set up, whenever the specified event occurs, Security
 Center will automatically start the chosen macro. For example, you
 could configure: *When "Zone motion detected" (event) occurs on
 "Zone 1" (entity), Then* *Run macro* *"ActivateCameraPreset"
 (action)* - this would launch a macro that perhaps moves a PTZ
 camera to a preset, turns on lights, etc., whenever motion is
 detected in that zone.

- **Linking to Custom Events:** Macros themselves can **raise custom
 events** in the system (by using the SDK to generate an event). This
 can be used in combination with event-to-action. For instance, a
 macro might detect a complex condition (maybe monitoring multiple
 inputs) and then raise a **Custom Event** (a user-defined event
 type). You can then configure an event-to-action for that custom
 event to trigger other actions. When setting up an event-to-action
 for a custom event, you have the option to filter by a text string,
 which must be included in the macro's code that triggers the
 event.
 Essentially, the macro can act as an advanced sensor, and the
 Security Center event-to-action system can react to the events the
 macro triggers. (This is an advanced use case. Not all macros need
 to raise events. Many will directly perform the desired actions
 within the macro code itself.)

- **Scheduled Tasks - Running Macros on a Timer:** Security Center
 provides a **Scheduled Tasks** feature (in Config Tool under
 Automation or System \> Scheduled Tasks) that lets you execute
 actions on a timetable. You can create a scheduled task to **Run a
 macro** at a specific date/time or on a recurring schedule (daily,
 weekly, etc.). The setup is similar: you add a Scheduled Task,
 configure the schedule (e.g., every night at 11:00 PM), and select
 the action "Run a macro," specifying which macro and any context
 override needed. The macro will then execute automatically according
 to that schedule, without any manual intervention. This is useful
 for routine automation like nightly data exports, system maintenance
 tasks, or scheduled notifications.

- **Persistent Macros (Continuous Monitoring):** If a macro is
 configured to run "automatically" in the sense of being a background
 watcher (for example, loops that monitor for certain conditions),
 you might start it once (maybe at system startup via a scheduled
 task or manually) and let it run continuously. In practice, one
 would typically use an event-to-action or schedule to start such a
 macro at the appropriate time (for example, at Directory startup or
 daily), and within the macro's code, it might subscribe to SDK
 events or poll conditions in a loop. Remember that a macro running
 continuously will consume resources on the server. Ensure it's
 efficient and perhaps uses sleep/delays if polling. Security Center
 5.13 also introduced an **Automation** workflow (more advanced than
 simple event-to-actions), but traditional macros remain a valid
 approach for custom behavior.

**Macro as an Action vs. Macro triggering Actions:** There is a
distinction between using *a macro as the action* (as in event-to-action
or schedule, where the system triggers the macro) and *a macro
performing actions* (within its code, using the SDK to manipulate the
system). Often, a macro will do things like control entities (lock
doors, move cameras, send emails, etc.) via the SDK calls. Those are the
macro's internal logic "actions." The event-to-action or schedule is
simply what gets the macro started.

In summary, macros integrate with Security Center's automation framework
in two main ways. **(1)** The system can *trigger the macro* in response
to events or time triggers. **(2)** The macro can *trigger system
actions or events* via code. This two-way linkage allows for powerful
automation scenarios. Always test automated macros thoroughly - since
they may run unattended, you want to ensure they behave as expected
under all conditions and include proper error handling (so they don't
run amok if something unexpected occurs).

## 5. Executing Macros Manually in Security Desk (Operator Use)

In addition to automatic triggers, operators in **Security Desk** (the
monitoring client) can launch macros manually when needed. This is
useful for on-demand actions or workflows initiated by a user. To
execute macros manually, the operator must have the proper privilege and
know how to access the macro:

- **Privilege Required:** Only users with the **"Execute macros"**
 privilege are allowed to start or stop macros from Security
 Desk.
 Administrators can assign this privilege to specific roles or users.
 Typically, it's given to security operators or supervisors who might
 need to run custom actions. Without this privilege, the Macros
 section won't be accessible in Security Desk.

- **System Status Task:** To run a macro, the operator should open the
 **System Status** task in Security Desk. Within System Status, there
 is a drop-down called **Monitor**. The operator should select
 **Macros** from that
 list.
 This will display all macros in the system that the user has
 permission to see (e.g., macros in partitions the user has access
 to). Each macro's name will appear as an entry, and if a macro is
 currently running, its status will be indicated.

- **Starting a Macro:** In the System Status \> Macros view, the
 operator can start a macro in two
 ways:

- Select the desired macro from the list and click the **Start**
 button (play icon) on the
 toolbar.

- Or simply click the **Start** button first, which will prompt to
 choose a macro from a dropdown list, then confirm
 start.
 Once started, the macro's status will change (it may show as
 "Running" or similar). If the macro requires no user input (most do
 not, since any needed context should already be configured), it will
 begin executing immediately on the server.

- **Stopping a Macro:** If a macro is long-running or needs to be
 halted, an operator with rights can stop it. In the same view,
 select the running macro and click the **Stop** button (square
 icon).
 This sends a stop command to terminate the macro's execution. (Under
 the hood, this likely interrupts the macro thread on the server.)
 Not all macros need manual stopping - many macros are written to
 perform a task and then exit on their own. But for those designed to
 run continuously or wait for triggers, the stop function is
 important.

- **User Interface Feedback:** When a macro is started or stopped,
 Security Desk provides feedback. For instance, the list might show
 the macro's state (running/completed). Additionally, events are
 logged (as we'll discuss in the monitoring section) which can give
 the operator confirmation that a macro started or ended. If a macro
 finishes quickly, the operator might just see it flash in the list
 or see a "Macro completed" event in the event log.

- **Launching Macros via Maps:** Genetec Security Desk Maps offer
 another convenient way for operators to trigger macros. In **Map
 Designer** (Config Tool), an admin can place a **Macro widget** on a
 map - essentially an icon that represents a
 macro.
 The admin can even override the macro's context for that widget
 (e.g., tie it to a specific door or
 camera).
 When an operator is viewing the map in Security Desk, they can click
 that macro icon to execute the macro instantly. This is a "quick
 action" mechanism, ideal for scenarios like: on a map of a building,
 clicking a macro icon could execute an emergency procedure macro
 (locking all doors, for example). The use of maps and macro widgets
 makes it very intuitive for operators to run macros without needing
 to open the System Status task or navigate lists.

- **Hot Actions (Manual Event Triggers):** Another way operators can
 indirectly start macros is through **Manual trigger events**
 (sometimes called "hot actions"). For example, an operator could
 trigger a custom event via a button (like a panic event), and you
 might have an event-to-action that catches that event to run a
 macro. While not executing the macro directly, the operator's manual
 action (triggering an event) leads to the macro running. This
 approach is often used to give operators a simplified one-click
 button (which triggers a hidden event) that in turn kicks off a
 macro or automation sequence.

In summary, operators typically use the System Status \> Macros
interface for manual control of
macros.
Ensure all operators who need this ability are trained on where to find
the macros and have the **Execute macros** privilege
enabled.
Also, be mindful of permissions: if certain macros should only be run by
certain users, use Security Center's partitioning or security rules to
hide those macros from unauthorized users. Macros can be powerful, so
you generally want only trusted personnel executing them manually.

## 6. Monitoring and Debugging Macro Execution

Because macros are essentially programs running inside your Security
Center system, it's important to monitor their execution and know how to
troubleshoot them. Genetec provides several tools and logs for this
purpose:

**Real-time Monitoring (System Status and Events):**\
When a macro runs, Security Center generates system events that indicate
the macro's status. Specifically: - **Macro started** - logged when the
macro begins
execution. -
**Macro completed** - logged when the macro finishes successfully
(exits
normally). -
**Macro aborted** - logged if the macro's execution fails due to an
error or is manually
stopped.

These events can be viewed in any monitoring task or event report. For
example, in Security Desk's **Monitoring** task, if you have the event
filter set to include "Macro events," you will see a line whenever a
macro starts or ends, along with its name and a timestamp. This is
useful for verifying that an automatic trigger actually launched the
macro, or if a macro completed its run. If a macro aborted with an
error, the event provides a clue that something went wrong. Operators or
administrators can click on these events to see details (there may be an
error message or stack trace associated if it crashed).

The **System Status** task (Macros view) also shows currently running
macros. If a macro is stuck or running longer than expected, it will
remain listed as running in that view. This can alert administrators
that a macro might be hung or still busy. From System Status, you could
stop it if necessary.

**Macro Logs and Error Messages:**\
While running, macros can output messages or encounter errors: -
**Standard Output/Logging:** Since macros run on the server, they do not
have a user interface to display messages. However, you can use the
Security Center SDK's logging functions (for example, writing to the
Security Center Directory logs or audit logs) or even
`Console.WriteLine()` which may appear in the server's console if it's
running interactively. Genetec's documentation encourages using console
traces for diagnostics. By enabling the **Debug Console** on the server
(via Genetec Server Admin or using the Security Desk About \> Debug
console option), you can capture runtime messages and trace
logs.
In practice, a macro developer might include debug printouts during
development (e.g., "Reached checkpoint A" etc.) which can then be
observed in the console logs when the macro runs. - **Error Handling:**
If the macro code throws an exception (unhandled), Security Center will
likely log this as a macro aborted event and possibly include the
exception info in server logs. These would typically appear in the
**Directory** logs because macros execute in the context of the
Directory role. You can find these logs via the Genetec Server Logs
directory or using the **Server Admin \> Logs** interface. The **Working
with logs and traces**
guide
in Genetec documentation provides details on locating log files and
enabling trace levels. For deeper debugging, Genetec support might
request enabling certain trace flags or using tools like ProcDump if a
macro is causing a crash, but those are advanced troubleshooting steps.

**Debugging Tools:**\
Debugging a macro is more challenging than debugging a regular
application because it runs inside the Security Center environment. Here
are some tips: - Use plenty of **log/trace statements** in your code to
follow the macro's logic. For example, log each major decision or value
of variables. You can remove or disable verbose logging once the macro
is stable. - Test the macro logic in an isolated way if possible. If you
have the Security Center SDK and a development environment, you could
simulate parts of it outside the system (this requires coding against
the SDK, which is a complex topic, but for simple logic you might test
without actual SDK calls). - Leverage the **Security Desk Debug
Console** for client-side issues or **Server Admin console** for
server-side. Enabling the console (via About \> Debug Console \> Enable,
then relaunch) allows you to go to a URL like
`http://localhost:6020/console/` to see live logs for Security Desk or
`6021/console/` for Config
Tool.
However, for macros which run on the server, you'd use the Server
Admin's console logs or trace files. - **Activity Trails:** If your
macro makes changes to the system (like creates an entity, changes a
door state, etc.), those changes might be recorded in the Security
Center **Audit Trails**. For example, if a macro adds a cardholder or
triggers an alarm, you could run an audit report to see if those actions
took place, confirming the macro's effect. - **Macro Code Errors on
Save:** Note that when you save a macro in Config Tool, it immediately
compiles. Any syntax errors are shown in a pop-up with line
numbers.
This helps catch compile-time issues. But logic errors (runtime issues)
won't be apparent until you run it. So after writing a macro, it's
recommended to run it in a test environment or with safe conditions
first. If something goes wrong, check the Macro events and server logs
for exceptions.

**Stopping runaway macros:** If a macro goes into an infinite loop or
hangs, it will not automatically stop (unless you coded a timeout). The
"Macro aborted" event won't appear unless it truly crashes. In such
cases, using System Status to **Stop** the macro is the primary way to
end it. If even that fails (very rare, but if the thread is stuck), a
last resort might be restarting the Security Center Directory role or
server process - which is disruptive, so it underscores the importance
of testing macros carefully.

In summary, leverage Security Center's built-in logging (macro events,
audit trails) and the debug/trace tools for monitoring macro execution.
By carefully instrumenting your macro and using these tools, you can
trace its behavior and diagnose issues. Always review the **Macro
started/completed/aborted**
events
after a macro runs - they are the quickest indicator of success or
failure. If a macro aborted, retrieve the error info from logs or the
event details to debug the root cause.

## 7. Use Cases for Macros (When to Use Them)

Macros are a powerful feature, and there are many scenarios where they
provide significant benefits. Here are some common use cases and
examples of how macros can be leveraged:

- **System Automation & Orchestration:** Macros can automate routine
 system tasks. For example, a macro could run every night to check
 all cameras and automatically reboot those that are offline, or
 generate a custom report and email it to administrators (beyond what
 the built-in automated reports allow). You could also automate
 maintenance tasks like purging old logs or toggling a setting on a
 schedule.

- **Custom Event Handling Logic:** Often, sites have unique
 requirements that go beyond simple event-to-action. A macro can
 implement complex logic: e.g., "If door A is forced open *and*
 camera B is offline *and* it's after hours, then trigger alarm X and
 send an email to the supervisor." While some of this can be done
 with multiple event-to-actions and triggers, a macro can combine
 multiple conditions and state checks in one coherent script. It can
 subscribe to live events (using the SDK's event listener) and apply
 logic that Security Center doesn't natively support with
 configuration alone.

- **Integration with External Systems:** Need to integrate Security
 Center with a third-party system quickly? Macros can be used for
 lightweight integrations. For instance, when a certain Security
 Center event occurs, a macro could make an HTTP API call to an
 external system (assuming network access and .NET libraries
 available) to notify it, or read from an external database and then
 perform actions in Security Center. Conversely, an external trigger
 could be fed into Security Center by a macro (for example, a macro
 might periodically poll a web service for alerts and then create a
 Custom Event in Security Center if something is found). This is
 somewhat limited by the fact that macros run within the Security
 Center server context and you don't want them to be too
 resource-intensive or waiting too long on external responses, but
 it's possible for moderate tasks.

- **Enhancing Operator Workflows:** Macros can streamline what would
 otherwise be multi-step procedures for operators. For example, an
 operator responding to an incident might normally have to unlock a
 door, turn on an intercom, move a PTZ camera, and start a recording
 - four separate actions. A macro can bundle those into one script
 and one click. The operator clicks "Run IncidentMacro" and the macro
 does all steps in sequence: unlock door, activate intercom, move
 camera, start recording, maybe even log an entry in a report. This
 not only saves time but ensures consistency (less room for operator
 error under stress). **Genetec ClearID integration example:**
 Genetec's ClearID (visitor management) documentation provides a
 macro that automatically checks in a visitor and grants access when
 their QR code is scanned at a
 gate.
 This macro ties together the access control and visitor management
 workflow seamlessly - something that would be hard to do without
 custom code.

- **Conditional Alarm Management:** You can use macros to implement
 advanced alarm logic. For instance, if multiple sensors trigger in a
 short time span, the macro could suppress individual alarms and
 raise a higher-level alarm. Or a macro could auto-acknowledge
 certain benign alarms after verifying conditions (freeing operators
 from doing it), or escalate alarms if an operator doesn't respond
 within a time frame (by, say, triggering a second alarm or
 notification).

- **Data Gathering and Reports:** While Security Center has reporting
 tools, a macro can gather system information in custom ways. A macro
 could iterate through all doors and compile a list of those
 unsecured, then present it or log it. Or collect counts of certain
 event occurrences over the last hour and output a summary. If you
 have the SDK knowledge, the macro can even create a file (e.g., CSV)
 with data and drop it to disk or email it. These kinds of on-demand
 or scheduled data gathering tasks are well-suited to macros.

- **Prototyping New Features:** If you need a functionality that isn't
 in the product, a macro can sometimes be a quick way to prototype it
 or implement it on a small scale. For example, before Genetec
 introduced an official feature, some customers used macros to
 implement custom anti-passback rules or multi-swipe behaviors by
 reacting to card reads in code. (Genetec now has built-in features
 for many of these, but a macro provided a stop-gap solution.)

In essence, macros shine in scenarios that require **custom logic,
cross-system coordination, or multi-step actions** that would otherwise
require manual intervention. They are ideal for **site-specific
customizations** - automating exactly what you need in your
environment. However, one should evaluate the complexity: if a required
automation can be done with built-in event-to-actions or the newer
Automation workflows, those might be simpler to maintain. Use a macro
when the built-in tools are insufficient for the task's logic
complexity.

## 8. Limitations and Special Considerations when Using Macros

While macros are extremely useful, it's important to be aware of their
limitations and to use them carefully:

- **Security & Permissions:** Because macros run code on the Security
 Center server, they can potentially do anything the Security Center
 SDK allows - including creating users, altering configurations,
 etc. In older versions, macros ran with full administrative
 privileges by default, which posed a security risk (a malicious
 macro could elevate privileges or damage the system). **Starting in
 Security Center 5.8, Genetec introduced an option to run macros with
 limited access
 rights**.
 On new installations, this is enabled by default (meaning macros run
 in a restricted context, preventing certain high-risk
 operations).
 If you upgraded from a pre-5.8 system, ensure this setting is turned
 on to avoid macros running with excessive
 rights.
 The setting is found in Genetec Server Admin under the Directory
 settings ("Run macros with limited access
 rights").
 With this enabled, macros will not be allowed to perform some
 critical changes (for example, they shouldn't be able to create an
 Admin user account unless explicitly allowed). Always restrict who
 can create and execute macros (via privileges and partitioning), to
 prevent abuse.

- **Stability and Performance:** A macro is essentially code running
 inside your mission-critical security system. Poorly written macros
 can consume high CPU or memory, or even cause the Directory service
 to become unresponsive. For example, an infinite loop or a loop that
 queries the database intensively could degrade performance. Thus,
 macros should be written efficiently: avoid tight loops without
 delays, avoid excessive logging in production, and release resources
 properly. Test the macro under load if possible. Also note that
 macros run on the server's CPU - if you trigger many macros at
 once, they will all compete for resources. There's no hardcoded
 limit to the number of macros that can run concurrently, so design
 your event-to-action rules carefully to avoid flooding the server
 with too many macro instances.

- **No User Interface (UI):** Macros do not have a graphical
 interface. They run in the background. The only way to interact
 (aside from providing parameters before launch) is via Security Desk
 controls (start/stop) or by the macro sending messages/events. If
 you need user interaction (e.g., prompt the user for input, or show
 a decision dialog), a macro alone can't do that directly. (You could
 have a macro send a message to Security
 Desk
 or trigger an alarm that an operator responds to, but it's
 indirect.) For more interactive functionality, a **Plugin** or
 **Custom UI** would be needed. So macros are best for
 behind-the-scenes logic, not interactive workflows requiring user
 input after launch.

- **Maintenance and Debugging:** Macros are essentially custom code --
 which means whenever you upgrade Security Center, you should verify
 that your macros still work. Genetec's SDK can change between
 versions (though minor updates are usually backward compatible).
 Always review the **Security Center Release Notes/SDK
 documentation** for any changes that might affect your macro (for
 example, if certain API calls are deprecated). Additionally,
 maintain the source code externally (don't rely on retrieving it
 from the system later) and document what each macro does. This helps
 if the original author is not available or if an issue arises later.
 Debugging macros can be difficult once they're deployed (as
 discussed, you rely on logs), so thorough testing in a staging
 environment is recommended.

- **Draft vs. Active Macros:** Remember that if a macro is left in
 **Draft** state, it will not
 run.
 This might sound obvious, but it's easy to forget to toggle off the
 draft mode after finishing development. Always double-check the
 macro's status if it's not executing when triggered. On the flip
 side, draft mode is helpful to prevent accidental execution of a
 macro that's not ready or fully tested.

- **Concurrency and Reentrancy:** If the same macro can be triggered
 by multiple events, it's possible multiple instances run at the same
 time (each in its own thread). There is no built-in mutex to
 serialize macro execution. If your macro accesses shared resources
 (files, external systems, or even the same Security Center
 entities), consider adding logic to prevent collisions (e.g.,
 ignoring reentrant triggers or using locks on critical sections).
 For example, if a macro is scheduled to run every minute but
 sometimes takes 2 minutes to complete, you could end up with
 overlapping runs. Design accordingly (perhaps the macro sets a flag
 when it starts and refuses to run if the flag is still set from a
 prior invocation, etc.).

- **Limitations on Supported Operations:** While macros can do a lot,
 not every action might be exposed via the SDK or allowed by the
 macro's limited rights. For instance, manipulating certain
 configuration aspects might only be available via configuration
 files or not at all. Always check the SDK documentation to see if
 what you want to do in a macro is supported. If you find yourself
 needing something very low-level or unsupported, that might be a
 sign that a different approach is needed (or engaging Genetec
 Professional Services for a more supported solution).

- **Error Handling and Fail-safe:** It's good practice to handle
 exceptions within your macro code. For example, wrap network calls
 or database calls in try-catch, so that a handled error doesn't
 crash the macro thread unexpectedly. Also consider fail-safes: if
 the macro is doing something critical (like unlocking doors in an
 emergency), ensure there's logic to handle edge cases (what if the
 door entities aren't found? what if the command fails? maybe log it
 or retry). Since macros can impact security operations, they should
 degrade gracefully (at minimum log and abort) rather than hanging.

- **Alternatives - Automation Workflows:** Genetec 5.13 introduced an
 **Automation** engine that can do more complex event handling with a
 visual interface (sometimes referred to as *"If-This-Then-That"*
 style configurations, or combining multiple conditions/actions).
 Before writing a macro, consider if the built-in automation feature
 can achieve the goal, as it might be easier for others to maintain
 later. Macros are still perfectly valid for highly custom needs or
 when you need to write code, but not every automation requires a
 macro anymore.

In conclusion, macros in Security Center 5.13 are a powerful extension
mechanism that, when used wisely, can greatly enhance your system's
capabilities.
Just remember to implement them with careful attention to security,
stability, and maintainability. Keep the limitations in mind, test
thoroughly, and document their behavior. With that, macros can be an
invaluable tool for customizing Genetec Security Center to fit your
unique security workflows.
