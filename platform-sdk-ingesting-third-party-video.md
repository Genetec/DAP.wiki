# Ingesting third-party video

Security Center receives third-party live streams through Generic Stream units and imports recorded files through Offline device units. An Archiver role manages the resulting video unit and camera, making the supplied video available to operators in Security Desk.

## Choosing an ingestion method

Choose a method based on what your integration supplies and when operators need the video. Live streams use the real-time streaming protocol (RTSP) or the real-time transport protocol (RTP). The RTP products receive packets over the user datagram protocol (UDP).

| Integration output | Manufacturer and product type | Result |
|--------------------|-------------------------------|--------|
| A live stream served through RTSP | **Generic Stream**, **RTSP** or **RTSP (No ping)** | Security Center connects to the RTSP server to receive video. |
| Live RTP video sent over UDP | **Generic Stream**, **RTP Unicast Udp** or **RTP Unicast Udp (No ping)** | Security Center listens on a UDP port on the Archiver server. |
| Live RTP video published to a multicast group | **Generic Stream**, **RTP Multicast** or **RTP Multicast (No ping)** | Security Center receives the configured multicast stream. |
| Completed MOV, AVI, or MP4 files | **Offline device**, **Network share** | The Archiver role imports recordings for playback. |

An administrator can enroll these units in Config Tool. A Platform SDK application can enroll them through `Engine.VideoUnitManager`; see [Enrolling a video unit](platform-sdk-enrolling-a-video-unit) for the required product-specific values and C# examples. Once enrolled, the integration supplies the stream or files directly to the configured destination.

## Supplying live video

A Generic Stream unit represents video supplied by your integration. Operators can view the resulting camera in Security Desk, and the Archiver role records the video according to the camera's recording settings. Configure and start the video source before verifying live video and recordings.

### Serving video through RTSP

Use RTSP when your integration hosts a stream that Security Center can request. Supply a complete URI, such as `rtsp://192.168.1.50:8554/loading-bay`, and any credentials required by the server.

Security Center retrieves a session description protocol (SDP) description from the RTSP server to determine the video codec. The server must return an SDP description for the supplied URI and accept subsequent requests to stream the video. The RTSP product supports UDP unicast, UDP multicast, and RTSP over TCP for receiving video.

The **RTSP (No ping)** product disables Internet control message protocol (ICMP) reachability checks. Use this variant when the RTSP server is reachable but ICMP echo requests are blocked. The RTSP connection and SDP exchange must still succeed.

### Sending RTP over UDP

Use **RTP Unicast Udp** when your integration sends video to a fixed UDP destination on the Archiver server. Supply the Archiver server's IPv4 address and the destination port, and then configure your publisher to send to that address and port. The **Video codec** selection must match the published video: **H.265/HEVC**, **H.264**, **MPEG-4**, or **MJPEG**.

Send video packetized as RTP for the selected codec. The Generic Stream RTP products require RTP packets; a UDP destination alone does not make an arbitrary video format compatible. Your integration starts and stops the publisher.

### Publishing RTP through multicast

Use an RTP multicast product when your integration publishes to a multicast group. Configure the camera's multicast address and port to match the publisher, and select the matching video codec. The network between the publisher and the Archiver server must deliver that multicast traffic.

**RTP Multicast (No ping)** requires a unit name and a codec during enrollment. It disables both ICMP checks and Internet group management protocol version 3 (IGMPv3) for the unit. Account for the IGMPv3 difference when configuring multicast delivery.

For either RTP transport, a **No ping** variant disables ICMP checks. An enrolled unit's online state does not confirm that the publisher is sending video. Verify live video in Security Desk and confirm that the expected recording period is available for playback.

## Supplying recorded files

An Offline device unit monitors a local or network folder and imports completed clips into its camera's archives. Each unit provides one camera for these recordings. Use a separate unit and folder for each source camera; a filename prefix does not select a destination camera. Operators play the imported recordings through that camera.

### Preparing the folder and recordings

Create the import folder before enrollment. Grant the account running the Genetec Server service read and write access to the folder and its files, and permission to create subfolders and move or delete files. Security Center imports files in the folder's top level; subfolders are not scanned for video.

Use a unique unit name across the Security Center system and any federated systems. Reusing a name can prevent enrollment because the name identifies the offline unit. Keep a consistent name when provisioning that source again.

For MOV, AVI, or MP4 clips, use H.264, MJPEG, or MPEG-4 video and preserve the recording's date and time. Name files with the documented pattern `XXXX_YYYY.MM.DD_HH.MM.SS.ext`, where `XXXX` describes the recording, the date and time identify its start, and `ext` is the file extension. For example, `loading-bay_2026.10.09_14.30.00.mp4` identifies a recording that starts at 14:30 on October 9, 2026.

For administrator setup and the documented video and audio formats, see [Importing external video files to Security Center](https://techdocs.genetec.com/r/en-US/Security-Center-Administrator-Guide-5.14/Importing-external-video-files-to-Security-Center) in the Security Center 5.14 documentation on Genetec TechDoc Hub.

### Preserving recording times

By default, Security Center uses the recording creation time stored in the file's media metadata. If that time is missing or invalid, Security Center uses the date and time in the filename. Keep the metadata and filename consistent; renaming a file does not override valid creation metadata.

AVI imports always interpret the selected start time in the camera's time zone. Supply AVI start times as local time in that zone. For MOV or MP4 clips whose dates represent local time, select **Enable time zone correction** in the offline unit's settings and configure the camera's time zone. For MOV or MP4 clips whose dates already represent coordinated universal time (UTC), leave the option cleared. This option applies the camera's time zone to the selected time, including time read from metadata.

An import requires a valid start time and a nonzero duration. Separate clips for the same offline camera must not overlap existing imported recordings. Check the imported time range before submitting another clip for the same period.

### Importing clips

Prepare the import folder, the unit's time zone, and the files before starting this procedure. Keep a separate copy of any original file you need to retain: Security Center deletes the source file after a successful import.

1. Enroll an **Offline device** unit with product type **Network share**, a unique **Unit name**, and the prepared folder's **Path**. Select the Archiver role that manages the recordings.
2. In Config Tool, select that Archiver role and open **Camera default settings**. Set **Automatic cleanup** to a duration longer than the age of the oldest recording you plan to import. For a 30-day-old recording, the administrator procedure recommends at least 32 days. This setting also affects other cameras managed by that Archiver role.
3. Finish writing each clip in a staging folder on the same volume as the import folder. Publish only completed, nonempty files, and close each file before making it available for import. Move the completed file into the import folder's top level.
4. Wait for processing. Successfully imported source files disappear from the folder. Importing can take 30 seconds or longer, depending on the number and size of the files.
5. In Security Desk, open the *Archives* task and verify the imported recording's time range, video, and audio.

Security Center can retry failed imports. Wait for the import attempt and any pending retries to finish before correcting and resubmitting a failed clip. If a file remains in the import folder after processing, inspect its dates, format, permissions, and any overlap with existing recordings. After correcting a clip whose video failed to import, submit it under a new filename that preserves the recording timestamp.

If `FailedAudioImports` appears, the video imported but audio failed or was truncated. Security Center preserves the original file in that subfolder. Verify the video already available in the *Archives* task before submitting a replacement, because another import covering that period can fail due to overlap.

## See also

- [About cameras](platform-sdk-cameras): Configuring recording and working with a camera's streams and archives
- [Archiver and auxiliary archiver roles](platform-sdk-archiver-role): Recording defaults and archive retention
- [Media SDK overview](media-sdk-overview): Playing and exporting video after ingestion
