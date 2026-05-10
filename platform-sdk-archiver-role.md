# About archiver and auxiliary archiver roles

The archiver roles are the server-side roles that record video. `ArchiverRole` records the video produced by its assigned cameras. `AuxiliaryArchiverRole` records selected cameras for redundancy or to a different storage location. Both extend `ArchiverRoleBase`, which provides the role-and-server inheritance, certificate handling, and per-camera statistics common to both.

Common use cases:

- Configure default recording behavior (retention, pre/post-event, audio recording) at the role level so cameras inherit it.
- Inspect per-camera and per-disk archiver statistics for a monitoring dashboard.
- Configure stream-encryption certificates so the archiver records encrypted video.
- Tune NTP and storage warning settings.
- Identify which cameras are recording on a given archiver, for inventory or audit purposes.

## Cameras assigned to an archiver

Both `ArchiverRole.ArchiveSources` and `AuxiliaryArchiverRole.ArchiveSources` list the cameras the role currently records.

```csharp
ArchiverRole archiver = engine.GetEntity<ArchiverRole>(archiverGuid);

Console.WriteLine($"Archiver: {archiver.Name} ({archiver.ArchiveSources.Count} cameras)");
foreach (Guid cameraGuid in archiver.ArchiveSources)
{
    Camera camera = engine.GetEntity<Camera>(cameraGuid);
    Console.WriteLine($"  Recording: {camera.Name}");
}
```

`ArchiverRoleBase.Cameras` is the inherited collection of every camera attached to the role. `ArchiveSources` is the more useful read for "what is this archiver recording right now."

To move a camera's parent video unit (and therefore its archiver) to a different archiver, use `Engine.ActionManager.MoveVideoUnit(VideoUnit unit, ArchiverRole destination)`.

## Default recording configuration

`ArchiverRole.RecordingConfiguration` is an `IArchiverRecordingConfiguration`. It carries the recording defaults that cameras inherit when their own `Camera.RecordingConfiguration.UseCustomRecordingSettings` is `false`. The interface exposes:

- General: `AudioRecording`, `AutomaticCleanup`, `RetentionPeriod`.
- Pre/post-event timings: `PreEventRecordingTime`, `PostEventRecordingTime`, `DefaultManualRecordingTime`.
- Scheduled modes: `ScheduledRecordingModes` (read-only collection), with `SetScheduledRecordingModes`, `AddScheduledRecordingModes`, and `RemoveScheduledRecordingModes` for mutation.
- Redundancy: `RedundantArchiving`.
- Encryption: `EncryptionEnabled`, `EncryptionType`.

```csharp
ArchiverRole archiver = engine.GetEntity<ArchiverRole>(archiverGuid);
IArchiverRecordingConfiguration defaults = archiver.RecordingConfiguration;

Console.WriteLine($"Default retention: {defaults.RetentionPeriod}");
Console.WriteLine($"Pre-event buffer: {defaults.PreEventRecordingTime}");
Console.WriteLine($"Post-event recording: {defaults.PostEventRecordingTime}");
```

For the full recording-configuration surface and how cameras opt in or out of inheritance, see [About cameras](platform-sdk-cameras).

## Auxiliary archiver: stream selection

`AuxiliaryArchiverRole.RecordingConfiguration` is an `IAuxRecordingConfiguration`. It exposes the same recording surface as the primary archiver, with one extra property: `VideoStream` (a `StreamingType`) that selects which of each camera's streams the auxiliary archiver records. Setting `VideoStream` to `StreamingType.LowQuality` makes the auxiliary record the camera's low-quality stream only, for example.

```csharp
AuxiliaryArchiverRole aux = engine.GetEntity<AuxiliaryArchiverRole>(auxGuid);
IAuxRecordingConfiguration config = aux.RecordingConfiguration;

config.VideoStream = StreamingType.LowQuality;
```

## Stream encryption

The archiver can record encrypted video for cameras whose stream encryption is enabled. Three properties and three method families control this:

- `ArchiverRole.IsEncryptionSupported`: read-only flag indicating whether the archiver can record encrypted streams.
- `ArchiverRole.EncryptionType`: read+write `EncryptionType` value. Sets the active encryption mode.
- `ArchiverRole.Certificates`: the read-only collection of `X509Certificate2` instances the archiver trusts.

To manage the certificate set, use:

- `AddCertificates(params X509Certificate2[] certificates)`
- `AddCertificates(X509Certificate2Collection certificates)`
- `AddCertificates(IEnumerable<X509Certificate2> certificates)`
- `RemoveCertificates(...)` (matching three overloads)
- `ClearCertificates()`

