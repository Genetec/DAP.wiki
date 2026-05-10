# About cameras

A `Camera` is the SDK's logical channel for video. It represents one feed produced by a piece of video hardware. Each camera lives on a parent `VideoUnit` (the device: IP camera, encoder, or video server) and is recorded by an `ArchiverRole` or `AuxiliaryArchiverRole`. Operators view the camera's live and playback streams in Security Desk; SDK applications configure the camera, manage its recording behavior, work with its archives, and observe its status.

Common use cases:

- Configure a camera's recording schedule and retention as part of an automated commissioning workflow.
- Read or change the per-stream bit rate, frame rate, or resolution to match a deployment's network or quality requirements.
- Trigger a manual recording in response to an external event (a paging system alert, a custom analytics rule).
- Protect a window of recorded video from automatic cleanup in support of an investigation.
- Observe a camera going offline so the integration can alert an operator before video loss is missed.
- Read the network and identification details of a video unit for inventory or audit purposes.

## The camera and video unit entity model

A `VideoUnit` is the SDK entity for a piece of video hardware. It owns identification metadata, network configuration, and a collection of cameras. A `Camera` is a logical channel hanging off the unit. A unit can host one or many cameras; a camera always has exactly one parent video unit.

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

VideoUnit identification is read-only: `Manufacturer`, `Model`, `SerialNumber`, `MacAddress`, `FirmwareVersion`, `HardwareVersion`. The writable surface is the network and credentials side: `Hostname`, `IPAddress`, `SubnetMask`, `Gateway`, `Dhcp`, `Username`, `Password`, `UseDefaultLogon`, plus `TimeZone` and `GeographicalLocation`.

For atomic network changes, prefer `UpdateNetworkSettings(IPAddress, IPAddress, IPAddress)`, which validates the combination as a unit. `IsNetworkSettingsCombinationValid(...)` lets the integration pre-check before committing.

## Recording configuration

A camera records when a recording mode fires. The camera's `RecordingConfiguration` is an `ICameraRecordingConfiguration`. When `UseCustomRecordingSettings` is `true`, the camera's local configuration is used. When `false`, the camera inherits the configuration from its parent `ArchiverRole`.

The configuration surface:

- General: `AudioRecording`, `AutomaticCleanup`, `RetentionPeriod`.
- Pre/post-event timings: `PreEventRecordingTime`, `PostEventRecordingTime`, `DefaultManualRecordingTime`.
- Scheduled modes: `ScheduledRecordingModes`, a read-only `IReadOnlyCollection<ScheduledRecordingMode>` listing the (schedule, recording mode) pairs configured on the camera.
- Inheritance: `UseCustomRecordingSettings`.
- Redundancy: `RedundantArchiving`.
- Encryption: `EncryptionEnabled`, `EncryptionType`.

`RecordingMode` enum values: `Off`, `Continuous`, `OnMotionOrManual`, `Manual`.

Read the configured scheduled modes:

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);
ICameraRecordingConfiguration recording = camera.RecordingConfiguration;

foreach (ScheduledRecordingMode mode in recording.ScheduledRecordingModes)
{
    Console.WriteLine($"Schedule {mode.Schedule}: {mode.Mode}");
}
```

Mutate scheduled modes through the methods inherited from `IRecordingConfiguration`:

- `SetScheduledRecordingModes(params ScheduledRecordingMode[] modes)`: replace the entire list.
- `AddScheduledRecordingModes(params ScheduledRecordingMode[] modes)`: append entries.
- `RemoveScheduledRecordingModes(params ScheduledRecordingMode[] modes)`: drop entries.

A `ScheduledRecordingMode` is built through the static factory `ScheduledRecordingMode.CreateFrom(Schedule schedule, RecordingMode mode)`. Static singletons `ContinuousRecording`, `ManualRecording`, `OffRecording`, and `OnMotionOrManualRecording` are also exposed for the always-schedule shortcut.

```csharp
Schedule alwaysOn = engine.GetEntity<Schedule>(scheduleGuid);

ScheduledRecordingMode mode = ScheduledRecordingMode.CreateFrom(
    alwaysOn,
    RecordingMode.Continuous);

recording.SetScheduledRecordingModes(mode);
```

## Manual recording control

Trigger and stop a manual recording on a camera. The two supported overloads accept a duration and a lock flag (the lock keeps the recording active for the full duration even if the trigger condition stops):

```csharp
camera.StartRecording(
    recordingLength: TimeSpan.FromMinutes(2),
    locked: true);

