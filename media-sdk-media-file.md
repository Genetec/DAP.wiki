# About MediaFile

`MediaFile` inspects an existing G64 or G64x file on disk. It exposes the unique sources contained in the file (cameras, audio, metadata streams) and the contained elementary files with their start time, end time, time zone, and watermark status.

`MediaFile` does not retrieve recordings from Security Center. It operates purely on a file that already exists. To produce that file, use [MediaExporter](media-sdk-export-archived-media).

## How inspection works

The `MediaFile` constructor opens the file and validates it. It throws when the path does not exist, the file is not a valid G64 or G64x package, or the file is empty. A missing path throws `FileNotFoundException`. Invalid or empty files throw during construction, so wrap construction in a try/catch when inspecting files whose validity is not guaranteed.

After construction, the file's structure is available through `UniqueSources` and `ContainedFiles`. `MediaFile` does not need an `Engine` and does not require a connection to Security Center; inspection is local.

## MediaFile

```csharp
using Genetec.Sdk.Media;

var mediaFile = new MediaFile(filePath);

foreach (UniqueSource source in mediaFile.UniqueSources)
{
    bool containsVideo = source.IsVideo;
    bool containsAudio = source.IsAudio;
    string encoderName = source.EncoderName;
    Guid encoderGuid = source.Encoder;
}

foreach (MediaFile.ContainedFile contained in mediaFile.ContainedFiles)
{
    DateTime startUtc = contained.StartTime;
    DateTime endUtc = contained.EndTime;
    bool isWatermarked = contained.IsWatermarked;
}
```

## UniqueSource

A `UniqueSource` identifies one source stream inside the file (a camera, an audio source, or a metadata stream). Use it when the application needs to show which sources are present, what media types they carry, and how they should be presented in a review UI.

| Member | Type | Description |
|---|---|---|
| `IsVideo` | `bool` | `true` when the source carries video. |
| `IsAudio` | `bool` | `true` when the source carries audio. |
| `Encoder` | `Guid` | Identity of the encoder that produced the source. |
| `EncoderName` | `string` | Human-readable encoder name. |
| `Origin` | `Guid` | Identity of the server or resource that produced the stream. |
| `Collection` | `Guid` | Identifier of the logical group of streams the source belongs to, usually a camera. |
| `CollectionName` | `string` | Human-readable collection name. |
| `MediaType` | `Guid` | Media type identifier (video, audio, or metadata). |
| `Usage` | `Guid` | Identifies the version or variant of the stream. |

## MediaFile.ContainedFile

`ContainedFile` describes one elementary file inside the package. A G64x package can contain several `ContainedFile` entries (multiple cameras or multiple time ranges).

| Member | Description |
|---|---|
| `Filename` | Name of the elementary file inside the package. |
| `StartTime` | UTC start time of the contained recording. |
| `EndTime` | UTC end time of the contained recording. |
| `TimeZone` | `TimeZoneInfo` recorded when the file was created. |
| `IsWatermarked` | `true` when the contained recording is watermarked. |
| `UniqueSource` | The `UniqueSource` this file belongs to. |

## See also

- [About MediaExporter](media-sdk-export-archived-media): Producing G64 and G64x export packages from Security Center recordings.
- [About G64 converters](media-sdk-g64-converters): Converting G64 and G64x packages to ASF or MP4.
- [About FileCryptingManager](media-sdk-file-crypting-manager): Encrypting and decrypting local media files.
