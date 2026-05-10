# About archive transfer

In Security Center, *archive transfer* is the mechanism that moves recorded video between archivers. The Platform SDK exposes the workflow through `Engine.ArchiveTransferManager`, a manager that creates and operates transfer groups for backups, retrievals, restores, and trickling transfers.

`ArchiveTransferManager` requires a Platform SDK `Engine` that is signed in to a Directory and has Media SDK enabled in its access level. Access the manager through the engine:

```csharp
ArchiveTransferManager manager = engine.ArchiveTransferManager;
```

Common use cases:

- Schedule recurring backups of recorded video from a primary archiver to a backup archiver.
- Retrieve archived video from edge storage on a camera back to a primary archiver.
- Restore archives back into a designated archiver, with optional protection windows.
- Trickle archives between archivers at low bandwidth, typically for federated installations.

## Creating a backup transfer group

A backup transfer group copies recorded video from one archiver to a backup archiver on a schedule. Use `CreateBackupBuilder` and the fluent setters, then call `Build` to produce a `TransferGroup`:

```csharp
TransferGroup backup = engine.ArchiveTransferManager
    .CreateBackupBuilder()
    .SetName("Nightly backup")
    .SetDescription("Backup of perimeter cameras")
    .SetSources(perimeterCameraGuids)
    .SetSimultaneousDownload(5)
    .SetRecurringDaily(
        atTimeOfDay: DateTime.Today.AddHours(22))
    .Build();
```

`SetName` must be called before `Build`; `Build` throws `InvalidOperationException` if no name was set. Source GUIDs passed to `SetSources` must resolve to entities of type `Camera`, `ArchiverRole`, or `Area`. Empty Guids or other entity types raise `ArgumentException` or `InvalidOperationException`.

The returned `TransferGroup` exposes `TransferGroupType`, `SimultaneousDownload`, and methods to inspect sources: `GetSources`, `GetCameras`, `GetCamerasAndArchivers`, `GetCamerasByArchiver`, and `GetAreas`.

## Creating a retrieve transfer group

A retrieve transfer group pulls archives back to a primary archiver, typically from edge storage on a camera. The pattern matches backup, but the builder comes from `CreateRetrieveBuilder`:

```csharp
TransferGroup retrieve = engine.ArchiveTransferManager
    .CreateRetrieveBuilder()
    .SetName("Edge retrieve")
    .SetSources(cameraGuid)
    .SetTimeRangeBetween(
        TimeSpan.FromHours(13),
        TimeSpan.FromHours(15))
    .SetManual()
    .Build();
```

The retrieve builder has two setters that the backup builder does not:

- `CoveringEverythingSinceLastTransfer` covers everything since the most recent successful transfer.
- `CoveringEverythingSinceLastTransferUpTo(int days)` caps that look-back at the specified number of days.

## Choosing what to transfer

By default, a transfer group transfers everything since the last successful transfer. To narrow the transfer to specific content categories, both builders share these setters:

- `SetAlarms(bool)`
- `SetBookmarks(bool)`
- `SetInputTriggers(bool)`
- `SetMotionEvents(bool)`
- `SetProtectedVideos(bool)`
- `SetVideoAnalyticsEvents(bool)`
- `SetAllArchiveswhenTheCameraWasOffline(bool)`

Calling any of these (with `true` or `false`) switches the transfer to selective mode. Calling them with `false` afterwards does not restore the "everything since last transfer" mode. To return to that mode explicitly, call `SetEverythingSinceLastTransfer`.

## Setting the time range

On the builders, use one of the supported time-range setters:

- `SetTimeRangeBetween(TimeSpan startTimeOfDay, TimeSpan endTimeOfDay)` for a time-of-day window.
- `SetFromLastMinute(int)`, `SetFromLastHour(int)`, `SetFromLastDays(int)` for a relative window ending when the transfer runs.

> [!NOTE]
> On the builders, `SetTimeRange(DateTime fromUTC, DateTime toUTC)` is marked obsolete and will not compile. Use `SetTimeRangeBetween` for a time-of-day window or one of the `SetFromLast*` methods for a relative window.

