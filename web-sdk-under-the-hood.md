# Understanding Web SDK internals

This guide explains how the Web SDK interprets `q=` requests, which SDK operations these requests support, and the limits of the query syntax.

## How the Web SDK works

The Web SDK exposes Security Center over HTTP. Some routes provide fixed REST operations, and some routes accept a `q=` query string that is split into top-level filters and resolved against a specific route target.

### Architecture overview

```mermaid
flowchart TB
    A[HTTP Client] --> B[Web SDK REST API]
    B --> C[Platform SDK<br/>Genetec.Sdk.dll]
    C --> D[Security Center Directory]
```

Key point: `/entity?q=...` is the broadest `q=` route, but it does not expose every SDK member automatically. A request succeeds only when the target member is available through the route, the supplied values can be converted to the expected types, and the caller has the required permissions.

### What this means for you

If you know which SDK members the target object exposes, you can often predict what a `q=` request can do:

- SDK property: property read or write.
- SDK method: method call.
- SDK collection: add, remove, clear, or index access.
- SDK nested object: dot notation access.

The main limits are:

- Each `q=` route targets a specific object type or workflow.
- Not every parameter type can be created from a query string.
- Permissions and SDK validation still apply after the query is parsed.

## How `q=` endpoints map to SDK objects

`q=` endpoints do not all behave the same way. Each one resolves the query against a different target.

### Endpoints that accept `q=`

These routes accept a `q=` query string and resolve it against route-specific targets:

| Web SDK endpoint | Verb | Target | Behavior |
|------------------|------|--------|----------|
| `/entity?q=...` | `GET` or `POST` | Current entity selected by the query | Reads and writes entity members, collections, and nested objects. On write requests, the route opens one SDK transaction for the whole request. |
| `/alarm?q=...` | `GET` | `AlarmManager` | Calls alarm-manager methods. Some method results are returned under fixed keys such as `alarminstanceid`, `Acknowledged`, and `IsActive`. |
| `/action?q=...` | `POST` | `ActionManager` | Calls action-manager methods and returns any non-null results. |
| `/report/{reportType}?q=...` | `GET` | Report query created for `reportType` | Creates the report query, applies the filters from `q=`, launches the query, and optionally projects entity fields through `ReturnFields@...`. |
| `/incident?q=...` | `GET` or `PUT` | Incident workflow | Creates or loads incidents, applies filters to the current incident, and sends incidents as they are completed. |

### Common direct endpoints

These routes do not use the generic member-access pattern from `q=`:

| Web SDK endpoint | Purpose |
|------------------|---------|
| `/activealarms` | Return the active alarm list |
| `/activemacros` | Return the running macro list |
| `/customEntityType/*` | Manage custom entity types |
| `/customField/{entityId}/{name}` | Read or write one custom-field value |
| `/customField/{entity-type}/{name}/{dataType}/{defaultValue}` | Create a custom-field definition |
| `/customField/{entity-type}/{name}` | Delete a custom-field definition |
| `/entity/{guid}` | Return the full entity payload |
| `/entity/exists/{guid}` | Check whether an entity exists |
| `/events/*` | Subscribe, unsubscribe, and raise events |
| `/licenseItemUsage` | Query license usage |
| `/tasks/*` | Execute saved tasks |

### How `q=` requests are processed

The controller first splits `q=` on top-level commas. Commas inside method calls, constructor calls, and collection literals stay inside the same filter, so values such as `SetTimeRange(2025-01-01T00:00:00Z,2025-01-02T00:00:00Z)` and `{guid-1,guid-2}` are not broken apart.

The Web SDK interprets each filter as a property read, property assignment, collection operation, or method call, and resolves it against the current route target.

At a high level, each `q=` route:

1. Chooses the route-specific target object or workflow.
2. Splits the query into top-level comma-delimited filters.
3. Resolves each filter against the current object as a property read, property set, collection update, or method call.
4. Serializes the response according to the `Accept` header.

The route-specific differences matter:

- `/entity` requires the query to select an entity before other filters are applied.
- `/alarm` forwards each filter sequentially to `AlarmManager` and returns some method results under fixed keys.
- `/action` forwards each filter sequentially to `ActionManager` and returns the non-null method results.
- `/report` creates the selected report query object, applies the filters, then executes the query once.
- `/incident` supports the `NewIncident` keyword and `GetIncident(...)` in addition to member access on the current incident.

### Examples

#### Alarm

```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-entity-guid})
```

SDK equivalent:
```csharp
Engine.AlarmManager.TriggerAlarm(alarmGuid, sourceEntityGuid);
```

#### Action

