Transactions in the Genetec SDK are a **local batching mechanism** that groups multiple entity operations together and sends them to Security Center as a single request. This provides significant performance benefits and ensures that related operations either all succeed together or all fail together.

Think of transactions like filling an online shopping cart before checking out, rather than buying items one at a time. Each item you add to the cart is stored locally, and only when you "checkout" (commit) does the actual purchase (server communication) happen.

## Understanding Transactions


SDK transactions work differently from traditional database transactions. They are primarily a **performance optimization tool** that batches operations:

**Without transactions:**
```csharp
// Each operation results in a separate server call
var cardholder = engine.CreateEntity("John Doe", EntityType.Cardholder); // Server call #1
cardholder.FirstName = "John";                                           // Server call #2  
cardholder.LastName = "Doe";                                             // Server call #3
cardholder.EmailAddress = "john@example.com";                            // Server call #4
// Total: 4 round-trips to server
```

**With transactions:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = engine.CreateEntity("John Doe", EntityType.Cardholder);
    cardholder.FirstName = "John";
    cardholder.LastName = "Doe";
    cardholder.EmailAddress = "john@example.com";
    // Total: 1 round-trip to server
});
```

### How Transactions Work

1. **Start Transaction**: SDK prepares to collect entity operations locally
2. **Accumulate Operations**: Entity changes are stored in memory, visible immediately in your application
3. **Commit Transaction**: All accumulated operations are sent to the server in one batch
4. **Server Processing**: Security Center applies all changes atomically - either all succeed or all fail

### Global Serialization

Manual transactions (using `CreateTransaction()` and `CommitTransaction()`) are **globally serialized** across your entire application through a synchronization lock. This means only one manual transaction can be active at any time, regardless of how many threads your application has. When Thread A starts a manual transaction, Thread B attempting to start a manual transaction will block and wait until Thread A completes.

`ExecuteTransaction()` also uses this same lock internally, but releases it upon completion. Multiple `ExecuteTransaction()` calls don't necessarily block each other unless they overlap in time.

This serialization prevents data corruption by ensuring that multiple threads cannot create conflicting changes to related entities simultaneously. While this might seem like a performance limitation, it's actually a critical safety feature.

## When and Why to Use Transactions

### Performance Benefits

The performance impact of transactions is based on the number of **requests to the directory server**. Each property change that results in a database update equals one request.

**Understanding Requests to Directory Server:**

Without transactions, every update to an entity is sent **immediately** to the Directory Server as a separate request:

```csharp
var cardholder = engine.CreateEntity("John", EntityType.Cardholder); 
// → Sent to Directory Server immediately (Request #1)

cardholder.FirstName = "John";                                       
// → Sent to Directory Server immediately (Request #2)

cardholder.LastName = "Doe";                                         
// → Sent to Directory Server immediately (Request #3)

cardholder.EmailAddress = "john@example.com";                        
// → Sent to Directory Server immediately (Request #4)

partition.AddMember(cardholder);                                     
// → Sent to Directory Server immediately (Request #5)
// Total: 5 requests to Directory Server
```

With transactions, all updates are collected locally and sent as **one batch** when you commit:

```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = engine.CreateEntity("John", EntityType.Cardholder); // Stored locally
    cardholder.FirstName = "John";                                       // Stored locally
    cardholder.LastName = "Doe";                                         // Stored locally
    cardholder.EmailAddress = "john@example.com";                        // Stored locally
    partition.AddMember(cardholder);                                     // Stored locally
    // All operations sent together as 1 request when transaction commits
});
// Total: 1 request to Directory Server
```

**Performance Impact:**
- **Few requests (1-5)**: Minor performance improvement
- **Medium requests (10-50)**: Significant performance improvement  
- **Many requests (100+)**: Major performance improvement

**No Transaction Overhead:**
Creating a transaction is essentially free, it just tells the SDK to start collecting operations in memory instead of sending them immediately. The real work happens when you commit, which sends all the collected operations to the Directory Server in one efficient batch.

### Data Consistency

Transactions ensure that related operations either all succeed together or all fail together. This prevents scenarios where partial updates leave your data in an inconsistent state.

**Example scenario**: Creating a cardholder and their access permissions
- Without transactions: If creating the access rule fails, you're left with a cardholder who has no access
- With transactions: If any part fails, no cardholder is created at all

### When to Use Transactions

**Use transactions when:**
- Creating multiple related entities that should exist together
- Performing batch operations (creating many entities of the same type)
- Any scenario where partial success would be problematic
- You want to optimize performance for multiple entity operations

**Transactions are optional**: You can create, update, and delete entities without using transactions. The choice depends on your performance and consistency requirements.

## Transaction Approaches

### ExecuteTransaction Methods (Recommended)

The `ExecuteTransaction` and `ExecuteTransactionAsync` methods handle the transaction lifecycle automatically and are recommended for most scenarios.

**Basic Synchronous Usage:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("John Doe", EntityType.Cardholder);
    cardholder.FirstName = "John";
    cardholder.LastName = "Doe";
    cardholder.EmailAddress = "john@example.com";
});
```

