# About video

In Security Center, video is delivered by a small set of related entities. A `VideoUnit` represents a piece of video hardware (an IP camera, an encoder, a video server). Each unit exposes one or more `Camera` entities, the logical channels that produce video. Each `Camera` has one or more `VideoStream` entities (the resolution and quality variants the device offers) and is owned by an `ArchiverRole` (or an `AuxiliaryArchiverRole`) that records its video.

The four conceptual layers of the video subsystem:

- **Hardware**: `VideoUnit`, the device. Cameras hang off it.
- **Logical channels**: `Camera`, the entity an integration usually works with.
- **Streams**: `VideoStream` per camera, plus a `StreamingType`-based binding that decides which stream is used for live, remote, recording, and quality-tiered display.
- **Storage**: `ArchiverRole` and `AuxiliaryArchiverRole`, the server-side roles that record and protect the video.

## Where to go next

- **Camera configuration, recording, manual record, video protection, and bookmarks**: see [About cameras](platform-sdk-cameras).
- **Archiver-side configuration, statistics, certificates, and stream encryption**: see [Archiver and auxiliary archiver roles](platform-sdk-archiver-role).
- **Backup, retrieval, restore, and trickling between archivers**: see [Archive transfer](platform-sdk-archive-transfer).
- **Bookmark and archiver event queries, archive transfer history**: see [Platform SDK report manager](platform-sdk-report-manager) and [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference).
- **Live and playback rendering, export, and PTZ control**: use the Media SDK. Start at [Media SDK overview](media-sdk-overview).

## Stream usage by streaming type

The SDK binds each stream to a *streaming type* (an intent like Live, Archiving, or low-quality) and applications retrieve a stream by intent rather than by guessing which physical stream is which. Change which stream serves a given role through `Camera.SetStreamUsage(StreamingType, Guid)`. Multicast address, preferred and supported connection types, and the compression configurations are defined directly on `VideoStream`. Bit rate, frame rate, resolution, and key-frame interval are defined on each compression configuration that a `VideoStream` exposes. For the setters, see [About cameras](platform-sdk-cameras).

## Recording inheritance

A camera records when a recording mode fires. The mode and schedule live on `Camera.RecordingConfiguration`. When `UseCustomRecordingSettings` is `false`, the camera inherits its recording configuration from the parent `ArchiverRole`. When `true`, the camera's local configuration is used. This inheritance is the lever for installation-wide defaults: configure the archiver once and most cameras follow it.

## Archives go through the report manager

Recorded video on an archiver is the *archive*. Archives are queried through the report manager, not read off the camera directly:

- `ArchiverEventQuery` for recording-state changes, archiving start and stop events, and recording problems.
- `BookmarkEventQuery` for operator-tagged moments on a camera.

Bookmarks are also exposed through events (`CameraBookmarkEvent`, `CameraLiveBookmarkAddedEvent`, `CameraPlaybackBookmarkAddedEvent`) and through `AddBookmarkAction`/`EditBookmarkAction`/`DeleteBookmarkAction`. *Video protection* (`Camera.AddVideoProtection`, `Camera.RemoveVideoProtection`, `Camera.StartVideoProtection`, `Camera.StopVideoProtection`) prevents an archive segment from being deleted by automatic cleanup.

## Archive transfer taxonomy

*Archive transfer* is the workflow that moves recordings between archivers:

- **Backup** copies video from a primary archiver to a backup archiver.
- **Retrieval** pulls archived video from edge storage on a camera back to a primary archiver.
- **Restore** brings archived data back into a designated archiver.
- **Trickling** moves archives at low bandwidth, typically across federated installations.

For the builder pattern, manual transfer services, and `Apply`/`Start`/`Stop` operations, see [Archive transfer](platform-sdk-archive-transfer).

## Health signals

`ArchiverRole.ArchiverStatisticsCollection` is indexed per archiver server. Each element reports aggregate figures (active and archiving camera counts, network throughput) and disk group statistics; within a disk group, the per-encoder statistics report a recording problem, such as a stream not being received or the disk being full, when a stream cannot be recorded. Treat this as the early signal: a recording problem appears here before it shows up in archive queries. `Camera.SupportsLiveStreaming` is a capability of the camera; it is `false` for ghost cameras and wearable cameras and does not indicate whether the unit is online or the stream is currently configured. Check `Camera.IsOnline` and the camera's stream configuration separately. Both `VideoUnit` and `Camera` raise `IsOnlineChanged` when their connectivity transitions.

## See also

- [About cameras](platform-sdk-cameras): Camera configuration, recording, manual record, video protection, and bookmarks.
- [Archiver and auxiliary archiver roles](platform-sdk-archiver-role): Archiver configuration, statistics, and certificates.
- [Archive transfer](platform-sdk-archive-transfer): Backup, retrieval, restore, and trickling.
- [Media SDK overview](media-sdk-overview): Live and playback rendering, export, PTZ.