## Recurrence

By default, a transfer group runs on a recurring schedule. To make it manual (started by your application via `StartTransfer`), call `SetManual`. Calling `EnableRecurring(false)` is equivalent: the implementation switches the transfer to manual mode internally.

To configure recurrence, choose one of:

- `SetRecurringDaily(DateTime atTimeOfDay, TimeSpan? duration = null)`
- `SetReccuringWeekly(DateTime atTimeOfDay, params DayOfWeek[] days)`, with an overload that accepts a `TimeSpan duration` between `atTimeOfDay` and `days`
- `SetReccuringHourly(int hours)`, where `hours` is between 1 and 24
- `SetReccuringMinutely(int minutes)`, where `minutes` is between 1 and 60

> [!NOTE]
> The `atTimeOfDay` parameter for the daily and weekly setters must have `Kind == DateTimeKind.Local`. Passing a UTC or unspecified `DateTime` raises `ArgumentException`. `DateTime.Today.AddHours(...)` produces a value of the correct kind.

## Starting and stopping a transfer group

`StartTransfer` and `StopTransfer` operate on existing transfer groups by GUID:

```csharp
manager.StartTransfer(backup.Guid);
// later
manager.StopTransfer(backup.Guid);
```

Both methods have an `IEnumerable<Guid>` overload that operates on multiple transfer groups in one call.

## One-off transfers

For one-time transfers that should not be persisted as a recurring group, the manager exposes three services. Each has its own surface and its own pre-conditions for `StartTransfer`.

### Manual backup

`CreateManualBackupTransferService` returns `ManualBackupTransferService`. The service supports the same content filters as the backup builder (`SetAlarms`, `SetBookmarks`, and so on), plus `SetSimultaneousDownload`, `SetOffloadBefore`, `SetOffloadAfter`, and `SetTimeRange(DateTime fromUTC, DateTime toUTC)`. Both `DateTime` arguments must have `Kind == DateTimeKind.Utc`. Configure sources with `SetSources`, then call `StartTransfer`. The call throws `InvalidOperationException` if no sources have been set.

### Manual restore

`CreateManualRestoreService` returns `ManualRestoreTransferService`. Configure the destination archiver with `SetDestination(Guid)`, the archiver agent that handles the restore with `SetArchiverAgent(Guid)`, and the archives to restore with `SetArchivesToRestore(RestoreData[])`. Each `RestoreData` carries a `FilePath`, `StartTime`, and `EndTime`. Optionally protect the restored archives with `SetArchiveProtectionFor(int days)`, `SetArchiveProtectionIndefinitely`, or `SetArchiveProtectionUntil(DateTime utcTime)`, then call `StartTransfer`. `StartTransfer` throws `InvalidOperationException` if either the destination or the restore data is missing.

### Manual trickling

`CreateManualTricklingTransferHandler` returns `ManualTricklingTransferService`, used to move archives from archiver to archiver. It supports the same content filters as the manual backup service plus the full builder time-range surface: `SetTimeRange`, `SetTimeRangeBetween`, and `SetFromLastMinute` / `SetFromLastHour` / `SetFromLastDays`. Configure sources with `SetSources` and the destination archiver with `SetDestination(Guid)`, then call `StartTransfer`. `StartTransfer` requires that the destination resolves to a running entity and that the destination is not also listed in the sources when a source entry is a `Role`.

## Querying transfer status and history

`ArchiveTransferManager` does not surface report queries. To inspect the live state of a transfer group or the history of past attempts, query `ArchiveTransferReport` and `TransferHistoryReport` through the report manager. For more information, see [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference).

## See also

- [About video](platform-sdk-video): the video hub.
- [About cameras](platform-sdk-cameras): The camera entity, recording configuration, manual record control, video protection, and stream usage.
- [Archiver and auxiliary archiver roles](platform-sdk-archiver-role): Archiver configuration, statistics, and certificate management.
- [Platform SDK report manager](platform-sdk-report-manager): Running queries against the Directory and processing results.
- [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference): The full catalog of query types, filters, and result schemas.
