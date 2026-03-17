# Working with macros

A macro in Security Center is an entity that contains C# code. Macros run server-side and can automate tasks, react to events, or integrate with external systems. The Web SDK lets you query, create, publish, start, stop, and monitor macros through REST endpoints.

## Querying macros

### List all macros

```http
GET /report/EntityConfiguration?q=EntityTypes@Macro,Page=1,PageSize=100
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Guid": "{macro-guid-1}"
      },
      {
        "Guid": "{macro-guid-2}"
      }
    ]
  }
}
```

### Get macro properties

```http
GET /entity?q=entity={macro-guid},Name,SourceCode,IsDraft,RunningState,DefaultParameters
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Name": "MyMacro",
      "SourceCode": "using Genetec.Sdk.Scripting;\npublic sealed class myMacro : UserMacro\n{\n    public override void Execute()\n    {\n        // macro logic here\n    }\n    protected override void CleanUp() { }\n}",
      "IsDraft": false,
      "RunningState": "Running",
      "DefaultParameters": []
    }
  }
}
```

**Available fields:**
- `Name` - Macro name
- `SourceCode` - The C# source code
- `IsDraft` - When `true`, the macro cannot be executed
- `RunningState` - Current state: `Running`, `NotRunning`, or `Warning`
- `DefaultParameters` - Array of default parameter values for the macro's execution context

## Creating macros

### Create a macro

```http
POST /entity?q=entity=NewEntity(Macro),Name=MyMacro,Guid
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Guid": "{new-macro-guid}"
    }
  }
}
```

The macro is created with default source code. Use `SetSourceCode` to replace it.

### Set source code

```http
POST /entity?q=entity={macro-guid},SetSourceCode({url-encoded-source-code})
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

**Notes:**
- The source code must be URL-encoded
- The macro is compiled when the source code is set, unless the macro is in draft mode. Draft macros store the source without compiling; compilation occurs when the macro is published.
- If compilation fails, the call returns an error
- Only administrators can set macro source code

### Create a macro with source code

You can combine creation and source code in a single request:

```http
POST /entity?q=entity=NewEntity(Macro),Name=MyMacro,SetSourceCode({url-encoded-source-code}),Guid
```

## Draft and publish

A macro in draft state cannot be executed. Use `SetMacroToDraft` and `PublishMacro` to toggle the draft state.

### Set a macro to draft

```http
POST /entity?q=entity={macro-guid},SetMacroToDraft()
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

This sets `IsDraft` to `true`. Only administrators can set macros to draft.

### Publish a macro

```http
POST /entity?q=entity={macro-guid},PublishMacro()
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

This sets `IsDraft` to `false` and recompiles the source code. If compilation fails, the call returns an error.

## Starting macros

Both methods start the macro using its default parameters. The Web SDK does not support passing custom parameter values at execution time or changing default parameter values. Configure default parameters through Config Tool or the Platform SDK.

### Using the action endpoint

```http
POST /action?q=StartMacro({macro-guid})
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": []
  }
}
```

This starts the macro but does not return the execution ID. To get the execution ID, use `/activemacrosdetails` after starting the macro, or use the `Execute()` method instead.

### Using the Execute method

```http
POST /entity?q=entity={macro-guid},Execute()
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Execute": "{execution-id}"
    }
  }
}
```

This starts the macro and returns the execution ID in the response. Use this execution ID to stop the specific instance.

**Notes:**
- The same macro can have multiple instances running at the same time
- Each instance gets a unique execution ID

## Stopping macros

There are two ways to stop a running macro instance. Both require the execution ID, not the macro entity GUID.

### Using the action endpoint

```http
POST /action?q=StopMacro({execution-id})
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": []
  }
}
```

### Using the AbortInstance method

```http
POST /entity?q=entity={macro-guid},AbortInstance({execution-id})
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

Unlike `StopMacro`, `AbortInstance` is called on the macro entity and requires both the macro GUID and the execution ID.

**Notes:**
- Get execution IDs from `/activemacrosdetails` or from the `Execute()` response
- Both methods stop the same execution instance

## Monitoring running macros

### List running macro GUIDs

```http
GET /activemacros
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      "{macro-guid-1}"
    ]
  }
}
```

The result is an empty array when no macros are running. If the same macro has multiple instances running, its GUID appears once per instance.

### List running macro details

```http
GET /activemacrosdetails
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Entity": "{macro-guid}",
        "ExecutionId": "{execution-id}",
        "Instigator": "{user-guid}",
        "StartTime": "2026-03-14T06:05:48.5880352Z"
      }
    ]
  }
}
```

**Response fields:**
- **Entity** - The GUID of the macro entity
- **ExecutionId** - The unique identifier for this execution instance
- **Instigator** - The GUID of the user who started the macro
- **StartTime** - The UTC timestamp of when the macro started

The result is an empty array when no macros are running.

## Macro assembly references

Retrieve the list of assembly references configured for macro compilation in system configuration:

```http
GET /entity?q=entity=00000000-0000-0000-0000-000000000007,GetMacroAssemblyReferences()
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "GetMacroAssemblyReferences": []
    }
  }
}
```

**Notes:**
- The entity `00000000-0000-0000-0000-000000000007` is the system configuration entity
- Returns an array of assembly reference strings configured for macro compilation

## See also

- [Actions](web-sdk-actions#macro-control) - StartMacro and StopMacro action reference
- [Entity Operations](web-sdk-entity-operations) - Creating and managing entities
- [Referencing Entities](web-sdk-referencing-entities) - Entity discovery and querying
