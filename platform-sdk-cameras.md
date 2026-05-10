# About cameras

A `Camera` is the SDK's logical channel for video. It represents one feed produced by a piece of video hardware. Each camera lives on a parent `VideoUnit` (the device: IP camera, encoder, or video server) and is recorded by an `ArchiverRole` or `AuxiliaryArchiverRole`. Operators view the camera's live and playback streams in Security Desk; SDK applications configure the camera, manage its recording behavior, work with its archives, and observe its status.

A unit can host one or many cameras; a camera always has exactly one parent video unit. `VideoUnit` identification (`Manufacturer`, `Model`, `SerialNumber`, `MacAddress`, `FirmwareVersion`, `HardwareVersion`) is read-only. The writable surface is the network and credentials side, plus `TimeZone` and `GeographicalLocation`.

## Common tasks

- [Enrolling a video unit](platform-sdk-enrolling-a-video-unit): add a new unit to a running archiver.
- Configure recording: see "Recording inheritance and scheduled modes" below.
- Trigger a manual recording: see "Manual recording" below.
- Protect a window of recorded video: see "Video protection" below.
- Add a bookmark on a camera's timeline: see "Bookmarks" below.
- Observe a unit going offline: see "Status and health" below.

## Updating network settings atomically

For network changes, prefer `VideoUnit.UpdateNetworkSettings(IPAddress, IPAddress, IPAddress)` over piecemeal property updates. The single call validates the IP, subnet mask, and gateway as a unit; piecemeal property writes can leave the unit in an invalid intermediate state. `IsNetworkSettingsCombinationValid(...)` lets the integration pre-check before committing.

## Recording inheritance and scheduled modes

A camera records when a recording mode fires. The mode and schedule live on `Camera.RecordingConfiguration` (an `ICameraRecordingConfiguration`). `UseCustomRecordingSettings` is the inheritance lever: when `false`, the camera inherits the configuration from its parent `ArchiverRole`; when `true`, the camera's local configuration is used. This is how installations carry archiver-wide defaults onto most cameras and override on a few.

A `ScheduledRecordingMode` pairs a `Schedule` with a `RecordingMode` (`Off`, `Continuous`, `OnMotionOrManual`, `Manual`). Build one through the static factory `ScheduledRecordingMode.CreateFrom(Schedule, RecordingMode)`. Static singletons `ContinuousRecording`, `ManualRecording`, `OffRecording`, and `OnMotionOrManualRecording` are exposed as the always-schedule shortcut.

```csharp
ICameraRecordingConfiguration recording = camera.RecordingConfiguration;

ScheduledRecordingMode mode = ScheduledRecordingMode.CreateFrom(
    schedule,
    RecordingMode.Continuous);

recording.SetScheduledRecordingModes(mode);
```

`SetScheduledRecordingModes` replaces the entire list. `AddScheduledRecordingModes` appends. `RemoveScheduledRecordingModes` drops entries.

## Manual recording

`Camera.StartRecording(TimeSpan recordingLength, bool locked)` triggers a manual recording. The lock flag keeps the recording active for the full duration even if the trigger condition stops. `Camera.StopRecording()` ends it.

```csharp
camera.StartRecording(
    recordingLength: TimeSpan.FromMinutes(2),
    locked: true);

camera.StopRecording();
```

A four-argument `StartRecording(TimeSpan, bool, Guid)` overload directs the recording at a specific archiver when the camera has multiple archiver targets; `StopRecording(Guid targetedRole)` is the matching stop. The older `StartRecording(TimeSpan)`, `StartRecording(TimeSpan, RecordingInitiator)`, and matching stop overloads are obsolete.

When the integration only holds a Guid (no `Camera` instance), `Engine.ActionManager.StartRecording(Guid camera, TimeSpan recordingLength, bool locked)` and `StopRecording(Guid camera)` give the same result through the action manager.

## Stream usage and per-stream configuration

A camera typically exposes several `VideoStream` entities. The SDK binds each stream to a *streaming type* (`Live`, `Remote`, `HighQuality`, `LowQuality`, `Archiving`) and applications retrieve a stream by intent rather than by guessing. `Camera.SetStreamUsage(StreamingType, Guid)` binds a stream to a role.

```csharp
foreach (VideoStreamUsage usage in camera.StreamUsages)
{
    VideoStream stream = engine.GetEntity<VideoStream>(usage.Stream);
    Console.WriteLine($"{usage.Usage}: {stream.Name}");
}

camera.SetStreamUsage(StreamingType.HighQuality, hqStreamGuid);
```

Per-stream setters (`SetBitRate`, `SetMaximumAllowedBitRate`, `SetFrameRate`, `SetResolution`, `SetKeyFrameInterval`, and so on) all take the schedule the change applies to as the first argument, so a camera carries different stream settings on different schedules.

