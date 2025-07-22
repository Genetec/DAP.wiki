## Using Debug Methods

The Genetec SDK enables you to define **debug methods**, which can be executed interactively through the Diagnostic Console while your application is running. These are useful for diagnostics, testing, and runtime introspection.

### Requirements

-   Your application must initialize the `DiagnosticServer`
    
-   A `Logger` must exist in the class where debug methods are defined.
    
-   Debug methods can have any access modifier (`public`, `private`, `protected`, etc.).
    
-   Methods can return `string` or `void`.
    
-   If the class contains a static logger, the debug methods must also be `static`.  
    If the class contains an instance logger, the debug methods must be instance methods.
    

### Unique DisplayName per Class

Each debug method **must have a unique `DisplayName` within the same class**.  
Two methods in the same class cannot have the same `DisplayName`.  
However, different classes can define methods with the same `DisplayName`.

Correct:

```csharp
// In ClassA
[DebugMethod(DisplayName = "TestMethod")]
public string TestMethod() { … }

// In ClassB
[DebugMethod(DisplayName = "TestMethod")]
public string TestMethod() { … }
```

Incorrect:

```csharp
// In the same class
[DebugMethod(DisplayName = "Duplicate")]
public string Method1() { … }

[DebugMethod(DisplayName = "Duplicate")]
public string Method2() { … }
```

### Attributes

#### `DebugMethodAttribute`

Marks the method as a debug method with metadata:

Property

Description

`Description`

Description shown in the console.

`DisplayName`

Name shown in the console. Must be unique within the class.

`IsHidden`

If true, hides the method from the list. The method must be invoked by manually entering its DisplayName.

`IsSecured`

If true, restricts invocation to the local machine.

#### `UserCommandAttribute`

Specifies the category under which the method appears in the Diagnostic Console:

```csharp
[UserCommand("MySampleCategory")]

```

### Examples

#### Instance Debug Method (with instance logger)

```csharp
[DebugMethod(DisplayName = "Instance Debug Method", Description = "Sample instance method")]
[UserCommand("MySampleCategory")]
public string SampleDebugMethod()
{
    return "Instance method executed.";
}
```

#### Static Debug Method (with static logger)

```csharp
[DebugMethod(DisplayName = "Static Debug Method", Description = "Sample static method")]
[UserCommand("MySampleCategory")]
public static string SampleStaticDebugMethod()
{
    return "Static method executed.";
}
```

### Running Debug Methods

1.  Start your application with `DiagnosticServer` initialized.
    
2.  Open a browser at:
    

```
http://localhost:<webServerPort>/Console
```

where `<webServerPort>` is the port you explicitly specified when calling `InitializeServer`.  
3. Navigate to the category defined by `UserCommand`.  
4. Execute methods interactively and view their results.

----------

## DiagnosticServer

The `DiagnosticServer` is responsible for hosting the Diagnostic Console and enabling logging visibility and debug methods in your application.

### Overview

-   Singleton: access it via `DiagnosticServer.Instance`.
    
-   Initializes a web interface for logs and debug commands.
        

### Important Note

Basic logging functionality using `Logger` and `LogTargets` works independently of the `DiagnosticServer`.  
You only need to initialize the `DiagnosticServer` if you want to expose the web-based Diagnostic Console and enable execution of debug methods.

### Example Initialization

```csharp
const int diagnosticServerPort = 4523;
const int webServerPort = 6023;

DiagnosticServer.Instance.InitializeServer(diagnosticServerPort, webServerPort);
```

-   There is **no default port**. You must specify `webServerPort` explicitly when calling `InitializeServer`.
    
-   Optional: supply password, certificate, or secure ports if needed.
    
-   Requires administrative privileges to bind ports.
    

### Accessing the Console

After initialization, open the Diagnostic Console in a browser:
```
http://localhost:<webServerPort>/Console
```

where `<webServerPort>` is the port you specified during initialization.

### Cleanup

Dispose properly when your application shuts down:

```csharp
if (DiagnosticServer.IsInstanceCreated && DiagnosticServer.Instance.IsInitialized)
{
    DiagnosticServer.Instance.Dispose();
}
```