**Asynchronous Usage:**
```csharp
await engine.TransactionManager.ExecuteTransactionAsync(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("Jane Doe", EntityType.Cardholder);
    cardholder.FirstName = "Jane";
    cardholder.LastName = "Doe";
    cardholder.EmailAddress = "jane@example.com";
});
```

**Returning Values:**
```csharp
var cardholderGuid = engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("Bob Smith", EntityType.Cardholder);
    cardholder.FirstName = "Bob";
    cardholder.LastName = "Smith";
    return cardholder.Guid;
});
```

**Benefits of ExecuteTransaction:**
- Automatic transaction lifecycle management
- Built-in exception handling with automatic rollback
- Thread-safe operation
- Works correctly in both plugin and external application contexts
- Prevents common mistakes like forgetting to commit or rollback

### Manual Transaction Control

Manual transactions give you explicit control over the transaction lifecycle but require careful error handling and threading considerations.

**Basic Manual Transaction:**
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
    // With default rollBackOnFailure: true, rollback already happened automatically
    logger.LogError(ex, "Transaction failed: {Message}", ex.Message);
    throw;
}
```

**Understanding rollBackOnFailure Parameter:**
```csharp
// These are equivalent (true is the default)
engine.TransactionManager.CommitTransaction();
engine.TransactionManager.CommitTransaction(rollBackOnFailure: true);

// With rollBackOnFailure: true (default):
// If CommitTransaction throws an exception, RollbackTransaction is called automatically

// With rollBackOnFailure: false:
// You must manually handle rollback in your catch block
engine.TransactionManager.CommitTransaction(rollBackOnFailure: false);
```

**When You Need Manual Rollback:**
Manual rollback is only needed in two scenarios:

1. **When using rollBackOnFailure: false** (rarely needed)
2. **When you want to abort before committing** (business logic decision)

```csharp
engine.TransactionManager.CreateTransaction();
try
{
    var cardholder = (Cardholder)engine.CreateEntity("John Doe", EntityType.Cardholder);
    
    // Check some business condition
    if (SomeBusinessConditionFails())
    {
        // Decide to abort before even attempting commit
        engine.TransactionManager.RollbackTransaction();
        return;
    }
    
    engine.TransactionManager.CommitTransaction(); // Automatic rollback on failure
}
catch (Exception ex)
{
    // Rollback already handled automatically
    throw;
}
```

### Participating Transactions (Not True Nesting)

When you call `ExecuteTransaction` from within another `ExecuteTransaction`, the inner call participates in the existing transaction rather than creating a new nested transaction. This is **not true nesting** like SQL Server supports - it's all one single transaction.

```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    // Outer transaction
    var partition = (Partition)engine.CreateEntity("Engineering", EntityType.Partition);
    
    // This call participates in the same transaction
    CreateUsersInPartition(partition);
    
    // Everything commits together as one atomic operation
});

void CreateUsersInPartition(Partition partition)
{
    // This automatically participates in the outer transaction if one exists
    engine.TransactionManager.ExecuteTransaction(() =>
    {
        var user1 = (Cardholder)engine.CreateEntity("User 1", EntityType.Cardholder);
        var user2 = (Cardholder)engine.CreateEntity("User 2", EntityType.Cardholder);
        
        partition.AddMember(user1);
        partition.AddMember(user2);
    });
}
```

## Threading Model and Application Types

Understanding the threading model is crucial for using transactions correctly, as the behavior differs significantly between plugins and external applications.

### Transaction State and Thread Affinity

**Per-Thread Transaction State:**
The `IsTransactionActive` property returns different values for different threads. Each thread tracks its own transaction state independently.

```csharp
// Thread A
engine.TransactionManager.CreateTransaction();
Console.WriteLine(engine.TransactionManager.IsTransactionActive); // True on Thread A

