# About video

In Security Center, video is delivered by a small set of related entities. A `VideoUnit` represents a piece of video hardware (an IP camera, an encoder, a video server). Each unit exposes one or more `Camera` entities — the logical channels that produce video. Each `Camera` has one or more `VideoStream` entities (the resolution and quality variants the device offers) and is owned by an `ArchiverRole` (or an `AuxiliaryArchiverRole`) that records its video. SDK applications use this model to configure cameras, manage recordings, query archives, and operate transfers between archivers.

The four conceptual layers of the video subsystem:

- **Hardware**: `VideoUnit`, the device. Cameras hang off it.
- **Logical channels**: `Camera`, the entity an integration usually works with.
- **Streams**: `VideoStream` per camera, plus a `StreamingType`-based binding that decides which stream is used for live, remote, recording, and quality-tiered display.
- **Storage**: `ArchiverRole` and `AuxiliaryArchiverRole`, the server-side roles that record and protect the video.

Common use cases:

- Configure a camera's recording schedule and quality settings during an automated commissioning workflow.
- Trigger a manual recording in response to an external event (a paging system alert, a custom analytics rule).
- Protect a window of recorded video from automatic cleanup in support of an investigation.
- Move recorded archives between archivers without operator intervention (backup, retrieval, federation).
- Read live archiver statistics for an integration dashboard.

## Cameras and video units

A `VideoUnit` is the SDK entity for a piece of video hardware. Each unit owns a collection of `Camera` entities, has identification metadata (manufacturer, model, firmware), exposes its network configuration (IP address, gateway, hostname), and is owned by exactly one archiver role.

```csharp
VideoUnit unit = engine.GetEntity<VideoUnit>(unitGuid);

Console.WriteLine(
    $"Unit: {unit.Manufacturer} {unit.Model}, " +
    $"firmware {unit.FirmwareVersion}, address {unit.IPAddress}");

ArchiverRole archiver = engine.GetEntity<ArchiverRole>(unit.ArchiverRoleGuid);

foreach (Guid cameraGuid in unit.Cameras)
{
    Camera camera = engine.GetEntity<Camera>(cameraGuid);
    Console.WriteLine($"  Camera: {camera.Name}");

}
```

`VideoUnit` is read-mostly for identification fields. The writable properties are the network-side ones (`Hostname`, `IPAddress`, `SubnetMask`, `Gateway`, `Dhcp`, `Username`, `Password`, `UseDefaultLogon`) plus `TimeZone` and `GeographicalLocation`. To change the network layout, prefer `UpdateNetworkSettings(IPAddress, IPAddress, IPAddress)`, which validates the combination atomically. Use `IsNetworkSettingsCombinationValid(...)` to pre-check.

`VideoUnit.IsRunning` reports whether the unit is currently running. The unit also raises `IsOnlineChanged` when its connectivity transitions.

`Camera` has its own surface for stream configuration, recording, manual record control, video protection, and analytics. The other H2s on this page describe those surfaces.

## Video streams and stream usage

A `Camera` typically exposes several `VideoStream` entities representing different resolution and quality variants the device supports. The SDK binds each stream to a *streaming type* (an intent like Live, Archiving, Low-Quality), and applications retrieve the correct stream by streaming type rather than by guessing which stream is which.

`StreamingType` enum values:

- `Live` (0)
- `Remote` (1)
- `HighQuality` (2)
- `LowQuality` (3)
- `Archiving` (4)

`Camera.StreamUsages` is the read-only list of `VideoStreamUsage` entries on a camera. Each entry pairs a stream `Guid` with its `StreamingType`. To change which stream serves a given streaming type, call `Camera.SetStreamUsage(StreamingType, Guid)`.

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);

