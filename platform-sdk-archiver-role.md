# About archiver and auxiliary archiver roles

Archiver roles are the server-side roles that record video. `ArchiverRole` records the video produced by its assigned cameras. `AuxiliaryArchiverRole` records selected cameras for redundancy or to a different storage location. Both extend `ArchiverRoleBase`, which provides the role-and-server inheritance, certificate handling, and per-camera statistics common to both.

## Which cameras is this archiver responsible for?

`ArchiverRole.ArchiveSources` and `AuxiliaryArchiverRole.ArchiveSources` list the cameras the role currently records. This is the right read for "what is this archiver recording right now."

```csharp
ArchiverRole archiver = engine.GetEntity<ArchiverRole>(archiverGuid);

Console.WriteLine($"Archiver: {archiver.Name} ({archiver.ArchiveSources.Count} cameras)");
foreach (Guid cameraGuid in archiver.ArchiveSources)
{
    Camera camera = engine.GetEntity<Camera>(cameraGuid);
    Console.WriteLine($"  Recording: {camera.Name}");
}
```

The inherited `ArchiverRoleBase.Cameras` collection lists every camera attached to the role, but `ArchiveSources` is the more useful read for live recording state.

To move a camera's parent video unit (and therefore its archiver) to a different archiver, use `Engine.ActionManager.MoveVideoUnit(VideoUnit unit, ArchiverRole destination)`.

## Which defaults do cameras inherit from this archiver?

`ArchiverRole.RecordingConfiguration` is an `IArchiverRecordingConfiguration` that carries the recording defaults cameras inherit when their own `Camera.RecordingConfiguration.UseCustomRecordingSettings` is `false`. Setting these once on the archiver cascades to most cameras.

```csharp
IArchiverRecordingConfiguration defaults = archiver.RecordingConfiguration;

Console.WriteLine($"Default retention: {defaults.RetentionPeriod}");
Console.WriteLine($"Pre-event buffer: {defaults.PreEventRecordingTime}");
Console.WriteLine($"Post-event recording: {defaults.PostEventRecordingTime}");
```

For the full recording surface (audio recording, automatic cleanup, scheduled modes, redundancy, encryption) and the inheritance lever, see [About cameras](platform-sdk-cameras).

## Which stream does an auxiliary archiver record?

`AuxiliaryArchiverRole.RecordingConfiguration` is an `IAuxRecordingConfiguration`. It exposes the shared recording configuration (audio recording, recording times, retention, automatic cleanup, and scheduled modes) plus one property the primary archiver does not have: `VideoStream` (a `StreamingType`) that selects which of each camera's streams the auxiliary archiver records. Unlike the primary archiver, it does not expose the redundancy or encryption settings. This is the lever for "record the low-quality stream redundantly":

```csharp
AuxiliaryArchiverRole aux = engine.GetEntity<AuxiliaryArchiverRole>(auxGuid);
IAuxRecordingConfiguration config = aux.RecordingConfiguration;

config.VideoStream = StreamingType.LowQuality;
```

## Which server is running this archiver right now?

Inherited from `ArchiverRoleBase`:

- `RoleServers` is the configured set: where the role *can* run.
- `AgentServers` is the running set: where the role's agent is currently active.
- `CurrentServer` is the live answer: the server actively hosting the role right now.
- `ArchiverRole.PrimaryServerGuid` is the primary in a multi-server deployment.

In a multi-server deployment, `CurrentServer` is the read for "where is the runtime now"; the configured/agent collections describe potential and active hosts but are not the same answer.

## How do I detect recording failure before querying archives?

`ArchiverRole.ArchiverStatisticsCollection` (an `IArchiverStatisticsCollection`) and the same collection on `AuxiliaryArchiverRole` expose per-camera runtime statistics indexed by camera Guid. The structured `RecordingProblem` value on each camera's encoder statistics is the early signal: a recording problem appears here before it shows up as a gap in `ArchiverEventQuery` results.

```csharp
IArchiverStatisticsCollection stats = archiver.ArchiverStatisticsCollection;
IArchiverStatistics cameraStats = stats[cameraGuid];

foreach (ArchiverDiskGroupStatistics group in cameraStats.DiskGroupStats)
{
    foreach (ArchiverEncoderStatistics encoder in group.EncoderStats)
    {
        if (encoder.Description != RecordingProblem.None)
        {
            Console.WriteLine($"Camera {cameraGuid}: {encoder.Description}");
        }
    }

    Console.WriteLine($"Disk load: {group.TotalLoadPercentage:N0}%");
    Console.WriteLine($"Estimated remaining: {group.EstimatedRemainingRecordingTime}");
}
```

`IArchiverStatistics` carries network bitrates (`NetworkIncomingBitrate`, `NetworkOutgoingBitrate`), the running counts (`ArchivingCameras`, `ActiveCameras`), and `DiskGroupStats` with per-disk (`DiskStats`) and per-encoder (`EncoderStats`) detail. The `RecordingProblem` value lives on each `ArchiverEncoderStatistics` entry. To force a fresh fetch, call `Engine.ActionManager.RefreshArchiverStatistics(Guid archiver)`.

## How do I get warned before archives are deleted?

`WarnWhenFilesWillBeDeleted` (bool) and `NbHoursAheadToWarnThatFilesWillBeDeleted` (`TimeSpan`) configure how far in advance the system raises warnings that recorded files are about to be removed by automatic cleanup. This is easy to miss when standing up a new archiver:

```csharp
archiver.WarnWhenFilesWillBeDeleted = true;
archiver.NbHoursAheadToWarnThatFilesWillBeDeleted = TimeSpan.FromHours(24);
```

## Stream encryption certificates

Stream encryption is configured on the role through certificates. `IsEncryptionSupported` reports the capability flag; `EncryptionType` sets the active mode; `Certificates` is the read-only collection of trusted `X509Certificate2` instances. Manage the set with `AddCertificates`, `RemoveCertificates`, and `ClearCertificates` (each has overloads for `params X509Certificate2[]`, `X509Certificate2Collection`, and `IEnumerable<X509Certificate2>`).

Build the certificate however your application loads it, then add it through the role:

```csharp
X509Certificate2 cert = LoadCertificate();

archiver.AddCertificates(cert);
```

## NTP

`ArchiverRole.NtpConfiguration` is an `NtpSettings` value (read+write) that controls how the archiver synchronizes its time source.

## See also

- [About video](platform-sdk-video): The video hub.
- [About cameras](platform-sdk-cameras): Camera-side recording configuration, manual record, video protection, and stream usage.
- [Archive transfer](platform-sdk-archive-transfer): Backup, retrieve, restore, and trickling between archivers.
- [Platform SDK report manager query reference](platform-sdk-report-manager-query-reference): Archiver event queries and archive transfer history.