// Thread B (simultaneously) 
Console.WriteLine(engine.TransactionManager.IsTransactionActive); // False on Thread B
```

**Global Serialization:**
Despite per-thread state tracking, manual transactions are globally serialized. Only one manual transaction can be active across the entire application at any time. When Thread A starts a manual transaction, Thread B attempting to start a manual transaction will block until Thread A completes.

**Thread Affinity for Manual Transactions:**
Manual transactions must start and complete on the same thread. Attempting to commit or rollback a transaction from a different thread than the one that started it will result in synchronization exceptions.

### Plugin Applications vs External Applications

**Plugin Applications (Custom Roles):**
Plugins run inside the Security Center process and have specific threading requirements:

- **EngineThread Requirement**: All entity operations must execute on the EngineThread
- **Thread Detection**: Use `engine.IsEngineThread` to check if you're on the correct thread (returns true only when actually on EngineThread)
- **Automatic Threading**: `ExecuteTransactionAsync` automatically ensures operations run on the EngineThread
- **Alternative Methods**: `QueueUpdate` and `QueueUpdateAndWait` can execute operations on EngineThread without automatic transaction creation

**External Applications (Console, WPF, WinForms, Windows Service, ASP.NET):**
External applications have more threading flexibility:

- **Any Thread**: Can use both `ExecuteTransaction` and `ExecuteTransactionAsync` on any thread
- **Manual Transactions**: Work on any thread, but must stay on the same thread throughout the transaction lifecycle
- **Thread Detection**: `engine.IsEngineThread` checks if on the proxy thread; in external apps, this depends on the proxy thread registration, but is generally not a concern for threading decisions
- **Full Control**: Complete control over threading model

### QueueUpdate vs ExecuteTransactionAsync

Understanding when to use these different methods is important for plugin development:

**ExecuteTransactionAsync:**
- EngineThread execution + automatic transaction management
- Use when you want both proper threading and transaction benefits

**QueueUpdate:**
- EngineThread execution + no automatic transaction
- Use when you want EngineThread execution but want to manage transactions manually or don't need transactions

**QueueUpdateAndWait:**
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
        // Rollback handled automatically with default rollBackOnFailure: true
        throw;
    }
});
```

## Rules and Restrictions

### What You Can Do Inside Transactions

**Entity Operations (Primary Purpose):**
- Create entities: `engine.CreateEntity("Name", EntityType.Cardholder)`
- Update entity properties: `cardholder.FirstName = "John"`
- Delete entities


**Acceptable Supporting Operations:**
- Simple logging for debugging purposes
- Fast calculations and data transformations
- Conditional logic and loops for entity processing
- Memory operations and variable assignments

### What You Must Never Do Inside Transactions

**I/O Operations:**
- File system access (reading or writing files)
- Network requests or HTTP calls
- Database calls to external databases
- Any operation that accesses external resources

**Async Operations:**
- Never use `await` keywords inside transactions (breaks thread affinity)
- No `Task.Delay()` or any delay operations


**Blocking Operations:**
- `Thread.Sleep()` calls
- Waiting on external events or signals

- Any operation that could block indefinitely

**Query Operations:**
- Never execute queries inside transactions - there is no point in doing so
- Queries should be executed before starting transactions or after committing them

### Why These Restrictions Exist

These restrictions exist because:

1. **Global Serialization**: Transactions hold locks that prevent other transactions from running. Any slow operation affects your entire application's transaction throughput.

2. **Thread Affinity**: Manual transactions must complete on the same thread they started on. Async operations can cause thread switching.

3. **Performance Impact**: Long-running operations inside transactions create bottlenecks for all other transaction operations.

4. **Design Purpose**: The transaction system is specifically optimized for fast, local entity operations, not general-purpose operations.

## Practical Examples

### Creating Multiple Related Entities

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