**Discover valid inputs first.** `VideoStream.VideoCompressionCapabilities` reports the supported bit-rate range, frame-rate range, and supported resolutions for the device. Pick a `StreamSupportedResolution` from `VideoCompressionCapabilities.SupportedResolutions` rather than constructing one. `StreamConnectionType` is a `[Flags]` enum; `SupportedConnectionTypes` is a bitmask of every value the device supports.

```csharp
foreach (Guid streamGuid in camera.Streams)
{
    VideoStream stream = engine.GetEntity<VideoStream>(streamGuid);

    // Cap the always-on schedule at 4 Mbps.
    stream.SetMaximumAllowedBitRate(alwaysOnSchedule, 4_000_000);
}
```

## Bookmarks

A bookmark is a moment on a camera's timeline tagged for later reference. The SDK exposes bookmarks through three surfaces:

- **Events** raised on the camera: `CameraBookmarkEvent`, `CameraLiveBookmarkAddedEvent`, `CameraPlaybackBookmarkAddedEvent`.
- **Queries** through the report manager: `BookmarkEventQuery` retrieves bookmarks by camera and time range.
- **Actions** for event-to-action wiring: `AddBookmarkAction`, `EditBookmarkAction`, `DeleteBookmarkAction`.

For direct add, edit, and delete on the connected user's session, `Engine.ActionManager` exposes `AddCameraBookmark(Guid, DateTime, string)`, `EditCameraBookmark(Guid, DateTime, string)`, and `DeleteCameraBookmark(Guid, DateTime)`.

```csharp
engine.ActionManager.AddCameraBookmark(
    cameraGuid,
    DateTime.UtcNow,
    "Suspect entered the lobby");
```

For the `BookmarkEventQuery` filter properties, see [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference).

## Video protection

Video protection prevents a window of recorded video from being deleted by automatic cleanup. Use it to preserve evidence beyond the configured retention period.

For a known past window:

```csharp
DateTime start = new DateTime(2025, 1, 15, 9, 0, 0, DateTimeKind.Utc);
DateTime end = new DateTime(2025, 1, 15, 10, 0, 0, DateTimeKind.Utc);

camera.AddVideoProtection(start, end, duration: TimeSpan.FromDays(30));
```

For an ongoing recording (a window whose end is "now plus the trailing span"):

- `Camera.StartVideoProtection(TimeSpan span, TimeSpan duration)` protects the trailing `span` of recorded video for the protection duration.
- `Camera.StopVideoProtection(TimeSpan delay)` ends an ongoing protection after a delay.

To remove a protection on a specific past window, call `Camera.RemoveVideoProtection(DateTime startTime, DateTime endTime)`.

For protecting a window across multiple cameras at once, `Engine.ActionManager.AddVideoProtection(IEnumerable<Guid>, DateTime, DateTime, TimeSpan)` and the matching `RemoveVideoProtection` overload operate on a list of cameras.

## Status and health

Both `Camera` and `VideoUnit` inherit `IsOnline` and `RunningState` from `Entity`. Both raise `IsOnlineChanged` when their connectivity transitions; the event arg carries no payload, so read `unit.IsOnline` (or `camera.IsOnline`) directly inside the handler:

```csharp
unit.IsOnlineChanged += (sender, e) =>
{
    Console.WriteLine($"Unit online state changed: {unit.IsOnline}");
};
```

`Camera.SupportsLiveStreaming` reports `false` when the unit is offline or the live stream is not configured. For archiver-side per-camera health (recording problems, disk and encoder load), `ArchiverRole.ArchiverStatisticsCollection` exposes structured `RecordingProblem` entries that surface before archive queries reflect the issue. See [Archiver and auxiliary archiver roles](platform-sdk-archiver-role) for the full statistics surface.

For unit-level recovery, `Engine.ActionManager.ReconnectVideoUnit(Guid)` and `RebootVideoUnit(Guid)` are the operator-side actions.

## See also

- [About video](platform-sdk-video): the video hub.
- [Archive transfer](platform-sdk-archive-transfer): backup, retrieval, restore, and trickling.
- [Archiver and auxiliary archiver roles](platform-sdk-archiver-role): archiver-side recording defaults, statistics, and certificates.
- [Camera blocking](media-sdk-camera-blocking): operator privacy controls.
- [Enrolling a video unit](platform-sdk-enrolling-a-video-unit): standalone procedure.
- [Export archived media](media-sdk-export-archived-media): G64/G64x export.
- [Play video with Media SDK](media-sdk-play-video): live and playback rendering.
- [PTZ coordinates manager](media-sdk-ptz-coordinates-manager): PTZ control through the Media SDK.
