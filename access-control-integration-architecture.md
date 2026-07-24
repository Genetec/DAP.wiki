# Access control integration architecture

Security Center supports different access control integration models. The correct model depends on which system owns the access control decision, which system owns the access control data, and where the physical hardware connects.

This page explains the two main architectures developers confuse most often:

- A Synergis RIO integration, where third-party hardware connects to a Synergis appliance and Synergis Softwire makes the access control decision.
- An external physical access control system plugin integration, where Security Center connects to another access control system that keeps its own server, database, controllers, and decision logic.

This page is not a product comparison. It is an architecture reference for developers who need to identify the correct integration model before writing code.

## Integration models

Use the decision owner as the first architectural boundary. If Synergis makes the access control decision, the integration belongs in the Synergis hardware path. If another access control system makes the decision, the integration is a bridge to that system.

| Model | Use this model when | Access decision owner | Security Center role | External system role |
| --- | --- | --- | --- | --- |
| Synergis RIO integration | You manufacture or control access control hardware that must behave like native Synergis-connected hardware | Synergis Softwire | Configures the access control model, evaluates access rules, monitors events, and sends commands | Reports hardware events and executes commands |
| External PACS plugin integration | You integrate an existing physical access control system (PACS) that already has its own server, database, controllers, and logic | External PACS | Mirrors entities, monitors events, and routes operator commands | Owns the access control model, makes decisions, and controls hardware |
| Platform SDK or Web SDK application | You need to automate, synchronize, report, or operate Security Center entities | Security Center or external system, depending on the entities involved | Exposes Security Center entities, reports, events, and commands through APIs | Supplies or consumes data through the application |

The Platform SDK and Web SDK are not hardware protocols. They let applications work with Security Center. They do not make unsupported controllers, readers, inputs, or outputs native Synergis hardware.

## Synergis RIO integration architecture

RIO is a hardware-level integration for third-party access control panels or interface modules. The third-party device communicates with a Synergis appliance over HTTPS. The appliance runs Synergis Softwire, which owns the access control logic.

```mermaid
flowchart LR
    subgraph SC[Security Center]
        CT[Config Tool]
        SD[Security Desk]
        DIR[Directory]
        AM[Access Manager]
    end

    subgraph SY[Synergis appliance]
        CL[Synergis Cloud Link or Synergis appliance]
        SW[Synergis Softwire]
        RIO[RIO channel and bus]
    end

    subgraph HW[Third-party hardware]
        PANEL[Panel or interface module]
        READER[Readers]
        INPUTS[Door contacts, REX, and inputs]
        OUTPUTS[Locks, relays, and outputs]
    end

    CT <--> DIR
    SD <--> DIR
    DIR <--> AM
    AM <--> CL
    CL <--> SW
    SW <--> RIO
    RIO <-- HTTPS --> PANEL
    PANEL <--> READER
    PANEL <--> INPUTS
    PANEL <--> OUTPUTS
```

In this architecture, the third-party hardware is not an independent access control system. It is an interface into Synergis. The hardware reports what happens at the edge, such as credential reads, PIN entries, input state changes, and online or offline state. Softwire evaluates access rules, schedules, antipassback, interlocks, first-person-in behavior, and other Synergis access control logic. Softwire then sends commands to the hardware, such as activating an output or providing reader feedback.

RIO does not require a separate middleware server. The hardware talks directly to the Synergis appliance through the RIO API.

## RIO runtime behavior

A typical RIO event path looks like this:

```mermaid
sequenceDiagram
    participant Reader
    participant Panel as Third-party panel
    participant RIO as RIO API
    participant Softwire as Synergis Softwire
    participant SC as Security Center

    Reader->>Panel: Credential presented
    Panel->>RIO: Report card swipe or PIN entry
    RIO->>Softwire: Forward access request
    Softwire->>Softwire: Evaluate access rules and door state
    Softwire->>RIO: Send output and reader feedback command
    RIO->>Panel: Return command through polling
    Panel->>Reader: Display feedback
    Panel->>Panel: Unlock or keep locked
    Softwire->>SC: Publish access event
```

The important architectural point is that the decision happens in Softwire. The panel does not decide whether the cardholder has access, except for supported offline behavior when the integration implements it and the system is configured for it.

## External PACS plugin integration architecture

An external PACS plugin integration connects Security Center to another complete access control system.

The external PACS keeps its own access control server, database, controllers, readers, inputs, outputs, and decision logic. The Security Center plugin role synchronizes or maps data from that system, receives events, and routes commands back to that system.

