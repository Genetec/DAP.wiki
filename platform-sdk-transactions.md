# About transactions

Entity transactions collect configuration changes made through an `Engine` and send them to the Directory in one request when committed. Security Center applies the submitted entity changes as a unit, so the complete batch is committed or rejected.

Atomicity applies only to the entity changes collected by the transaction. Logging, file operations, network calls, actions, and other external side effects are not part of the transaction and are not rolled back.

This page covers entity transactions. To batch events raised through the SDK, see [Event transactions](platform-sdk-events#event-transactions).

## Understanding transactions

SDK transactions work differently from traditional database transactions. They are primarily a **performance optimization tool** that batches operations:

### Without transactions
```csharp
// Each operation results in a separate server call
var cardholder = (Cardholder)engine.CreateEntity("John Doe", EntityType.Cardholder); // Server call #1
cardholder.FirstName = "John";                                           // Server call #2  
cardholder.LastName = "Doe";                                             // Server call #3
cardholder.EmailAddress = "john@example.com";                            // Server call #4
// Total: 4 round-trips to server
```

### With transactions
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("John Doe", EntityType.Cardholder);
    cardholder.FirstName = "John";
    cardholder.LastName = "Doe";
    cardholder.EmailAddress = "john@example.com";
    // Total: 1 round-trip to server
});
```

### How transactions work

1. **Start transaction**: SDK prepares to collect entity operations locally
2. **Accumulate operations**: Entity changes are stored in memory, visible immediately in your application
3. **Commit transaction**: All accumulated operations are sent to the server in one batch
4. **Server processing**: Security Center applies all changes atomically - either all succeed or all fail

### Per-engine serialization

Entity transactions are serialized per `Engine`. `ExecuteTransaction` and manual transactions hold the engine's update lock until commit or rollback. Another entity update that uses the same `Engine` waits for that lock.

This lock does not coordinate transactions from other `Engine` instances or other applications.

## When and why to use transactions

Transactions are most useful when you want better performance, consistent multi-entity changes, or both.

### Request batching

Outside a transaction, an entity creation or persistent property update sends an entity-update request to the Directory. During a transaction, those changes remain local until commit and are sent together in one request.

Batching reduces Directory round trips. The performance difference depends on the number and cost of the entity changes, the network, and Directory processing. Keep each transaction focused and short.

### Data consistency

Transactions ensure that related operations either all succeed together or all fail together. This prevents scenarios where partial updates leave your data in an inconsistent state.

**Example scenario**: Creating a cardholder and their access permissions
- Without transactions: If creating the access rule fails, you're left with a cardholder who has no access
- With transactions: If any part fails, no cardholder is created at all

### When to use transactions

Choose transactions when you need grouped entity updates that must commit together.

#### Use transactions when
- Creating multiple related entities that should exist together
- Performing batch operations (creating many entities of the same type)
- Any scenario where partial success would be problematic
- You want to optimize performance for multiple entity operations

**Transactions are optional**: You can create, update, and delete entities without using transactions. The choice depends on your performance and consistency requirements.

## Transaction approaches

Use the automatic helpers for most scenarios and fall back to manual control only when you need explicit lifecycle handling.

### ExecuteTransaction methods (recommended)

The `ExecuteTransaction` and `ExecuteTransactionAsync` methods handle the transaction lifecycle automatically and are recommended for most scenarios.

#### Basic synchronous usage
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("John Doe", EntityType.Cardholder);
    cardholder.FirstName = "John";
    cardholder.LastName = "Doe";
    cardholder.EmailAddress = "john@example.com";
});
```

#### Asynchronous usage
```csharp
await engine.TransactionManager.ExecuteTransactionAsync(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("Jane Doe", EntityType.Cardholder);
    cardholder.FirstName = "Jane";
    cardholder.LastName = "Doe";
    cardholder.EmailAddress = "jane@example.com";
});
```

