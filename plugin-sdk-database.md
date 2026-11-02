# About plugin database integration

Plugins can integrate with SQL Server for persistent storage. The database infrastructure is managed by Security Center through a state machine.

## Database architecture

```mermaid
flowchart TB
    A[Plugin Host Database Layer] --> B[Creates/Upgrades/Connects to SQL Server]
    B --> C[Calls plugin's DatabaseManager methods]
    C --> D[Plugin uses connection string for data access]
```

Database state machine:
```mermaid
stateDiagram-v2
    [*] --> Startup
    Startup --> Connected: Version valid
    Startup --> WaitingForUpgrade: Version too old
    Startup --> Disconnected: Connection failed or no DB
    Disconnected --> Startup: Retry or recovered
    Disconnected --> Creating: CreateDatabase or auto-create
    Creating --> Startup: Create complete
    Creating --> Error: Create failed
    WaitingForUpgrade --> Upgrading: UpgradeDatabase
    WaitingForUpgrade --> Disconnected: Connection lost
    Upgrading --> Startup: Upgrade finished
    Connected --> Disconnected: Connection lost
    Connected --> BackingUp: BackupDatabase
    Connected --> Restoring: RestoreDatabase
    Connected --> Dropping: DropDatabase
    Connected --> Cleanup: CleanupDatabase
    Connected --> ResolvingConflicts: ResolveConflicts
    BackingUp --> Connected: Backup complete (prev Connected)
    BackingUp --> Startup: Backup complete (prev not Connected)
    BackingUp --> Error: Backup failed
    Restoring --> Startup: Restore complete
    Restoring --> Error: Restore failed
    Dropping --> Disconnected: Drop complete
    Cleanup --> Startup: Cleanup complete
    ResolvingConflicts --> Startup
    Error --> Startup: Retry
```

Key concepts:
- Security Center manages database lifecycle
- Plugin provides schema and logic via DatabaseManager
- Each plugin role instance gets its own database
- Security Center provides database configuration for each role
- Supports SQL Server only (no other databases)

## Implementing database support

Implement the `IPluginDatabaseSupport` interface:

```csharp
public class MyPlugin : Plugin, IPluginDatabaseSupport
{
    public DatabaseManager DatabaseManager => new MyDatabaseManager();
}
```

Interface requirements:
- Must provide a `DatabaseManager` instance
- DatabaseManager defines schema, upgrades, and cleanup
- Security Center calls DatabaseManager methods at appropriate times

## DatabaseManager class

Create a class inheriting from `DatabaseManager`:

Every `DatabaseManager` subclass must override `GetSpecificCreationScript` and `SetDatabaseInformation`. Override `OnDatabaseStateChanged`, `GetDatabaseCleanupThresholds`, `DatabaseCleanup`, and `GetDatabaseUpgradeItems` only when your plugin needs state notifications, cleanup settings, cleanup work, or database upgrade scripts.

```csharp
public class MyDatabaseManager : DatabaseManager
{
    private DatabaseConfiguration m_config;

    public override string GetSpecificCreationScript(string databaseName)
    {
        // Return the SQL that creates your plugin's tables.
        return string.Empty;
    }

    public override void SetDatabaseInformation(DatabaseConfiguration config)
    {
        m_config = config;
    }
}
```

### UseSingleUserDatabaseCreation property

Controls whether the database is created in single-user mode:

```csharp
public class MyDatabaseManager : DatabaseManager
{
    // Override to disable single-user mode during database creation
    public override bool UseSingleUserDatabaseCreation => false;
}
```

Default value: `true`

When `true` (default):
- Database is created in single-user mode
- Prevents other connections during creation
- Provides exclusive access for schema setup
- Recommended for most scenarios

When `false`:
- Database is created in multi-user mode
- Other connections may access the database during creation
- Use when single-user mode causes issues with your database setup

## Database lifecycle

Use database-state notifications to determine when the plugin can access its database.

### Initialization sequence

The database layer starts after `OnPluginLoaded()` and before `OnPluginStart()`:

