# About PlaybackStreamReader

`PlaybackStreamReader` connects to a recorded stream and reads raw frames in sequence. It exposes archived video, audio, or metadata as a frame-level data feed instead of a rendered player or an export package.

Use `PlaybackStreamReader` when the application needs the recorded bytes for analytics, custom investigation tools, or batch processing. To play video, use [MediaPlayer](media-sdk-play-video). For an export package, use [MediaExporter](media-sdk-export-archived-media). To find out where recordings exist before reading, use [PlaybackSequenceQuerier](media-sdk-playback-sequence-querier).

## How reading works

Create a reader through `CreateVideoReader`, `CreateAudioReader`, or `CreateReader`, depending on the kind of stream. Call `ConnectAsync`, and then call `SeekAsync(DateTime)` to position the reader at a UTC time. Read frames in a loop with `ReadAsync`.

`ConnectAsync` does not complete until at least one playback source is available. Call `ConnectAsync` before `SeekAsync` or `ReadAsync`: the reader cannot seek until it is connected to a playback source.

`ReadAsync` returns a `RawDataContent` object for each frame. The reader signals end-of-recording by returning `null` from `ReadAsync` once. Calling `ReadAsync` again past the end without seeking throws `EndReachedException`.

`PlaybackStreamReader` implements `IDisposable` and exposes a `DisposeAsync()` method that returns `Task` for asynchronous disposal. Use `await reader.DisposeAsync()` for async cleanup, or `reader.Dispose()` in synchronous contexts.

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

After the end of recording, reposition the reader with `SeekAsync` before calling `ReadAsync` again. If the reader is no longer connected to a playback source, reconnect with `ConnectAsync` or end the workflow. Do not call `ReadAsync` on a disposed reader.

## RawDataContent

| Member | Type | Description |
|---|---|---|
| `FrameTime` | `DateTime` | UTC timestamp of the frame. |
| `IsKeyFrame` | `bool` | `true` when the frame is a key frame. |
| `Data` | `ArraySegment<byte>` | Raw frame bytes. Read `Data.Count` bytes starting at `Data.Offset` in `Data.Array`. |
| `Format` | `EncodingType` | Frame encoding or payload format. Overlay frames use `EncodingType.Overlay`. |
| `MediaType` | `Guid` | Stream type identifier (video, audio, or metadata). |
| `PlaybackSourceGuid` | `Guid` | Source the frame was read from. |
| `Sequence` | `DateTimeRange` | The recorded sequence range that contains the frame. |

`RawDataContent` implements `IDisposable`. Use `using` when reading a frame so it disposes regardless of how the loop exits. Do not store `RawDataContent` past the iteration; copy the data into application-owned buffers if a later thread needs to process it.

## Read a recorded overlay

Find the named overlay in `Camera.MetadataStreams`, and pass its `StreamId` to `CreateReader`. Use the stream identifier, not a layer identifier. One overlay stream can contain multiple layers.

The following method reads one frame and returns an application-owned copy of its bytes. It requires a connected `Engine`, a loaded `Camera`, the name used with `OverlayFactory.Get`, and a UTC time for which overlay data was recorded. It returns `null` if the reader reaches the end of recording without a frame.

```csharp
using System;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Media.Reader;

static async Task<byte[]> ReadOverlayFrameAsync(
    Engine engine,
    Camera camera,
    string overlayName,
    DateTime startTimeUtc,
    CancellationToken cancellationToken)
{
    MetadataStreamInfo stream = camera.MetadataStreams
        .FirstOrDefault(item => item.Name == overlayName);

    if (stream == null)
    {
        throw new InvalidOperationException(
            "The camera has no metadata stream with that name.");
    }

    using (PlaybackStreamReader reader =
        PlaybackStreamReader.CreateReader(engine, camera.Guid, stream.StreamId))
    {
        await reader.ConnectAsync(cancellationToken);
        await reader.SeekAsync(startTimeUtc, cancellationToken);

        using (RawDataContent frame = await reader.ReadAsync(cancellationToken))
        {
            if (frame == null)
            {
                return null;
            }

            byte[] payload = new byte[frame.Data.Count];
            Buffer.BlockCopy(frame.Data.Array, frame.Data.Offset, payload, 0, payload.Length);

            return payload;
        }
    }
}
```

Copy the bytes before disposing `RawDataContent`. For a sequence of frames, keep the reader connected and call `ReadAsync` in a loop. Preserve `FrameTime` and `IsKeyFrame` along with each copied payload when processing the sequence later.

A single overlay frame can contain several layers. Process all contained layers rather than assuming that each drawing call or `Update` produces one returned frame.