#### Returning values
```csharp
Guid cardholderGuid = engine.TransactionManager.ExecuteTransaction(() =>
{
    Cardholder cardholder = (Cardholder)engine.CreateEntity("Bob Smith", EntityType.Cardholder);
    cardholder.FirstName = "Bob";
    cardholder.LastName = "Smith";
    return cardholder.Guid;
});
```

#### How ExecuteTransaction manages the lifecycle

`ExecuteTransaction`:

- Creates a transaction when none is active on the current thread.
- Participates in the existing transaction when called from the transaction-owning thread.
- Rolls back and rethrows the exception if the delegate throws.
- Commits after the synchronous delegate returns.
- Supports returning a value through `Func<TResult>`.

`ExecuteTransactionAsync` schedules the same synchronous transaction work and returns a `Task` that completes after the transaction finishes.

### Manual transaction control

Manual transactions give you explicit control over the transaction lifecycle but require careful error handling and threading considerations.

Do not call `CreateTransaction()` while a manual transaction is already active. Manual transactions do not support nesting.

Calling `CommitTransaction()` or `RollbackTransaction()` without an active transaction throws `SdkException` with `SdkError.NoActiveTransaction`.

#### Basic manual transaction
```csharp
engine.TransactionManager.CreateTransaction();
try
{
    var cardholder = (Cardholder)engine.CreateEntity("Alice Johnson", EntityType.Cardholder);
    cardholder.FirstName = "Alice";
    cardholder.LastName = "Johnson";
    cardholder.EmailAddress = "alice@example.com";
    
    // Default behavior: rollBackOnFailure is true
    engine.TransactionManager.CommitTransaction();
}
catch (Exception ex)
{
    // Automatic rollback happens only when CommitTransaction itself fails.
    // An exception thrown before CommitTransaction runs leaves the
    // transaction active, so roll it back here.
    if (engine.TransactionManager.IsTransactionActive)
    {
        engine.TransactionManager.RollbackTransaction();
    }

    logger.LogError(ex, "Transaction failed: {Message}", ex.Message);
    throw;
}
```

#### Understanding the rollBackOnFailure parameter
`CommitTransaction()` is equivalent to `CommitTransaction(rollBackOnFailure: true)`. If the Directory rejects the commit, the transaction is rolled back before the SDK throws the corresponding exception.

With `rollBackOnFailure: false`, a rejected commit leaves the transaction active. Call `RollbackTransaction()` in the catch block before continuing.

#### When you need manual rollback
Manual rollback is needed in three scenarios:

1. **When an exception occurs before `CommitTransaction` runs**: Nothing rolls back automatically, so the transaction stays active and keeps its lock. Roll back in your catch block.
2. **When using `rollBackOnFailure: false`**: A rejected commit leaves the transaction active.
3. **When you want to abort before committing**: Call `RollbackTransaction()` and then leave the operation.

The catch block must still roll back if an earlier operation throws while the transaction remains active.

### Participating transactions (not true nesting)

An `ExecuteTransaction` call made on the transaction-owning thread while another transaction is active participates in the existing transaction. Only the outer call commits or rolls back the transaction.

```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    Partition partition = (Partition)engine.CreateEntity(
        "Engineering",
        EntityType.Partition);

    CreateCardholdersInPartition(engine, partition);
});

void CreateCardholdersInPartition(Engine engine, Partition partition)
{
    engine.TransactionManager.ExecuteTransaction(() =>
    {
        Cardholder cardholder1 = (Cardholder)engine.CreateEntity(
            "Cardholder 1",
            EntityType.Cardholder);

        Cardholder cardholder2 = (Cardholder)engine.CreateEntity(
            "Cardholder 2",
            EntityType.Cardholder);

        partition.AddMember(cardholder1);
        partition.AddMember(cardholder2);
    });
}
```

## Threading model and application types

Understanding the threading model is crucial for using transactions correctly, as the behavior differs significantly between plugins and external applications.

