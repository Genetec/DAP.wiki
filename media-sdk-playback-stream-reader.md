# About PlaybackStreamReader

`PlaybackStreamReader` connects to a recorded stream and reads raw frames in sequence. It exposes archived video, audio, or metadata as a frame-level data feed instead of a rendered player or an export package.

Use `PlaybackStreamReader` when the application needs the recorded bytes for analytics, custom investigation tools, or batch processing. To play video, use `MediaPlayer`. For an export package, use `MediaExporter`. To find out where recordings exist before reading, use `PlaybackSequenceQuerier`.

## How reading works

Create a reader through `CreateVideoReader`, `CreateAudioReader`, or `CreateReader`, depending on the kind of stream. Call `ConnectAsync`, and then call `SeekAsync(DateTime)` to position the reader at a UTC time. Read frames in a loop with `ReadAsync`.

`ConnectAsync` does not complete until at least one playback source is available. Call `ConnectAsync` before `SeekAsync` or `ReadAsync`: the reader cannot seek until it is connected to a playback source.

`ReadAsync` returns a `RawDataContent` object for each frame. The reader signals end-of-recording by returning `null` from `ReadAsync` once. Calling `ReadAsync` again past the end without seeking throws `EndReachedException`.

`PlaybackStreamReader` implements `IDisposable` and exposes a `DisposeAsync()` method that returns `Task` for asynchronous disposal. Use `await reader.DisposeAsync()` for async cleanup, or `reader.Dispose()` in synchronous contexts.

## PlaybackStreamReader

```csharp
using System;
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

        Console.WriteLine($"{content.FrameTime:O} | Format={content.Format} | Bytes={content.Data.Count}");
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

Each factory has an overload that accepts a playback source GUID as the last parameter. Use it when the application must read from one specific archive source instead of any available source. Find the playback source GUID with the `QuerySequencesBySourcesAsync` method of `PlaybackSequenceQuerier`.

## ReadAsync results

`ReadAsync` returns one of:

| Result | Meaning | Handle by |
|---|---|---|
| `RawDataContent` | A frame is available. | Read the data, dispose the content, and continue the loop. |
| `null` | The reader reached the end of recording for the first time. | Break the loop, or call `SeekAsync` to resume from a different time. |

After the end of recording, reposition the reader with `SeekAsync` before calling `ReadAsync` again. If the reader is no longer connected to a playback source, reconnect with `ConnectAsync` or end the workflow. Do not call `ReadAsync` on a disposed reader.

## RawDataContent

| Member | Type | Description |
|---|---|---|
| `FrameTime` | `DateTime` | UTC timestamp of the frame. |
| `IsKeyFrame` | `bool` | `true` when the frame is a key frame. |
| `Data` | `ArraySegment<byte>` | Raw frame bytes. Read `Data.Count` bytes starting at `Data.Offset` in `Data.Array`. |
| `Format` | `EncodingType` | Frame encoding or payload format. Overlay frames use `EncodingType.Overlay`. |
| `MediaType` | `Guid` | Stream type identifier for video, audio, or metadata. |
| `PlaybackSourceGuid` | `Guid` | Source the frame was read from. |
| `Sequence` | `DateTimeRange` | The recorded sequence range that contains the frame. |

`RawDataContent` implements `IDisposable`. Use `using` when reading a frame so it disposes regardless of how the loop exits. Do not retain `RawDataContent` after the loop iteration ends. If the data is needed afterward, copy it into buffers owned by your application.

## Identify metadata streams

Use `Camera.MetadataStreams` to find the metadata streams associated with a camera. Each `MetadataStreamInfo` describes one stream:

| Member | Use |
|---|---|
| `Name` | Select the stream by its configured name. |
| `StreamId` | Identify the individual stream to pass to `PlaybackStreamReader.CreateReader`. |
| `MediaType` | Identify the metadata category. Multiple streams can have the same media type. |
| `IsGhost` | Identify streams retained for playback after their original source stops producing data. |

The following method lists the streams on a loaded camera:

```csharp
using System;
using Genetec.Sdk.Entities;