```http
POST /action?q=StartMacro({macro-guid})
```

SDK equivalent:
```csharp
Engine.ActionManager.StartMacro(macroGuid);
```

#### Report

```http
GET /report/CardholderConfiguration?q=FirstName=John,Page=1,PageSize=10
```

SDK equivalent:
```csharp
var query = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);
query.FirstName = "John";
query.Page = 1;
query.PageSize = 10;
QueryCompletedEventArgs args = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
```

### Discovering supported members

To determine which members a `q=` route supports:

1. Identify the route target.
2. Identify the corresponding SDK type.
3. Use the type's member names and signatures when building the query.

## Understanding the SDK entity model

Security Center entities such as cardholders, doors, cameras, alarms, schedules, and maps are represented as SDK classes.

### Entity hierarchy

All entities inherit from a common base `Entity` class:

```mermaid
flowchart TB
    Entity[Entity<br/>base class]
    Entity --> Cardholder
    Entity --> Door
    Entity --> Camera
    Entity --> Credential
    Entity --> Schedule
    Entity --> Alarm
    Entity --> Area
    Entity --> More[... additional entity types]
```

### Entity components

Each entity type has:

1. Properties, such as `Cardholder.FirstName`, `Door.IsLocked`, and `Camera.IsOnline`.
2. Methods, such as `Cardholder.SetAccessPermissionLevel()` and `Door.DoorSideIn.AddCamera()`.
3. Collections, such as `Cardholder.Credentials`, `Door.UnlockSchedules`, and `Cardholder.Groups`.
4. Nested objects, such as `Cardholder.Status`, `Door.DoorForced`, and `Door.DoorHeld`.

### Discovering entity members

To discover the members available for a specific entity:

1. Call `GET /entity/{guid}` to confirm the entity type.
2. Look up the matching SDK class in the SDK reference.
3. Use those property and method names in `/entity?q=...`.

## Dynamic property and method access

The Web SDK resolves member names from the query string at runtime.

### Property access

SDK property names are matched case-insensitively:

```http
# All of these read the same property
GET /entity?q=entity={guid},Name
GET /entity?q=entity={guid},name
GET /entity?q=entity={guid},NAME
```

Use the SDK's original casing in documentation and examples, even though the lookup is case-insensitive.

### Custom fields

Custom fields can be read and written through `/entity?q=...`, but they are not resolved the same way as SDK properties.

```http
# Read custom fields
GET /entity?q=entity={cardholder-guid},FirstName,LastName,BuildingCode,Department

# Update custom fields
POST /entity?q=entity={cardholder-guid},BuildingCode=B-101,Department=Engineering
```

When the current object is an entity, the Web SDK checks for a matching custom field before it checks the entity's properties.

> [!IMPORTANT]
> If a custom field name matches an SDK property name on the same entity type, the custom field takes precedence for both reads and writes.

Example:

```http
# If the entity has a custom field named Name and also the SDK property Name
GET /entity?q=entity={guid},Name
```

That request resolves to the custom field, not to the SDK property.

Other points:

- Custom fields are matched by exact name and entity type.
- The supported custom-field value types are `Text`, `Numeric`, `Boolean`, `DateTime`, `Decimal`, `Image`, `Entity`, and `Date`.
- Inside `q=`, an unwrapped member name is limited to letters, digits, underscores, and the dot that starts nested-member navigation. Characters such as `@`, `[`, and `{` carry their own meaning in the query syntax.
- Wrapping a name in braces lifts that restriction, so `{Employee Badge Number}` resolves as a single member name. A comma inside braces belongs to the name rather than separating two filters.
- A name containing `=` is the exception: it can be read through `q=` but not written. Use the dedicated `/customField/...` routes to write it.

### Dot notation for nested properties

Access nested object properties using dot notation:

```http
# Access nested Status object properties
GET /entity?q=entity={cardholder-guid},Status.ActivationDate,Status.ExpirationDate

# Access nested door-property objects
GET /entity?q=entity={door-guid},DoorForced.IsActive,DoorHeld.TriggerTime
```

The Web SDK resolves each path segment from left to right. On a write, if an intermediate object is `null` and its type supports default construction, the Web SDK creates the object, assigns it to the parent property, and continues down the path.

If the intermediate type cannot be created or cannot be assigned back to the parent property, the write fails.

### Method invocation

Method names are matched case-insensitively, and only public methods exposed on the current target object are considered.

An entity method can be called when:

- The method name resolves on the current target object.
- The supplied values can be converted to the required parameter types.
- The caller has permission to perform the operation.
- The SDK accepts the operation at runtime.

Examples:

```http
# Cardholder.SetAccessPermissionLevel(int level)
POST /entity?q=entity={cardholder-guid},SetAccessPermissionLevel(5)

# Door.DoorSideIn.AddCamera(Guid cameraGuid)
POST /entity?q=entity={door-guid},DoorSideIn.AddCamera({camera-guid})
```

### Method matching

When a method has multiple overloads, supply arguments that unambiguously identify the intended overload:

- Method names are matched case-insensitively.
- Arguments are bound positionally.
- The supplied values must convert cleanly to the expected parameter types.
- Optional trailing parameters with default values can be omitted.

If more than one overload could fit, simplify the call or test it directly against a live system.

If no method matches the supplied arguments, the Web SDK returns an error such as:

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Could not call method MethodName from MethodName(arg1,arg2). Error: No method matches the parameters."
    }
  }
}
```

### Positional parameters

Method and constructor arguments are bound **positionally**, not by name. Supply arguments in the same order as the SDK method signature.

```http
# Correct - positional arguments in SDK parameter order
POST /entity?q=entity={cardholder-guid},SetAccessPermissionLevel(5)
```

> [!WARNING]
> Named parameter syntax (for example, `SetAccessPermissionLevel(level=5)`) is **not supported**. The token `level=5` is treated as a literal argument value, not as a named parameter, so methods expecting non-string types usually fail.

### Constructing object arguments

Some SDK methods accept parameters that are SDK class instances rather than simple values. Pass these using constructor syntax directly inside the method call parentheses:

```http
POST /entity?q=entity={map-guid},Add(CameraMapObject(){LinkedEntity={camera-guid},Latitude=45.5,Longitude=103.8})
```

Supply the class name with constructor arguments, followed by an optional property initializer in braces. The constructed object is then passed to the target property or method.

Constructor arguments follow the same positional rules as method arguments.

Examples keep initializer braces and commas unencoded for readability. Replace placeholders such as `{camera-guid}` with real values.

### Parameter type limitations

Not all SDK methods are callable through the Web SDK. A method call can succeed only when every argument can be created from the query string.

The Web SDK converts each argument to the required parameter type. Supported conversions include scalar values, GUID and entity references, collection literals, and constructor expressions for SDK classes.

Examples of supported parameter types:

| Parameter type | Example |
|------|---------|
| Primitives (`int`, `bool`, `string`, `double`) | `SetAccessPermissionLevel(5)` |
| `System.Guid` | `Remove({map-object-id})` |
| `System.TimeSpan` | `ActivationMode=RelativeDeactivation(30.00:00:00)` |
| Enums | `Add(TextBlockMapObject(){Text=Hello,TextAlignment=Left})` |
| SDK classes with public constructors | `Add(CameraMapObject(){LinkedEntity={camera-guid},Latitude=45.5,Longitude=103.8})` |
| `List<Guid>` as a single collection literal | `SetParkingZoneRules({guid-1,guid-2})` |

For collection-valued method parameters, pass the entire list as one argument. `SetParkingZoneRules({guid-1},{guid-2})` is a two-argument call, not a single `List<Guid>` argument.

You can supply primitives, enums, `Guid`, `DateTime`, `TimeSpan`, entity references, collection literals, and SDK classes that you can construct directly in the query.

Important constraints:

| Limitation | Reason |
|------|--------|
| Most interface parameters | The Web SDK cannot determine which concrete type to instantiate |
| Abstract class parameters | The Web SDK cannot instantiate an abstract type |
| Types without a simple scalar form or accessible constructor path | The Web SDK cannot create the value directly from the query |

Treat interface-typed or abstract parameters as unsupported unless you already have a tested request for that exact method.

When the target SDK member expects an entity value, use a GUID or `LogicalId(...)` expression.

To determine whether a method is callable:

1. Check the method signature in the SDK reference.
2. Confirm that each parameter can be supplied as a scalar, entity reference, constructor expression, collection literal, or custom-field filter.
3. Treat interface, abstract, or unsupported parameter types as not callable through `q=`.
4. Test the request against a live system, because permissions and SDK business rules are enforced after binding.

## Working with collections

Collection updates are driven by the first control character that follows the collection name.

### Collection operations

| Operation | Syntax | Notes |
|-----------|--------|-------|
| Add | `Collection@item` | Calls `Add(...)` on the collection |
| Remove by value | `Collection-item` | Calls `Remove(...)` on the collection |
| Remove by index | `Collection-[0]` | Calls `RemoveAt(...)` on the collection |
| Clear | `Collection*` | Calls `Clear()` on the collection |
| Read by index | `Collection[0]` | Calls the collection indexer |

Multiple collection actions can be chained in one filter. For example, a mutable schedule collection can be cleared and repopulated in separate requests:

```http
# Add one item
POST /entity?q=entity={door-guid},UnlockSchedules@{schedule-guid}

