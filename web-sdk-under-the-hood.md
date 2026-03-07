# Understanding Web SDK internals

For developers who want to understand how the Web SDK architecture works and how to leverage its full capabilities.

## How the Web SDK Works

The Web SDK is an **HTTP API** that exposes Security Center entities and operations. Under the hood, it provides direct access to the **Genetec .NET SDK** entity model.

### Architecture Overview

```mermaid
flowchart TB
    A[HTTP Client] --> B[Web SDK REST API]
    B --> C[Platform SDK<br/>Genetec.Sdk.dll]
    C --> D[Security Center Directory]
```

**Key principle:** Any property or method available on a Genetec SDK entity can be accessed through the Web SDK using the `q=` query syntax.

### What This Means for You

If you understand the Platform SDK entity model, you automatically understand what's possible with the Web SDK:

- **SDK Property** → Web SDK field read/write
- **SDK Method** → Web SDK method execution
- **SDK Collection** → Web SDK collection operations
- **SDK Nested Property** → Web SDK dot notation access

---

## Web SDK Endpoints Map to SDK Classes

The Web SDK exposes multiple HTTP endpoints. Some endpoints use reflection to invoke methods and properties on SDK classes, while others have direct implementations.

### Endpoints Using Reflection (`q=` parameter)

These endpoints use **reflection** to dynamically invoke SDK methods and properties:

| Web SDK Endpoint | Maps To | Reflection Target | Purpose |
|------------------|---------|-------------------|---------|
| `/entity?q=...` | Entity classes | Entity properties/methods | Access entity properties, methods, and collections |
| `/alarm?q=...` | `Engine.AlarmManager` | AlarmManager methods | Trigger alarms, acknowledge, query alarm state |
| `/action?q=...` | `Engine.ActionManager` | ActionManager methods | Execute actions and macros |
| `/report/{reportType}?q=...` | `Engine.ReportManager` | ReportQuery object | Execute reports with filters and pagination |
| `/incident?q=...` | `Engine.IncidentManager` | Custom logic + IncidentManager | Create and manage incidents (see note below) |

**Note on `/incident` endpoint:**
The incident endpoint uses `Engine.IncidentManager` but implements **custom workflow logic** for incident creation and management. It's not pure reflection like the other endpoints - it has specialized handling for the `NewIncident` keyword and transaction management.

### Endpoints WITHOUT Reflection (Direct Implementation)

These endpoints have **direct implementations** and do NOT use the `q=` reflection pattern:

| Web SDK Endpoint | Purpose |
|------------------|---------|
| `/customField/{entityId}/{name}` | Get/set custom field values directly |
| `/customField/{type}/{name}/{dataType}/{defaultValue}` | Create/delete custom field definitions |
| `/events/*` | Event streaming, subscriptions, event raising |
| `/customEntityType/*` | Custom entity type management |
| `/tasks/*` | Execute saved tasks |
| `/activealarms` | Get list of active alarms |
| `/activemacros` | Get running macros |
| `/licenseItemUsage` | Query license usage |
| `/entity/{guid}` | Get complete entity data (no `q=`) |
| `/entity/exists/{guid}` | Check entity existence |

**Key Difference:**
- **Reflection-based endpoints** (`q=` parameter) → Dynamic method/property resolution from query string
- **Direct implementation endpoints** → Fixed REST endpoints with predefined behavior

### Understanding the Pattern

**All endpoints with `q=` parameters work the same way:**

1. The Web SDK parses the `q=` query string
2. It uses reflection to resolve method/property names on the target SDK class
3. It executes the operations on the SDK class instance
4. It returns the results as JSON/XML

**Example: Alarm Endpoint**

```http
GET /alarm?q=TriggerAlarm({alarm-guid},{source-entity-guid})
```

This maps to:
```csharp
// SDK equivalent
Engine.AlarmManager.TriggerAlarm(alarmGuid, sourceEntityGuid);
```

**Example: Action Endpoint**

```http
POST /action?q=StartMacro({macro-guid})
```

This maps to:
```csharp
// SDK equivalent
Engine.ActionManager.StartMacro(macroGuid);
```

**Example: Report Endpoint**

```http
GET /report/CardholderConfiguration?q=FirstName=John,Page=1,PageSize=10
```

This maps to:
```csharp
// SDK equivalent
var query = (CardholderConfigurationQuery)engine.ReportManager.CreateReportQuery(ReportType.CardholderConfiguration);
query.FirstName = "John";
query.Page = 1;
query.PageSize = 10;
QueryCompletedEventArgs args = await Task.Factory.FromAsync(query.BeginQuery, query.EndQuery, null);
```

### Why This Matters