foreach (VideoStreamUsage usage in camera.StreamUsages)
{
    VideoStream stream = engine.GetEntity<VideoStream>(usage.Stream);
    Console.WriteLine($"{usage.Usage}: {stream.Name}");
}
```

The per-stream surface — bit rate, frame rate, resolution, key-frame interval, multicast addresses, connection types, compression capabilities — lives on `VideoStream`. For the full setter surface, see [About cameras](platform-sdk-cameras).

## Recording

A camera records when a recording mode fires. The recording mode and its schedule live on the camera's `RecordingConfiguration`, an `ICameraRecordingConfiguration` that surfaces the writable properties:

- `AudioRecording`, `AutomaticCleanup`, `RetentionPeriod`.
- `PreEventRecordingTime`, `PostEventRecordingTime`, `DefaultManualRecordingTime`.
- `ScheduledRecordingModes`: a collection of `ScheduledRecordingMode` entries, each pairing a `Schedule` with a `RecordingMode` (`Off`, `Continuous`, `OnMotionOrManual`, `Manual`).
- `UseCustomRecordingSettings`: when `false`, the camera inherits its recording configuration from its parent `ArchiverRole`.
- `RedundantArchiving`, `EncryptionEnabled`, `EncryptionType`.

Read the configured scheduled modes:

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);
ICameraRecordingConfiguration recording = camera.RecordingConfiguration;

foreach (ScheduledRecordingMode mode in recording.ScheduledRecordingModes)
{
    Console.WriteLine($"Schedule {mode.Schedule}: {mode.Mode}");
}
```

Trigger a manual recording. The two supported overloads accept a duration and a lock flag (the lock keeps the recording active for the full duration even if the trigger condition stops):

```csharp
camera.StartRecording(
    recordingLength: TimeSpan.FromMinutes(2),
    locked: true);

// Stop the recording explicitly when needed.
camera.StopRecording();
```

A `targetedRole` overload is available to direct the recording at a specific archiver when the camera has multiple archiver targets.

For scheduled-mode mutation through `Set/Add/RemoveScheduledRecordingModes` and the rest of the recording surface, see [About cameras](platform-sdk-cameras).

## Archives, bookmarks, and video protection

Recorded video on an archiver is the *archive*. Archives are queried through the report manager rather than read off the camera directly. Two query types are most common:

- `ArchiverEventQuery` for recording-state changes, archiving start and stop events, and recording problems.
- `BookmarkEventQuery` for operator-tagged moments on a camera.

A `Bookmark` is a moment on a camera's timeline that an operator (or an SDK application) tagged for later reference. The SDK exposes bookmarks through events (`CameraBookmarkEvent`, `CameraLiveBookmarkAddedEvent`, `CameraPlaybackBookmarkAddedEvent`), through `BookmarkEventQuery` for historical retrieval, and through the `AddBookmarkAction`, `EditBookmarkAction`, and `DeleteBookmarkAction` action types for mutation.

*Video protection* prevents an archive segment from being deleted by automatic cleanup. Use it when an event needs to be preserved beyond the standard retention period:

```csharp
DateTime start = new DateTime(2025, 1, 15, 9, 0, 0, DateTimeKind.Utc);
DateTime end = new DateTime(2025, 1, 15, 10, 0, 0, DateTimeKind.Utc);

camera.AddVideoProtection(start, end, duration: TimeSpan.FromDays(30));

// Remove protection on a specific window.
camera.RemoveVideoProtection(start, end);
```

For ongoing recordings, `Camera.StartVideoProtection(TimeSpan span, TimeSpan duration)` protects the trailing `span` of recorded video plus the protection duration; `Camera.StopVideoProtection(TimeSpan delay)` ends the ongoing protection after a delay.

For the full bookmark surface (events, queries, and actions) and the camera-side video-protection methods, see [About cameras](platform-sdk-cameras). For querying patterns and the `BookmarkEventQuery` filter properties, see [Platform SDK report manager](platform-sdk-report-manager) and [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference).

## Archive transfer

*Archive transfer* is the workflow that moves recordings between archivers. Backups copy video from a primary archiver to a backup archiver. Retrievals pull archived video from edge storage on a camera back to a primary archiver. Restores bring archived data back into a designated archiver. Trickling transfers move archives at low bandwidth, typically across federated installations.

For the full workflow — including the builder pattern for transfer groups, the manual transfer services, and the `Apply` and `Start` / `Stop` operations — see [Archive transfer](platform-sdk-archive-transfer).

## Archiver and Auxiliary Archiver roles

