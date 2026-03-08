# About access control in the Web SDK

Access control in Security Center answers a simple question: can this person access this place at this time?

In Web SDK terms, that question is built from a small set of entities:

* `Cardholder` and `Visitor` represent the people.
* `Credential` is how the person is identified.
* `CardholderGroup` lets you manage multiple people together.
* `Schedule` defines when access applies.
* `Door`, `DoorSide`, `Elevator`, `Floor`, and `Area` represent where access applies.
* `AccessRule` ties those pieces together.

One concept is especially important: access is granted or denied to people, not to credentials. A credential is only the way the system identifies the person who is requesting access.

## Core model

The access-control model can be summarized like this:

| Question | Main entities | Meaning |
|----------|---------------|---------|
| Who? | `Cardholder`, `Visitor`, `CardholderGroup` | The person or group of people requesting access |
| How is the person identified? | `Credential` | The card, PIN, mobile credential, or other format presented to the system |
| Where? | `Door`, `DoorSide`, `Elevator`, `Floor`, `Area` | The place where access is requested |
| When? | `Schedule` | The time window when access is allowed or denied |
| What decides the result? | `AccessRule` | The configuration that combines people, places, and schedules |

## Entity relationships

The relationships between the main access-control entities look like this:

```mermaid
classDiagram
    class Cardholder
    class Visitor
    class Credential
    class CardholderGroup
    class AccessRule
    class Schedule
    class Door
    class DoorSide
    class Elevator
    class Floor
    class Area

    Visitor --|> Cardholder
    Cardholder "1" --> "0..*" Credential : identified by
    CardholderGroup "1" --> "0..*" Cardholder : contains
    AccessRule --> Schedule : uses
    AccessRule --> Cardholder : applies to
    AccessRule --> CardholderGroup : applies to
    AccessRule --> Door : applies to
    AccessRule --> Elevator : applies to
    AccessRule --> Area : applies to
    Door "1" --> "2" DoorSide : has
    Elevator "1" --> "0..*" Floor : serves
    Area --> Door : groups
    Area --> Elevator : groups
```

This diagram is conceptual. It shows how the main access-control entities relate to each other in Web SDK workflows.

## Cardholders and visitors

`Cardholder` is the standard person profile used for ongoing access.

`Visitor` represents a person who is managed with the same access-control model, but typically for short-term access. Visitors usually have a shorter lifecycle and are often checked in and checked out explicitly.

In practical terms:

* Cardholders and visitors are the people to whom access is granted or denied.
* Both can be created and retrieved through `/entity`.
* Visitors also appear in `/report/Visitor` for both active and archived search, and they support visitor-specific lifecycle fields such as `Arrival`, `VisitDate`, `Departure`, escort assignment, and `Checkout()`.

Cardholders and visitors also have status operations. You can activate or deactivate them through the `Status` member.

### Cardholder properties

The main cardholder properties exposed by the Web SDK map closely to the fields shown in Config Tool.

| Config Tool label | Web SDK member | Read | Update |
|-------------------|----------------|------|--------|
| First name | `FirstName` | Yes | `FirstName={value}` |
| Last name | `LastName` | Yes | `LastName={value}` |
| Email address | `EmailAddress` | Yes | `EmailAddress={value}` |
| Mobile phone number | `MobilePhoneNumber` | Yes | `MobilePhoneNumber={value}` |
| Use extended grant time | `UseExtendedGrantTime` | Yes | `UseExtendedGrantTime=true` or `false` |
| Can escort visitors | `CanEscort` | Yes | `CanEscort=true` or `false` |
| Bypass antipassback rules | `AntipassbackExemption` | Yes | `AntipassbackExemption=true` or `false` |
| Trigger code | `TriggerCode` | Yes | `TriggerCode={non-zero-byte}` |
| Security clearance | `AccessPermissionLevel` | Yes | `SetAccessPermissionLevel({level})` |
| Security clearance inherited | `InheritAccessPermissionLevel` | Yes | `SetInheritAccessPermissionLevel(true)` or `SetInheritAccessPermissionLevel(false)` |
| Offline toggle function | `OfflineToggleFunction` | Yes | `OfflineToggleFunction=true` or `false` |
| Offline revalidation period | `OfflineRevalidationPeriod` | Yes | `OfflineRevalidationPeriod={days}` |
| Status | `Status.State` | Yes | Use `Status` methods |
| Activation | `Status.ActivationDate` | Yes | Use `Status.Activate(...)` |
| Expiration | `Status.ExpirationDate`, `Status.ExpirationType` | Yes | Use `Status.Deactivate(...)` or other `Status` methods |

Two details are easy to miss:

* Config Tool calls this value `Security clearance`, but the Web SDK member is `AccessPermissionLevel`.
* `TriggerCode` cannot be set to `0`. Use a non-zero value to enable it.

Not every cardholder field uses the same update form.

* Most simple fields use direct property assignment such as `FirstName={value}`.
* Security clearance uses methods: `SetAccessPermissionLevel(...)` and `SetInheritAccessPermissionLevel(...)`.
* Status uses methods such as `Status.Activate()` and `Status.Deactivate(...)`.

### Visitor properties

Visitor-management integrations usually use `/entity` for active visitor creation and updates, and `/report/Visitor` to list active or archived visitors.

The main visitor properties exposed by the Web SDK are:

| Meaning | Web SDK member | Read | Update |
|---------|----------------|------|--------|
| First name | `FirstName` | Yes | `FirstName={value}` |
| Last name | `LastName` | Yes | `LastName={value}` |
| Email address | `EmailAddress` | Yes | `EmailAddress={value}` |
| Mobile phone number | `MobilePhoneNumber` | Yes | `MobilePhoneNumber={value}` |
| Arrival time | `Arrival` | Yes | `Arrival={date-time}` |
| Visit time | `VisitDate` | Yes | `VisitDate={date-time}` |
| Departure time | `Departure` | Yes | `Departure={date-time}` |
| Check-in time | `CheckinDate` | Yes | No |
| Escort | `Escort` | Yes | Use `AssignEscorts(...)` |
| Second escort | `Escort2` | Yes | Use `AssignEscorts(...)` |
| Mandatory escort | `MandatoryEscort` | Yes | `MandatoryEscort=true` or `false` |
| Status | `Status.State` | Yes | Use `Status` methods |
| Activation | `Status.ActivationDate` | Yes | Use `Status.Activate(...)` or `Arrival={date-time}` |
| Expiration | `Status.ExpirationDate` | Yes | Use `Status.Deactivate(...)` or `Departure={date-time}` |

Two visitor-specific details are worth calling out:

* `Arrival` and `Departure` are the visitor-facing lifecycle fields. They control when the visitor becomes active and when that access period ends.
* Use `AssignEscorts(...)` when you need to manage escorts. It is the clearest way to set the escort list because it handles both escort slots in one request.
* For a single escort, pass the escort GUID first and `00000000-0000-0000-0000-000000000000` as the second argument.