**Discoverability:**
- If you know the SDK class (e.g., `Engine.AlarmManager`), you know what methods are available via the Web SDK
- Check the [SDK Class Reference](https://developer.genetec.com) for method signatures and parameters
- The Web SDK automatically handles parameter parsing and type conversion

**Consistency:**
- All `q=` endpoints follow the same reflection-based pattern
- Method names, parameter names, and return types match the SDK
- Case-insensitive property/method name matching

**SDK-First Design:**
- The Web SDK is a thin HTTP wrapper over the Platform SDK
- No Web SDK-specific abstractions or renamed methods
- Direct access to SDK functionality

**Limited Exposure:**
- **NOT all SDK managers are exposed** - only `AlarmManager`, `ActionManager`, `IncidentManager`, and `ReportManager`
- Other managers (like `LoginManager`, `TransactionManager`, `SecurityManager`, etc.) are not directly accessible via reflection endpoints
- Entity operations provide the primary interface to the SDK - manager endpoints supplement specific workflows

### Discovering Available Operations

**For each endpoint type:**

1. **Entity operations** - Refer to individual entity class documentation
   - Example: `Genetec.Sdk.Entities.Cardholder` class

2. **Alarm operations** - Refer to `Genetec.Sdk.Workflows.AlarmManager` class
   - Example: `TriggerAlarm()`, `AcknowledgeAlarm()`, `ForceAlarm()`

3. **Action operations** - Refer to `Genetec.Sdk.Workflows.ActionManager` class
   - Example: `StartMacro()`, `StopMacro()`, `ExecuteActionPlan()`, `UnlockDoor()`

4. **Incident operations** - Refer to `Genetec.Sdk.Workflows.IncidentManager` class
   - Example: `CreateIncident()`, `GetIncident()`, `SendIncident()`

5. **Report operations** - Refer to `Genetec.Sdk.Workflows.IReportManager` interface
   - Example: `CreateReportQuery()`, report types and filter parameters

**Access the SDK documentation:**
- Navigate to [Genetec SDK Class Reference](https://developer.genetec.com)
- Search for the class or interface name
- Review available methods, parameters, and return types

---

## Understanding the Genetec SDK Entity Model

All Security Center entities (Cardholder, Door, Camera, Alarm, etc.) are represented as classes in the Genetec .NET SDK.

### Entity Hierarchy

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
    Entity --> More[... 50+ entity types]
```

### Entity Components

Each entity type has:

1. **Properties** - Data fields
   - Example: `Cardholder.FirstName`, `Door.IsLocked`, `Camera.IsOnline`

2. **Methods** - Operations
   - Example: `Cardholder.SetAccessPermissionLevel()`, `Door.DoorSideIn.AddCamera()`

3. **Collections** - Related entities
   - Example: `Cardholder.Credentials`, `Door.UnlockSchedules`, `Schedule.AccessRules`

4. **Nested Objects** - Complex properties
   - Example: `Cardholder.Status`, `Door.DoorForced`, `Door.DoorHeld`

### Exploring the Entity Model

**To discover all available properties, methods, and collections for each entity type:**

**[Genetec SDK Class Reference](https://developer.genetec.com)**

The Class Reference provides complete documentation for:
- All entity types
- Property names and types
- Method signatures
- Collection types
- Nested object structures

---

## Dynamic Property and Method Access

The Web SDK uses the entity model to **dynamically** resolve property and method names from your queries.

### Property Access is Case-Insensitive

Property and method names are matched **case-insensitively**:

```http
# All of these work (but use proper casing for clarity):
GET /entity?q=entity={guid},Name
GET /entity?q=entity={guid},name
GET /entity?q=entity={guid},NAME
```

**Best practice:** Use exact property casing as defined in the SDK Class Reference.

### Custom Fields

Custom fields are treated **exactly like regular properties** by the Web SDK. You don't need special syntax, just use the custom field name.

```http
# Read custom fields
GET /entity?q=entity={cardholder-guid},FirstName,LastName,BuildingCode,Department

# Update custom fields
POST /entity?q=entity={cardholder-guid},BuildingCode=B-101,Department=Engineering
```

**Property Resolution Order:**

When you reference a property name, the Web SDK resolves it in this order:

1. **Custom fields** - Checked FIRST by matching name + entity type
2. **SDK properties** - Checked if no custom field matches
3. **Error** - If neither custom field nor SDK property found

> [!IMPORTANT]
> Custom fields take precedence over SDK properties. If a custom field name matches an SDK property name, the custom field wins.

**Example:**
```http
# If entity has custom field "Name" AND SDK property "Name"
GET /entity?q=entity={guid},Name
# Returns: Custom field value (not SDK property)
```

**Best practice:** Avoid naming custom fields the same as SDK properties to prevent confusion.

**How it works:**
1. Check if a custom field with that name exists for the entity type
2. If found, read/write the custom field value with automatic type conversion
3. If not found, try to resolve as an SDK property
4. If neither found, return error

**Custom field types supported:**
- String
- Integer
- Boolean
- DateTime
- Decimal
- Entity references (GUID)
- Time

**Naming restrictions for `q=` syntax:**
Custom field names can only contain: **letters, digits, underscores, and dots** (`\w` and `.`).

- ✅ Valid: `BuildingCode`, `Employee_ID`, `Group.SubField`
- ❌ Invalid: `Building Code` (space), `Cost-Center` (hyphen), `Field@Name` (@ symbol)

> [!NOTE]
> The dedicated `/customField/` API endpoints support any character via URL encoding, but the `q=` query syntax is limited by regex pattern matching.

### Dot Notation for Nested Properties

Access nested object properties using dot notation:

```http
# Access nested Status object properties
GET /entity?q=entity={cardholder-guid},Status.ActivationDate,Status.ExpirationDate

# Access nested DoorForced properties
GET /entity?q=entity={door-guid},DoorForced.Enabled,DoorForced.Duration
```

**How it works:** The Web SDK navigates the object graph, accessing each property in sequence.

### Method Invocation

Any public method on an entity can be invoked:

```http
# Cardholder.SetAccessPermissionLevel(int level)
POST /entity?q=entity={cardholder-guid},SetAccessPermissionLevel(5)

# Door.DoorSideIn.AddCamera(Guid cameraGuid)
POST /entity?q=entity={door-guid},DoorSideIn.AddCamera({camera-guid})
```

**Method resolution:** The Web SDK automatically selects the best-matching method based on parameter count and types.

#### Method Resolution Priority

When multiple method overloads exist with the same name, the Web SDK selects the best match using this priority order:

**1. Parameter Count Match**
- Methods with parameter counts matching the query are tried first
- Methods with more parameters are prioritized over methods with fewer parameters
- Default parameters are automatically filled if not provided in the query

**Example:**
```csharp
// SDK has these overloads:
public void UpdateSchedule(TimeSpan duration)
public void UpdateSchedule(TimeSpan duration, bool enabled)
public void UpdateSchedule(TimeSpan duration, bool enabled, string name)
```

```http
# Query provides 2 parameters
POST /entity?q=entity={guid},UpdateSchedule(01:00:00,true)
# Resolves to: UpdateSchedule(TimeSpan duration, bool enabled)

# Query provides 1 parameter (second has default value)
POST /entity?q=entity={guid},UpdateSchedule(01:00:00)
# Resolves to: UpdateSchedule(TimeSpan duration) if it exists
# OR UpdateSchedule(TimeSpan duration, bool enabled = default) if first doesn't exist
```

**2. Type Specificity**
- When parameter counts are equal, methods with specific parameter types are preferred over generic types
- Non-string parameters (GUID, DateTime, int, enum, etc.) are considered more specific than string parameters
- The Web SDK attempts type conversion and selects methods where conversion succeeds

**Example:**
```csharp
// SDK has these overloads:
public void AssignRole(Guid roleGuid)
public void AssignRole(string roleName)
```

```http
# Query provides a GUID
POST /entity?q=entity={guid},AssignRole({12345678-1234-1234-1234-123456789abc})
# Resolves to: AssignRole(Guid roleGuid) - more specific type match

# Query provides a string
POST /entity?q=entity={guid},AssignRole(Admin Role)
# Resolves to: AssignRole(string roleName)
```

**3. Default Parameters**
- Methods with optional parameters (default values) can be called with fewer arguments
- Missing arguments are automatically filled with their default values
- The Web SDK tries all possible parameter combinations from most parameters to fewest

**Example:**
```csharp
// SDK method with defaults:
public void Configure(bool enabled = true, int timeout = 30, string mode = "Auto")
```

```http
# All parameters provided
POST /entity?q=entity={guid},Configure(false,60,Manual)
# Calls: Configure(enabled: false, timeout: 60, mode: "Manual")

# Only first parameter provided
POST /entity?q=entity={guid},Configure(false)
# Calls: Configure(enabled: false, timeout: 30, mode: "Auto")

# No parameters provided
POST /entity?q=entity={guid},Configure()
# Calls: Configure(enabled: true, timeout: 30, mode: "Auto")
```

**4. Case-Insensitive Matching**
- Method names are matched case-insensitively
- `SetAccessPermissionLevel`, `setaccesspermissionlevel`, and `SETACCESSPERMISSIONLEVEL` all resolve to the same method

**Resolution Failure:**
If no method matches the provided parameters, the Web SDK returns an error:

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

### Positional Parameters Only

Method and constructor arguments are bound **positionally**, not by name. Supply arguments in the same order as the SDK method signature.

```http
# Correct - positional arguments in SDK parameter order
POST /entity?q=entity={cardholder-guid},SetAccessPermissionLevel(5)
```

> [!WARNING]
> Named parameter syntax (for example, `SetAccessPermissionLevel(level=5)`) is **not supported**. The token `level=5` is treated as a literal argument value, not as a named parameter, so methods expecting non-string types usually fail.

### Constructing method parameters

Some SDK methods accept parameters that are SDK class instances rather than simple values. Pass these using constructor syntax directly inside the method call parentheses:

```http
POST /entity?q=entity=<map-guid>,Add(CameraMapObject(){LinkedEntity=<camera-guid>,Latitude=45.5,Longitude=103.8})
```

The Web SDK resolves the class name, matches a public constructor, instantiates the object, and then applies the trailing property initializer before passing it to the method. Constructor arguments follow the same rules as method arguments: positional order and type coercion apply.

For classes with parameterless constructors, property initialization is often the simplest way to populate the object after construction. See [Property Initialization Syntax](#property-initialization-syntax) for details.

The Web SDK parser understands `{...}` initializer syntax directly. When constructing raw URLs manually, percent-encode reserved query characters such as `{`, `}`, `,`, and `+`, or use an HTTP client that encodes them automatically.

When a method parameter expects an SDK helper class such as `MapObject` or `PtzPriority`, pass an instance using constructor syntax. Raw scalar values work only when the SDK member itself expects that scalar type.

### Parameter type limitations

Not all SDK methods are callable through the Web SDK. The reflection layer can bind values only when the parameter type can be resolved from the request.

Common supported binding paths:

| Binding path | Example |
|------|---------|
| Primitives (`int`, `bool`, `string`, `double`) | `SetAccessPermissionLevel(5)` |
| `System.Guid` | `Remove(<map-object-id>)` |
| `System.TimeSpan` | `ActivationMode=RelativeDeactivation(30.00:00:00)` |
| Enums | `Add(TextBlockMapObject(){Text=Hello,TextAlignment=Left})` |
| SDK classes with public constructors | `Add(CameraMapObject(){LinkedEntity=<camera-guid>,Latitude=45.5,Longitude=103.8})` |
| `List<Guid>` as a single collection literal | `SetParkingZoneRules({<guid1>,<guid2>})` |

Additional built-in converters also exist for types such as `Guid`, `DateTime`, `TimeSpan`, `IPAddress`, `Color`, and several collection types. Check the SDK surface you are calling to confirm the target member actually accepts that type.

Important constraints:

| Limitation | Reason |
|------|--------|
| Interface parameters without a concrete type | The reflection layer cannot instantiate an interface |
| Abstract class parameters | The reflection layer cannot instantiate an abstract class |
| Types without a public constructor or registered converter | The reflection layer has no way to create the value from the request |

Entity and entity-subclass parameters are resolved from GUIDs or `LogicalId(...)` expressions when the target SDK member expects an entity type.

To determine whether a method is callable:

1. Check the method signature in the SDK reference or source code
2. Confirm that each parameter can be bound through a built-in converter, entity resolution, or constructor syntax
3. If a parameter is an interface, an abstract class, or a type without a usable constructor or converter, the call is not supported
4. Test the request against a live system to confirm. Permission checks, entity state, and business rules are applied after binding.

---

## Working with Collections

Collections in the SDK (like `UnlockSchedules`, `Credentials`, `AccessRules`) implement standard .NET collection interfaces, enabling rich manipulation through the Web SDK.

### Collection Types

Common collection types in the SDK:
- `Collection<Guid>` - Collection of entity GUIDs
- `ReadOnlyCollection<Guid>` - Read-only GUID collection
- `CredentialCollection` - Specialized credential collection
- `UnlockScheduleCollection` - Specialized schedule collection

### Collection Operations

The Web SDK supports these operations on collections:

| Operation | Syntax | SDK Equivalent |
|-----------|--------|----------------|
| **Add** | `Collection@item` | `Collection.Add(item)` |
| **Remove** | `Collection-item` | `Collection.Remove(item)` |
| **Clear** | `Collection*` | `Collection.Clear()` |
| **Index Access** | `Collection[0]` | `Collection[0]` |

### Adding to Collections

```http
# Add single schedule to Door.UnlockSchedules
POST /entity?q=entity={door-guid},UnlockSchedules@{schedule-guid}

# Add multiple schedules
POST /entity?q=entity={door-guid},UnlockSchedules@{guid1}@{guid2}@{guid3}
```

**SDK mapping:** Calls `UnlockSchedules.Add()` for each GUID.

### Removing from Collections

```http
# Remove schedule from Door.UnlockSchedules
POST /entity?q=entity={door-guid},UnlockSchedules-{schedule-guid}

# Remove multiple schedules
POST /entity?q=entity={door-guid},UnlockSchedules-{guid1}-{guid2}
```

**SDK mapping:** Calls `UnlockSchedules.Remove()` for each GUID.

### Clearing Collections

```http
# Clear all schedules from Door.UnlockSchedules
POST /entity?q=entity={door-guid},UnlockSchedules*
```

**SDK mapping:** Calls `UnlockSchedules.Clear()`.

### Collection Index Access

Access individual items by zero-based index:

```http
# Get first credential from Cardholder.Credentials
GET /entity?q=entity={cardholder-guid},Credentials[0]

# Get first credential's name
GET /entity?q=entity={cardholder-guid},Credentials[0].Name
```

**SDK mapping:** Accesses collection indexer `Credentials[0]`, then navigates to properties.

### Read-Only Collections

Some collections are read-only and provide specialized methods:

```http
# Cardholder.AccessRules is read-only - cannot use @ operator
# Instead, manage access rules through AccessRule entities

# Door.Areas is read-only - managed by Area entities
GET /entity?q=entity={door-guid},Areas
```

**To identify read-only collections:** Check the SDK Class Reference for property types. Collections typed as `IReadOnlyCollection<T>` or `ReadOnlyCollection<T>` are read-only.

---

## Advanced Query Features

Beyond basic property access, the Web SDK supports advanced features that leverage the SDK's type system.

### Object Construction

Create SDK objects inline using constructor syntax:

```http
# Create RelativeDeactivation object for Cardholder.ActivationMode
POST /entity?q=entity={cardholder-guid},ActivationMode=RelativeDeactivation(30.00:00:00)
```

**How it works:** The Web SDK instantiates the SDK class `RelativeDeactivation` with the provided constructor arguments.

**Namespace resolution:** You can use simple names (like `RelativeDeactivation`) or fully-qualified names (`Genetec.Sdk.Entities.Activation.RelativeDeactivation`).

### Property Initialization Syntax

For objects requiring both constructor arguments and property initialization, use curly braces after the constructor:

**Syntax:**
```
ClassName(constructorArg1,constructorArg2){PropertyName1=value1,PropertyName2=value2}
```

**Example:**
```http
# Create object via constructor, then set properties
POST /entity?q=entity={guid},PropertyName=ClassName(arg1,arg2){PropertyName1=value1,PropertyName2=value2}
```

**Execution order:**
1. Constructor called: `new ClassName(arg1, arg2)`
2. Properties set: `PropertyName1 = value1`, `PropertyName2 = value2`
3. Object assigned to entity property

> [!NOTE]
> This pattern is rarely needed because most SDK objects use constructor-only syntax.

### Nested Type Syntax

SDK classes can contain nested type definitions. Access nested types using the `+` operator:

**Syntax:**
```
OuterClassName+NestedClassName(arguments)
```

**Pattern:**
```
PropertyName=OuterClass%2BNestedClass(arguments)
PropertyName=Namespace.OuterClass%2BNestedClass(arguments)
```

**Fully-qualified nested types** work the same way. The Web SDK resolves the base type first, then the nested type.

**Why the `+` operator:**
- In C#, nested types are referenced as `OuterClass.NestedClass`
- In URLs, dots have special meaning in the query syntax (property navigation)
- The `+` operator explicitly indicates a nested type reference

When constructing raw URLs manually, encode `+` as `%2B`. Many HTTP clients treat an unencoded `+` in the query string as a space before the Web SDK parser sees it.

**Combined with property initialization:**
```
PropertyName=OuterClass%2BNestedClass(arguments){PropertyName=value}
```

---

## Type System and Conversions

The Web SDK automatically converts between HTTP string values and SDK types using a prioritized resolution process.

### Type Resolution Order

When converting a string value to a property type, the Web SDK attempts conversions in this specific order:

1. **Predefined Type Converters** - Common SDK types (GUID, DateTime, TimeSpan, Image, collections, etc.)
2. **Credential Format** - Special handling for credential data formats
3. **Enum Values** - All SDK enum types (case-insensitive name matching)
4. **Entity References** - Entity GUIDs and LogicalId resolution
5. **Value Type Fallback** - Generic conversion for remaining value types (int, decimal, etc.)

**Why this matters:**
- The first matching conversion wins
- More specific types are tried before generic fallbacks
- Understanding the order helps debug conversion issues

**Example:**
```http
# String "5" converting to property of type CardholderState (enum)
POST /entity?q=entity={guid},State=5
```
- Step 1: Not a predefined type (5 is not a GUID, DateTime, etc.) → Skip
- Step 2: Not credential format → Skip
- Step 3: Try enum conversion → Success! (5 maps to enum value)
- Steps 4-5: Not reached

### Supported Type Conversions

| SDK Type | Query String Format | Example |
|----------|-------------------|---------|
| `string` | Plain text | `Name=John Doe` |
| `int`, `uint`, `long` | Numeric | `AccessPermissionLevel=5` |
| `bool` | true/false (case-insensitive) | `IsEnabled=true` |
| `Guid` | GUID or LogicalId | `OwnerId={guid}` or `OwnerId=LogicalId(User,10)` |
| `DateTime` | ISO 8601 or multiple formats | `ActivationDate=2025-01-15T00:00:00Z` |
| `TimeSpan` | hh:mm:ss or days.hh:mm:ss | `Duration=01:30:00` or `Duration=2.00:00:00` |
| `Enum` | Enum name or numeric value | `State=Active` or `State=5` |
| `Image` | Base64 or multipart | `Picture=$ImageData` |

### Character Escaping in Values

Certain characters have special meaning in the query syntax and must be backslash-escaped when used as literal values.

**Characters requiring backslash escaping:**

| Character | Purpose | When to Escape | Example |
|-----------|---------|----------------|---------|
| `,` (comma) | Parameter separator | Always in values | `Description=fun\,crazy\,cool` |
| `@` (at sign) | Add to collection operator | When used as literal | `Email=user\@example.com` |
| `-` (minus) | Remove from collection operator | When used as literal | `Name=John\-Paul` |
| `*` (asterisk) | Clear collection operator | When used as literal | `Note=Price is 10\*2` |
| `(` `)` (parentheses) | Method call delimiters | When used as literal | `Formula=\(a+b\)*c` |

> [!NOTE]
> **Escaping commas and URL decoding:** The HTTP layer URL-decodes query parameters before the Web SDK parses them. To include a literal comma in a value, encode a backslash before the comma: `Incident%5C%2C%20text` → server receives `Incident\, text` which stores `Incident, text`.

**Important escaping rules:**

1. **Backslash escaping works everywhere** - Including inside method call parentheses (e.g., `SetValue(Hello\,World)` passes `Hello,World` as the argument)
2. **Commas must always be escaped** - Even inside collection braces or complex values
3. **URL encoding for non-Latin characters** - Use percent-encoded Unicode (e.g., `%C2%B0` for degree symbol)
4. **Base64 for binary data** - Images and byte arrays must be Base64-encoded

**Examples:**

```http
# Escape commas in descriptions
POST /entity?q=entity={guid},Description=First\,Second\,Third

# Escape @ in email addresses
POST /entity?q=entity={guid},Emails@admin\@example.com@support\@example.com

# Escape parentheses in formulas
POST /entity?q=entity={guid},Note=Calculate: \(x+y\)*z

# URL encode special characters
POST /entity?q=entity={guid},Temperature=25%C2%B0C

# Base64 for images
POST /entity?q=entity={guid},Picture=iVBORw0KGgoAAAANSUhEUgAAAAUA...
```

**Escaping context:**
- **Backslash escaping** applies to query control characters (`,`, `@`, `-`, `*`, `(`, `)`) in both property values and method arguments
- **URL encoding** is an HTTP transport concern handled before the Web SDK parser sees the string. Use it for non-ASCII characters and characters that are not allowed in URLs (such as `{`, `}`, and spaces)
- **Binary data**: Always use Base64 encoding

**See also:** [Character Escaping](web-sdk-entity-operations#character-escaping) in the Entity Operations guide for complete escaping rules and examples.

### GUID Resolution

GUIDs can be specified in multiple formats:

```http
# Direct GUID
entity=12345678-1234-1234-1234-123456789abc

# GUID with braces
entity={12345678-1234-1234-1234-123456789abc}

# LogicalId (resolved to GUID)
entity=LogicalId(Cardholder,42)
```

**LogicalId resolution:** The Web SDK queries the SDK to resolve `LogicalId(EntityType, ID)` to the corresponding entity GUID.

### Enum Values

Enums are specified by name (case-insensitive):

```http
# CardholderState enum
POST /entity?q=entity={cardholder-guid},State=Active

# AccessPointSide enum
POST /entity?q=entity={guid},Side=Alpha
```

**Refer to SDK documentation** for valid enum values for each property.

### Image and Binary Data

For large binary data (images, files), use multipart form encoding:

```http
POST /entity?q=entity={cardholder-guid},Picture=$ImageData
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="ImageData"

[binary image data]
------WebKitFormBoundary--
```

**Prefix with `$`:** Indicates the value is in the multipart body, not the query string.

**SDK mapping:** The binary data is converted to the appropriate SDK type (e.g., `System.Drawing.Image` for `Cardholder.Picture`).

---

## Response Serialization Formats

The Web SDK supports multiple serialization formats for responses. The format is controlled by the `Accept` HTTP header.

### Available Formats

| Accept Header | Format | Performance | Recommendation |
|--------------|--------|-------------|----------------|
| `text/json` | JSON | **Fastest** | ✅ **Always use this** |
| `application/jsonrequest` | JSON (legacy) | Slower | Legacy compatibility only |
| `text/xml` | XML | Slower | When XML is required |
| `application/xml` | XML (legacy) | Slower | Legacy compatibility only |
| `*/*` or omitted | XML (default) | Slower | ❌ **Avoid** - use explicit format |

### Format Selection Logic

The Web SDK determines the response format based on the `Accept` header:

1. **`text/json`** → Modern JSON serialization (fastest)
2. **`application/jsonrequest`** → Legacy JSON serialization (Security Center 5.7 and earlier)
3. **`text/xml`** → Modern XML serialization
4. **`application/xml`** → Legacy XML serialization
5. **`*/*` or missing** → Defaults to XML (slowest)

### JSON vs XML Performance

**JSON is significantly faster** than XML for several reasons:

- **Serialization speed**: JSON serializer is optimized for performance
- **Payload size**: JSON produces smaller response bodies
- **Parsing efficiency**: JSON is faster to parse on the client side
- **Network transfer**: Smaller payloads reduce bandwidth usage

**Performance comparison** (typical entity read):
- JSON (`text/json`): ~5-10ms serialization
- XML (`text/xml`): ~15-30ms serialization
- **Impact multiplies** with large responses (reports, batch operations)

### Best Practice: Always Use JSON

**Always include this header in your requests:**

```http
Accept: text/json
```

**Why this matters:**
- 2-3x faster response serialization
- Smaller response payload (30-50% reduction)
- Better client-side parsing performance
- Modern standard for REST APIs

**Example requests:**

```bash
# Good - Explicit JSON format
curl -X GET "https://server:4590/WebSdk/entity?q=entity={guid},Name,Description" \
  -H "Authorization: Basic [credentials]" \
  -H "Accept: text/json"

# Bad - Defaults to XML (slower)
curl -X GET "https://server:4590/WebSdk/entity?q=entity={guid},Name,Description" \
  -H "Authorization: Basic [credentials]"
```

### JSON Response Structure

All JSON responses follow this structure:

```json
{
  "Rsp": {
    "Status": "Ok|Fail|TooManyResults",
    "Result": { /* response data */ },
    "Message": "Optional error message"
  }
}
```

**Status values:**
- `Ok` - Operation succeeded
- `Fail` - Operation failed (see `Message` field)
- `TooManyResults` - Query exceeded result limit (entity configuration queries support pagination; activity reports require query refinement)

### XML Response Structure

XML responses have equivalent structure:

```xml
<WebSdk>
  <Rsp>
    <Status>Ok</Status>
    <Result>
      <!-- response data -->
    </Result>
  </Rsp>
</WebSdk>
```

**When to use XML:**
- Legacy integrations requiring XML
- Systems that cannot parse JSON
- Specific tooling that expects XML

**In all other cases, use JSON.**

---

## Transactional Behavior

Transactional behavior varies by endpoint. Understanding which operations are atomic is critical for data integrity.

### Transaction Support by Endpoint

| Endpoint | Transactional | Behavior |
|----------|---------------|----------|
| `/entity` | ✅ **YES** | All operations in the request are atomic - all succeed or all fail |
| `/alarm` | ❌ **NO** | Each alarm operation executes independently |
| `/action` | ❌ **NO** | Each action executes independently |
| `/report` | ❌ **NO** | Report queries are atomic by nature (single operation) |
| `/incident` | ✅ **YES** | Each incident creation/update is atomic |

### Entity Endpoint - Full Transaction Support

The `/entity` endpoint wraps all operations in a Platform SDK transaction.

**Request lifecycle:**

```mermaid
flowchart TB
    A[1. HTTP Request received] --> B[2. Transaction started]
    B --> C[3. Parse query string]
    C --> D[4. Execute all operations sequentially]
    D --> E{All succeed?}
    E -->|Yes| F[Commit transaction]
    E -->|No| G[Rollback transaction]
```

### Atomicity Guarantees (Entity Endpoint Only)

**Single entity, multiple updates:**
```http
POST /entity?q=entity={guid},Name=NewName,Description=NewDesc,IsEnabled=true
```
- All three property updates execute in one transaction
- If `IsEnabled=true` fails, `Name` and `Description` are rolled back
- **Result:** Entity is unchanged (no partial update)

**Multiple entities:**
```http
POST /entity?q=entity={guid1},Name=Name1,entity={guid2},Name=Name2,entity={guid3},Name=Name3
```
- All three entity updates in one transaction
- If `entity={guid3}` operation fails, changes to `entity={guid1}` and `entity={guid2}` are rolled back
- **Result:** None of the entities are modified

**Entity creation with initialization:**
```http
POST /entity?q=entity=NewEntity(Cardholder),FirstName=John,LastName=Doe,BuildingCode=B-101
```
- Entity creation and all property sets in one transaction
- If `BuildingCode` fails, entity creation is rolled back
- **Result:** Entity is NOT created in the directory

### Transaction Benefits (Entity Endpoint)

1. **Data consistency** - No partial updates in the directory
2. **Rollback safety** - Failed operations don't leave corrupt data
3. **Referential integrity** - Entity relationships remain valid
4. **No manual cleanup** - Automatic rollback on any error

### Non-Transactional Endpoints

**Alarm, Action, and Report endpoints do NOT use transactions:**

```http
# Each alarm operation is independent
POST /alarm?q=TriggerAlarm({alarm1},{source}),TriggerAlarm({alarm2},{source})
```
- First `TriggerAlarm` executes
- Second `TriggerAlarm` executes
- If second fails, first alarm is already triggered (no rollback)

```http
# Each action is independent
POST /action?q=UnlockDoor({door1}),UnlockDoor({door2}),UnlockDoor({door3})
```
- Doors unlock sequentially
- If third fails, first two doors remain unlocked (no rollback)

**Why no transactions?**
- These operations interact with physical hardware and external systems
- Rollback is not meaningful (can't "un-trigger" an alarm or "re-lock" a door that was unlocked)
- Each operation is designed to be independent

### Incident Endpoint - Per-Operation Atomicity

```http
POST /incident?q=entity=NewIncident,Title=Security Breach,Priority=1
```
- Each incident creation/update is atomic
- Multiple incidents in one request are processed independently
- If one incident fails, others may still succeed

### Error Handling

**Entity endpoint (transactional):**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Message": "Transaction Failed: Property 'BuildingCode' validation failed"
  }
}
```
> [!IMPORTANT]
> NO changes from the request are saved. The entire request is rolled back.

**Non-transactional endpoints:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Message": "Failed to trigger alarm {guid2}"
  }
}
```
> [!IMPORTANT]
> Previous operations in the request may have already executed successfully.

### Best Practices

**For critical multi-step operations:**
- Use `/entity` endpoint when you need all-or-nothing behavior
- Group related updates in a single `/entity` request
- Verify results before proceeding to next step

**For independent operations:**
- Use `/alarm`, `/action` endpoints for hardware control
- Handle partial failures gracefully
- Don't rely on rollback behavior

**For batch operations:**
- Consider whether atomicity is required
- If updates must succeed together, use `/entity`
- If updates are independent, non-transactional endpoints may be acceptable

---

## Discovering Entity Capabilities

### How to Find Available Properties and Methods

**Step 1:** Identify the entity type
```http
GET /entity/{guid}
```
Response includes `"EntityType": "Cardholder"`

**Step 2:** Look up the entity in the SDK Class Reference
- Navigate to **[Genetec SDK Class Reference](https://developer.genetec.com)**
- Find the entity class (e.g., `Genetec.Sdk.Entities.Cardholder`)
- Browse properties, methods, and collections

**Step 3:** Use the property/method in your query
```http
GET /entity?q=entity={guid},PropertyName
POST /entity?q=entity={guid},MethodName(args)
```

### Common Entity Patterns

Most entities follow these patterns:

**Status and State:**
- Many entities have `Status`, `State`, or `IsOnline` properties
- Example: `Cardholder.Status`, `Door.IsLocked`, `Camera.IsOnline`

**Hierarchical Relationships:**
- `Parents` - Parent entities (read-only collection)
- `Children` - Child entities (read-only collection)
- Example: `Cardholder.Parents` returns cardholder groups

**Activation/Expiration:**
- Entities with lifecycle management have activation properties
- Example: `Cardholder.Status.ActivationDate`, `Credential.ExpirationDate`

**Access Control:**
- Entities in access control have permission-related properties
- Example: `Door.AccessPermissionLevel`, `Cardholder.AccessRules`

### Testing and Experimentation

**Read-only operations are safe:**
```http
# Get all properties from an entity (safe exploration)
GET /entity/{guid}