// Stop the recording explicitly when needed.
camera.StopRecording();
```

A four-argument `StartRecording(TimeSpan, bool, Guid)` overload directs the recording at a specific archiver when the camera has multiple archiver targets. `StopRecording(Guid targetedRole)` is the matching stop overload.

The older `StartRecording(TimeSpan)`, `StartRecording(TimeSpan, RecordingInitiator)`, `StopRecording(TimeSpan)`, and `StopRecording(TimeSpan, RecordingInitiator)` overloads are obsolete; use the lock-flag versions instead.

For triggering a manual recording on a camera the integration may not hold an entity reference for, `Engine.ActionManager.StartRecording(Guid camera, TimeSpan recordingLength, bool locked)` and `StopRecording(Guid camera)` provide the equivalent operations through the action manager.

## Video streams and stream usage

A camera typically exposes several `VideoStream` entities representing different resolution and quality variants the device supports. The SDK binds each stream to a *streaming type* (the role the stream serves) so applications retrieve a stream by streaming type rather than by guessing which physical stream is which.

`StreamingType` enum: `Live` (0), `Remote` (1), `HighQuality` (2), `LowQuality` (3), `Archiving` (4).

`Camera.Streams` is a list of stream Guids attached to the camera. `Camera.StreamUsages` is a list of `VideoStreamUsage` entries, each pairing a stream Guid with a `StreamingType`. `Camera.SetStreamUsage(StreamingType, Guid)` binds a stream to a role.

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);

foreach (VideoStreamUsage usage in camera.StreamUsages)
{
    VideoStream stream = engine.GetEntity<VideoStream>(usage.Stream);
    Console.WriteLine($"{usage.Usage}: {stream.Name}");
}

// Bind the high-quality stream to a specific stream Guid.
camera.SetStreamUsage(StreamingType.HighQuality, hqStreamGuid);
```

Per-stream configuration lives on `VideoStream`. Each setter takes the schedule the change applies to as the first argument, so the camera can carry different stream settings on different schedules:

- Bit rate: `SetBitRate(Guid schedule, int bitRate)`, `SetMaximumAllowedBitRate(Guid schedule, int maximumAllowedBitRate)`, `SetConstantBitRate(Guid schedule, bool constantBitRate)`.
- Frame rate: `SetFrameRate(Guid schedule, int frameRate)`, `SetDynamicFrameRate(Guid schedule, bool dynamicFrameRate)`, `SetDynamicFrameRateMinimumFrameRate(Guid schedule, int minimum)`.
- Resolution: `SetResolution(Guid schedule, StreamSupportedResolution resolution)`, `SetCompressionResolution(Guid schedule, StreamSupportedResolution resolution)`.
- Recording cadence: `SetRecordingFrameInterval(Guid schedule, RecordingFrameInterval interval)`.
- Key-frame interval: `SetKeyFrameInterval(Guid schedule, int keyFrameInterval, KeyFrameIntervalMeasure measure)`, `SetKeyFrameIntervalMeasure(Guid schedule, KeyFrameIntervalMeasure measure)`, `SetDynamicKeyFrameInterval(Guid schedule, bool dynamicKeyFrameInterval)`, `SetDynamicKeyFrameIntervalMaximumLength(Guid schedule, int maximumLength)`.

Read-side properties on `VideoStream`:

- `VideoCompressionCapabilities`: the supported bit-rate range, frame-rate range, and supported resolutions for this device. Use this to discover valid inputs before calling the setters.
- `VideoCompressions` and `VideoCompressionAlgorithm`: per-codec configuration and the active codec.
- `PreferredConnectionType` (read+write) and `SupportedConnectionTypes` (read-only): `StreamConnectionType` is a `[Flags]` enum with values `Unknown`, `Unicast`, `Multicast`, `Tcp`, `RtspStreamOverHttp`, `SameAsUnit`, plus RTSP-over-TCP/HTTPS variants and `BestAvailable`. `SupportedConnectionTypes` is a bitmask of every value the device supports.
- `MulticastAddress`, `MulticastAddressIPv6` (read+write).
- `BoostQualityOnEventRecording` and `BoostQualityOnManualRecording`: per-stream boost-quality profiles applied during the corresponding recording events.

`StreamSupportedResolution` (the input type for the resolution setters) carries `Width`, `Height`, `PalWidth`, `PalHeight`, `OmnicastResolution`, and `IsImageCropped`. Pick a resolution from `VideoCompressionCapabilities.SupportedResolutions` to ensure the device supports it.