static void ListMetadataStreams(Camera camera)
{
    foreach (MetadataStreamInfo stream in camera.MetadataStreams)
    {
        Console.WriteLine($"{stream.Name} | StreamId={stream.StreamId} | MediaType={stream.MediaType} | Archived only={stream.IsGhost}");
    }
}
```

Select a stream by its identifier, name, and media type rather than assuming that the first entry contains the required metadata. The stream identifier differs from both the media type identifier and an overlay layer identifier.

Security Center uses distinct media type identifiers for these metadata categories:

| Metadata category | `MediaType` |
|---|---|
| Security Center overlay | `d6882ac2-c02d-4eff-9217-9397ebafb3e4` |
| ONVIF analytics | `b23f13aa-1f1d-4d87-865a-d1d706584504` |
| Bosch video content analysis | `cf640c0f-7b5b-4207-bd47-d219a634619c` |

Each returned `RawDataContent` also exposes `MediaType` and `Format`. Use `MediaType` to identify the stream category and `Format` to select how to interpret the bytes. For example, `EncodingType.Overlay` identifies overlay drawing data, and `EncodingType.OnvifAnalytics` identifies ONVIF analytics XML. A generic `EncodingType.Metadata` value does not identify the fields within a vendor-specific payload.

## Read native camera metadata

Native camera metadata is produced by the camera and made available through its Security Center integration. The camera model, firmware, and driver must support the metadata stream. To read recorded native metadata, select a stream listed in `Camera.MetadataStreams` and a time range for which that metadata was recorded.

Use `CreateReader`, `ConnectAsync`, `SeekAsync`, and `ReadAsync` for the selected stream. The reader returns the frame bytes, media type, format, and timestamp. Parse ONVIF analytics data as XML. Decode vendor-specific metadata according to its payload format. Apply overlay drawing decoding only to frames whose format is `EncodingType.Overlay`.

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

## Inspect recorded overlay content

An overlay frame contains binary drawing data. Reading the frame bytes gives the application access to recorded text, geometry, colors, layer properties, embedded images, and image placements. The application must decode the payload before it can inspect those values.

The [PlaybackStreamReader sample on GitHub](https://github.com/Genetec/DAP/tree/main/Samples/Media%20SDK/PlaybackStreamReaderSample) prints decoded overlay content. Set `cameraGuid`, `metadataStreamName`, `startTimeUtc`, and `endTimeUtc` to select the camera, stream, and recorded interval. Leaving `metadataStreamName` empty selects all metadata streams associated with the camera.

For overlays, the sample prints layer identifiers, canvas dimensions, depth, duration, default visibility, geometry, text runs, embedded image information, and destination rectangles. It reports payloads that it cannot decode. The decoded values describe the drawings; displaying them requires a renderer.

Image data is returned within the overlay payload. The sample identifies embedded PNG data, prints its byte count and SHA-256 hash, and lists the image placements. It inspects the bytes in memory without saving image files. An image can have multiple placements within the same layer update.

## Inspect overlay content as JSON

To produce readable JSON, decode the drawing data and serialize the selected values into an application-defined structure. Serializing the original `byte[]` usually produces a Base64 string, which preserves the bytes but does not expose text or geometry as JSON properties.

The following JSON contains selected fields from two layers in an overlay key frame. The property names define an application-specific representation, not a JSON response returned by Security Center:

```json
{
  "frameTimeUtc": "2026-10-21T07:16:05.347Z",
  "isKeyFrame": true,
  "layers": [
    {
      "id": "3f6138e9-9bbd-4118-86fc-3b139688b462",
      "depth": 1,
      "canvas": { "width": 640, "height": 360 },
      "durationSeconds": 88,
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
      "id": "2eb7f754-fcd5-462e-a90a-8ff14539d420",
      "depth": 9,
      "canvas": { "width": 640, "height": 360 },
      "durationSeconds": 90,
      "displayedByDefault": true,
      "elements": [
        {
          "type": "textRun",
          "text": "Vehicle detected",
          "baseline": { "x": 20, "y": 52.12 },
          "fontSize": 24,
          "color": "#FFFFFFFF"
        }
      ]
    }
  ]
}
```

Text positions describe glyph baselines, which can differ from the top-left coordinates supplied to `DrawText`. For image layers, include the image bytes as Base64 or store the image separately, and preserve the mapping between each image and its destination rectangles.

JSON containing selected fields is useful for inspection and searching. Reproducing the drawing also requires font and glyph metrics, clipping, timing, visibility, depth, and image placements.

## Encryption and readback

Security Center overlay metadata follows the effective video encryption setting for its camera. Enabling encryption also protects the overlay payload, including its text, geometry, and embedded images.

| Video encryption setting | Live overlay payload | Overlay payload stored by the Archiver |
|---|---|---|
| Disabled | Not encrypted by this setting. | Not encrypted by this setting. |
| In transit only | Encrypted. | Not encrypted by this setting. |
| In transit and at rest | Encrypted. | Encrypted. |

Use the same reader workflow for all three settings. To read recordings encrypted at rest, your application needs the decryption certificate and its private key. The SDK handles playback decryption for an authorized client, so readable metadata returned by `ReadAsync` does not mean that the stored or transmitted payload was unencrypted.

Process the returned bytes using the decoder for their reported `Format`. The metadata category and payload format remain separate from the recording encryption setting.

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

`ConnectAsync`, `SeekAsync`, and `ReadAsync` accept a cancellation token. Pass a cancellation token so your application can stop reading when the user closes the view, switches cameras, or stops analysis.

## See also

- [About PlaybackSequenceQuerier](media-sdk-playback-sequence-querier): Finding where recordings exist before reading frames.
- [About MediaExporter](media-sdk-export-archived-media): Producing G64 and G64x export packages from Security Center recordings.
- [About MediaPlayer](media-sdk-play-video): MediaPlayer WPF control for live, recorded, and local-file playback.
- [About OverlayFactory](media-sdk-overlay-factory): Create overlays and understand the recorded drawing content.
- [About media file formats](media-sdk-media-file-formats): Retain overlay streams in G64x exports.