For example:

```http
POST /entity?q=entity={visitor-guid},AssignEscorts({escort-guid},00000000-0000-0000-0000-000000000000)
```

### What checkout does

`Checkout()` changes how the visitor is accessed through the Web SDK.

After a visitor checks out:

* the active visitor no longer resolves through `/entity`
* the visitor no longer appears in `GET /report/Visitor?q=VisitorStates@Active,...`
* the visitor becomes searchable in `GET /report/Visitor?q=VisitorStates@Archived,...`

Archived visitors are searched through `/report/Visitor`, not through `/entity`.

Search archived visitors with the same visitor-report fields you use for active visitors, such as `FirstName`, `LastName`, `FullName`, `Email`, and `MobilePhoneNumber`.

Archived visitor results include lifecycle details that matter to visitor-management integrations, such as `CheckinDate`, `CheckoutDate`, `VisitorState`, escort fields, and contact information.

## Escorts

An escort is a cardholder who accompanies a visitor.

Escort is part of the access-control model, not just a visitor detail:

* A cardholder can be marked as eligible to escort visitors.
* A visitor can be assigned one or two escorts.
* A visitor can require an escort.
* The system also exposes a maximum number of visitors that one escort can accompany at the same time.

In Web SDK terms, the main escort-related members are:

* `Cardholder.CanEscort`
* `Visitor.AssignEscorts(...)`
* `Visitor.MandatoryEscort`
* `MaximumVisitorsSingleEscort`

Escort behavior can also appear in door-related access behavior, because escort requirements may affect whether a visitor is allowed through a controlled access point.

## Credentials

`Credential` is how the system identifies the person requesting access.

Examples include:

* Card formats
* PIN credentials
* License plate credentials
* Mobile credentials

One person can have multiple credentials. Replacing or adding a credential does not change who the person is or which access rules apply to that person.

### Credential creation formats

Most credential creation requests follow the same pattern:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=...,Guid
```

The Web SDK Postman collection currently documents the following credential creation formats:

The simple numeric formats are usually the easiest to create and test. The more advanced formats use either XML payloads or field-name/value maps.

**Wiegand and card formats**

Standard 26-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=WiegandStandardCredentialFormat({facility},{number}),Guid
```

Standard 26-bit from undecoded Wiegand:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=<UndecodedWiegand><BitLength>26</BitLength><FormatType>00000000-0000-0000-0000-000000000200</FormatType><Raw>{raw-data}</Raw></UndecodedWiegand>,Guid
```

HID H10306 34-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=WiegandH10306CredentialFormat({facility},{number}),Guid
```

HID Corporate 1000 35-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=WiegandCorporate1000CredentialFormat({company-id},{card-id}),Guid
```

HID H10302 37-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=WiegandH10302CredentialFormat({number}),Guid
```

HID H10304 37-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=WiegandH10304CredentialFormat({company-id},{card-id}),Guid
```

HID Corporate 1000 48-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=Wiegand48BitCorporate1000CredentialFormat({company-id},{card-id}),Guid
```

HID Corporate 1000 48-bit from undecoded Wiegand:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=<UndecodedWiegand><BitLength>48</BitLength><FormatType>00000000-0000-0000-0000-000000000800</FormatType><Raw>{raw-data}</Raw></UndecodedWiegand>,Guid
```

CSN 32-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=WiegandCsn32CredentialFormat({card-id}),Guid
```

CSN 32-bit from undecoded Wiegand:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=<UndecodedWiegand><BitLength>32</BitLength><FormatType>00000000-0000-0000-0000-000000000700</FormatType><Raw>{raw-data}</Raw></UndecodedWiegand>,Guid
```

FASC-N 75-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=FascN75BitCardCredentialFormat({{"Agency Code","{agency-code}"},{"System Code","{system-code}"},{"Credential Number","{credential-number}"},{"Exp Data","{exp-data}"}}),Guid
```

FASC-N 200-bit:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=FascN200BitCardCredentialFormat({{"Agency Code","{agency-code}"},{"System Code","{system-code}"},{"Credential Number","{credential-number}"},{"CS","{cs}"},{"ICI","{ici}"},{"PI","{pi}"},{"OC","{oc}"},{"OI","{oi}"},{"POA","{poa}"},{"LRC","{lrc}"}}),Guid
```

Generic undecoded Wiegand:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=<UndecodedWiegand><BitLength>{bit-length}</BitLength><FormatType>{custom-format-id}</FormatType><Raw>{raw-data}</Raw></UndecodedWiegand>,Guid
```

Raw card:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=RawCardCredentialFormat({raw-data},{bit-length}),Guid
```

**Other credential formats**

License plate:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=LicensePlateCredentialFormat({license-plate}),Guid
```

License plate using XML:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=<Plate><Plate>{license-plate}</Plate></Plate>,Guid
```

PIN:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=KeypadCredentialFormat({pin}),Guid
```

PIN using XML:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=<Keypad><Code>{pin}</Code></Keypad>,Guid
```

Custom card format:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=CustomCredentialFormat({format-guid},{{"{field-name-1}","{field-value-1}"},{"{field-name-2}","{field-value-2}"}}),Guid
```