```mermaid
flowchart TB
    A[1. Plugin constructed] --> B["2. Plugin.Initialize(engine, roleGuid, culture)<br/>OnPluginLoaded() runs"]
    B --> C{Implements IPluginDatabaseSupport?}
    C -->|No| H1[3. OnPluginStart called]
    C -->|Yes| D[3. DatabaseManager.SetDatabaseInformation]
    D --> E["4. Database layer created<br/>reads GetDatabaseUpgradeItems()"]
    E --> F[5. Database state machine starts]
    F --> G["6. Creating state calls GetSpecificCreationScript()<br/>when database is missing"]
    F --> I["7. Upgrading state runs upgrade items<br/>when version is behind"]
    F --> J["8. OnDatabaseStateChanged notifications<br/>Startup, Disconnected, Creating, Upgrading, Connected, Error"]
    F --> H2[9. OnPluginStart called]
```

Critical timing:
- In `OnPluginLoaded()`, database may not be ready
- `OnPluginStart()` does not guarantee `DatabaseState.Connected`
- Use `OnDatabaseStateChanged()` to wait for `DatabaseState.Connected`

See [Plugin SDK Lifecycle](plugin-sdk-lifecycle) for lifecycle details.

## DatabaseManager methods

### GetSpecificCreationScript()

Called if the database doesn't exist. Returns SQL to create tables and schema.

```csharp
public override string GetSpecificCreationScript(string databaseName)
{
    return $@"
        CREATE TABLE [{databaseName}].[dbo].[EventLog] (
            [Id] INT IDENTITY(1,1) PRIMARY KEY,
            [Timestamp] DATETIME2 NOT NULL,
            [EventType] NVARCHAR(50) NOT NULL,
            [Description] NVARCHAR(MAX),
            [EntityGuid] UNIQUEIDENTIFIER
        );
        
        CREATE INDEX IX_EventLog_Timestamp 
        ON [{databaseName}].[dbo].[EventLog]([Timestamp]);
        
        CREATE TABLE [{databaseName}].[dbo].[Configuration] (
            [Key] NVARCHAR(100) PRIMARY KEY,
            [Value] NVARCHAR(MAX)
        );
    ";
}
```

> [!IMPORTANT]
> * Security Center supplies the database name
> * Always use the `databaseName` parameter in your SQL
> * If the script fails, database creation fails

### SetDatabaseInformation()

Called before the database layer starts and provides connection info.

```csharp
public override void SetDatabaseInformation(DatabaseConfiguration config)
{
    m_config = config;

    // Use CreateSqlDatabaseConnection() for a ready-to-use connection
    // or use ConnectionString + DatabaseCredential for manual connection creation

    // Store the connection information for later database operations
}
```

DatabaseConfiguration properties:
- `ConnectionString` - SQL Server connection string. Does not include credentials when SqlCredential is used.
- `DatabaseCredential` - SqlCredential for authentication. Null when Windows integrated security is used.
- `CreateSqlDatabaseConnection()` - Creates a configured SqlConnection ready for use

`CreateSqlDatabaseConnection()` returns a `Microsoft.Data.SqlClient.SqlConnection`, and `DatabaseCredential` is a `Microsoft.Data.SqlClient.SqlCredential` - not the legacy `System.Data.SqlClient` types. Reference the `Microsoft.Data.SqlClient` package if you declare these types explicitly or build commands and parameters yourself.

When called:
- Before the database layer starts
- Before `OnPluginStart()`

### OnDatabaseStateChanged()

Called on database state transitions.

```csharp
public override void OnDatabaseStateChanged(DatabaseNotification notification)
{
    switch (notification.State)
    {
        case DatabaseState.Disconnected:
            // Handle disconnected state
            break;
            
        case DatabaseState.Creating:
            // Handle database creation state
            break;
            
        case DatabaseState.Upgrading:
            // Handle database upgrade state
            break;
            
        case DatabaseState.Connected:
            // Handle connected state
            break;
            
        case DatabaseState.Error:
            // Handle database error state
            break;
    }
}
```

DatabaseNotification properties:
- `State` - Current database state

## Database cleanup

Config Tool allows administrators to configure data retention policies for plugins.

### GetDatabaseCleanupThresholds()

Define data retention thresholds that appear in Config Tool:

```csharp
public override IEnumerable<DatabaseCleanupThreshold> GetDatabaseCleanupThresholds()
{
    yield return new DatabaseCleanupThreshold(
        name: "EventLog",
        title: "Event Log",
        defaultIsEnabled: true,
        defaultRetentionPeriod: 90);

    yield return new DatabaseCleanupThreshold(
        name: "AuditTrail",
        title: "Audit Trail",
        defaultIsEnabled: true,
        defaultRetentionPeriod: 365);
}
```

