# Macro SDK Overview

This guide explains how macros work in Genetec Security Center, how to create and configure them, and how to monitor their execution. For developing custom macro code, see the [Macro SDK Developer Guide](macro-sdk-developer-guide).

## About macros

A macro in Genetec Security Center is a custom C# script that extends the system's functionality. Macros are entities stored in the Directory that encapsulate C# programs, allowing you to implement custom logic or automation not available through standard configuration.

Macros can execute manually (on-demand by an operator) or automatically when certain conditions or events occur. In automatic mode, the macro runs as a background process waiting for its trigger conditions to be met.

**Purpose:** Macros add custom functionalities to Security Center beyond built-in features. They can automate repetitive tasks, enforce custom business rules, integrate with external systems via SDK calls or API requests, or react to complex event conditions. Macros empower administrators to tailor the system's behavior through scripting, providing flexibility for site-specific workflows and automation.

## Creating macros

Macros can be created in two ways:

- **Config Tool**: Manually create and configure macro entities through the graphical interface
- **Platform SDK**: Programmatically create macros using the `Engine.CreateEntity()` API

For details on programmatic macro creation, see [Creating macros with the Platform SDK](macro-sdk-developer-guide#creating-macros-with-the-platform-sdk) in the developer guide.

### Creating macros in Config Tool

To create a macro in Config Tool:

1. In Config Tool, open the **System** task and select **Macros**.
2. Click **Add Macro** (+) and enter a name for the macro.
3. In the **Properties** tab, provide the C# code:
   - Click **Import from file** to load a `.cs` source file
   - Or type/paste code directly in the text editor
4. Optionally, click **Check syntax** to validate the code for compilation errors.
5. To save incomplete code, enable **Draft** mode before saving.
6. Click **Apply** to save the macro.

Once saved (and not in draft), the macro is compiled and stored in the Directory. It becomes available as a system entity that can be executed.

> [!NOTE]
> Only users with administrative privileges can create, modify, or delete macros in Config Tool.

### Scripting environment

Macros are written in C# and run on the Security Center .NET SDK runtime. C# is the only supported scripting language. You can develop code in any C# editor or IDE (such as Visual Studio), then import it into Config Tool. The built-in editor is convenient for minor edits but lacks advanced features like IntelliSense.

Macro code runs within the Security Center server context, providing access to the Security Center SDK namespaces for interacting with entities like cameras, doors, and alarms. External .NET libraries are not typically referenced unless they are part of the .NET base class library or the Security Center SDK.

### Macro scope

Macros are system-wide (global) entities. Once created, a macro is stored in the Directory and can be accessed or executed from any Security Desk client with appropriate permissions. Macros run on the server (Directory role) by default, meaning they have access to the entire system's data.

You can control scope via partitions and permissions. Place a macro in a specific partition so only users with access to that partition can see or execute it, effectively making it local to certain departments or sites.

### Versioning

Aside from Draft mode, macros do not have built-in version history or rollback. Maintain source code in an external version control system (such as Git) outside of Security Center. Keep backups of previous code, as overwriting a macro's code and saving it loses the previous version unless saved separately.

## Macro execution contexts

Macros can accept input parameters, allowing the same script to be reused with different contexts or values. Parameters are defined as public properties in the C# code and must be one of these types:

- `System.Boolean`
- `System.String`
- `System.Int32`
- `System.Guid`
- `System.DateTime`
- `System.Double`

For each public property of these types, Security Center exposes a parameter in the macro's execution context.

### Default execution context

The **Default execution context** tab in Config Tool shows all input parameters your macro defines. Configure default values for each parameter here. This default context is used when the macro runs without explicitly specifying a context, such as when started manually from the Config Tool toolbar or System task.

### Overriding context at runtime

When triggering a macro via event-to-action or scheduled tasks, you can provide a custom context. In the event-to-action or scheduled task configuration, specify **Context** or **Override context** to enter values for the macro's parameters.

If a macro is placed on a map, you can override its context for that map object so the macro runs with predefined parameters when clicked.

**Example:** A macro that unlocks doors in a given area might define a `public Guid AreaId` parameter. Set `AreaId` to "Building A" in the default context, but override it to "Building B" or "Building C" on different maps or triggers. The macro uses whichever `AreaId` is passed to unlock doors in that area.

> [!IMPORTANT]
> If no context is provided at runtime, the default context values are used. Ensure default values are set to something safe. Initialize public properties with default values in code or check for null to avoid runtime errors.

For detailed information on defining parameters in code, see [Defining macro parameters](macro-sdk-developer-guide#defining-macro-parameters) in the developer guide.

## Automating macros

Macros integrate with Security Center's event-driven automation, allowing them to launch automatically in response to system events or on schedules.

### Event-to-action

In Config Tool, under **System > Actions** (or the **Automation** task in 5.13), create an event-to-action rule linking an event (trigger) to an action. Select **Run a macro** as the action type.

When configuring an event-to-action:
1. Select the **When** event (such as "Door forced open")
2. Set the **Action** to "Run a macro"
3. Choose which macro to run
4. Configure context parameters if needed

Once set up, whenever the specified event occurs, Security Center automatically starts the chosen macro.

**Example:** Configure "When 'Zone motion detected' occurs on Zone 1, Then Run macro 'ActivateCameraPreset'" to launch a macro that moves a PTZ camera to a preset whenever motion is detected.

### Custom events

Macros can raise custom events in the system using the SDK. Configure an event-to-action for that custom event to trigger other actions. When setting up an event-to-action for a custom event, filter by a text string that must be included in the macro's code that triggers the event.

The macro acts as an advanced sensor, and the event-to-action system reacts to events the macro triggers.

### Scheduled tasks

In Config Tool under **Automation** or **System > Scheduled Tasks**, create a scheduled task to run a macro at a specific date/time or on a recurring schedule (daily, weekly, etc.).

Configure the schedule and select the action "Run a macro," specifying which macro and any context override needed. The macro executes automatically according to that schedule without manual intervention.

### Persistent macros

For macros designed to run continuously (such as background watchers monitoring conditions), start them once via a scheduled task or manually and let them run. Within the macro code, subscribe to SDK events or poll conditions in a loop.

> [!WARNING]
> A continuously running macro consumes server resources. Ensure it's efficient and uses sleep/delays if polling.

## Executing macros manually

Operators in Security Desk can launch macros manually for on-demand actions or workflows.

### Required privilege

Only users with the **Execute macros** privilege can start or stop macros from Security Desk. Assign this privilege to specific roles or users who need to run custom actions. Without this privilege, the Macros section is not accessible in Security Desk.

### Starting macros

To run a macro:
1. Open the **System Status** task in Security Desk
2. In the **Monitor** dropdown, select **Macros**
3. Start a macro by either:
   - Selecting the macro from the list and clicking **Start** (play icon)
   - Clicking **Start**, then choosing a macro from the dropdown

Once started, the macro's status changes to "Running." If the macro requires no user input, it begins executing immediately on the server.

### Stopping macros

To halt a long-running macro, select the running macro and click **Stop** (square icon). This sends a stop command to terminate the macro's execution on the server.

### Launching macros via maps

In Map Designer (Config Tool), place a **Macro widget** on a map - an icon representing a macro. Override the macro's context for that widget (such as tying it to a specific door or camera).

When operators view the map in Security Desk, they click the macro icon to execute the macro instantly. This provides a quick action mechanism ideal for emergency procedures or location-specific workflows.

### Manual event triggers

Operators can indirectly start macros through manual trigger events (hot actions). An operator triggers a custom event via a button, and an event-to-action catches that event to run a macro. This gives operators a simplified one-click button that kicks off a macro or automation sequence.

> [!TIP]
> Use Security Center's partitioning or security rules to hide certain macros from unauthorized users. Macros can be powerful, so generally only trusted personnel should execute them manually.

## Monitoring macros

Security Center generates system events indicating macro status:

- **Macro started**: Logged when the macro begins execution
- **Macro completed**: Logged when the macro finishes successfully
- **Macro aborted**: Logged if the macro's execution fails or is manually stopped

View these events in the Security Desk **Monitoring** task with the event filter set to include "Macro events." Events show the macro name and timestamp, useful for verifying that an automatic trigger launched the macro or if a macro completed its run.

The **System Status** task (Macros view) shows currently running macros. If a macro is stuck or running longer than expected, it remains listed as running. From System Status, you can stop it if necessary.

### Stopping runaway macros

If a macro goes into an infinite loop or hangs, use System Status to **Stop** the macro. If that fails (rare), restart the Security Center Directory role or server process as a last resort, though this is disruptive.

> [!IMPORTANT]
> Always test macros carefully before deploying them in production to avoid runaway processes.

For detailed debugging techniques and logging strategies, see [Debugging macros](macro-sdk-developer-guide#debugging-macros) in the developer guide.

## Use cases

Macros provide significant benefits in many scenarios:

### System automation and orchestration

Automate routine system tasks. A macro could run nightly to check all cameras and automatically reboot offline ones, or generate a custom report and email it to administrators beyond what built-in automated reports allow.

### Custom event handling logic

Implement complex logic beyond simple event-to-action: "If door A is forced open AND camera B is offline AND it's after hours, then trigger alarm X and send an email to the supervisor." A macro combines multiple conditions and state checks in one coherent script, subscribing to live events and applying logic Security Center doesn't natively support with configuration alone.

### Integration with external systems

Use macros for lightweight integrations. When a Security Center event occurs, a macro can make an HTTP API call to an external system, or read from an external database and perform actions in Security Center. A macro might periodically poll a web service for alerts and create a Custom Event in Security Center if something is found.

### Enhancing operator workflows

Streamline multi-step procedures. Instead of an operator unlocking a door, turning on an intercom, moving a PTZ camera, and starting a recording separately, a macro bundles those into one script. The operator clicks "Run IncidentMacro" and the macro performs all steps in sequence, ensuring consistency and reducing operator error under stress.

### Conditional alarm management

Implement advanced alarm logic. If multiple sensors trigger in a short timespan, the macro could suppress individual alarms and raise a higher-level alarm. A macro could auto-acknowledge certain benign alarms after verifying conditions, or escalate alarms if an operator doesn't respond within a time frame.

### Data gathering and reports

Gather system information in custom ways. A macro could iterate through all doors and compile a list of unsecured ones, or collect counts of certain event occurrences over the last hour and output a summary. The macro can create a file (such as CSV) with data and save it to disk or email it.

### Prototyping new features

Use macros to prototype functionality not yet in the product or implement it on a small scale. Before Genetec introduced official features, some customers used macros to implement custom anti-passback rules or multi-swipe behaviors by reacting to card reads in code.

> [!TIP]
> Macros shine in scenarios requiring custom logic, cross-system coordination, or multi-step actions that would otherwise require manual intervention. Evaluate whether built-in event-to-actions or the newer Automation workflows can achieve the goal before writing a macro, as those might be simpler to maintain.

## Limitations and considerations

### Security and permissions

Macros run code on the Security Center server and can potentially do anything the Security Center SDK allows, including creating users and altering configurations. In older versions, macros ran with full administrative privileges by default, posing a security risk.

Starting in Security Center 5.8, Genetec introduced an option to run macros with limited access rights. On new installations, this is enabled by default (macros run in a restricted context, preventing certain high-risk operations). If you upgraded from a pre-5.8 system, ensure this setting is turned on to avoid macros running with excessive rights.

The setting is in Genetec Server Admin under Directory settings ("Run macros with limited access rights"). With this enabled, macros cannot perform some critical changes (such as creating Admin user accounts unless explicitly allowed).

Always restrict who can create and execute macros via privileges and partitioning to prevent abuse.

### Stability and performance

Poorly written macros can consume high CPU or memory or cause the Directory service to become unresponsive. An infinite loop or a loop that queries the database intensively could degrade performance. Write macros efficiently: avoid tight loops without delays, avoid excessive logging in production, and release resources properly.

Macros run on the server's CPU. If you trigger many macros at once, they all compete for resources. There is no hardcoded limit to the number of macros that can run concurrently, so design your event-to-action rules carefully to avoid flooding the server with too many macro instances.

### No user interface

Macros do not have a graphical interface. They run in the background. The only way to interact is via Security Desk controls (start/stop) or by the macro sending messages/events. If you need user interaction (such as prompting the user for input or showing a decision dialog), a macro alone cannot do that directly. For interactive functionality, a Plugin or Custom UI would be needed.

### Maintenance and upgrades

Whenever you upgrade Security Center, verify that your macros still work. Genetec's SDK can change between versions, though minor updates are usually backward compatible. Always review the Security Center Release Notes and SDK documentation for changes that might affect your macro (such as deprecated API calls).

Maintain source code externally and document what each macro does. This helps if the original author is not available or if an issue arises later. Debugging macros can be difficult once deployed, so thorough testing in a staging environment is recommended.

### Draft vs active macros

If a macro is left in Draft state, it will not run. This might sound obvious, but it's easy to forget to toggle off draft mode after finishing development. Always double-check the macro's status if it's not executing when triggered.

Draft mode is helpful to prevent accidental execution of a macro that's not ready or fully tested.

### Concurrency and reentrancy

If the same macro can be triggered by multiple events, multiple instances may run at the same time (each in its own thread). There is no built-in mutex to serialize macro execution. If your macro accesses shared resources (files, external systems, or the same Security Center entities), consider adding logic to prevent collisions.

For example, if a macro is scheduled to run every minute but sometimes takes 2 minutes to complete, you could end up with overlapping runs. Design accordingly (the macro could set a flag when it starts and refuse to run if the flag is still set from a prior invocation).

### Limitations on supported operations

Not every action might be exposed via the SDK or allowed by the macro's limited rights. Manipulating certain configuration aspects might only be available via configuration files or not at all. Always check the SDK documentation to see if what you want to do in a macro is supported.

### Error handling and fail-safes

Handle exceptions within your macro code. Wrap network calls or database calls in try-catch so a handled error doesn't crash the macro thread unexpectedly. Consider fail-safes: if the macro does something critical (like unlocking doors in an emergency), ensure there's logic to handle edge cases (what if the door entities aren't found? what if the command fails?). Macros should degrade gracefully (at minimum log and abort) rather than hanging.

### Alternatives

Genetec 5.13 introduced an Automation engine that can do complex event handling with a visual interface (If-This-Then-That style configurations, combining multiple conditions/actions). Before writing a macro, consider if the built-in automation feature can achieve the goal, as it might be easier for others to maintain later. Macros remain valid for highly custom needs or when you need to write code, but not every automation requires a macro.

## Next steps

To learn how to develop macro code, see the [Macro SDK Developer Guide](macro-sdk-developer-guide).