```mermaid
flowchart LR
    subgraph SC[Security Center]
        CT[Config Tool]
        SD[Security Desk]
        DIR[Directory]
        PLUGIN[Plugin role]
        PDB[Plugin database or mapping store]
        CLIENT[Optional client extensions]
    end

    subgraph IL[Integration layer]
        PROXY[Proxy service]
        API[Vendor API or SDK adapter]
    end

    subgraph PACS[External PACS]
        SERVER[PACS server]
        DB[PACS database]
        CTRL[Controllers]
        READER[Readers]
        IO[Inputs and outputs]
        LOCKS[Locks and door hardware]
    end

    CT <--> DIR
    SD <--> DIR
    CLIENT <--> CT
    CLIENT <--> SD
    DIR <--> PLUGIN
    PLUGIN <--> PDB
    PLUGIN <--> PROXY
    PROXY <--> API
    API <--> SERVER
    SERVER <--> DB
    SERVER <--> CTRL
    CTRL <--> READER
    CTRL <--> IO
    CTRL <--> LOCKS
```

The plugin role is not a replacement for Access Manager or Softwire. It does not turn external controllers into Synergis controllers. It gives Security Center a server-side integration point that can synchronize entities, display status, raise events, answer reports, and route operator commands according to what the external PACS API supports.

The plugin copies the entities that operators need to monitor: cardholders and their pictures, credentials, doors, readers, units, inputs, outputs, and areas, based on what the external PACS API provides.

The plugin creates Security Center entities. Operators monitor an imported door the same way they monitor any other door, and they find imported cardholders, credentials, and areas in the same tasks, maps, and reports as the rest of the system. The difference is ownership: the plugin role owns these entities, not an Access Manager role. Security Center has no connection to the physical hardware; the external PACS controls the hardware. The state of a door, reader, unit, input, or output reflects what the external PACS last reported. When an operator sends a command to one of these entities, Security Center passes the command to the external PACS, and the external PACS operates the hardware.

The plugin does not copy access rules or schedules. The external PACS decides who can go through which door, so the access rules and schedules stay in the external PACS. Each access event already identifies the cardholder and the door, and that is enough to monitor activity and run reports.

Many PACS integrations use a proxy service. A proxy can isolate vendor SDK dependencies, run near the external PACS server, handle COM or bitness constraints, normalize vendor APIs, and keep the Security Center plugin role independent from vendor-specific runtime requirements.

## Plugin runtime behavior

External PACS events originate outside Security Center. The plugin receives those events and represents them in Security Center.

```mermaid
sequenceDiagram
    participant Panel as External controller
    participant PACS as External PACS server
    participant Proxy as Proxy service
    participant Plugin as Security Center plugin role
    participant SC as Security Center
    participant SD as Security Desk

    Panel->>PACS: Access event
    PACS->>Proxy: Event notification or poll response
    Proxy->>Plugin: Normalized event
    Plugin->>SC: Raise or map event
    SC->>SD: Display event and associated context
```

The external PACS continues to generate events while the plugin is disconnected. The plugin role can restart, the proxy service can restart, the network path can fail, or the external PACS server can go offline. The integration must define how it recovers the events generated during the disconnection.

A recoverable event path has three parts:

- The plugin persists a recovery marker for the last processed event, such as an event sequence number or timestamp assigned by the external PACS.
- After a reconnection, the plugin queries the external PACS for the events generated after the marker, stores them with their original timestamps so reports stay complete, and then resumes the live feed.
- The plugin deduplicates recovered events against events already received, because a push channel can redeliver events during a reconnection.

Recovered events represent past activity. Store them for reports and history, and reserve live event monitoring for current activity.

Event recovery depends on the external PACS API. If the API cannot return events for a past time range or replay missed notifications, events generated during a disconnection are lost. Confirm this capability during API evaluation, before implementation.

Commands follow the opposite path. Security Center does not directly energize the lock. Security Center asks the plugin to perform an operation, and the plugin asks the external PACS to perform the operation.

```mermaid
sequenceDiagram
    participant SD as Security Desk
    participant SC as Security Center
    participant Plugin as Security Center plugin role
    participant Proxy as Proxy service
    participant PACS as External PACS server
    participant Panel as External controller

    SD->>SC: Operator command
    SC->>Plugin: Plugin request or action
    Plugin->>Proxy: Vendor-neutral command
    Proxy->>PACS: Vendor API call
    PACS->>Panel: Controller command
    Panel->>PACS: Command result
    PACS->>Proxy: Result or event
    Proxy->>Plugin: Normalized result
    Plugin->>SC: Update status or raise event
```

The command set depends on the external PACS API and the plugin implementation. Unlock, lock, lockdown, reset, and group commands are not guaranteed by the Plugin SDK. The plugin must explicitly map each operation to a supported external PACS operation.

## SDK responsibilities

Each SDK or protocol has a specific role. Choosing a more advanced SDK does not change the architecture if the decision owner stays the same.

| Capability | Platform SDK or Web SDK | Plugin SDK | Workspace SDK | RIO |
| --- | --- | --- | --- | --- |
| Create or update Security Center cardholders and credentials | Supported | Supported through the plugin `Engine` | Not applicable | Not applicable |
| Monitor Security Center events | Supported | Supported | Supported for client UI extensions | Not applicable |
| Build a server-side role hosted by Security Center | Not supported | Supported | Not supported | Not applicable |
| Add custom Security Desk or Config Tool UI | Not supported | Server side only | Supported | Not applicable |
| Connect third-party hardware to Synergis Softwire | Not supported | Not supported by itself | Not supported | Supported |
| Make Synergis the access decision owner for third-party hardware | Not supported | Not supported by itself | Not supported | Supported |
| Mirror an external PACS into Security Center | Limited application pattern | Supported architecture | Optional UI layer | Not the intended model |