Credential request:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=CardRequestCredentialFormat(),Guid
```

When you send XML-based credential formats in the query string, URL-encode the XML in the actual request.

For advanced credential formats such as FASC-N and custom card formats, make sure the field names and values match the target format definition exactly.

The standard Web SDK collection also exposes mobile credential provider lookup operations, but those are separate from the `NewEntity(Credential),Format=...` creation patterns listed above.

### How to fill credential format parameters

The placeholders used in credential creation requests are not interchangeable. Each one has a specific meaning and expected value format.

| Placeholder | Meaning | Value format |
|-------------|---------|--------------|
| `{facility}` | The facility code portion of the credential | Decimal integer |
| `{company-id}` | The company or facility portion used by that specific card format | Decimal integer |
| `{number}` | The card number portion of the credential | Decimal integer |
| `{card-id}` | The card identifier portion of the credential | Decimal integer in the constructor forms shown above |
| `{pin}` | The keypad PIN | Numeric text |
| `{license-plate}` | The plate text | Plain text |
| `{raw-data}` | The raw card payload for raw or undecoded Wiegand credentials | Hexadecimal text without `0x` |
| `{bit-length}` | The number of bits represented by the credential payload | Decimal integer |
| `{format-guid}` | The GUID of an existing custom card format definition | GUID |
| `{field-name}` / `{field-value}` | A field from a custom card format or FASC-N field map | Exact field name and value format required by that format |

### Built-in numeric credential ranges

The constructor forms shown above use decimal numeric arguments unless the request uses the raw XML-based undecoded Wiegand form.

| Format | Fields | Allowed range |
|--------|--------|---------------|
| Standard 26-bit | `{facility}`, `{number}` | `{facility}`: `0` to `255`; `{number}`: `0` to `65535` |
| HID H10306 34-bit | `{facility}`, `{number}` | `{facility}`: `0` to `65535`; `{number}`: `0` to `65535` |
| HID Corporate 1000 35-bit | `{company-id}`, `{card-id}` | `{company-id}`: `0` to `4095`; `{card-id}`: `0` to `1048575` |
| HID H10302 37-bit | `{number}` | `0` to `34359738367` |
| HID H10304 37-bit | `{company-id}`, `{card-id}` | `{company-id}`: `0` to `65535`; `{card-id}`: `0` to `524287` |
| HID Corporate 1000 48-bit | `{company-id}`, `{card-id}` | `{company-id}`: `0` to `4194304`; `{card-id}`: `0` to `8388608` |
| CSN 32-bit | `{card-id}` | Decimal `0` to `4294967295` |
| PIN | `{pin}` | Up to `16` digits |
| License plate | `{license-plate}` | Up to `12` characters after spaces are removed |

PIN values are treated as numeric text, and leading zeroes are preserved.

The maximum PIN length is fixed at `16` digits.

The minimum PIN length is a system setting enforced when a PIN credential is created. The Web SDK does not expose a public setting to read or change that value directly.

This has an important implication for integrations: a client can enforce the `16`-digit maximum locally, but it cannot know the active minimum PIN length from the Web SDK alone. If the minimum matters to the workflow, get it from the system administrator or handle the credential-creation error returned by the server when a PIN is too short.

### Raw and undecoded credential values

`{raw-data}` is hexadecimal text. Do not include a `0x` prefix.

Examples:

* `RawCardCredentialFormat(1A302,32)`
* `<UndecodedWiegand><BitLength>32</BitLength><FormatType>00000000-0000-0000-0000-000000000700</FormatType><Raw>1A2B3C4D</Raw></UndecodedWiegand>`

Use `{bit-length}` as the actual size of the credential payload in bits. Common values in the built-in formats are `26`, `32`, `34`, `35`, `37`, `48`, `75`, and `200`.

For raw-card and undecoded Wiegand formats, the hexadecimal value must fit inside the specified bit length.

For CSN 32-bit credentials, use the constructor form when you have the numeric value of the CSN. Use the undecoded Wiegand XML form when you want to send the raw hexadecimal payload directly.

### FASC-N field ranges

FASC-N formats use field-name/value maps instead of a short numeric constructor.

FASC-N 75-bit fields:

| Field | Allowed range |
|-------|---------------|
| `Agency Code` | `0` to `16383` |
| `System Code` | `0` to `16383` |
| `Credential Number` | `0` to `1048575` |
| `Exp Data` | `0` to `33554431` |

FASC-N 200-bit fields:

| Field | Allowed range |
|-------|---------------|
| `Agency Code` | `0` to `9999` |
| `System Code` | `0` to `9999` |
| `Credential Number` | `0` to `999999` |
| `CS` | `0` to `9` |
| `ICI` | `0` to `9` |
| `PI` | `0` to `9999999999` |
| `OC` | `0` to `9` |
| `OI` | `0` to `9999` |
| `POA` | `0` to `9` |
| `LRC` | Hexadecimal `0` to `0x10` |

### Custom card format fields

`CustomCredentialFormat({format-guid}, {...})` uses the field names and value formats defined by the target custom card format.

That means:

* `{format-guid}` must be the GUID of an existing custom card format definition.
* Field names must match the custom format definition exactly.
* Field values must use the representation required by that field, such as decimal, hexadecimal, or UTF-8 text.

If you are creating a custom-format credential, look up the format definition first and then build the value map from that definition.

For more information, see [Working with Custom Card Formats](web-sdk-custom-card-formats).

### Credential lifecycle

The most common credential operations are:

* Create the credential in the right format
* Assign it to a cardholder
* Unassign it if needed
* Activate or deactivate it
* Query its format or access behavior

## Cardholder groups

`CardholderGroup` lets you manage access for multiple people at once.

Instead of assigning the same access rule to many individuals one by one, you can add cardholders to a group and assign the rule to the group. This is the normal way to manage access at scale.

In Web SDK workflows, cardholder groups are typically used to:

* Organize people by role, team, tenant, or department
* Apply the same access rule to many people
* Change group membership without changing the access rule itself

### Cardholder group properties

The cardholder-group properties that are most useful in Web SDK requests are:

| Config Tool label | Web SDK member | Read | Update |
|-------------------|----------------|------|--------|
| Email address | `EmailAddress` | Yes | Yes, with `EmailAddress={value}` |
| Make available to visitors | `IsVisitorGroup` | Yes | Yes, with `IsVisitorGroup=true` or `false` |
| Security clearance | `AccessPermissionLevel` | Yes | Yes, through `SetAccessPermissionLevel({level})` |
| Security clearance inherited | `InheritAccessPermissionLevel` | Yes | Yes, through `SetInheritAccessPermissionLevel(true)` or `SetInheritAccessPermissionLevel(false)` |
| Cardholders | `Children` or `Members` | Yes | Use group membership methods, not direct property assignment |
| Parent groups | `Parents` | Yes | No direct property assignment |
| Access rules | `AccessRules` | Yes | Manage by adding or removing rules on the places where they apply |

One important naming detail: Config Tool calls this value `Security clearance`, but the Web SDK member is `AccessPermissionLevel`.

Another important limitation is the `Bypass antipassback rules` toggle shown in Config Tool. That setting is not exposed through the `q=` member surface for `CardholderGroup`, so this guide does not use it in Web SDK examples.

### Built-in cardholder groups

Security Center includes two built-in cardholder groups that are important in access-control workflows:

| Group | GUID | Meaning |
|-------|------|---------|
| `All cardholders` | `00000000-0000-0000-0000-000000000008` | The built-in group that represents all cardholders |
| `Visitors` | `00000000-0000-0000-0000-00000000000d` | The built-in group used for visitors |

These groups already exist in the system. You do not create them yourself.

The `Visitors` group is a cardholder group with `IsVisitorGroup=true`.

The `All cardholders` group is especially important because system-wide access behavior is often expressed through rules that target this built-in group.

## Schedules

`Schedule` defines when access applies.

Schedules are used in two important ways:

* On `AccessRule`, to define when the rule is active
* On `Door` and `Floor`, to define unlock or free-access periods

This distinction matters:

* An access rule schedule controls when a person is allowed or denied by that rule.
* A door or floor unlock schedule controls when the place itself is freely accessible.

This guide treats schedules mainly as entities that you assign to rules, doors, and floors.

The Web SDK can create an empty `Schedule` entity, check whether a time is covered, and reset its coverage.

The limitation is that creating the schedule entity is not the same thing as building a useful schedule definition. In practice, normal schedule coverage authoring is not something you can reliably build from simple `q=` request patterns. For access-control integrations, the practical approach is to use schedules that already exist in Security Center and assign them by GUID.

That is why the examples in this guide focus on using existing schedules instead of trying to build full schedule coverage from scratch.

## Access rules

`AccessRule` is the main access decision entity.

An access rule combines:

* The people it applies to
* The schedule it uses
* The places where it applies
* Whether it grants or denies access while the rule is active

In Web SDK workflows, access rules are usually:

* Permanent, for normal ongoing access
* Temporary, for time-limited access

Access rules are assigned to places such as doors, elevators, and areas. The rule then applies to the people or groups attached to that rule.

Because access rules apply to people and groups, not to credentials, replacing a credential does not require you to rebuild the person’s access rules.

An access rule can be used in two different ways:

* as a grant rule
* as a deny rule

The Web SDK exposes this through `IsDenyingRule`.

* `IsDenyingRule=false` means the rule grants access while it is active.
* `IsDenyingRule=true` means the rule denies access while it is active.

That distinction is important because the same access-rule structure can be used either to allow normal access or to block access during a scheduled period.

### Access rules versus direct access

Access rules and direct access are not the same thing.

Use an access rule when you want a reusable access decision that combines:

* people or groups
* a schedule
* one or more controlled places

Use direct access when you want to grant a specific person or group access on a specific access point without creating a reusable rule.

In practice:

* Access rules are applied to places such as doors, elevators, and areas.
* Direct access is applied to specific access points such as a door side or a floor.
* Access rules are the normal way to manage ongoing access.
* Direct access is better suited to exceptions, special cases, or tightly targeted grants.

This distinction matters because an access rule carries schedule logic, while a direct access grant does not create that same reusable rule structure.

### Built-in access rules

Security Center also includes two built-in access rules:

| Rule | GUID | Meaning |
|------|------|---------|
| `All open rule` | `00000000-0000-0000-0000-00000000000a` | A built-in grant rule |
| `Lockdown rule` | `00000000-0000-0000-0000-000000000009` | A built-in deny rule |

These rules already exist in the system. They are system rules, not ordinary user-created rules.

In the Web SDK:

* `All open rule` is a permanent rule with `IsSystemRule=true` and `IsDenyingRule=false`.
* `Lockdown rule` is a permanent rule with `IsSystemRule=true` and `IsDenyingRule=true`.
* Both use the built-in `Always` schedule.
* Both target the built-in `All cardholders` group.

Conceptually:

* `All open rule` means access is granted to all cardholders while that rule is applied.
* `Lockdown rule` means access is denied to all cardholders while that rule is applied.

These rules are useful when you need a broad system behavior instead of a custom rule for a smaller set of people.

## Doors and door sides

`Door` is one of the most common access-controlled entities.

A door has two sides:

* `DoorSideIn`
* `DoorSideOut`

This matters because access is directional. A person might be allowed on one side of the door but not the other.

In Web SDK requests, you can work with the whole door or with one specific side:

* Use the door when you assign access rules or read door-level state.
* Use a door side when the direction matters.

Each door side can also expose its own nested access points, such as a reader, a request-to-exit device, and an entry sensor. Read `DoorSideIn` or `DoorSideOut` when you need that side-specific structure.

For door operations, keep configuration and live actions separate:

* use `/entity` to read or update door configuration
* use `/action` for one-time door operations such as a manual unlock

`/action?q=UnlockDoor({door-guid})` and `/action?q=Open({door-guid})` have the same effect. Both perform the same momentary door-unlock operation.

### Door properties

A door has its own settings, and it also exposes nested door-specific groups such as `DoorForced`, `DoorHeld`, `RequestToExit`, `VisitorEscort`, and `TwoPersonRule`.

| Meaning | Web SDK member | Read | Update |
|---------|----------------|------|--------|
| Locked state | `IsLocked` | Yes | No |
| Open state | `IsOpen` | Yes | No |
| Door type | `DoorType` | Yes | No |
| Unlocked for maintenance | `MaintenanceModeActive` | Yes | `MaintenanceModeActive=true` or `false` |
| Standard grant time | `StandardGrantTimeInSeconds` | Yes | `StandardGrantTimeInSeconds={seconds}` |
| Extended grant time | `ExtendedGrantTimeInSeconds` | Yes | `ExtendedGrantTimeInSeconds={seconds}` |
| Standard entry time | `StandardEntryTimeInSeconds` | Yes | `StandardEntryTimeInSeconds={seconds}` |
| Extended entry time | `ExtendedEntryTimeInSeconds` | Yes | `ExtendedEntryTimeInSeconds={seconds}` |
| Relock on close | `RelockOnClose` | Yes | `RelockOnClose=true` or `false` |
| Relock delay | `RelockDelayInSeconds` | Yes | `RelockDelayInSeconds={seconds}` |
| Ignore access events while unlocked by schedule | `IgnoreAccessEventsWhenUnlockedBySchedule` | Yes | `IgnoreAccessEventsWhenUnlockedBySchedule=true` or `false` |
| Ignore door-open-too-long events while unlocked by schedule | `IgnoreDoorOpenTooLongEventWhenUnlockedBySchedule` | Yes | `IgnoreDoorOpenTooLongEventWhenUnlockedBySchedule=true` or `false` |
| Unlock schedules | `UnlockSchedules` | Yes | Use collection syntax |
| Unlock exception schedules | `UnlockExceptionSchedules` | Yes | Use collection syntax |
| Door forced behavior | `DoorForced.IsActive`, `DoorForced.BuzzerBehavior` | Yes | `DoorForced.IsActive={bool}`, `DoorForced.BuzzerBehavior={behavior}` |
| Door held behavior | `DoorHeld.IsActive`, `DoorHeld.TriggerTime`, `DoorHeld.BuzzerBehavior` | Yes | `DoorHeld.IsActive={bool}`, `DoorHeld.TriggerTime={seconds}`, `DoorHeld.BuzzerBehavior={behavior}` |
| Request-to-exit behavior | `RequestToExit.UnlockOnRex`, `RequestToExit.IgnoreRexEventsWhenDoorOpen`, `RequestToExit.HoldoffAfterClosedDelayInSeconds`, `RequestToExit.HoldoffAfterGrantedDelayInSeconds` | Yes | `RequestToExit...={value}` |
| Visitor escort delay | `VisitorEscort.MaximumDelayBetweenCardPresentations` | Yes | `VisitorEscort.MaximumDelayBetweenCardPresentations={seconds}` |
| Two-person rule | `TwoPersonRule.IsActive` | Yes | Use `EnableTwoPersonRule(...)` or `DisableTwoPersonRule()` |
| Areas linked to the door | `Areas` | Yes | Update the area with `AddDoor(...)` or `AddCaptiveDoor(...)` |

A few door-specific rules matter in practice:

* Read `DoorForced` and `DoorHeld` separately when you need both. If you request `DoorForced.IsActive` and `DoorHeld.IsActive` together, the response only contains one `IsActive` field.
* Update `StandardGrantTimeInSeconds` and `ExtendedGrantTimeInSeconds` together when you change both values.
* `StandardEntryTimeInSeconds` and `ExtendedEntryTimeInSeconds` matter only when the door has an entry sensor.
* `UnlockSchedules` are the free-access schedules on the door. `UnlockExceptionSchedules` are the schedules that carve out exceptions to that free-access period.
* `DoorHeld.TriggerTime` and `DoorHeld.BuzzerBehavior` are meaningful only when `DoorHeld.IsActive=true`.
* Some door settings depend on controller or hardware capabilities. A member can exist on the door and still return an error when that hardware does not support the setting.

### Door templates

A door template is a reusable door configuration pattern.

Use a door template when many doors should share the same setup. A template can carry:

* hardware mapping choices
* door-property defaults
* access-rule selectors
* card-and-PIN settings

In the Web SDK, a door template is its own entity type.

The most important door-template operations are:

* `Apply(...)` to configure a door from the template
* `GetAppliedDoors()` to see which doors already use the template
* `GetCurrentAccessPointSelectors()` to inspect the template's hardware-selection rules
* `GetCurrentAccessRuleDescriptors()` to inspect the template's access-rule selection rules
* `GetCurrentCardAndPinSettings()` to inspect the template's card-and-PIN behavior

Applying a door template is an advanced configuration change. It can modify how a door is mapped to units, interface modules, and related access points.

### Door hardware mapping

The Config Tool Hardware tab is mostly about how the door is wired and which devices are attached to it.

In Web SDK terms, the most useful hardware-mapping members are:

* `PreferredUnit`
* `PreferredInterface`
* `DoorLockDevice`
* `DoorSideIn.Reader`, `DoorSideIn.Rex`, `DoorSideIn.EntrySensor`
* `DoorSideOut.Reader`, `DoorSideOut.Rex`, `DoorSideOut.EntrySensor`
* `GetConnections({access-point-type})`

The most useful hardware-mapping update operations are:

* `SetPreferredUnit(...)`
* `RemovePreferredUnit()`
* `SetPreferredInterface(...)`
* `RemovePreferredInterface()`
* `DoorLockDevice={device-guid}`
* `AddConnection(...)`
* `UpdateConnection(...)`
* `RemoveConnection(...)`
* `RemoveConnectionByDevice(...)`

One rule matters here: nested side hardware is easy to read, but it is not managed through a path such as `DoorSideIn.Reader.Device={device-guid}` on the door itself.

Use the door's connection methods when you need to change the mapping, and query the side-specific nested members when you need to inspect the current hardware layout.

### Access rules on both sides or one side

When you assign an access rule to a door, you can apply it to:

* the door in general
* the `In` side only
* the `Out` side only
* `Both` sides explicitly

That is different from granting direct access on a door side.

A side-specific access rule is still an access rule. It remains reusable and can still carry schedule-based behavior.

A direct grant on `DoorSideIn` or `DoorSideOut` is not the same thing. It applies directly to that side and is useful when you want a targeted grant without creating or reusing an access rule.

## Elevators and floors

`Elevator` controls access to elevator usage.

`Floor` represents an elevator destination that can be attached to an elevator. Floors also have their own schedule-related operations.

Conceptually:

* The elevator is the access-controlled asset.
* Floors are the destinations that belong to that elevator.
* Access can be managed at the elevator level or the floor level, and schedules can also be applied at the floor level.

In the Web SDK, an elevator returns its floors as floor GUIDs in `Floors`. Query the floor directly by GUID when you need its `Name`, `LogicalOrder`, `UnlockSchedules`, `UnlockExceptionSchedules`, or `AccessRules`.

Floors are not created with `NewEntity(Floor)`. In practice, create or obtain them through elevator configuration, then work with the floor entity by GUID.

For floors, use `AccessRules@{access-rule-guid}` to assign rule-based access and `UnlockSchedules@{schedule-guid}` to assign free-access periods.

At runtime, floor access can also be overridden temporarily through `/action`, which is different from changing the floor configuration or its normal assigned schedules.

## Areas

`Area` represents a secured space.

Areas are important because they let you model access in terms of spaces instead of only individual doors. An area can group related access-controlled elements and is also used in people-count workflows.

In Web SDK operations, areas distinguish between:

* Perimeter doors, which define the boundary of the area
* Captive doors, which are inside the area but do not define that boundary

The difference is important:

* A perimeter door is a door you cross to enter or exit the area.
* A captive door is a door that belongs to the area, but moving through it does not mean entering or leaving that area.

This distinction matters because perimeter doors are used for area entry and exit, while captive doors are internal to the area. In practical terms, perimeter doors are the doors that matter when you model area crossings, direction, people counting, and similar area-based access behavior.

In the Web SDK, the most useful area members for this are:

* `PerimeterDoors`
* `AllDoors`
* `CaptiveAccessPoints`
* `EntryAccessPoints`
* `ExitAccessPoints`

When you add a door to an area:

* `AddDoor({door-guid})` adds it as a perimeter door
* `AddCaptiveDoor({door-guid})` adds it as a captive door

Door sides are also relative to the area. For a perimeter door, the `In` and `Out` meaning depends on whether that side enters the area or exits it.

## How the pieces work together

A typical access-control workflow looks like this:

1. Create a `Cardholder` or `Visitor`.
2. Create or assign one or more `Credential` entities.
3. Optionally add the person to a `CardholderGroup`.
4. Create an `AccessRule`.
5. Assign a `Schedule` to that access rule.
6. Apply the access rule to a `Door`, `Elevator`, `Floor`, or `Area`.

That is the core pattern to keep in mind when reading or writing Web SDK access-control requests.

## Configuration versus live actions

Use `/entity` when you are configuring access control:

* configure access-control entities and relationships such as people, credentials, groups, rules, schedules, doors, elevators, floors, and areas
* assign credentials, groups, rules, schedules, doors, floors, and areas
* read the current configuration state

Use `/action` when you want to perform a live operational command:

* momentarily unlock a door
* override a door or floor locking schedule for a time window
* turn a door buzzer on or off
* forgive antipassback
* correct area people-count state

This distinction matters because `/entity` changes the configured access-control model, while `/action` applies an operation to the running system.

### Antipassback and people counting

Antipassback and people counting are runtime concepts, not just configuration concepts.

People counting keeps track of whether a person is considered inside or outside an area. Antipassback uses that same movement state to prevent impossible or repeated movements, such as entering twice in a row without a matching exit.

For Web SDK integrations, the practical consequence is:

* use access rules, areas, and doors to model normal movement
* use `/action` when you need to correct runtime state after an exception, operator intervention, or data mismatch

The most important runtime correction actions are:

* `ForgiveAntipassback({cardholder-guid})`
* `ModifyPeopleCount({area-guid},{cardholder-guid},true|false)`
* `ResetPeopleCount({area-guid})`

## Searching for access-control entities

Use `/entity` when you already know the entity GUID.

Use report endpoints when you need to search by name, status, format, or other criteria first.

The main search routes for access-control integrations are:

| What you want to find | Route | Typical filters |
|-----------------------|-------|-----------------|
| Cardholders | `/report/CardholderConfiguration` | `FirstName`, `LastName`, `FullName`, `Email`, `MobilePhoneNumber`, `CardholderGroupIds`, `AccessStatus` |
| Visitors | `/report/Visitor` | `VisitorStates`, `FirstName`, `LastName`, `FullName`, `Email`, `MobilePhoneNumber` |
| Credentials | `/report/CredentialConfiguration` | `UniqueIds`, `UnassignedOnly`, `FormatType`, `MobileCredentialOnly` |
| Access rules | `/report/AccessRuleConfiguration` | `Name`, `AccessRuleType` |
| Cardholder groups, schedules, doors, elevators, floors, and areas | `/report/EntityConfiguration` | `EntityTypes`, `Name`, `Description`, `ReturnFields` (`EntityTypes@AccessPoint` for floors) |

A few practical search rules are worth keeping in mind:

* Use `/report/Visitor` when you need visitor lifecycle search, especially active versus archived visitors.
* Search `Door` first, then read `DoorSideIn` or `DoorSideOut` from the door entity.
* For floors, either search the elevator first and read `Floors`, or search `/report/EntityConfiguration` with `EntityTypes@AccessPoint` when you already know the floor name.
* For a more complete guide to report endpoints, filters, `ReturnFields`, and specialized configuration queries, see [Referencing entities](web-sdk-referencing-entities).

## Common operations

The examples in this section show common Web SDK request shapes for access-control tasks.

### Searching

Search cardholders by first and last name:

```http
GET /report/CardholderConfiguration?q=FirstName={first-name},LastName={last-name},PageSize=10
```

Search cardholders by email address:

```http
GET /report/CardholderConfiguration?q=Email={email},PageSize=10
```

Search credentials by unique value:

```http
GET /report/CredentialConfiguration?q=UniqueIds@KeypadCredentialFormat({pin}),PageSize=10
```

Find unassigned credentials:

```http
GET /report/CredentialConfiguration?q=UnassignedOnly=true,PageSize=10
```

Search access rules by name:

```http
GET /report/AccessRuleConfiguration?q=Name={rule-name},PageSize=10
```

Search schedules by name:

```http
GET /report/EntityConfiguration?q=EntityTypes@Schedule,Name={schedule-name},PageSize=10,ReturnFields@Name
```

Search cardholder groups by name:

```http
GET /report/EntityConfiguration?q=EntityTypes@CardholderGroup,Name={group-name},PageSize=10,ReturnFields@Name
```

Search doors by entity type:

```http
GET /report/EntityConfiguration?q=EntityTypes@Door,PageSize=10,ReturnFields@Name
```

Search areas by entity type:

```http
GET /report/EntityConfiguration?q=EntityTypes@Area,PageSize=10,ReturnFields@Name
```

### Creating people

Create a cardholder:

```http
POST /entity?q=entity=NewEntity(Cardholder),Name={name},FirstName={first-name},LastName={last-name},EmailAddress={email},MobilePhoneNumber={mobile-phone},Guid
```

Read the main cardholder properties:

```http
GET /entity?q=entity={cardholder-guid},FirstName,LastName,EmailAddress,MobilePhoneNumber,UseExtendedGrantTime,CanEscort,AntipassbackExemption,TriggerCode,AccessPermissionLevel,InheritAccessPermissionLevel,OfflineToggleFunction,OfflineRevalidationPeriod,Status.State,Status.ActivationDate,Status.ExpirationDate,Status.ExpirationType
```

Update the basic contact properties:

```http
POST /entity?q=entity={cardholder-guid},FirstName={first-name},LastName={last-name},EmailAddress={email},MobilePhoneNumber={mobile-phone}
```

Update the boolean access-control properties:

```http
POST /entity?q=entity={cardholder-guid},UseExtendedGrantTime=true,CanEscort=true,AntipassbackExemption=true,OfflineToggleFunction=true,OfflineRevalidationPeriod=14
```

Set the trigger code:

```http
POST /entity?q=entity={cardholder-guid},TriggerCode=5
```

Set the security clearance:

```http
POST /entity?q=entity={cardholder-guid},SetAccessPermissionLevel({level})
```

Make the cardholder inherit the security clearance from its group:

```http
POST /entity?q=entity={cardholder-guid},SetInheritAccessPermissionLevel(true)
```

Stop inheriting the security clearance from the group:

```http
POST /entity?q=entity={cardholder-guid},SetInheritAccessPermissionLevel(false)
```

Read the current status:

```http
GET /entity?q=entity={cardholder-guid},Status.State,Status.ActivationDate,Status.ExpirationDate,Status.ExpirationType
```

Deactivate a cardholder now:

```http
POST /entity?q=entity={cardholder-guid},Status.Deactivate()
```

Set a cardholder expiration date:

```http
POST /entity?q=entity={cardholder-guid},Status.Deactivate({expiration-date-time})
```

Activate a cardholder:

```http
POST /entity?q=entity={cardholder-guid},Status.Activate()
```

Create a visitor:

```http
POST /entity?q=entity=NewEntity(Visitor),Name={name},FirstName={first-name},LastName={last-name},EmailAddress={email},MobilePhoneNumber={mobile-phone},Guid
```

Read the main visitor properties:

```http
GET /entity?q=entity={visitor-guid},FirstName,LastName,EmailAddress,MobilePhoneNumber,Arrival,VisitDate,Departure,CheckinDate,Escort,Escort2,MandatoryEscort,Status.State,Status.ActivationDate,Status.ExpirationDate
```

Update the visitor timing and escort requirement:

```http
POST /entity?q=entity={visitor-guid},Arrival={arrival-date-time},VisitDate={visit-date-time},Departure={departure-date-time},MandatoryEscort=true
```

Check in a visitor:

```http
POST /entity?q=entity={visitor-guid},Status.Activate()
```

Check out a visitor:

```http
POST /entity?q=entity={visitor-guid},Checkout()
```

Allow a cardholder to escort visitors:

```http
POST /entity?q=entity={cardholder-guid},CanEscort=true
```

Require an escort for a visitor:

```http
POST /entity?q=entity={visitor-guid},MandatoryEscort=true
```

Assign escorts to a visitor:

```http
POST /entity?q=entity={visitor-guid},AssignEscorts({escort-guid},{escort2-guid})
```

Find active visitors by name:

```http
GET /report/Visitor?q=VisitorStates@Active,FirstName={first-name},LastName={last-name}
```

Find archived visitors by name:

```http
GET /report/Visitor?q=VisitorStates@Archived,FirstName={first-name},LastName={last-name}
```

Find archived visitors by full name:

```http
GET /report/Visitor?q=VisitorStates@Archived,FullName={full-name}
```

Find archived visitors by email address:

```http
GET /report/Visitor?q=VisitorStates@Archived,Email={email}
```

### Creating and assigning credentials

Create a PIN credential:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=KeypadCredentialFormat({pin}),Guid
```