# Add multiple items
POST /entity?q=entity={door-guid},UnlockSchedules@{guid1}@{guid2}

# Remove by value
POST /entity?q=entity={door-guid},UnlockSchedules-{schedule-guid}

# Remove by index
POST /entity?q=entity={door-guid},UnlockSchedules-[0]

# Clear the collection
POST /entity?q=entity={door-guid},UnlockSchedules*
```

These operators are not universal. Each one depends on a specific collection capability:

- `@item` requires an `Add(...)` method.
- `-item` requires a `Remove(...)` method.
- `-[0]` requires a `RemoveAt(int)` method.
- `*` requires a `Clear()` method.
- `[0]` requires an integer indexer.

The supported operations depend on the declared collection type:

| Declared collection type | `@item` | `-item` | `-[0]` | `*` | `[0]` | Notes |
|---------------------------|---------|---------|--------|-----|-------|-------|
| `EntityCollection` and its subclasses | Yes | Yes | Yes | Yes | Yes | Mutable indexed `Guid` collections. Representative members: `Door.UnlockSchedules`, `Cardholder.Credentials`, `Cardholder.Groups`. |
| `IList<T>`, `List<T>`, `Collection<T>`, `ObservableCollection<T>` | Yes | Yes | Yes | Yes | Yes | Mutable indexed collections. Collection operators (`@`, `-`, `*`) only work when the getter returns a live reference to the backing collection (for example, `AccessRule.Members : ObservableCollection<Guid>`). When the getter returns a copy, use `=` with list literal syntax instead (see below). |
| `ICollection<T>` | Yes | Yes | No | Yes | No | Supports adding, removing, and clearing items, but not numeric indexing. Mutation requires a writable collection and a getter that returns the backing collection. Common on query objects such as `ParkingZones`, `SourceIds`, and `CustomFields`. |
| `ReadOnlyCollection<T>` | No | No | No | No | Yes | Read-only but indexed. Representative member: `Map.MapObjects : ReadOnlyCollection<MapObject>`. |
| `IReadOnlyCollection<T>` | No | No | No | No | No | Read-only and not numerically indexed. Representative members: `Cardholder.Parents`, `CardholderGroup.Children`. |
| `IEnumerable<T>` | No | No | No | No | No | Supports enumeration only. Representative members: `User.PrivateTasks`, `User.PublicTasks`. |
| Other concrete collection classes | Depends | Depends | Depends | Depends | Depends | A concrete class does not get special treatment just because it is concrete. `BehaviorCollection`, for example, is not a general mutable indexed collection. |

These rules assume the supplied value can be converted to the collection item type. GUID collections are usually straightforward. Object collections may require constructor syntax or dedicated entity methods instead of a raw scalar value.

A method parameter typed as a supported collection or dictionary type is supplied as a single literal. For example, a method taking `List<Guid>` accepts `{guid-1,guid-2}` as one argument. See [Type system and conversions](#type-system-and-conversions) for the supported types.

A dictionary-typed property or method parameter uses nested `{key,value}` groups, one per entry:

```http
POST /entity?q=entity={camera-guid},CloudStreamingUrls={{Key1,Value1},{Key2,Value2}}
```

The `{key:value}` form is not valid for a dictionary literal and fails to parse. Use the nested `{key,value}` groups instead.

### Index access

Index access is zero-based:

```http
GET /entity?q=entity={door-guid},UnlockSchedules[0]
GET /entity?q=entity={map-guid},MapObjects[0]
```

The return type depends on the collection type:

- `EntityCollection`-derived collections store `Guid` values. `CredentialCollection` and `UnlockScheduleCollection` both derive from `EntityCollection`, so `Credentials[0]` or `UnlockSchedules[0]` returns a `Guid`.
- Object collections return the indexed object itself. For example, `Map.MapObjects` is a `ReadOnlyCollection<MapObject>`, so `MapObjects[0]` returns a map object.
- Plain `ICollection<T>`, `IReadOnlyCollection<T>`, and `IEnumerable<T>` should not be treated as numerically indexable just because they contain multiple items.

If the indexed item is an object, you can keep navigating:

```http
GET /entity?q=entity={map-guid},MapObjects[0].Latitude
```

### Get-only versus read/write collection properties

For collection properties, the presence of a setter is not the main rule.

The collection object returned by the getter decides the behavior:

- A get-only property can still support collection updates when it returns a mutable collection instance. That is why `UnlockSchedules`, `Credentials`, and `Groups` work with collection operators even though those properties do not have setters.
- A get-only property remains read-only when the returned type is read-only. `MapObjects`, `Parents`, and `Children` stay read-only for that reason.
- A settable property does not become indexable or fully mutable just because it has a setter. The collection type still determines which operators are valid.
- When a settable collection property returns a copy from its getter, collection operators (`@`, `-`, `*`) mutate the copy and the changes are lost. Use the `=` operator with list literal syntax to replace the entire collection through the setter:

```http
POST /entity?q=entity={alarm-guid},AttachedEntities={guid1,guid2,guid3}
```

`Alarm.AttachedEntities : IList<Guid>` is the most common example. The `@` operator appears to succeed but the added value does not persist. Use `=` with the `{value1,value2}` list syntax instead.

### When the property is read-only but the entity still exposes methods

Some entities expose a read-only collection property and separate methods for modifying the underlying relationship.

`Map.MapObjects` is the clearest example:

- `MapObjects[0]` and `MapObjects[0].Latitude` are valid reads.
- To add or remove map objects, use the owning `Map` methods such as `Add(...)`, `Update(...)`, and `Remove(...)`, not collection operators on `MapObjects`.

When a collection property is read-only, always check whether the entity exposes dedicated methods for the same concept.

## Advanced query features

Beyond basic property access, the Web SDK can also construct SDK objects inline.

### Object construction

Use constructor syntax when the target property or method parameter expects an SDK class with a compatible public constructor:

```http
# Create RelativeDeactivation object for Cardholder.ActivationMode
POST /entity?q=entity={cardholder-guid},ActivationMode=RelativeDeactivation(30.00:00:00)
```

You can use a simple type name such as `RelativeDeactivation` or a fully qualified name such as `Genetec.Sdk.Entities.Activation.RelativeDeactivation`.

If the simple name does not resolve cleanly, use the fully qualified name.

### Property initialization syntax

Use curly braces after the constructor when you need to set additional properties on the object you are creating.

```text
ClassName(constructorArg1,constructorArg2){PropertyName1=value1,PropertyName2=value2}
```

```http
POST /entity?q=entity={map-guid},Add(TextBlockMapObject(){Text=Lobby,TextAlignment=Left,Latitude=45.5,Longitude=103.8})
```

The same `{Property=value}` pattern works after a default constructor or a constructor with arguments.

The Web SDK applies this pattern in this order:

1. Constructor called: `new ClassName(arg1, arg2)`
2. Properties set: `PropertyName1 = value1`, `PropertyName2 = value2`
3. Object passed to the target property or method

### Nested type syntax

SDK classes can contain nested type definitions. Access nested types using the `+` operator:

```text
OuterClassName+NestedClassName(arguments)
```

A real example is the `Mask` value on `VideoMotion`, which uses the nested type `MotionQuery.MotionMask`:

```text
Genetec.Sdk.Queries.Video.MotionQuery+MotionMask(2,2,true)
```

Fully qualified nested types work the same way. The Web SDK resolves the outer type first, then the nested type.

When constructing raw URLs manually, encode `+` as `%2B`. In query strings, an unencoded `+` is commonly interpreted as a space before the Web SDK parses the request.

## Type system and conversions

The Web SDK converts query string values to the expected SDK types automatically. Common supported conversions include:

### Common conversion rules

| SDK type | Query string format | Example |
|----------|-------------------|---------|
| `string` | Plain text | `Name=John Doe` |
| `int`, `uint`, `long` | Numeric | `AccessPermissionLevel=5` |
| `bool` | true/false (case-insensitive) | `IsEnabled=true` |
| `Guid` | GUID or `LogicalId(...)` | `OwnerId={guid}` or `OwnerId=LogicalId(Cardholder,42)` |
| `DateTime` | Server culture, invariant culture, or supported exact formats | `ActivationDate=2025-01-15T00:00:00Z` |
| `TimeSpan` | hh:mm:ss or days.hh:mm:ss | `Duration=01:30:00` or `Duration=2.00:00:00` |
| `Enum` | Enum name or numeric value | `DoorForced.BuzzerBehavior=SuppressReaderBuzzer` |
| `Image` and `byte[]` | Base64 text | `Picture=iVBORw0KGgoAAAANSUhEUgAAAAUA...` |
| `Color` | Four `;`-separated ARGB bytes | `Color=255;0;0;255` |
| `IPAddress` | IP address text | `Address=192.168.1.10` |
| `PhysicalAddress` | MAC address text | `Mac=00-1A-2B-3C-4D-5E` |
| `XElement` | XML text | `Data=<root/>` |
| `TimeZoneInfo` | Serialized time zone | `TimeZone=...` |
| `IPartitionSupport` | Entity GUID of a partition-supporting entity | `Partition={guid}` |
| Entity-typed parameter | Entity GUID or `LogicalId(...)` | `Owner={guid}` |

A method parameter that is typed as `IEngine` or `Engine` is supplied automatically from the active session. You do not need to pass a value for it.

`DateTime` parsing has one limit: time-only strings such as `06:43:22` are rejected to avoid ambiguous matches with `TimeSpan`.

### Character escaping in values

Escape only the characters that would otherwise change how the query is split.

Use these rules:

- Escape a comma with `\,` when it is part of one literal value and would otherwise split top-level filters or method arguments.
- In a simple property assignment after `=`, characters such as `@` and parentheses usually do not need backslash escaping.
- Do not over-escape commas that are already inside balanced parentheses or braces. Those commas are already treated as part of nested content.
- URL-encode transport-sensitive characters such as spaces, `+`, braces, and non-ASCII text when you build raw URLs manually.

> [!WARNING]
> A leading `-` in a non-string property value is a known limitation. In some `q=` requests, the Web SDK does not treat it as a negative sign.
>
> For example, `Latitude=-45.5` can fail instead of setting a negative latitude. Do not assume `Property=-value` is safe for direct non-string property assignments unless you have tested that exact request on your target version.

The HTTP layer URL-decodes query parameters before the Web SDK parses them. To include a literal comma in a value, encode a backslash before the comma. For example, `Incident%5C%2C%20text` is decoded to `Incident\\, text`, which stores `Incident, text`.

Backslash escaping works inside method arguments as well as property values.

```http
# Escape commas in descriptions
POST /entity?q=entity={guid},Description=First\,Second\,Third