The `ArchiverRole` is the role on a Security Center server that records the video produced by its assigned cameras. Each archiver carries a default recording configuration (an `IArchiverRecordingConfiguration`) that cameras inherit unless `Camera.RecordingConfiguration.UseCustomRecordingSettings` is set to `true`.

Reads are straightforward:

- `ArchiverRole.ArchiveSources` — the cameras assigned to this archiver.
- `ArchiverRole.RecordingConfiguration` — the role-level recording defaults (retention, pre/post-event times, audio recording, scheduled modes for cameras that inherit).
- `ArchiverRole.ArchiverStatisticsCollection` — runtime statistics including disk and encoder load, plus `RecordingProblem` entries when an archiver cannot record a stream.
- `ArchiverRole.PrimaryServerGuid` — the primary server hosting the role.
- `ArchiverRole.NtpConfiguration` — the NTP settings the archiver applies to its units.

Video stream encryption is configured on the role through `Certificates` and the `Add/Remove/ClearCertificates` methods, with `EncryptionType` controlling the policy and `IsEncryptionSupported` reporting capability.

```csharp
ArchiverRole archiver = engine.GetEntity<ArchiverRole>(archiverGuid);

Console.WriteLine($"Recording {archiver.ArchiveSources.Count} cameras");
Console.WriteLine(
    $"Default retention: {archiver.RecordingConfiguration.RetentionPeriod}");
```

`AuxiliaryArchiverRole` is the role used to record selected cameras for redundancy, often onto separate storage. Its surface mirrors the archiver role's read side, with `RecordingConfiguration` typed as `IAuxRecordingConfiguration` (which adds a `VideoStream` selector — the `StreamingType` the auxiliary archiver records).

For archiver-role configuration, archiver statistics, and certificate management, see [Archiver and auxiliary archiver roles](platform-sdk-archiver-role).

## Unit status and health

Both `VideoUnit` and `Camera` inherit `IsOnline` and `RunningState` from `Entity`. Together they tell an SDK application whether a piece of video hardware is currently reachable and what state it is in.

```csharp
VideoUnit unit = engine.GetEntity<VideoUnit>(unitGuid);

Console.WriteLine($"Unit online: {unit.IsOnline}");
Console.WriteLine($"Running state: {unit.RunningState}");

unit.IsOnlineChanged += (sender, e) =>
{
    Console.WriteLine($"Unit online state changed: {e.IsOnline}");
};
```

`Camera.SupportsLiveStreaming` reports whether the camera currently supports a live feed (false for cameras whose unit is offline or whose live stream is not configured). `Camera.VideoSignalRate` reports the analog video signal rate where applicable.

On the archiver side, `ArchiverRole.ArchiverStatisticsCollection` surfaces per-camera statistics, including `RecordingProblem` entries when a stream cannot be recorded. Treat this as a health signal: a missing or failing recording shows up here before it shows up in archive queries.

For camera and video-unit status events, manual record control, video protection, and the camera entity's full surface, see [About cameras](platform-sdk-cameras).

## See also

- [About cameras](platform-sdk-cameras): the camera entity surface in depth — streams, recording, manual record, video protection, and bookmarks.
- [Archiver and auxiliary archiver roles](platform-sdk-archiver-role): archiver configuration, statistics, and certificate management.
- [Archive transfer](platform-sdk-archive-transfer): backup, retrieval, restore, and trickling workflows.
- [Maps](platform-sdk-maps): placing cameras and video objects on operator maps.
- [Platform SDK report manager](platform-sdk-report-manager) and [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference): bookmark queries, archiver event queries, archive transfer history, and other video-related queries.
- [Media SDK overview](media-sdk-overview): live and playback rendering, export, and the media client surface.
- [Play video with Media SDK](media-sdk-play-video): operator-facing video display.
- [Export archived media](media-sdk-export-archived-media): G64/G64x export.
- [PTZ coordinates manager](media-sdk-ptz-coordinates-manager): PTZ control.
- [Web SDK video](web-sdk-video): the Web SDK angle on cameras, recording configuration, and stream operations.
- [Workspace SDK monitors](workspace-sdk-monitors) and [Workspace SDK tiles](workspace-sdk-tiles): displaying video in Security Desk.