# Test specific property access
GET /entity?q=entity={guid},PropertyName
```

**Write operations require caution:**
- Test updates on non-production systems first
- Understand property constraints and validation rules
- Check SDK documentation for read-only properties

---

## Example Workflows

### Workflow 1: Creating and Configuring a Cardholder

```http
# Step 1: Create cardholder
POST /entity?q=entity=NewEntity(Cardholder),FirstName=John,LastName=Doe,EmailAddress=john.doe@example.com,Guid

# Response includes new GUID
# Use the GUID for subsequent operations

# Step 2: Set access permission level
POST /entity?q=entity={cardholder-guid},SetAccessPermissionLevel(5)

# Step 3: Add to cardholder groups (via collection)
POST /entity?q=entity={cardholder-guid},Groups@{group-guid-1}@{group-guid-2}

# Step 4: Upload photo (multipart)
POST /entity?q=entity={cardholder-guid},Picture=$PhotoData
Content-Type: multipart/form-data
[multipart body with photo]
```

### Workflow 2: Configuring Door Unlock Schedules

```http
# Step 1: Clear existing unlock schedules
POST /entity?q=entity={door-guid},UnlockSchedules*

# Step 2: Add new schedules
POST /entity?q=entity={door-guid},UnlockSchedules@{schedule-1}@{schedule-2}

