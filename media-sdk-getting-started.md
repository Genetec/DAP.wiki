# Getting started with the Media SDK

Every Media SDK workflow starts with a connected Platform SDK `Engine` and ends with one or more Media SDK components disposed. This page covers the setup, the order in which things must happen, and the rules that apply across components.

## Prerequisites

Before any Media SDK code runs, the application needs:

- The Security Center SDK installed on the machine.
- A valid SDK certificate and a Security Center license that includes Media SDK access.
- An application that targets .NET Framework. The Media SDK runs on .NET Framework only and is not supported on .NET 8, including the `net8.0-windows` SDK build; the DAP Media SDK samples target `net481`.
- References to `Genetec.Sdk.dll` (the Platform SDK) and `Genetec.Sdk.Media.dll` (the Media SDK).
- A Platform SDK `Engine` that is signed in to a Directory.
- The Security Center privileges required for the operation: live video, playback, export, PTZ control, audio transmission, and so on.
- The identifier for what you're working with: a camera GUID, a stream GUID, a destination folder, or a local file path.

`MediaPlayer` is a WPF control. The headless components (`VideoSourceFilter`, `MediaExporter`, `PlaybackStreamReader`, the converters) do not require WPF but still hold native media resources and must be disposed.

## Order of operations

Media SDK components do not authenticate. Sign in with the Platform SDK first, then hand the connected engine to the Media SDK component you need.

1. Create and connect the Platform SDK `Engine`.
2. Resolve the camera, stream, or other entity you need from the Platform SDK.
3. Create the Media SDK component.
4. Before `Initialize`, set the properties that the SDK only accepts before initialization, such as `VideoSourceFilter.ForceYUVOutput` and `AllowSharedPlayback` on `VideoSourceFilter` or `AudioVideoSourceFilter`. Other properties, such as `AudioVideoSourceFilter.IsAudioEnabled` and `MediaPlayer.HardwareAccelerationEnabled`, can be changed after initialization.
5. Subscribe to the events you need.
6. Call `Initialize` (or the equivalent constructor / factory method).
7. Start the operation: `PlayLive`, `PlayArchive`, `ExportAsync`, `ConvertAsync`, `BeginEncryption` / `EndEncryption`, and similar.

Setting `VideoSourceFilter.ForceYUVOutput` or `AllowSharedPlayback` after `Initialize` throws `InvalidOperationException`. `AudioVideoSourceFilter.IsAudioEnabled` and `MediaPlayer.HardwareAccelerationEnabled` do not have that restriction.

## Identifiers

| Identifier | Used by | Notes |
|---|---|---|
| Camera GUID | `MediaPlayer`, source filters, `MediaExporter`, `PlaybackStreamReader`, overlays, PTZ managers, audio components, `AnalogMonitorController` | Resolve through the Platform SDK before passing it to the Media SDK. |
| Stream GUID | Metadata stream reading and sequence queries | Use the camera GUID for normal video and audio. Use a stream GUID only when the workflow targets a metadata stream. |
| Playback source GUID | `PlaybackStreamReader` and `PlaybackSequenceQuerier` | Required when the application must read from one specific archive source rather than letting Security Center pick. |
| Client subnet GUID | Route selection on player-style components and `MediaExporter` | Pass `Guid.Empty` for the default media route. |
| Local file path | `MediaPlayer.OpenFile`, `MediaFile`, the converters, `FileCryptingManager` | Validate the path exists and is readable before starting a long-running operation. |
| `DateTimeRange` | Export, sequence query, audit reports, recorded-stream reading | Always UTC. Convert at the UI boundary. |

## Disposal

Most Media SDK components implement `IDisposable` and hold native resources. Dispose them when the workflow ends.

Frame event arguments are a special case. `FrameDecodedEventArgs`, `AudioFrameDecodedEventArgs`, and the `DecodedFrameContent` / `DecodedAudioFrameContent` they carry hold native buffers that the SDK reuses. Dispose the event argument before the handler returns; reading buffer pointers after disposal is undefined. See [VideoSourceFilter](media-sdk-video-source-filter) for the full rule.

`MediaPlayer.CleanUpStaticResources()` exists for one-time process shutdown. It releases the static resources held by `PublicMediaPlayerProxy`, the abstract base shared by `VideoSourceFilter` and `AudioVideoSourceFilter`. Call it once when the application is finished with `MediaPlayer` and any source-filter components. `MediaExporter` and `PlaybackStreamReader` do not share these resources and are not affected.

## Next steps

- [About MediaPlayer](media-sdk-play-video)
- [About VideoSourceFilter](media-sdk-video-source-filter)
- [About MediaExporter](media-sdk-export-archived-media)
- [About camera blocking](media-sdk-camera-blocking)