DatabaseCleanupThreshold constructor:
```csharp
DatabaseCleanupThreshold(string name, string title, bool defaultIsEnabled = true, int defaultRetentionPeriod = 90)
```

- `name` - Unique identifier for this threshold, used in the `DatabaseCleanup` callback
- `title` - User-friendly title displayed in Config Tool
- `defaultIsEnabled` - Whether cleanup is enabled by default
- `defaultRetentionPeriod` - Default number of days to retain data. Must be > 0 if enabled and 0 if disabled.

Config Tool displays these thresholds and allows administrators to:
- Adjust retention periods
- Schedule automatic cleanup
- Manually trigger cleanup

### DatabaseCleanup()

Called when cleanup is triggered by a schedule or manually:

```csharp
public override void DatabaseCleanup(string name, int retentionPeriod)
{
    switch (name)
    {
        case "EventLog":
            CleanupEventLog(retentionPeriod);
            break;

        case "AuditTrail":
            CleanupAuditTrail(retentionPeriod);
            break;
    }
}

private void CleanupEventLog(int retentionDays)
{
    var cutoffDate = DateTime.UtcNow.AddDays(-retentionDays);

    using (var connection = m_config.CreateSqlDatabaseConnection())
    {
        connection.Open();

        using (var command = connection.CreateCommand())
        {
            command.CommandText = @"
                DELETE FROM EventLog
                WHERE Timestamp < @CutoffDate";
            command.Parameters.AddWithValue("@CutoffDate", cutoffDate);

            command.ExecuteNonQuery();
        }
    }
}
```

> [!IMPORTANT]
> - Cleanup runs on a background thread
> - Can be long-running without blocking the plugin
> - Should handle errors gracefully
> - Log progress and results

## Database upgrades

Support database schema versioning with upgrade scripts.

### GetDatabaseUpgradeItems()

Define incremental schema upgrades:

```csharp
public override IEnumerable<DatabaseUpgradeItem> GetDatabaseUpgradeItems()
{
    // Upgrade from version 500001 to 500002
    yield return new DatabaseUpgradeItem(
        sourceVersion: 500001,
        targerVersion: 500002,
        upgradeScript: @"
            ALTER TABLE EventLog
            ADD [Severity] INT NOT NULL DEFAULT 0;
        ");

    // Upgrade from version 500002 to 500003
    yield return new DatabaseUpgradeItem(
        sourceVersion: 500002,
        targerVersion: 500003,
        upgradeScript: @"
            CREATE TABLE AuditLog (
                Id INT IDENTITY(1,1) PRIMARY KEY,
                Timestamp DATETIME2 NOT NULL,
                Action NVARCHAR(100),
                UserGuid UNIQUEIDENTIFIER
            );
        ");

    // Upgrade from version 500003 to 500004
    yield return new DatabaseUpgradeItem(
        sourceVersion: 500003,
        targerVersion: 500004,
        upgradeScript: @"
            CREATE INDEX IX_AuditLog_Timestamp
            ON AuditLog(Timestamp);
        ");
}
```

DatabaseUpgradeItem constructor:
```csharp
DatabaseUpgradeItem(int sourceVersion, int targerVersion, string upgradeScript)
```

- `sourceVersion` - The version to upgrade from
- `targerVersion` - The version to upgrade to (note: parameter name contains a typo in the API)
- `upgradeScript` - SQL script to run for this upgrade

> [!NOTE]
> The parameter name `targerVersion` contains a typo in the SDK API. Use this exact spelling when using named parameters.

### Version tracking

Security Center records the schema version of the plugin's database as an integer in a `Version` table that it creates in that database. Do not create, modify, or drop this table in your creation or upgrade scripts; read it only when diagnosing an upgrade problem.

The expected version of the database is the `TargetVersion` of the last upgrade item (the items are ordered by `SourceVersion`), or 500001 when the plugin returns no upgrade items. On a new database, no upgrade scripts run: Security Center runs the creation script, and then writes the expected version to the `Version` table. The creation script must therefore always produce the full, current schema.

### Which upgrade items run

When the stored version is behind the expected version, the database enters the `WaitingForUpgrade` state. During the upgrade, the items run ordered by `SourceVersion`, and only the items with a `TargetVersion` higher than the stored version run; the other items are skipped.

Each item runs in its own transaction: Security Center splits the script into batches on lines that contain only `GO`, executes the batches, and updates the stored version to the item's `TargetVersion` in the same transaction. When an item fails, the transaction rolls back, the remaining items do not run, and the database returns to the `WaitingForUpgrade` state at the last committed version.