### Transaction state and thread affinity

Use this section to understand how transaction state is stored and how threads affect it.

#### Transaction owner

`IsTransactionActive` returns `true` only on the thread that owns the current transaction. It returns `false` on other threads, even while those threads are waiting for the same engine's update lock.

#### Per-engine serialization
Manual transactions are serialized per `Engine`. Only one manual transaction can be active on a given engine at any time. When one thread starts a manual transaction, another thread attempting to start a manual transaction on the same engine waits until the first transaction finishes.

#### Thread affinity for manual transactions
Manual transactions must start and complete on the same thread. Moving the transaction lifecycle between threads is unsupported.

### Plugin applications vs external applications

Use these distinctions to choose the right transaction pattern for your hosting model.

#### Plugin applications

- Run entity update work on the engine thread.
- When `engine.IsEngineThread` is `true`, use `ExecuteTransaction`.
- From another thread, await `ExecuteTransactionAsync` to schedule the transaction on the engine thread.
- Use `QueueUpdate` or `QueueUpdateAndWait` when engine-thread execution is required without automatic transaction management.

#### External applications

- `ExecuteTransaction` and `ExecuteTransactionAsync` can be used without plugin engine-thread dispatch.
- A manual transaction must remain on the thread that created it for its complete lifecycle.

### QueueUpdate vs ExecuteTransactionAsync

Understanding when to use these different methods is important for plugin development:

#### ExecuteTransactionAsync
- Runs the transaction on the engine thread and manages commit and rollback
- Use from a thread other than the engine thread
- Do not call it from the engine thread; when `engine.IsEngineThread` is `true`, call `ExecuteTransaction` instead

#### QueueUpdate
- EngineThread execution + no automatic transaction
- Use when you want EngineThread execution but want to manage transactions manually or don't need transactions

#### QueueUpdateAndWait
- Same as QueueUpdate but blocks until completion
- Use when you need synchronous execution on EngineThread

```csharp
// In a plugin - ExecuteTransactionAsync (most common)
await engine.TransactionManager.ExecuteTransactionAsync(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("Name", EntityType.Cardholder);
});

// In a plugin - QueueUpdate without transaction (for single operations)
engine.TransactionManager.QueueUpdate(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("Name", EntityType.Cardholder);
    // Single operation sent to server immediately
});

// In a plugin - QueueUpdate with manual transaction (advanced scenarios)
engine.TransactionManager.QueueUpdate(() =>
{
    engine.TransactionManager.CreateTransaction();
    try
    {
        var cardholder1 = (Cardholder)engine.CreateEntity("Name1", EntityType.Cardholder);
        var cardholder2 = (Cardholder)engine.CreateEntity("Name2", EntityType.Cardholder);
        engine.TransactionManager.CommitTransaction();
    }
    catch
    {
        if (engine.TransactionManager.IsTransactionActive)
        {
            engine.TransactionManager.RollbackTransaction();
        }

        throw;
    }
});
```

## Transaction delegate requirements

Transaction delegates are synchronous. Do not pass an async lambda to `ExecuteTransaction` or `ExecuteTransactionAsync`. The transaction can commit when the lambda returns its `Task`, before the asynchronous work finishes.

Do not call `CreateTransaction`, `CommitTransaction`, or `RollbackTransaction` inside an `ExecuteTransaction` delegate. The helper owns that lifecycle.

Keep transaction delegates short because they hold the engine's update lock. Complete file, network, database, and other potentially blocking work before entering the transaction or after it commits.

Run report queries outside the entity transaction. Query results do not participate in the entity commit.

External side effects are not rolled back if the entity commit fails.

## Practical examples

These examples show how to group related entity operations into a single commit.

### Creating multiple related entities