The Plugin SDK builds on the Platform SDK. A plugin receives an authenticated `Engine` and can use Platform SDK APIs from inside a Security Center role. This does not make the Platform SDK a hardware protocol.

## Common misconceptions

The same questions appear repeatedly in access control integration requests. Resolve these questions before you choose an SDK or start implementation.

| Question or assumption | Correct interpretation |
| --- | --- |
| "Can we replace RIO with the Platform SDK?" | No. The Platform SDK works with Security Center entities and operations. RIO is the hardware protocol that lets third-party panels communicate with a Synergis appliance. |
| "We have readers that use OSDP or Wiegand. Is that a Security Center SDK integration?" | Not by itself. OSDP and Wiegand describe reader-to-controller wiring. If the reader connects to a supported Synergis hardware path, Synergis owns the access decision. |
| "We want Security Center to be the command center, but our PACS makes all decisions." | That is an external PACS plugin architecture. Security Center can monitor, synchronize, and send supported commands, but the external PACS remains the decision owner. |
| "Do we need Synergis Cloud Link?" | For RIO and native Synergis hardware integrations, the Synergis appliance is the integration point. For a pure external PACS plugin bridge, the external PACS remains the hardware integration point. |
| "Can a plugin expose every controller, reader, input, and output from another PACS?" | Only if the external PACS API exposes that data and the plugin models it. Mirrored objects are not the same as native Synergis hardware. |
| "Can Security Center lock, unlock, lockdown, or reset external PACS doors?" | Only for commands that the external PACS API supports and that the plugin implements. Security Center routes the command to the external PACS. |
| "Can Security Center show video for external access events?" | Yes, if the plugin maps events to Security Center context that operators and reports can use. Playback behavior depends on timestamps, entity mapping, and the UI or report workflow. |
| "Which system owns cardholder and credential data?" | Choose one system of record. Synchronization direction is an architecture decision, not an SDK detail. Avoid bidirectional writes unless you have conflict rules. |
| "Is a widget or context menu mandatory?" | No. Client UI extensions are optional. They help operators run commands or view status, but they do not define the integration architecture. |
| "Can RIO integrate an entire PACS server?" | No. RIO integrates hardware into Synergis. It is not intended to mirror another complete access control system. |

## Requirements to define before implementation

Before you request SDK access or start coding, write down the integration boundaries. The answers determine whether you need RIO, a plugin, a Platform SDK or Web SDK application, or a combination.

- Which system makes the access decision
- Which system owns cardholders and credentials
- Which system owns doors, elevators, areas, schedules, and access rules
- Which physical device connects to the reader, lock, REX, and door contact
- Which events must appear in Security Center
- Which commands operators must run from Security Center
- Whether commands target Synergis hardware or an external PACS API
- Whether controller, reader, input, and output status must appear in Security Center
- Whether the integration needs custom Config Tool or Security Desk UI
- Whether the external system provides an API, SDK, event stream, or database contract

If the request cannot answer these questions, the request is not ready for SDK selection.

## Architecture examples

These examples show how to classify common requests.

| Request | Recommended architecture | Reason |
| --- | --- | --- |
| "We manufacture an access control interface panel and want it to work with Synergis." | RIO | The panel must behave as Synergis-connected hardware, and Softwire must make access decisions. |
| "We have an existing PACS deployment and want Security Center operators to monitor events and unlock doors." | External PACS plugin | The external PACS already owns the controllers and decision logic. |
| "We want to create cardholders and credentials from another business application." | Platform SDK or Web SDK application | The application works with Security Center data. It does not integrate hardware. |
| "We want to add a Security Desk button for a custom access control command." | Workspace SDK plus server-side implementation | The button is client UI. The command still needs a server-side or external-system path. |
| "We have a reader that speaks OSDP and want to connect it to supported Synergis hardware." | Native Synergis hardware path | Reader wiring does not require a Security Center plugin when Synergis already supports the controller path. |

## See also

- [Synergis RIO developer guide](synergis-rio-developer-guide): Minimum implementation path for an access control integration using the RIO protocol.
- [About access control](platform-sdk-access-control): Core Security Center access control concepts exposed by the Platform SDK.
- [About access control units and interface modules](platform-sdk-access-control-units): Access control unit and interface-module entities in the Platform SDK.
- [About cardholders and credentials](platform-sdk-cardholders-and-credentials): Cardholder and credential lifecycle in Security Center.
- [About the Plugin SDK](plugin-sdk-overview): Server-side plugin role architecture.
- [Plugin SDK entity mappings](plugin-sdk-entity-mappings): Patterns for mapping Security Center entities to external system records.
- [Workspace SDK dashboard widgets](workspace-sdk-dashboard-widgets): Client-side UI extensions for Security Desk and Config Tool.