The returned bytes contain overlay data, including text, geometry, and embedded images. They are not rendered video frames. See [Recorded overlay content](media-sdk-overlay-factory#recorded-overlay-content) for the drawing information available in the payload.

## Inspect overlay content as JSON

An overlay payload is binary, not JSON. `PlaybackStreamReader` provides the frame bytes and timing information; it does not deserialize drawing objects or convert them to JSON. Calling a JSON serializer on the `byte[]` normally produces a Base64 string, which preserves the bytes but does not expose text, shapes, or coordinates as JSON properties.

To produce readable JSON, decode the overlay frame, extract the drawing XAML and embedded images, and map the recovered values to an application-defined JSON structure. This requires a decoder for the overlay format used by the recording. The reader does not provide that decoder or a JSON schema. Do not treat a decoder built for one SDK version as a version-independent format contract.

For example, a decoded frame can be projected into the following JSON. This example shows two layers and selected drawing fields. The property names belong to the application, not to a JSON response returned by Security Center.

```json
{
  "frameTimeUtc": "2026-10-19T09:01:32.927Z",
  "isKeyFrame": true,
  "layers": [
    {
      "id": "16e9797b-a126-4d00-98b3-3b06527e0bc9",
      "depth": 1,
      "canvas": { "width": 640, "height": 360 },
      "durationSeconds": 22,
      "displayedByDefault": true,
      "elements": [
        {
          "type": "ellipse",
          "center": { "x": 120, "y": 100 },
          "radiusX": 70,
          "radiusY": 35,
          "fill": "#FF00FF00",
          "stroke": { "color": "#FFFF0000", "thickness": 3 }
        }
      ]
    },
    {
      "id": "3c51fe41-41e8-4685-ba6d-5d55e896e888",
      "depth": 8,
      "canvas": { "width": 640, "height": 360 },
      "durationSeconds": 24,
      "displayedByDefault": false,
      "text": "Overlay Unicode: cafe é 测试",
      "elements": [
        {
          "type": "textRun",
          "text": "Overlay Unicode: cafe é ",
          "baseline": { "x": 20, "y": 52.12 },
          "fontSize": 24,
          "color": "#FFFFFFFF"
        },
        {
          "type": "textRun",
          "text": "测试",
          "baseline": { "x": 282.78, "y": 52.12 },
          "fontSize": 24,
          "color": "#FFFFFFFF"
        }
      ]
    }
  ]
}
```

The combined `text` value above joins two glyph runs produced by font fallback. Text positions are glyph baselines, so they differ from the top-left point passed to `DrawText`. For image layers, the JSON representation can include PNG bytes as Base64 and a list of destination rectangles that reference the image.

This projection is useful for inspection and searching. Reproducing the drawing requires retaining the complete drawing data, including font and glyph metrics, clipping, and image placements, rather than only the selected fields shown above.

## Encryption and readback

Use the same reader workflow for recordings made with each `EncryptionType` value:

| Recording encryption setting | Overlay readback |
|---|---|
| `None` | Returns the overlay frame payload. |
| `SRTP_InTransit` | Returns the overlay frame payload after SDK transport handling. |
| `SRTP_InTransit_AtRest` | Returns the overlay frame payload when the client has the required decryption certificate and private key. |

With the required certificate available, all three settings allow the drawing content to be recovered, including text, geometry, colors, image bytes, layer properties, and timing. Keep encrypted recordings encrypted and let the SDK handle playback decryption; the application processes the bytes returned by `ReadAsync`.

## Metadata access options

Use the API that matches the required result:

| Required result | SDK member |
|---|---|
| Recorded metadata frames for application processing | `PlaybackStreamReader.CreateReader` followed by `ReadAsync`. |
| Live or recorded overlays displayed over video | `MediaPlayer.SubscribeMetadataStream`. |
| A locator for a live or recorded metadata stream | `MediaUrl.BuildMetadataStreamUrl(Engine, Guid, Guid, Guid, bool)`. Pass `true` for live or `false` for playback. |
| Stream and file information from an exported G64x package | `MediaFile.UniqueSources` and `MediaFile.ContainedFiles`. These describe the package rather than decode its drawing frames. |

`BuildMetadataStreamUrl` returns a Security Center media locator. Consuming that locator requires a media client that supports the stream and its configured security. It is not an HTTP JSON endpoint or a Media Gateway URL. Use `PlaybackStreamReader` when the application needs recorded metadata bytes through the Media SDK.

## Cancellation

`ConnectAsync`, `SeekAsync`, and `ReadAsync` accept a cancellation token. Pass one when the user can end the read loop by closing the view, switching cameras, or ending the analytics window.

## See also

- [About PlaybackSequenceQuerier](media-sdk-playback-sequence-querier): Finding where recordings exist before reading frames.
- [About MediaExporter](media-sdk-export-archived-media): Producing G64 and G64x export packages from Security Center recordings.
- [About MediaPlayer](media-sdk-play-video): MediaPlayer WPF control for live, recorded, and local-file playback.
- [About OverlayFactory](media-sdk-overlay-factory): Create overlays and understand the recorded drawing content.
- [About media file formats](media-sdk-media-file-formats): Retain overlay streams in G64x exports.