Create a standard 26-bit credential:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=WiegandStandardCredentialFormat({facility},{number}),Guid
```

Create an HID H10302 37-bit credential:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=WiegandH10302CredentialFormat({number}),Guid
```

Create a license plate credential:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=LicensePlateCredentialFormat({license-plate}),Guid
```

Create a raw card credential:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=RawCardCredentialFormat({raw-data},{bit-length}),Guid
```

Create a credential request:

```http
POST /entity?q=entity=NewEntity(Credential),Name={name},Format=CardRequestCredentialFormat(),Guid
```

Read the credential format that was stored:

```http
GET /entity?q=entity={credential-guid},Format
```

Assign a credential to a cardholder:

```http
POST /entity?q=entity={credential-guid},Cardholder={cardholder-guid}
```

Unassign a credential from a cardholder:

```http
POST /entity?q=entity={credential-guid},CardholderGuid=00000000-0000-0000-0000-000000000000
```

The property name changes on purpose. The assign example uses `Cardholder={cardholder-guid}` because it reads naturally as a relationship update. The unassign example uses `CardholderGuid=00000000-0000-0000-0000-000000000000` because clearing the GUID is the clearest way to remove the assignment.

Deactivate a credential:

```http
POST /entity?q=entity={credential-guid},Status.Deactivate()
```

