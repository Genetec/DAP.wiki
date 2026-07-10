# Getting started with the Media SDK

Most Media SDK workflows start with a connected Platform SDK `Engine` and end with one or more Media SDK components disposed. The file-based components, the G64 converters and `FileCryptingManager`, work on local files and do not need an `Engine`. This page covers the setup, the order in which things must happen, and the rules that apply across components.

## Prerequisites

Before any Media SDK code runs, the application needs:

- The Security Center SDK installed on the machine.
- A valid SDK certificate and a Security Center license that includes Media SDK access.
- An application that targets .NET Framework. The Media SDK runs on .NET Framework only and is not supported on .NET 8, including the `net8.0-windows` SDK build; the DAP Media SDK samples target `net481`.
- References to `Genetec.Sdk.dll` (the Platform SDK) and `Genetec.Sdk.Media.dll` (the Media SDK).
- A Platform SDK `Engine` that is logged on to a Directory, for workflows that access Security Center video, audio, or export data. The file-based converters and `FileCryptingManager` do not need one.
- The Security Center privileges required for the operation: live video, playback, export, PTZ control, audio transmission, and so on.
- The identifier for what you're working with: a camera GUID, a stream GUID, a destination folder, or a local file path.

`MediaPlayer` is a WPF control. The headless components (`VideoSourceFilter`, `MediaExporter`, `PlaybackStreamReader`, the converters) do not require WPF but still hold native media resources and must be disposed.

## Order of operations

Media SDK components do not authenticate. Log on with the Platform SDK first, then hand the connected engine to the Media SDK component you need.

1. Create and connect the Platform SDK `Engine`.
2. Resolve the camera, stream, or other entity you need from the Platform SDK.
3. Create the Media SDK component.
4. Before `Initialize`, set the properties that the SDK only accepts before initialization, such as `VideoSourceFilter.ForceYUVOutput`, `AllowSharedPlayback` on `VideoSourceFilter` or `AudioVideoSourceFilter`, and `MediaPlayer.HardwareAccelerationEnabled`. Other properties, such as `AudioVideoSourceFilter.IsAudioEnabled`, can be changed after initialization.
5. Subscribe to the events you need.
6. Call `Initialize` (or the equivalent constructor / factory method).
7. Start the operation: `PlayLive`, `PlayArchive`, `ExportAsync`, `ConvertAsync`, `BeginEncryption` / `EndEncryption`, and similar.

Setting `VideoSourceFilter.ForceYUVOutput`, `AllowSharedPlayback`, or `MediaPlayer.HardwareAccelerationEnabled` after `Initialize` throws `InvalidOperationException`. `AudioVideoSourceFilter.IsAudioEnabled` does not have that restriction.

## Next steps

- [About MediaPlayer](media-sdk-play-video)
- [About VideoSourceFilter](media-sdk-video-source-filter)
- [About MediaExporter](media-sdk-export-archived-media)
- [About camera blocking](media-sdk-camera-blocking)