Upgrades run during database state transitions and can still be in progress when `OnPluginStart()` runs.

### Version numbering

- Chain the items: each item's `SourceVersion` is the previous item's `TargetVersion`, in ascending order.
- When the first release of a plugin returns no upgrade items, its databases are created at version 500001. Number the first upgrade item from 500001 (for example, 500001 to 500002); an item with a lower `TargetVersion` never runs on those databases.
- Never edit or renumber an upgrade script after shipping it. Databases at or above its `TargetVersion` skip the item, so the change never reaches them.

### Database version warnings

- When the stored version is behind the expected version, the role enters a warning state with the message "Database waiting for upgrade." Upgrade the database from the role's **Resources** tab in Config Tool (see [Database configuration in Config Tool](#database-configuration-in-config-tool)). While the upgrade runs, the message is "Database update in progress."
- When the stored version is higher than the expected version, the role does not connect to the database, and the role logs report "Database version is higher than current version". This happens when a previous plugin version connects to a database that a newer plugin version already upgraded. Deploy the current plugin version, or restore the database backup that matches the installed version.
- When an upgrade item fails, the role reports "Database update failed:" with the SQL error, and the database stays at the last committed version.

## Using the database

### Database access

Use the `DatabaseConfiguration` from `SetDatabaseInformation()`. Wait for
`DatabaseState.Connected` in `OnDatabaseStateChanged()` before using the database.

```csharp
private DatabaseConfiguration m_dbConfig;

public override void SetDatabaseInformation(DatabaseConfiguration config)
{
    m_dbConfig = config;
}

public override void OnDatabaseStateChanged(DatabaseNotification notification)
{
    if (notification.State == DatabaseState.Connected)
    {
        InsertEvent("Plugin started", "PluginStarted");
    }
}

private void InsertEvent(string description, string eventType)
{
    using (var connection = m_dbConfig.CreateSqlDatabaseConnection())
    {
        connection.Open();

        using (var command = connection.CreateCommand())
        {
            command.CommandText = @"
                INSERT INTO EventLog (Timestamp, EventType, Description)
                VALUES (@Timestamp, @EventType, @Description)";
            command.Parameters.AddWithValue("@Timestamp", DateTime.UtcNow);
            command.Parameters.AddWithValue("@EventType", eventType);
            command.Parameters.AddWithValue("@Description", description);

            command.ExecuteNonQuery();
        }
    }
}
```

### Async database operations

Use async methods for database access:

```csharp
private async Task<List<(DateTime Timestamp, string EventType,
    string Description)>> GetRecentEventsAsync(int count)
{
    var events = new List<(DateTime, string, string)>();

    using (var connection = m_dbConfig.CreateSqlDatabaseConnection())
    {
        await connection.OpenAsync();

        using (var command = connection.CreateCommand())
        {
            command.CommandText = @"
                SELECT TOP (@Count) Timestamp, EventType, Description
                FROM EventLog
                ORDER BY Timestamp DESC";
            command.Parameters.AddWithValue("@Count", count);

            using (var reader = await command.ExecuteReaderAsync())
            {
                while (await reader.ReadAsync())
                {
                    events.Add((
                        reader.GetDateTime(0),
                        reader.GetString(1),
                        reader.GetString(2)));
                }
            }
        }
    }

    return events;
}
```

## Database configuration in Config Tool

Administrators configure database settings in Config Tool:

Path: **System** > **Roles** > **PLUGIN-ROLE** > **Resources** > **Database**

Replace PLUGIN-ROLE with your plugin role name.

Configurable settings:
- SQL Server instance
- Database name, generated automatically and editable
- Connection encryption
- Cleanup thresholds and schedules

Database capabilities:
- Database resources are added to the role when `IPluginDatabaseSupport` is implemented
- Database encryption support is available with `IPluginDatabaseSupport`

## See also

- [Plugin SDK overview](plugin-sdk-overview): Plugin architecture, lifecycle, and components.
- [Plugin SDK threading](plugin-sdk-threading): Engine thread, QueueUpdate, and async patterns for plugins.
- [Plugin SDK lifecycle](plugin-sdk-lifecycle): Plugin initialization, startup, and disposal phases.
- [Plugin SDK state management](plugin-sdk-state-management): Reporting plugin and entity health to Config Tool.
- [About logging](platform-sdk-logging): SDK logging configuration and severity levels.