Activate a credential:

```http
POST /entity?q=entity={credential-guid},Status.Activate()
```

### Working with cardholder groups

Create a cardholder group:

```http
POST /entity?q=entity=NewEntity(CardholderGroup),Name={name},Guid
```

Read the main group properties:

```http
GET /entity?q=entity={cardholder-group-guid},EmailAddress,IsVisitorGroup,AccessPermissionLevel,InheritAccessPermissionLevel,Children,Members,Parents,AccessRules
```

Read the built-in `All cardholders` group:

```http
GET /entity?q=entity=00000000-0000-0000-0000-000000000008,Name,IsVisitorGroup,Children,AccessRules
```

Read the built-in `Visitors` group:

```http
GET /entity?q=entity=00000000-0000-0000-0000-00000000000d,Name,EmailAddress,IsVisitorGroup,AccessPermissionLevel,InheritAccessPermissionLevel
```

Set the group email address:

```http
POST /entity?q=entity={cardholder-group-guid},EmailAddress={email}
```

Make a group available to visitors:

```http
POST /entity?q=entity={cardholder-group-guid},IsVisitorGroup=true
```

Set the group security clearance:

```http
POST /entity?q=entity={cardholder-group-guid},SetAccessPermissionLevel({level})
```

Make the group inherit its security clearance:

```http
POST /entity?q=entity={cardholder-group-guid},SetInheritAccessPermissionLevel(true)
```

Add a cardholder to a group:

```http
POST /entity?q=entity={cardholder-group-guid},AddCardholderIntoGroup({cardholder-guid})
```

Remove a cardholder from a group:

```http
POST /entity?q=entity={cardholder-group-guid},RemoveCardholderFromGroup({cardholder-guid})
```

Deactivate a cardholder:

```http
POST /entity?q=entity={cardholder-guid},Status.Deactivate()
```

Activate a cardholder:

```http
POST /entity?q=entity={cardholder-guid},Status.Activate()
```

### Creating access rules

Create a permanent access rule:

```http
POST /entity?q=entity=NewEntity(AccessRule),Name={name},Guid
```

Create a deny access rule:

```http
POST /entity?q=entity=NewEntity(AccessRule),Name={name},IsDenyingRule=true,Guid
```

Create a temporary access rule:

```http
POST /entity?q=entity=NewEntity(AccessRule,Temporary),Name={name},StartTime={start-time},EndTime={end-time},Guid
```

Assign a schedule to an access rule:

```http
POST /entity?q=entity={access-rule-guid},Schedule={schedule-guid}
```

Add a cardholder to an access rule:

```http
POST /entity?q=entity={access-rule-guid},AddCardholders({cardholder-guid})
```