# Step 3: Verify configuration
GET /entity?q=entity={door-guid},UnlockSchedules,IsLocked,DoorType

# Step 4: Check first schedule details
GET /entity?q=entity={door-guid},UnlockSchedules[0]
```

### Workflow 3: Batch Operations Across Multiple Entities

```http
# Update multiple doors in single request
POST /entity?q=entity={door-1},AccessPermissionLevel=3,entity={door-2},AccessPermissionLevel=3,entity={door-3},AccessPermissionLevel=3

# Read status from multiple cameras
GET /entity?q=entity={cam-1},IsOnline,RecordingState,entity={cam-2},IsOnline,RecordingState,entity={cam-3},IsOnline,RecordingState
```

---

## See also

- **[Web SDK Getting Started](web-sdk-getting-started)** - Initial setup and authentication
- **[Web SDK Entity Operations](web-sdk-entity-operations)** - Complete query syntax reference
- **[Web SDK Entity Reference](web-sdk-reference)** - Entity-specific documentation
- **[Web SDK Performance Guide](web-sdk-performance-guide)** - Optimization strategies
- **[Genetec SDK Class Reference](https://developer.genetec.com)** - Complete SDK entity documentation
- **[Postman Collection](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN)** - Ready-to-use example requests

---

## Summary

The Web SDK provides HTTP/REST access to select parts of the Genetec SDK entity model and manager classes. Understanding the SDK structure (entities, managers, properties, methods, collections, and types) unlocks the full power of the Web SDK.

**Key Takeaways:**

1. **Reflection-based endpoints** (`q=` parameter):
   - `/entity?q=...` → Entity properties/methods
   - `/alarm?q=...` → `Engine.AlarmManager`
   - `/action?q=...` → `Engine.ActionManager`
   - `/report/{type}?q=...` → `Engine.ReportManager`
   - `/incident?q=...` → `Engine.IncidentManager` (with custom logic)

2. **Direct implementation endpoints** (no reflection):
   - `/customField/*`, `/events/*`, `/tasks/*`, `/entity/{guid}`, etc.
   - Fixed REST patterns with predefined behavior

3. **Limited SDK exposure**:
   - Only specific managers are exposed (`AlarmManager`, `ActionManager`, `IncidentManager`, `ReportManager`)
   - Other SDK managers are not directly accessible
   - Entity operations provide the primary SDK interface

4. **Serialization matters**:
   - Always use `Accept: text/json` for best performance (2-3x faster than XML)
   - JSON produces smaller payloads and faster parsing
   - Default (`*/*`) uses XML (slowest option)

5. **Type conversions are automatic** - The Web SDK handles string-to-type conversion

6. **Transactions on entity endpoint** - The `/entity` endpoint is transactional (all operations succeed or all fail); other endpoints are not

7. **SDK Class Reference is your guide** - Use [developer.genetec.com](https://developer.genetec.com) to discover capabilities

By understanding that the Web SDK is a **selective** reflection-based HTTP interface to the Platform SDK, you can leverage your SDK knowledge to build powerful integrations with Security Center.
