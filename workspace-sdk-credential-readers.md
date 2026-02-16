# About credential readers

Credential readers capture credential data from external hardware such as card readers, biometric scanners, and access control devices. They integrate into Security Center's credential management workflows for creating new credentials and retrieving existing ones.

Use credential readers when you need to capture credential data from hardware that Security Center does not natively support. Examples include:

* Reading access cards from a USB desktop card reader to enroll new credentials
* Capturing biometric data from a fingerprint scanner for credential creation
* Listening to access point events on a door to retrieve credential data from card swipes

## How credential readers work

1. The module registers a `CredentialReader` with the workspace during `Load`
2. The system filters available readers by calling `SupportsOperationMode()` with the current workflow mode
3. The system calls `CreateView()` to obtain the reader's configuration interface and displays it in the credential management dialog
4. The system calls `Activate()` to start the reader, which begins listening for hardware events
5. When the reader detects a credential, it raises `CredentialRetrieved` (new credential) or `ExistingCredentialRetrieved` (existing credential in the system)
6. The system reads the credential data from the event arguments
7. The system calls `Deactivate()` when the workflow completes, and `Dispose()` to release resources

## CredentialReader

Inherit from `CredentialReader` and implement the abstract members:

```csharp
public class MyCredentialReader : CredentialReader
{
    public override string Name => "My Credential Reader";

    public override Guid UniqueId =>
        new Guid("A1B2C3D4-E5F6-7890-ABCD-EF1234567890");

    public override bool IsValid => m_isConnected;

    public override OperationMode OperationMode { get; set; }

    public override bool SupportsOperationMode(
        OperationMode mode)
    {
        return mode == OperationMode.Creation
            || mode == OperationMode.Retrieval;
    }

    public override UIElement CreateView()
    {
        return new MyReaderControl();
    }

    public override void Activate()
    {
        // Start listening for credential scans
    }

    public override void Deactivate()
    {
        // Stop listening for credential scans
    }

    public override void Dispose()
    {
        // Release hardware resources
    }
}
```

### CredentialReader members

| Member | Kind | Description |
|--------|------|-------------|
| `IsValid` | Property (abstract) | Whether the reader is in a valid state and ready to read credentials. |
| `OperationMode` | Property (abstract) | The current operation mode of the reader. |
| `Priority` | Property (virtual) | Display order when multiple readers are available. Lower values appear first. Defaults to `int.MaxValue`. |
| `Activate()` | Method (abstract) | Called when the reader is activated. Start listening for credential scans. |
| `Deactivate()` | Method (abstract) | Called when the reader is deactivated. Stop listening for credential scans. |
| `CreateView()` | Method (abstract) | Create the reader's visual interface. Returns a new `UIElement` each time it is called. |
| `SupportsOperationMode(OperationMode)` | Method (abstract) | Return `true` when the reader supports the specified operation mode. |
| `Dispose()` | Method (abstract) | Release resources used by the reader. |

### Raising credential events

When the reader detects a credential, raise the appropriate event:

```csharp
// New credential detected
var format = new WiegandCredentialFormat();
format.SetValues(facilityCode, cardNumber);
OnCredentialRetrieved(
    new CredentialRetrievedEventArgs(format));

// Existing credential detected
OnExistingCredentialRetrieved(
    new ExistingCredentialRetrievedEventArgs(
        credentialGuid));
```

| Event | Description |
|-------|-------------|
| `CredentialRetrieved` | Raised when a new credential is detected. The `CredentialRetrievedEventArgs` contains the `CredentialFormat` data. |
| `ExistingCredentialRetrieved` | Raised when an existing credential is detected. The `ExistingCredentialRetrievedEventArgs` contains the credential entity `Guid`. |

### OperationMode

The `OperationMode` enum defines the context in which the reader operates:

| Value | Description |
|-------|-------------|
| `Creation` | Creating a new credential. |
| `Retrieval` | Retrieving an existing credential. |
| `BatchCreation` | Creating credentials in batch. |
| `All` | All operation modes. |

## CardholderCredentialReader

`CardholderCredentialReader` extends `CredentialReader` with cardholder context. When the reader is loaded within a cardholder workflow, the system provides the cardholder's identifier.

```csharp
public class MyCardholderReader : CardholderCredentialReader
{
    // Same abstract members as CredentialReader,
    // plus cardholder context

    public override void Activate()
    {
        if (CardholderId.HasValue)
        {
            // Reader is active within a cardholder context
        }
    }
}
```

### Additional members

| Member | Kind | Description |
|--------|------|-------------|
| `CardholderId` | Property (Guid?) | The contextual cardholder identifier. `null` when the reader is not loaded in a cardholder context. |
| `CarholderIdChanged` | Event | Raised when the contextual cardholder identifier changes. |

## Registering a credential reader

> [!IMPORTANT]
> This component requires a valid [SDK certificate](workspace-sdk-certificates).

Register the reader in your module's `Load` method:

```csharp
public override void Load()
{
    m_reader = new MyCredentialReader();
    m_reader.Initialize(Workspace);
    Workspace.Components.Register(m_reader);
}

public override void Unload()
{
    if (m_reader != null)
    {
        Workspace.Components.Unregister(m_reader);
    }
}
```