```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    // Create a cardholder
    var cardholder = (Cardholder)engine.CreateEntity("John Doe", EntityType.Cardholder);
    cardholder.FirstName = "John";
    cardholder.LastName = "Doe";
    cardholder.EmailAddress = "john@example.com";

    // Create a partition for organization
    var partition = (Partition)engine.CreateEntity("Engineering Team", EntityType.Partition);
    
    // Add cardholder to partition
    partition.AddMember(cardholder);
    
    // All operations succeed together or fail together
});
```

### Batch creating multiple entities

```csharp
await engine.TransactionManager.ExecuteTransactionAsync(() =>
{
    // Create multiple cardholders in one transaction
    for (int i = 1; i <= 10; i++)
    {
        var cardholder = (Cardholder)engine.CreateEntity($"User {i}", EntityType.Cardholder);
        cardholder.FirstName = "User";
        cardholder.LastName = i.ToString();
        cardholder.EmailAddress = $"user{i}@example.com";
    }
    
    // All 10 cardholders are sent to the Directory in one request
});
```

### Conditional operations within transactions

```csharp
Guid CreateCardholder(
    Engine engine,
    Partition employeePartition,
    string emailAddress)
{
    return engine.TransactionManager.ExecuteTransaction(() =>
    {
        Cardholder cardholder = (Cardholder)engine.CreateEntity(
            "Jane Smith",
            EntityType.Cardholder);

        cardholder.FirstName = "Jane";
        cardholder.LastName = "Smith";
        cardholder.EmailAddress = emailAddress;

        if (emailAddress.EndsWith(
            "@company.com",
            StringComparison.OrdinalIgnoreCase))
        {
            employeePartition.AddMember(cardholder);
        }

        return cardholder.Guid;
    });
}
```

## Error handling

If the transaction delegate throws, `ExecuteTransaction` rolls back and rethrows that exception. If the Directory rejects the commit, the SDK rolls back by default and reports the failure as a public exception.

```csharp
try
{
    engine.TransactionManager.ExecuteTransaction(() =>
    {
        var cardholder = (Cardholder)engine.CreateEntity("Test User", EntityType.Cardholder);
        cardholder.FirstName = "Test";
        cardholder.LastName = "User";
        cardholder.EmailAddress = "test@example.com";
    });

    logger.LogInformation("Transaction completed successfully");
}
catch (Exception ex)
{
    logger.LogError(ex, "Transaction failed and no changes were applied");
    throw;
}
```

Commit failures are reported as follows:

- A security failure can throw `SecurityException`.
- A recursion violation throws `SdkException` with `SdkError.RecursionViolation`.
- A license limit failure throws `SdkException` with `SdkError.LicenseCountExceeded`.
- A privilege failure throws `SdkException` with `SdkError.UnsufficientPrivilege`.
- Other commit failures throw `SdkException` with `SdkError.TransactionFailed`.

With a manual transaction, an exception raised inside the body before `CommitTransaction` runs leaves the transaction active. Roll it back in your catch block:

```csharp
engine.TransactionManager.CreateTransaction();
try
{
    var cardholder = (Cardholder)engine.CreateEntity("Manual Transaction User", EntityType.Cardholder);
    cardholder.FirstName = "Manual";
    cardholder.LastName = "User";

    engine.TransactionManager.CommitTransaction();
}
catch (Exception ex)
{
    if (engine.TransactionManager.IsTransactionActive)
    {
        engine.TransactionManager.RollbackTransaction();
    }

    logger.LogError(ex, "Manual transaction failed and was rolled back");
    throw;
}
```

## See also

- [About entities](platform-sdk-entities): Entity creation, updates, deletion, and partition membership.
- [About the Engine entity cache](platform-sdk-entity-cache): How the Engine caches entity data locally.
- [Tutorial 11: Batch updates with transactions](platform-sdk-tutorial-11-batch-updates-with-transactions): A step-by-step entity transaction example.
- [About the Platform SDK](platform-sdk-overview): SDK assemblies and the `Engine` class.