# In a simple property assignment, @ is part of the value
POST /entity?q=entity={cardholder-guid},EmailAddress=john.doe@example.com

# Encode transport-sensitive characters such as spaces and +
POST /entity?q=entity={guid},Description=Calculate:%20(x%2By)*z

# Collection syntax still uses @ structurally
POST /entity?q=entity={door-guid},UnlockSchedules@{guid1}@{guid2}

# Base64 for images
POST /entity?q=entity={guid},Picture=iVBORw0KGgoAAAANSUhEUgAAAAUA...
```

The distinction is position: `@` is structural immediately after a collection name, but inside `Property=value` it is treated as part of the value.

Use URL encoding for transport-level characters such as spaces, braces, `+`, or non-ASCII characters. Use Base64 for image and byte-array values.

For complete escaping rules and examples, see [Character escaping](web-sdk-entity-operations#character-escaping).

### GUID resolution

GUIDs can be specified in multiple formats:

```http
# Direct GUID
entity=12345678-1234-1234-1234-123456789abc

# GUID with braces
entity={12345678-1234-1234-1234-123456789abc}

# LogicalId (resolved to GUID)
entity=LogicalId(Cardholder,42)
```

The `LogicalId(...)` form is `LogicalId(EntityType, logicalId)`.

### Enum values

Enums can be specified by name or by numeric value:

```http
# DoorForcedBehavior enum
POST /entity?q=entity={door-guid},DoorForced.BuzzerBehavior=SuppressReaderBuzzer