`RecordingFrameInterval` enum sets the recording frame rate independently of the encoder's output. Values include `RecordAllFrames`, `RecordAllKeyFrames`, and a series of fractional rates (for example `Record10FramePer1Second`, `Record1FramePer5Seconds`, `Record1FramePer1Minute`).

```csharp
Camera camera = engine.GetEntity<Camera>(cameraGuid);

foreach (Guid streamGuid in camera.Streams)
{
    VideoStream stream = engine.GetEntity<VideoStream>(streamGuid);

    // Apply a 4 Mbps cap on the always-on schedule.
    stream.SetMaximumAllowedBitRate(alwaysOnSchedule, 4_000_000);
}
```

## Bookmarks

A bookmark is a moment on a camera's timeline that an operator (or an SDK application) tagged for later reference. Bookmarks have a timestamp on a camera, a textual description, and integrate with the report manager for historical retrieval.

The SDK exposes bookmarks through three surfaces:

- **Events**: `CameraBookmarkEvent`, `CameraLiveBookmarkAddedEvent`, and `CameraPlaybackBookmarkAddedEvent` fire on the camera when a bookmark is added.
- **Queries**: `BookmarkEventQuery` retrieves bookmarks by camera and time range. Run it through the report manager.
- **Actions**: `AddBookmarkAction`, `EditBookmarkAction`, and `DeleteBookmarkAction` modify bookmarks in event-to-action wiring.

For direct add, edit, and delete operations on the connected user's session, `Engine.ActionManager` exposes:

- `AddCameraBookmark(Guid cameraGuid, DateTime bookmarkTimestamp, string description)`
- `EditCameraBookmark(Guid cameraGuid, DateTime bookmarkTimestamp, string description)`
- `DeleteCameraBookmark(Guid cameraGuid, DateTime bookmarkTimestamp)`

```csharp
engine.ActionManager.AddCameraBookmark(
    cameraGuid,
    DateTime.UtcNow,
    "Suspect entered the lobby");
```

For the `BookmarkEventQuery` filter properties and the supported execution patterns, see [Platform SDK report manager](platform-sdk-report-manager) and [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference).

## Video protection

Video protection prevents a window of recorded video from being deleted by automatic cleanup. Use it to preserve evidence beyond the configured retention period.

- `Camera.AddVideoProtection(DateTime startTime, DateTime endTime, TimeSpan duration)` protects a past time range for the specified duration.
- `Camera.RemoveVideoProtection(DateTime startTime, DateTime endTime)` removes a previously applied protection.
- `Camera.StartVideoProtection(TimeSpan span, TimeSpan duration)` protects an ongoing recording, covering the trailing `span` of recorded video for the given protection duration.
- `Camera.StopVideoProtection(TimeSpan delay)` ends an ongoing protection after the delay.

```csharp
DateTime start = new DateTime(2025, 1, 15, 9, 0, 0, DateTimeKind.Utc);
DateTime end = new DateTime(2025, 1, 15, 10, 0, 0, DateTimeKind.Utc);

camera.AddVideoProtection(start, end, duration: TimeSpan.FromDays(30));
```

For protecting a window across multiple cameras at once, `Engine.ActionManager` exposes:

- `AddVideoProtection(IEnumerable<Guid> cameraGuids, DateTime startTime, DateTime endTime, TimeSpan duration)`
- `RemoveVideoProtection(IEnumerable<Guid> cameraGuids, DateTime startTime, DateTime endTime, TimeSpan duration)`

## Status and health

Both `Camera` and `VideoUnit` inherit `IsOnline` and `RunningState` from `Entity`. `IsOnline` reports current connectivity. `RunningState` reports the operational state machine (a `State` value such as `Running`, `Maintenance`, `Lost`, etc.).

```csharp
VideoUnit unit = engine.GetEntity<VideoUnit>(unitGuid);

Console.WriteLine($"Unit online: {unit.IsOnline}");
Console.WriteLine($"Running state: {unit.RunningState}");

unit.IsOnlineChanged += (sender, e) =>
{
    Console.WriteLine($"Unit online state changed: {unit.IsOnline}");
};
```

`Camera.SupportsLiveStreaming` reports whether the camera currently supports a live feed (false when the unit is offline or the live stream is not configured). `Camera.VideoSignalRate` reports the analog video signal rate where applicable.

For archiver-side per-camera health (recording problems, disk and encoder load), see `ArchiverRole.ArchiverStatisticsCollection` covered in [Archiver and auxiliary archiver roles](platform-sdk-archiver-role).