### Batch Creating Multiple Entities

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
    
    // Much faster than 10 individual operations
});
```

### Conditional Operations Within Transactions

```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("Jane Smith", EntityType.Cardholder);
    cardholder.FirstName = "Jane";
    cardholder.LastName = "Smith";
    cardholder.EmailAddress = "jane@example.com";
    
    // Conditional logic based on data is fine
    if (cardholder.EmailAddress.EndsWith("@company.com"))
    {
        var employeePartition = (Partition)engine.CreateEntity("Employees", EntityType.Partition);
        employeePartition.AddMember(cardholder);
        
        logger.LogDebug("Created employee cardholder {Name}", cardholder.Name);
    }
});
```

## Plugin Entity Ownership Considerations

When creating entities from plugins, be aware that those entities are automatically owned by the plugin and have special properties. Key considerations:

- **Running State**: Plugin-owned entities don't automatically have their running state managed. Set `entity.RunningState = State.Running` to avoid entities appearing offline (red) in Config Tool.
- **Deletion Restrictions**: Plugin-owned entities can only be deleted by the owning plugin, not from Config Tool.
- **Ownership Release**: Use `entity.ReleaseOwnership()` to transfer control to Config Tool administrators.

**Example:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    var userGroup = (UserGroup)engine.CreateEntity("My Group", EntityType.UserGroup);
    userGroup.Description = "Created by plugin";
    
    // Set running state so it doesn't appear red in Config Tool
    userGroup.RunningState = State.Running;
    
    // Optional: Release ownership if Config Tool should manage it
    userGroup.ReleaseOwnership();
});
```

For complete details on plugin entity ownership, see [Plugin Entity Ownership](Plugin-Entity-Ownership.md).

## Error Handling

Understanding the specific exceptions that can occur during transaction operations helps you build robust applications.

### Exceptions from CommitTransaction

Based on the SDK implementation, `CommitTransaction()` can throw these specific exceptions:

**Before attempting commit:**
- `SdkException(SdkError.NoActiveTransaction)` - No transaction is currently active

**During commit (server communication errors):**
- `SecurityException` - Insufficient privileges for the operations
- `SdkException(SdkError.LicenseCountExceeded)` - Operations would exceed license limits
- `SdkException(SdkError.RecursionViolation)` - Operations would cause a recursion violation
- `SdkException(SdkError.TransactionFailed)` - General server error (default case)

### Example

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
catch (SecurityException ex)
{
    logger.LogError(ex, "Insufficient privileges for transaction");
}
catch (SdkException ex)
{
    logger.LogError(ex, "SDK transaction failed: {ErrorMessage}", ex.Message);
    
    switch (ex.ErrorCode)
    {
        case SdkError.LicenseCountExceeded:
            logger.LogError("License limit exceeded");
            break;
            
        case SdkError.RecursionViolation:
            logger.LogError("Transaction caused a recursion violation");
            break;
      
        case SdkError.TransactionFailed:
            logger.LogError("General transaction failure");
            break;

        default:
            logger.LogError("Unknown SDK error: {ErrorCode}", ex.ErrorCode);
            break;
    }
}
catch (Exception ex)
{
    logger.LogError(ex, "Unexpected error during transaction");
    throw;
}
```

### Manual Transaction Error Handling

```csharp
engine.TransactionManager.CreateTransaction();
try
{
    var cardholder = (Cardholder)engine.CreateEntity("Manual Transaction User", EntityType.Cardholder);
    cardholder.FirstName = "Manual";
    cardholder.LastName = "User";
    
    // Default rollBackOnFailure: true means automatic rollback on commit failure
    engine.TransactionManager.CommitTransaction();
}
catch (SdkException ex)
{
    // Rollback already happened automatically due to default rollBackOnFailure: true
    logger.LogError(ex, "Transaction failed and was automatically rolled back");
    throw;
}
catch (Exception ex)
{
    // For non-SDK exceptions, check if rollback is needed
    if (engine.TransactionManager.IsTransactionActive)
    {
        logger.LogWarning("Manual rollback needed for non-SDK exception");
        engine.TransactionManager.RollbackTransaction();
    }
    
    logger.LogError(ex, "Unexpected error in manual transaction");
    throw;
}
```

## Best Practices

### Choose the Right Transaction Method

**Use ExecuteTransaction for Most Scenarios:**
```csharp
// Recommended approach - handles everything automatically
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = (Cardholder)engine.CreateEntity("Jane Doe", EntityType.Cardholder);
    cardholder.FirstName = "Jane";
    cardholder.LastName = "Doe";
});
```

**Use Manual Transactions Only When Necessary:**
Manual transactions should only be used when you need specific control over the transaction lifecycle that `ExecuteTransaction` doesn't provide, such as conditional rollback based on business logic.

### Keep Transactions Fast and Focused

**Good Transaction Structure:**
```csharp
engine.TransactionManager.ExecuteTransaction(() =>
{
    // Fast entity operations only
    var cardholder = (Cardholder)engine.CreateEntity("Alice Smith", EntityType.Cardholder);
    cardholder.FirstName = "Alice";
    cardholder.LastName = "Smith";
    cardholder.EmailAddress = "alice@example.com";
    
    var partition = (Partition)engine.CreateEntity("Sales Team", EntityType.Partition);
    partition.AddMember(cardholder);
    
    // Simple logging is acceptable
    logger.LogDebug("Created cardholder {Name} in partition {Partition}", 
                   cardholder.Name, partition.Name);
});
```

### Separate I/O from Transactions

**Correct Pattern - I/O Before/After Transactions:**
```csharp
// I/O operations outside transaction
var userData = await LoadUserDataFromFile("users.json");
var validationResult = await ValidateUserWithExternalService(userData);