# TextAlignment enum inside an object initializer
POST /entity?q=entity={map-guid},Add(TextBlockMapObject(){Text=Lobby,TextAlignment=Left,Latitude=45.5,Longitude=103.8})
```

Prefer enum names in documentation and requests. Numeric values can parse, but named values are clearer and less error-prone, and undefined numeric values can still fail later in SDK business logic.

### Image and binary data

For `Image` and `byte[]` values, the Web SDK expects Base64 text.

You can supply that Base64 text either directly in the query string or in a multipart body.

The token name is arbitrary, but it must match the multipart part name exactly.

```http
POST /entity?q=entity={cardholder-guid},Picture=$photo
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="$photo"
Content-Type: text/plain

[base64 image text]
------WebKitFormBoundary--
```

The multipart part name must match the token from the query string, including the leading `$`.

## Response serialization formats

The Web SDK recognizes four `Accept` media types for modern and legacy JSON and XML response formats.

| Accept header | Strategy | Content type returned | Notes |
|---------------|----------|-----------------------|-------|
| `text/json` | Modern JSON | `text/json` | Uses the current JSON response format. |
| `text/xml` | Modern XML | `text/xml` | Uses the current XML response format. |
| `application/jsonrequest` | Legacy JSON | `application/jsonrequest` | Uses the legacy serializer and legacy field names. |
| `application/xml` | Legacy XML | `application/xml` | Uses the legacy XML serializer. |
| `*/*` or no recognized media type | Legacy XML fallback | `application/xml` | This is the fallback path when no recognized type is selected. |

### How format selection works

The Web SDK reads the `Accept` media types in order and uses the last recognized format in that sequence. If nothing matches, it falls back to the legacy XML format.

That means two things:

- `Accept: text/json` is the clearest choice for new clients because it selects the modern JSON format directly.
- If you send multiple recognized media types, a later recognized value in that enumeration can override an earlier one.

### Modern response envelope

Modern JSON and modern XML use the same response envelope. The JSON form looks like this:

```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Name": "Lobby Door"
    }
  }
}
```

`Rsp` can contain these members:

- `Status`
- `Result`
- `ObsoletedMembers`

`Result` and `ObsoletedMembers` are omitted when they are `null`.

Handled errors are also wrapped in `Rsp`. The error message is not a top-level `Rsp.Message` field. It is serialized inside `Rsp.Result`:

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Must supply entity query."
    }
  }
}
```

Modern XML is produced from the same `Rsp` payload and is wrapped in a `WebSdk` root node:

```xml
<WebSdk>
  <Rsp>
    <Status>Ok</Status>
    <Result>
      <Name>Lobby Door</Name>
    </Result>
  </Rsp>
</WebSdk>
```

### Legacy response formats

Legacy response formats differ from modern response formats in field names and XML structure.

- Legacy JSON uses lowercase names such as `rsp`, `status`, and `result`.
- Legacy XML uses an `rsp` root element with the status stored as an attribute, for example `<rsp status="Ok">...</rsp>`.

Use the legacy formats only when you need compatibility with an older client that requires them.

### Checking success and failure

For the routes covered in this article, handled failures usually return HTTP `200 OK` with `Rsp.Status = "Fail"`. Check `Rsp.Status` instead of relying on the HTTP status code alone.

`Rsp.Status` can be:

- `Ok`
- `Partial`
- `Fail`
- `TooManyResults`

`Partial` and `TooManyResults` are produced by report queries.

## Request scope

Only the `/entity` route opens a Platform SDK transaction for the whole request.

| Endpoint | Request transaction | Behavior |
|----------|---------------------|----------|
| `/entity` | Yes | Creates one SDK transaction for the request, commits it on success, and rolls it back if the request fails. |
| `/alarm` | No | Splits `q=` into method calls and executes them sequentially on `AlarmManager`. |
| `/action` | No | Splits `q=` into method calls and executes them sequentially on `ActionManager`. |
| `/report/{report-type}` | No | Builds a report query, applies filters, launches it once, and serializes the result. |
| `/incident` | No generic request transaction | Creates or loads incidents sequentially and sends each completed incident before continuing. |

### What `/entity` guarantees

Use `POST` for property assignments, collection updates, and entity creation.

`GET /entity?q=...` can still execute methods, but it cannot assign properties, modify collections, or create entities.

A single `/entity` request is one SDK transaction, even when it contains multiple `entity=` segments or creates a new entity and then initializes it.

```http
POST /entity?q=entity={guid},Name=NewName,Description=NewDesc
POST /entity?q=entity={guid-1},Name=Name1,entity={guid-2},Name=Name2
POST /entity?q=entity=NewEntity(Cardholder),FirstName=John,LastName=Doe
```

If any operation in that request fails, the route returns a failure response and rolls back the active transaction. When the failure comes from an inner SDK exception, the message is wrapped as `Transaction Failed: ...`.

### What the other routes do not guarantee

The manager-style routes do not open a transaction around the request.

For `/alarm` and `/action`, earlier method calls are not undone if a later method call fails.

For `/incident`, each completed incident is sent before the request moves on to the next one. If a later step fails, any incident that was already sent is not rolled back.

For `/report/{report-type}`, report results can return `Ok`, `Partial`, or `TooManyResults`.

### Failure responses

A failed transactional `/entity` request is serialized like any other handled exception:

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "Message": "Transaction Failed: ..."
    }
  }
}
```

A failed `/alarm`, `/action`, or `/incident` request also returns `Rsp.Status = "Fail"`, but earlier side effects from the same request may already have happened.

## Discovering entity capabilities

To discover what an entity supports, read the entity and look up its members in the SDK class reference.

### Starting from the entity

Use these routes first:

```http
GET /entity/basic/{id}
GET /entity/{id}
GET /entity?q=entity={id},MemberName
```

`/entity/{id}` gives you the full serialized entity. `/entity/basic/{id}` returns only the properties declared on the base `Entity` type, wrapped under an `Entity` object. A targeted `q=` read is useful once you already know the member name you want to test.

Inside `q=`, entity references are resolved in two stages: the resolver first tries to parse a GUID, and if that does not match, it looks for `LogicalId(EntityType,number)` and resolves it through `SdkEngine.GetEntity(entityType, logicalId)`. The `EntityType` token in `LogicalId(...)` is case-insensitive.

### Matching names to the SDK

Once you know the entity type, confirm the public member names in the SDK class reference.

Look there for:

- The entity class name that matches `EntityType`
- Public property names
- Public method names
- Parameter order and parameter types
- Enum values
- Nested object types

For reports, `ReturnFields` is narrower than full `q=` parsing. Each requested field must be either a direct entity property name or a custom field name. Dot notation is not supported there.

### Patterns worth watching for

Some patterns come up often when you move between the SDK and `q=`:

- Collection members derived from `EntityCollection` usually expose GUID values when you index them or enumerate them through `q=`.
- Nested component objects such as `DoorForced`, `DoorHeld`, and entity-specific `Status` objects can be traversed with dot notation.
- Manager routes such as `/alarm` and `/action` use public manager method names, not entity method names.

### Safe exploration

`GET /entity/{id}` and `GET /entity/basic/{id}` are the safest discovery calls because they do not depend on guessing a method signature.

`GET /entity?q=entity={id},MemberName` is the next step when you want to confirm how a specific member behaves in a `q=` request.

## Example request patterns

These examples use SDK members. Whether the requests succeed depends on your privileges, your entity configuration, and the objects that exist in your directory.

### Creating and configuring a cardholder

Use one `/entity` request for creation and simple property initialization:

```http
POST /entity?q=entity=NewEntity(Cardholder),FirstName=John,LastName=Doe,EmailAddress=john.doe@example.com
```

Then call the cardholder method that sets the access permission level:

```http
POST /entity?q=entity={cardholder-guid},SetAccessPermissionLevel(5)
```

Then add the cardholder to one or more groups through the `Groups` collection:

```http
POST /entity?q=entity={cardholder-guid},Groups@{group-guid-1}@{group-guid-2}
```

To upload a picture, target the `Picture` property with a multipart token:

```http
POST /entity?q=entity={cardholder-guid},Picture=$photo
```

The multipart body must contain a part named `$photo`, and the part value must be the Base64 text of the image.

### Updating door unlock schedules

Clear the collection:

```http
POST /entity?q=entity={door-guid},UnlockSchedules*
```

Add schedule GUIDs:

```http
POST /entity?q=entity={door-guid},UnlockSchedules@{schedule-guid-1}@{schedule-guid-2}
```

Verify the collection and a few direct properties:

```http
GET /entity?q=entity={door-guid},UnlockSchedules,IsLocked,DoorType
```

Read a single indexed value:

```http
GET /entity?q=entity={door-guid},UnlockSchedules[0]
```

For `UnlockSchedules`, the indexed value is a schedule GUID, not a `Schedule` entity.

### Batching multiple entities in one request

You can switch targets by repeating `entity=` inside one `/entity` request. On `/entity`, those operations still share the same transaction.

```http
POST /entity?q=entity={door-guid-1},AccessPermissionLevel=3,entity={door-guid-2},AccessPermissionLevel=3,entity={door-guid-3},AccessPermissionLevel=3
GET /entity?q=entity={camera-guid-1},IsOnline,RecordingState,entity={camera-guid-2},IsOnline,RecordingState,entity={camera-guid-3},IsOnline,RecordingState
```

### Calling multiple methods on the same entity

You can include multiple `AddMember(...)` calls in a single request, separated by commas, without repeating `entity=` when all calls target the same entity. These two forms are equivalent:

```http
POST /entity?q=entity={partition-guid},AddMember({entity-guid-1}),AddMember({entity-guid-2}),AddMember({entity-guid-3})
```

```http
POST /entity?q=entity={partition-guid},AddMember({entity-guid-1}),entity={partition-guid},AddMember({entity-guid-2}),entity={partition-guid},AddMember({entity-guid-3})
```

Both produce the same result. The first form is shorter because all calls target the same entity. Calls are processed in order, so later calls can depend on earlier ones.

## See also

- [Getting started with Security Center Web SDK](web-sdk-getting-started): Authentication, your first API call, and Web SDK role setup.
- [Reference](web-sdk-reference): Well-known GUIDs, card format identifiers, and enumerations.
- [The /report endpoint](web-sdk-reports): The `/report` endpoint and report query filters.
