# About PlaybackStreamReader

`PlaybackStreamReader` connects to a recorded stream and reads raw frames in sequence. It exposes archived video, audio, or metadata as a frame-level data feed instead of a rendered player or an export package.

Use `PlaybackStreamReader` when the application needs the recorded bytes (analytics, custom investigation tools, batch processing). For a normal video playback experience, use [MediaPlayer](media-sdk-play-video). For an export package, use [MediaExporter](media-sdk-export-archived-media). To find out where recordings exist before reading, use [PlaybackSequenceQuerier](media-sdk-playback-sequence-querier).

## How reading works

Create a reader through one of three factory methods, depending on the kind of stream (`CreateVideoReader`, `CreateAudioReader`, `CreateReader`). Call `ConnectAsync`, then `SeekAsync(DateTime)` to position the reader at a UTC time, then read frames in a loop with `ReadAsync`.

`ConnectAsync` does not complete until at least one playback source is available. Call it before `SeekAsync` or `ReadAsync`; calling either before a successful connect raises `ConnectionLostException`.

`ReadAsync` returns a `RawDataContent` object for each frame. The reader signals end-of-recording by returning `null` from `ReadAsync` once. Calling `ReadAsync` again past the end without seeking throws `EndReachedException`.

`PlaybackStreamReader` implements `IDisposable` and exposes a `DisposeAsync()` method (returning `Task`) for asynchronous disposal. Use `await reader.DisposeAsync()` for async cleanup, or `reader.Dispose()` in synchronous contexts.

## PlaybackStreamReader

```csharp
using Genetec.Sdk.Media;
using Genetec.Sdk.Media.Reader;

PlaybackStreamReader reader =
    PlaybackStreamReader.CreateVideoReader(engine, cameraGuid);

try
{
    await reader.ConnectAsync();
    await reader.SeekAsync(startTimeUtc);

    while (true)
    {
        using RawDataContent content = await reader.ReadAsync();

        if (content == null)
        {
            break;
        }

        ProcessFrame(
            content.FrameTime,
            content.Data,
            content.Format);
    }
}
finally
{
    await reader.DisposeAsync();
}
```

## Factory methods

| Method | Use it for |
|---|---|
| `CreateVideoReader(IEngine, Guid cameraGuid)` | Recorded video for the camera. |
| `CreateAudioReader(IEngine, Guid cameraGuid)` | Recorded audio for the camera. |
| `CreateReader(IEngine, Guid cameraGuid, Guid streamGuid)` | A specific metadata stream associated with the camera. |

Each factory has an overload that accepts a playback source GUID as the last parameter. Use it when the application must read from one specific archive source instead of any available source. Find the playback source GUID with [PlaybackSequenceQuerier](media-sdk-playback-sequence-querier) `QuerySequencesBySourcesAsync`.

## ReadAsync results

`ReadAsync` returns one of:

| Result | Meaning | Handle by |
|---|---|---|
| `RawDataContent` | A frame is available. | Read the data, dispose the content, continue the loop. |
| `null` | The reader reached the end of recording (first time). | Break the loop, or call `SeekAsync` to resume from a different time. |
| `EndReachedException` | `ReadAsync` was called past the end without an intervening `SeekAsync`. | Seek to a new time before reading again. |
| `ConnectionLostException` | The reader is no longer connected to a playback source. | Reconnect or stop the workflow. |
| `TaskCanceledException` | The cancellation token canceled the operation. | End the reader workflow. |
| `ObjectDisposedException` | The reader has been disposed. | Do not reuse the instance. |

## RawDataContent

| Member | Type | Description |
|---|---|---|
| `FrameTime` | `DateTime` | UTC timestamp of the frame. |
| `IsKeyFrame` | `bool` | `true` when the frame is a key frame. |
| `Data` | `ArraySegment<byte>` | Raw frame bytes. Use `Data.Count` for the size. |
| `Format` | `EncodingType` | Codec the stream uses. |
| `MediaType` | `Guid` | Stream type identifier (video, audio, or metadata). |
| `PlaybackSourceGuid` | `Guid` | Source the frame was read from. |
| `Sequence` | `DateTimeRange` | The recorded sequence range that contains the frame. |

`RawDataContent` implements `IDisposable`. Use `using` when reading a frame so it disposes regardless of how the loop exits. Do not store `RawDataContent` past the iteration; copy the data into application-owned buffers if a later thread needs to process it.

## Cancellation

`ConnectAsync`, `SeekAsync`, and `ReadAsync` accept a cancellation token. Pass one when the read loop can be ended by the user (closing the view, switching cameras, ending the analytics window).

## See also

- [About PlaybackSequenceQuerier](media-sdk-playback-sequence-querier): Finding where recordings exist before reading frames.
- [About MediaExporter](media-sdk-export-archived-media): Producing G64 and G64x export packages from Security Center recordings.
- [About MediaPlayer](media-sdk-play-video): MediaPlayer WPF control for live, recorded, and local-file playback.