if (validationResult.IsValid)
{
    // Fast transaction for entity operations only
    var cardholderGuid = engine.TransactionManager.ExecuteTransaction(() =>
    {
        var cardholder = (Cardholder)engine.CreateEntity(userData.Name, EntityType.Cardholder);
        cardholder.FirstName = userData.FirstName;
        cardholder.LastName = userData.LastName;
        cardholder.EmailAddress = userData.Email;
        return cardholder.Guid;
    });
    
    // I/O operations after transaction
    await NotifyExternalSystem(cardholderGuid);
    await UpdateAuditLog(cardholderGuid, "Created");
}
```

### Design Transaction-Aware Methods

Structure your code so that methods can be called from within transactions or standalone:

```csharp
public void CreateUserWithAccess(string userName, string accessLevel)
{
    // This method can be called from within a transaction or standalone
    engine.TransactionManager.ExecuteTransaction(() =>
    {
        var cardholder = CreateCardholder(userName);
        var accessRule = CreateAccessLevelForUser(cardholder.Guid, accessLevel);
        
        logger.LogInformation("Created user {Name} with access level {Level}", 
                             userName, accessLevel);
    });
}

private Cardholder CreateCardholder(string name)
{
    // This method only contains entity operations, safe to call in any context
    var cardholder = (Cardholder)engine.CreateEntity(name, EntityType.Cardholder);
    cardholder.FirstName = name.Split(' ')[0];
    cardholder.LastName = name.Split(' ').LastOrDefault() ?? "";
    return cardholder;
}

private AccessRule CreateAccessLevelForUser(Guid cardholderGuid, string level)
{
    var accessRule = (AccessRule)engine.CreateEntity($"Access for {cardholderGuid}", EntityType.AccessRule);
    // Configure access rule based on level
    return accessRule;
}
```

### Transaction Size Guidelines

**Focus on operation speed rather than entity count:**
- The nature of changes matters more than quantity
- Fast entity operations can include hundreds of entities
- Complex entity relationships may limit the practical transaction size
- Monitor performance and adjust based on your specific use case

**Don't retry without changes:**
If a transaction fails, simply retrying the exact same operations will fail again for the same reason. Only retry if you're making actual changes to address the failure cause (fixed permissions, etc.).

## Common Pitfalls and Solutions

### Threading Mistakes

**Problem: Mixing Manual Transactions with Threading**
```csharp
// WRONG
engine.TransactionManager.CreateTransaction();
await Task.Run(() =>
{
    var entity = engine.CreateEntity("Name", EntityType.Cardholder);
});
engine.TransactionManager.CommitTransaction();
```

**Solution: Use ExecuteTransaction or Stay on Same Thread**
```csharp
// CORRECT - Let ExecuteTransaction handle threading
engine.TransactionManager.ExecuteTransaction(() =>
{
    var entity = engine.CreateEntity("Name", EntityType.Cardholder);
});