Add a cardholder group to an access rule:

```http
POST /entity?q=entity={access-rule-guid},AddCardholders({cardholder-group-guid})
```

Read the schedule currently assigned to an access rule:

```http
GET /entity?q=entity={access-rule-guid},Schedule
```

Read whether an access rule is currently a grant rule or a deny rule:

```http
GET /entity?q=entity={access-rule-guid},IsDenyingRule
```

Read the built-in `All open rule`:

```http
GET /entity?q=entity=00000000-0000-0000-0000-00000000000a,Name,IsSystemRule,IsDenyingRule,AccessRuleType,ScheduleGuid,Cardholders
```

Read the built-in `Lockdown rule`:

```http
GET /entity?q=entity=00000000-0000-0000-0000-000000000009,Name,IsSystemRule,IsDenyingRule,AccessRuleType,ScheduleGuid,Cardholders
```

Turn an existing access rule into a deny rule:

```http
POST /entity?q=entity={access-rule-guid},IsDenyingRule=true
```

### Working with doors

Read common door properties:

```http
GET /entity?q=entity={door-guid},Name,DoorType,IsLocked,IsOpen,StandardGrantTimeInSeconds,ExtendedGrantTimeInSeconds,StandardEntryTimeInSeconds,ExtendedEntryTimeInSeconds,RelockDelayInSeconds,RelockOnClose,UnlockSchedules,UnlockExceptionSchedules
```

Read the door-forced settings:

```http
GET /entity?q=entity={door-guid},DoorForced.IsActive,DoorForced.BuzzerBehavior
```

Read the door-held settings:

```http
GET /entity?q=entity={door-guid},DoorHeld.IsActive,DoorHeld.TriggerTime,DoorHeld.BuzzerBehavior
```

Read the request-to-exit settings:

```http
GET /entity?q=entity={door-guid},RequestToExit.UnlockOnRex,RequestToExit.IgnoreRexEventsWhenDoorOpen,RequestToExit.HoldoffAfterClosedDelayInSeconds,RequestToExit.HoldoffAfterGrantedDelayInSeconds
```

Read both door sides and their side-specific access points:

```http
GET /entity?q=entity={door-guid},DoorSideIn,DoorSideOut
```

Update the standard and extended grant times:

```http
POST /entity?q=entity={door-guid},StandardGrantTimeInSeconds={standard-seconds},ExtendedGrantTimeInSeconds={extended-seconds}
```

Update the relock delay:

```http
POST /entity?q=entity={door-guid},RelockDelayInSeconds={seconds}
```

Ignore access events while the door is unlocked by schedule:

```http
POST /entity?q=entity={door-guid},IgnoreAccessEventsWhenUnlockedBySchedule=true
```

Update the request-to-exit delay after the door closes:

```http
POST /entity?q=entity={door-guid},RequestToExit.HoldoffAfterClosedDelayInSeconds={seconds}
```

Update the maximum delay allowed between a visitor and an escort presentation:

```http
POST /entity?q=entity={door-guid},VisitorEscort.MaximumDelayBetweenCardPresentations={seconds}
```

Update the door-held trigger time:

```http
POST /entity?q=entity={door-guid},DoorHeld.TriggerTime={seconds}
```

`DoorHeld.IsActive` must already be `true` before you change `DoorHeld.TriggerTime`.

### Working with door templates and hardware mapping

These are advanced configuration operations. Use them only when you have the required units, interface modules, and devices, and when it is safe to change the door's hardware mapping.

Query door templates:

```http
GET /report/EntityConfiguration?q=EntityTypes@DoorTemplate,Page=1,PageSize=10,ReturnFields@Name
```

Create a door template:

```http
POST /entity?q=entity=NewEntity(DoorTemplate),Name={name},Guid
```

Read the main door-template flags:

```http
GET /entity?q=entity={door-template-guid},Name,IsHardwareMappingEnabled,IsHardwareSettingsEnabled,IsDoorPropertiesEnabled,IsAccessRulesEnabled
```

Read the current door-template selectors and assignments:

```http
GET /entity?q=entity={door-template-guid},GetCurrentAccessPointSelectors(),GetCurrentAccessRuleDescriptors(),GetCurrentCardAndPinSettings(),GetAppliedDoors()
```

Apply a door template to a door:

```http
POST /entity?q=entity={door-template-guid},Apply({door-guid},{unit-guid},{interface-guid})
```

Read the door's current hardware mapping:

```http
GET /entity?q=entity={door-guid},PreferredUnit,PreferredInterface,DoorLockDevice
```

Read the side-specific reader, request-to-exit device, and entry sensor:

```http
GET /entity?q=entity={door-guid},DoorSideIn.Reader,DoorSideIn.Rex,DoorSideIn.EntrySensor,DoorSideOut.Reader,DoorSideOut.Rex,DoorSideOut.EntrySensor
```

Read the mapped door lock and door sensor connections:

```http
GET /entity?q=entity={door-guid},GetConnections(DoorLock),GetConnections(DoorSensor)
```

Set the preferred unit:

```http
POST /entity?q=entity={door-guid},SetPreferredUnit({unit-guid})
```

Set the preferred interface:

```http
POST /entity?q=entity={door-guid},SetPreferredInterface({interface-guid})
```

Set the door lock device:

```http
POST /entity?q=entity={door-guid},DoorLockDevice={device-guid}
```

Add a mapped connection:

```http
POST /entity?q=entity={door-guid},AddConnection({device-guid},{access-point-type})
```

Update a mapped connection:

```http
POST /entity?q=entity={door-guid},UpdateConnection({access-point-guid},{device-guid})
```

Remove a mapped connection:

```http
POST /entity?q=entity={door-guid},RemoveConnection({access-point-guid})
```

### Applying access to places

Apply an access rule to a door:

```http
POST /entity?q=entity={door-guid},AddAccessRule({access-rule-guid})
```

Apply an access rule to both sides of a door explicitly:

```http
POST /entity?q=entity={door-guid},AddAccessRule({access-rule-guid},Both)
```

Apply an access rule to the `In` side of a door only:

```http
POST /entity?q=entity={door-guid},AddAccessRule({access-rule-guid},In)
```

Apply an access rule to the `Out` side of a door only:

```http
POST /entity?q=entity={door-guid},AddAccessRule({access-rule-guid},Out)
```

Read the access rules assigned to the `In` side of a door:

```http
GET /entity?q=entity={door-guid},FetchAccessRulesForSide(In)
```

Apply an access rule to an area:

```http
POST /entity?q=entity={area-guid},AddAccessRule({access-rule-guid})
```

Apply an access rule to an elevator:

```http
POST /entity?q=entity={elevator-guid},AddAccessRule({access-rule-guid})
```

Grant direct access on one door side:

```http
POST /entity?q=entity={door-guid},DoorSideIn.AddCardholderOrGroup({cardholder-guid})
```

Grant direct access to a cardholder group on one door side:

```http
POST /entity?q=entity={door-guid},DoorSideIn.AddCardholderOrGroup({cardholder-group-guid})
```

Read the floor GUIDs attached to an elevator:

```http
GET /entity?q=entity={elevator-guid},Floors
```

Read a floor directly:

```http
GET /entity?q=entity={floor-guid},Name,Elevator,LogicalOrder,UnlockSchedules,UnlockExceptionSchedules,AccessRules
```

Grant access to a floor through an access rule:

```http
POST /entity?q=entity={floor-guid},AccessRules@{access-rule-guid}
```

Read both door sides and their current side-specific access configuration:

```http
GET /entity?q=entity={door-guid},DoorSideIn,DoorSideOut
```

### Working with floors and unlock schedules

Create an empty schedule record:

```http
POST /entity?q=entity=NewEntity(Schedule),Name={name},Guid
```

This creates the schedule entity itself, but not a full working coverage definition. For most access-control workflows, use an existing schedule.

Attach a floor to an elevator:

```http
POST /entity?q=entity={elevator-guid},AddFloor({floor-guid})
```

Add an unlock schedule to a door:

```http
POST /entity?q=entity={door-guid},UnlockSchedules@{schedule-guid}
```

Add an unlock schedule to a floor:

```http
POST /entity?q=entity={floor-guid},UnlockSchedules@{schedule-guid}
```

Search a floor by name when you already know the floor name:

```http
GET /report/EntityConfiguration?q=EntityTypes@AccessPoint,Name={floor-name},NameSearchMode=Is,PageSize=10,ReturnFields@Name@EntityType@EntitySubType
```

Check whether a schedule covers a specific time:

```http
GET /entity?q=entity={schedule-guid},IsTimeCovered({date-time})
```

Read the current coverage and twilight support of a schedule:

```http
GET /entity?q=entity={schedule-guid},Coverage,SupportTwilightCoverage
```

Reset a schedule to an empty coverage:

```http
POST /entity?q=entity={schedule-guid},Reset()
```

### Working with live access-control actions

Momentarily unlock a door:

```http
POST /action?q=UnlockDoor({door-guid})
```

Perform the same momentary unlock using the alternate action name:

```http
POST /action?q=Open({door-guid})
```

These two actions have the same behavior. Use whichever name is clearer for your integration. This guide prefers `UnlockDoor(...)`.

Turn the buzzer off on a door:

```http
POST /action?q=SetBuzzerState({door-guid},false)
```

Forgive antipassback for a cardholder:

```http
POST /action?q=ForgiveAntipassback({cardholder-guid})
```

Other operational access-control actions that are often relevant in integrations include:

* `OverrideLockingScheduleOnDoor({door-guid},{unlock},{start-time},{end-time})`
* `OverrideLockingScheduleOnFloor({elevator-guid},{floor-guid},{unlock},{all-floors},{start-time},{end-time})`
* `ModifyPeopleCount({area-guid},{cardholder-guid},true|false)`
* `ResetPeopleCount({area-guid})`