For unit-level reconnect or reboot operations, `Engine.ActionManager` exposes:

- `ReconnectVideoUnit(Guid videoUnitGuid)`
- `RebootVideoUnit(Guid videoUnitGuid)`

## Adjacent video topics

A camera is part of a larger video pipeline. The hub page covers the surrounding context. For specific concerns:

- **PTZ control**: see [PTZ coordinates manager](media-sdk-ptz-coordinates-manager). The Platform SDK's `PtzCapabilities` and `IPtzCapabilities` describe what the camera supports; the runtime PTZ commands are issued through the Media SDK.
- **Live and playback rendering**: see [Play video with Media SDK](media-sdk-play-video).
- **Export**: see [Export archived media](media-sdk-export-archived-media).
- **Camera blocking** (operator privacy controls): see [Camera blocking](media-sdk-camera-blocking).
- **Map placement**: see [Maps](platform-sdk-maps).

## Enrolling a video unit

The end-to-end workflow to add a new video unit to a running archiver. The result is an enrolled `VideoUnit`, its `Camera` entities visible in the system, and an `EnrollmentResult.Added` event raised on the unit manager.

### Prerequisites

- The Media SDK license option must be enabled.
- The target `ArchiverRole` must be running.
- You must know the unit's manufacturer name, product type, address (IP or hostname), port, and login credentials.

### Procedure

1. Subscribe to the enrollment status event on `IVideoUnitManager` before sending the request. Only units enrolled by this session raise this event.

   ```csharp
   engine.VideoUnitManager.EnrollmentStatusChanged += (sender, e) =>
   {
       Console.WriteLine($"Address: {e.Address}, result: {e.EnrollmentResult}");
       if (e.EnrollmentResult == EnrollmentResult.Added)
           Console.WriteLine($"Enrolled unit guid: {e.Unit}");
   };
   ```

2. Discover the product information for the target manufacturer. `FindProductsByManufacturer` returns a `VideoUnitProductInfo` for each product type the manufacturer reports.

   ```csharp
   VideoUnitProductInfo productInfo = engine.VideoUnitManager
       .FindProductsByManufacturer("Axis")
       .FirstOrDefault(p => p.ProductType == "M3045-V");
   ```

3. Build an `AddVideoUnitInfo` with the unit's address and credentials. Pass `useDefaultCredentials: false` when supplying an explicit username and password. The example uses `NetworkCredential.SecurePassword` to convert a plaintext password into a `SecureString`.

   ```csharp
   var endpoint = new IPEndPoint(IPAddress.Parse("192.168.1.50"), 80);

   var unitInfo = new AddVideoUnitInfo(productInfo, endpoint, useDefaultCredentials: false)
   {
       UserName = "admin",
       Password = new NetworkCredential("", "admin-password").SecurePassword,
   };
   ```

4. Send the enrollment request to the archiver and inspect the immediate response. `AddUnitResponse.Error` and `MissingInformation` report whether the request itself was accepted; the actual enrollment outcome arrives later through the event.

   ```csharp
   AddUnitResponse response = await engine.VideoUnitManager
       .AddVideoUnit(unitInfo, archiverRoleGuid);

   if (response.Error != Error.None)
       Console.WriteLine($"Request rejected: {response.Error}, missing: {response.MissingInformation}");
   ```

5. Wait for `EnrollmentStatusChanged` to fire with `EnrollmentResult.Added`. The event also reports terminal failures including `BadLogin`, `LicenseError`, `Timeout`, `AlreadyAdded`, and `AlreadyExistingElsewhere`.

To attach the unit's cameras to a specific area on enrollment, use the `AddVideoUnit(AddVideoUnitInfo, Guid archiverRole, Guid area)` overload. To remove a unit, call `engine.VideoUnitManager.DeleteVideoUnit(unitGuid, deleteVideoArchives)`; setting `deleteVideoArchives` to `false` converts the unit's cameras into ghost cameras and preserves the recorded archives.

## See also

- [About video](platform-sdk-video): the video hub.
- [Archive transfer](platform-sdk-archive-transfer): Backup, retrieve, restore, and trickling workflows that move recorded video between archivers.
- [Platform SDK report manager](platform-sdk-report-manager) and [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference): bookmark queries, archiver event queries, and other video-related queries.
- [Workspace SDK monitors](workspace-sdk-monitors) and [Workspace SDK tiles](workspace-sdk-tiles): displaying video in Security Desk.