// OR for manual transactions - stay on the same thread
engine.TransactionManager.CreateTransaction();
try
{
    var entity = engine.CreateEntity("Name", EntityType.Cardholder);
    engine.TransactionManager.CommitTransaction();
}
catch
{
    // Rollback handled automatically with default rollBackOnFailure: true
    throw;
}
```

### I/O Operations in Transactions

**Problem: Performing I/O Inside Transactions**
```csharp
// NOT RECOMMENDED
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = engine.CreateEntity("Name", EntityType.Cardholder);
    
    // These should NOT be in transactions
    File.WriteAllText("log.txt", "Created cardholder");           // File I/O
    var response = httpClient.GetAsync("api/notify").Result;      // Network I/O
    var dbResult = database.Query("SELECT * FROM table");        // Database I/O
});
```

**Solution: Separate I/O from Transactions**
```csharp
// CORRECT - Separate I/O from entity operations
Guid cardholderGuid;

// Transaction for entity operations only
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = engine.CreateEntity("Name", EntityType.Cardholder);
    cardholderGuid = cardholder.Guid;
});

// I/O operations after the transaction is complete
File.WriteAllText("log.txt", $"Created cardholder {cardholderGuid}");
await httpClient.PostAsync("api/notify", new { id = cardholderGuid });
database.Execute("INSERT INTO audit_log VALUES (?)", cardholderGuid);
```

### Incorrect Rollback Understanding

**Problem: Unnecessary Manual Rollback**
```csharp
// WRONG
engine.TransactionManager.CreateTransaction();
try
{
    var cardholder = engine.CreateEntity("John Doe", EntityType.Cardholder);
    engine.TransactionManager.CommitTransaction();
}
catch (Exception ex)
{
    engine.TransactionManager.RollbackTransaction(); // Unnecessary! Already done automatically
    throw;
}
```

**Solution: Trust the Default Behavior**
```csharp
// CORRECT - Default rollBackOnFailure: true handles it
engine.TransactionManager.CreateTransaction();
try
{
    var cardholder = engine.CreateEntity("John Doe", EntityType.Cardholder);
    engine.TransactionManager.CommitTransaction(); // Automatic rollback on failure
}
catch (Exception ex)
{
    // Rollback already happened automatically, just handle the error
    logger.LogError(ex, "Transaction failed");
    throw;
}
```

### Async Operations in Transactions

**Problem: Using Await Inside Transactions**
```csharp
// WRONG - await breaks thread affinity
engine.TransactionManager.CreateTransaction();
var cardholder = engine.CreateEntity("Name", EntityType.Cardholder);
await Task.Delay(100); // This breaks thread affinity
engine.TransactionManager.CommitTransaction(); // May fail with synchronization exception
```

**Solution: Keep Transactions Synchronous**
```csharp
// CORRECT - No async operations in transactions
engine.TransactionManager.ExecuteTransaction(() =>
{
    var cardholder = engine.CreateEntity("Name", EntityType.Cardholder);
    cardholder.FirstName = "Test";
    // Only synchronous entity operations
});
```

## Frequently Asked Questions

### Basic Usage Questions

**Q: When should I use transactions?**
A: Use transactions whenever you're performing multiple entity operations that should be treated as a single unit of work. This includes creating related entities, batch operations, or any scenario where partial success would be problematic. Even for single entity operations, transactions can provide performance benefits.

**Q: Are transactions required for entity operations?**
A: No, transactions are optional. You can create, update, and delete entities without using transactions. However, transactions provide significant performance benefits when doing multiple operations and ensure consistency for related operations.

**Q: Should I use ExecuteTransaction or manual transaction control?**
A: Use `ExecuteTransaction` or `ExecuteTransactionAsync` for most scenarios. They handle the transaction lifecycle automatically, provide built-in error handling, and work correctly in both plugin and external application contexts. Only use manual transactions when you need very specific control over the transaction lifecycle.

**Q: Can I call ExecuteTransaction from within another ExecuteTransaction?**
A: Yes, but this creates participating transactions, not true nested transactions. The inner call simply participates in the existing transaction rather than creating a new one. All operations are part of one single transaction that either succeeds or fails as a unit.

### Performance Questions

**Q: Are transactions faster than individual operations?**
A: Yes, significantly faster for multiple operations. Each individual operation requires a round-trip to the server, while transactions batch multiple operations into a single server communication. The performance benefit increases with the number of operations.

**Q: Why are transactions globally serialized?**
A: Manual transactions use a global synchronization lock to prevent data corruption by ensuring only one set of entity modifications can happen at a time. This prevents conflicts when multiple threads try to modify related entities simultaneously. It prioritizes data integrity over concurrent performance.

**Q: Does global serialization mean my application is single-threaded?**
A: No, only manual transactions using `CreateTransaction()`/`CommitTransaction()` are globally serialized through a lock. Your application can be multithreaded, but when using manual transactions, only one thread can hold the transaction lock at a time. `ExecuteTransaction()` also uses this lock but releases it after completion, so multiple `ExecuteTransaction()` calls can proceed unless they overlap in time.

### Threading Questions

**Q: Can I use transactions in multithreaded applications?**
A: Yes, but with important considerations. Use `ExecuteTransaction` methods for thread safety. Manual transactions must stay on a single thread and are globally serialized. The `ExecuteTransaction` methods handle threading correctly and are recommended for multithreaded scenarios.

**Q: How do transactions work differently in plugins vs external applications?**
A: In plugins, entity operations must execute on the EngineThread, and `ExecuteTransactionAsync` automatically handles this requirement. In external applications, there are fewer threading restrictions. Use `engine.IsEngineThread` to check thread context in plugins.

**Q: When should I use QueueUpdate vs ExecuteTransactionAsync in plugins?**
A: Use `ExecuteTransactionAsync` when you want both proper threading and automatic transaction management. Use `QueueUpdate` or `QueueUpdateAndWait` when you want EngineThread execution but prefer to manage transactions manually or don't need transactions at all.

### Error Handling Questions

**Q: What happens if my transaction fails?**
A: With `ExecuteTransaction`, automatic rollback occurs and an exception is thrown. With manual transactions using the default `rollBackOnFailure: true`, rollback happens automatically when `CommitTransaction()` throws an exception. You still need to handle the exception appropriately.

**Q: When do I need to manually call RollbackTransaction()?**
A: Only in two scenarios: 1) When using `rollBackOnFailure: false` with manual transactions, or 2) When you want to abort a transaction before committing based on business logic. In most cases, automatic rollback handles it for you.

**Q: Can I partially commit a transaction?**
A: No, transactions are all-or-nothing. Either all operations succeed, or all are rolled back. You cannot commit some operations and rollback others within the same transaction.

**Q: How do I know if a transaction is still active?**
A: Use `engine.TransactionManager.IsTransactionActive`. This returns `true` if the current thread has an active transaction. Remember that this is per-thread - each thread has its own transaction state.

### Integration Questions

**Q: Can I use transactions with queries?**
A: You should never execute queries inside transactions - there is no point in doing so. Queries should be executed before starting transactions or after committing them. The transaction mechanism is specifically designed for entity operations.

**Q: Can I use logging inside transactions?**
A: Yes, using a Logger inside a transaction is generally acceptable. Simple logging operations for debugging and auditing purposes are fine. Avoid logging that involves I/O operations or could block.

### Plugin-Specific Questions

**Q: How do I know if I'm on the correct thread in a plugin?**
A: Use `engine.IsEngineThread` to check if you're on the EngineThread. In plugins, this only returns true when actually on the EngineThread. In external applications, it always returns true.

**Q: Can I use async/await in plugin transactions?**
A: You can use `ExecuteTransactionAsync` to start transactions from non-engine threads, but the actual transaction operations must be synchronous. Never use `await` inside the transaction delegate as it breaks thread affinity.

**Q: What's the difference between QueueUpdate and ExecuteTransactionAsync?**
A: `ExecuteTransactionAsync` provides EngineThread execution plus automatic transaction management. `QueueUpdate` and `QueueUpdateAndWait` provide EngineThread execution but no automatic transaction - you can choose to create transactions manually or not use them at all.

**Q: Do I always need transactions in plugins?**
A: No, transactions are optional in plugins just like in external applications. The requirement is that entity operations must run on the EngineThread, not that they must be in transactions. Use transactions when you want the performance and consistency benefits.