Build the certificate however your application loads it, then add it through the role:

```csharp
X509Certificate2 cert = LoadCertificate();

archiver.AddCertificates(cert);
```

## NTP and storage warnings

`ArchiverRole.NtpConfiguration` is an `NtpSettings` value that controls how the archiver synchronizes its time source. It is read+write.

`ArchiverRole.WarnWhenFilesWillBeDeleted` (bool) and `NbHoursAheadToWarnThatFilesWillBeDeleted` (`TimeSpan`) configure how far in advance the system raises warnings that recorded files are about to be removed by automatic cleanup.

```csharp
archiver.WarnWhenFilesWillBeDeleted = true;
archiver.NbHoursAheadToWarnThatFilesWillBeDeleted = TimeSpan.FromHours(24);
```

## Servers, agents, and primary server

Inherited from `ArchiverRoleBase`:

- `RoleServers`: the servers the role is configured to run on.
- `AgentServers`: the servers currently running the role's agent.
- `CurrentServer`: the server that is actively hosting the role right now.
- `ArchiverRole.PrimaryServerGuid`: the primary server hosting this archiver.

Use these reads to determine where the archiver's runtime is currently located in a multi-server deployment.

## Statistics and per-camera health

`ArchiverRole.ArchiverStatisticsCollection` (an `IArchiverStatisticsCollection`) and the same collection on `AuxiliaryArchiverRole` expose per-camera runtime statistics. The collection is indexed by camera Guid:

```csharp
IArchiverStatisticsCollection stats = archiver.ArchiverStatisticsCollection;
IArchiverStatistics cameraStats = stats[cameraGuid];

Console.WriteLine(
    $"{cameraStats.ArchiverName}: " +
    $"{cameraStats.ArchivingCameras} archiving / {cameraStats.ActiveCameras} active");
Console.WriteLine($"Network in: {cameraStats.NetworkIncomingBitrate:N0} bps");
Console.WriteLine($"Network out: {cameraStats.NetworkOutgoingBitrate:N0} bps");
```

Each `IArchiverStatistics` carries:

- `Guid` (the camera Guid), `Server` (the server reporting), `ArchiverName`, `CaptureTime` (when this snapshot was taken).
- `NetworkIncomingBitrate`, `NetworkOutgoingBitrate` in bits per second.
- `ArchivingCameras` and `ActiveCameras`: the running archiver-side counts.
- `DiskGroupStats`: a sequence of `ArchiverDiskGroupStatistics`, one per disk group.

`ArchiverDiskGroupStatistics` is the per-disk-group view of storage and load:

- `DiskStats`: per-disk `ArchiverDiskStatistics` (`AvailableSpace`, `FreeSpace`, `UsedSpace`, `TotalSpace`, `LoadPercent`, `Name`, `Writable`, `IsCurrent`).
- `EncoderStats`: per-camera `ArchiverEncoderStatistics` (`RecordingState`, `IsArchived`, `ArchivingBandwidth`, `VideoReceivingRate`, `VideoWritingRate`, `AudioReceivingRate`, `AudioWritingRate`, `MetadataReceivingRate`, `MetadataWritingRate`, `EncoderArchivingStartTime`, `EncoderArchivingEndTime`, `TotalDuration`).
- `Description`: a `RecordingProblem` value that describes the current recording problem on the camera, if any.
- Aggregate properties: `TotalSpace`, `TotalUsedSpace`, `TotalFreeSpace`, `TotalAvailableSpace`, `TotalLoadPercentage`, `TotalDuration`, `TotalProtectedSize`, `TotalUnprotectedSize`, `EstimatedRemainingRecordingTime`, `WorstCaseBandwidth`, `AverageDiskUsagePerDay`, `AverageDiskUsagePerCameraDay`.

A `RecordingProblem` value on the encoder statistics is the structured signal that a camera is failing to record. Treat it as a health alert: a recording problem appears here before it is visible in archive queries.

To force a fresh statistics fetch from the role, call `Engine.ActionManager.RefreshArchiverStatistics(Guid archiver)`.

## See also

- [About video](platform-sdk-video): the video hub.
- [About cameras](platform-sdk-cameras): The camera entity, recording configuration, manual record control, video protection, and stream usage.
- [Archive transfer](platform-sdk-archive-transfer): Backup, retrieve, restore, and trickling workflows that move recorded video between archivers.
- [Platform SDK report manager](platform-sdk-report-manager) and [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference): archiver event queries and archive transfer history.
