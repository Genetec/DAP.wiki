# Media Gateway developer guide

The Media Gateway role exposes live and playback Security Center video streams to external applications using standard Real Time Streaming Protocol (RTSP) URLs. It also provides HTTP endpoints for thumbnails from recorded video, agent selection, and video export.

## Architecture

The Media Gateway consists of two main components:

- **Media Gateway role:** Manages Media Gateway agents across one or more servers and handles load balancing of stream requests.
- **Media Gateway agents:** Execute on assigned servers and handle the actual RTSP connections from external applications.

The Media Gateway follows the RFC 2326 standard for RTSP protocol implementation.

## Licensing

The Media Gateway requires a valid Security Center license with the **Number of RTSP streams** option. This license sets the maximum number of concurrent RTSP streams the gateway can serve.

## Deployment

Consider role instances, server assignments, and ports when deploying Media Gateway.

- Starting with Security Center 5.10, you can create more than one Media Gateway role in the same system, including on the same server. Each role must use unique ports or application paths to avoid conflicts. Use separate role instances for different network segments or use cases.
- **Multi-server support:** Assign the role to multiple servers for load balancing and redundancy.
- **Default port:** The Media Gateway listens on **TCP 654** by default. This is not the RTSP default of TCP 554 defined by RFC 2326; Security Center reserves 554 for the Media Router role, which serves RTSP for internal video routing on the same host. Port 654 is configurable in Config Tool. RTSP clients that default to port 554 must be told the explicit Media Gateway port.

## How to access RTSP video streams

The URI format used for accessing live or playback streams via the Media Gateway is structured as follows:

```text
rtsp://<username>:<password>@<authority>:<port>/<cameraId>/<stream>?<parameters>
```

- `username`: Optional Security Center user credential.
- `password`: Optional password for `username`. For RTSP connections, the Media Gateway role can be configured with explicit passwords for Security Center users.
- `authority`: The Media Gateway server IP address or hostname.
- `port`: The Media Gateway port number. The default is 654.
- `cameraId`: The camera's globally unique identifier (GUID).
- `stream`: The stream type: `live`, `playback`, or another configured stream, such as `remote`, `highres`, or `lowres`.
- `parameters`: Optional playback options, such as a time range.

To obtain a camera GUID, check whether a camera is online, or read a camera's stream resolution and codec before connecting, use the Web SDK. See [About video in the Web SDK](web-sdk-video). That guide's [Finding the Media Gateway role](web-sdk-video#finding-the-media-gateway-role) section also shows how to read this role's listen port, RTSPS setting, assigned servers, and running state.

## Live streaming

For live streaming, the URI doesn't require parameters:

```text
rtsp://<authority>:<port>/<cameraId>/live
```

### Example

```text
rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/live
```

## Playback streaming

Playback allows you to retrieve recorded video streams for a specific time range or from a specific start time.

If no `range` or `Range` is provided, playback defaults to the **last five minutes** of recorded video.

### Supported parameters

The playback start time can be specified in two supported ways: as a URL parameter or as a request header.

#### As a URL parameter (start time only)

The `range` query parameter supports an ISO 8601 format without the `clock=` prefix. Append a `Z` suffix to force the timestamp to be interpreted as UTC. A `range` value without a `Z` suffix is interpreted as the Media Gateway server's local time and converted to UTC, which can place the resolved time hours away from what you intended on a server that is not in UTC.

```text
rtsp://<authority>:<port>/<cameraId>/playback?range=YYYY-MM-DDTHH:MM:SSZ
```

Example (UTC):

```text
rtsp://10.200.78.109:654/00000001-0000-babe-0000-df7434997b3b/playback?range=2025-06-17T04:17:00Z
```

#### As a request header (start and optional end time)

For full control over the playback range, use the `Range` header in the RTSP `PLAY` request. The `clock=` syntax requires the `Z` suffix on each timestamp, so it is unambiguously UTC.

```text
Range: clock=YYYYMMDDTHHMMSSZ-YYYYMMDDTHHMMSSZ
```

Example:

```text
Range: clock=20250617T041700Z-20250617T042000Z
```

The end time is optional. To play forward indefinitely from a specific start, send only the start with a trailing dash:

```text
Range: clock=20250617T041700Z-
```

A `Range:` header that omits the start, for example `clock=-20250617T042000Z` or just `clock=-`, is silently replaced with a default start time chosen by the gateway. The same fallback applies to a malformed `clock=` value. To request a specific start, always include it explicitly.

> [!NOTE]
> The URL-based `range` parameter accepts only a single start time in `YYYY-MM-DDTHH:MM:SS` format. To specify both a start and an end time, use the `Range` request header instead. The default playback duration when no range is provided is five minutes; this default can be changed by configuring the `RelativeSequenceLength` parameter in `MediaGateway.gconfig`. See the configuration options section.

### Playback examples

- **Default playback of the last five minutes:**

  ```text
  rtsp://<authority>:<port>/<cameraId>/playback
  ```

- **Playback from a specific time:**

  ```text
  rtsp://<authority>:<port>/<cameraId>/playback?range=<start>
  ```

### Example RTSP command for playback

```text
PLAY rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/playback RTSP/1.0
CSeq: 3
Session: 12345678
Range: clock=20211208T083000Z-20211208T084000Z
```

### Additional stream types

Some cameras support multiple video streams with different resolutions or purposes. The availability of these streams depends on the camera model and its configuration in Security Center:

- **Remote stream (`remote`):**

  ```text
  rtsp://<authority>:<port>/<cameraId>/remote
  ```

- **High-resolution stream (`highres`):**

  ```text
  rtsp://<authority>:<port>/<cameraId>/highres
  ```

- **Low-resolution stream (`lowres`):**

  ```text
  rtsp://<authority>:<port>/<cameraId>/lowres
  ```

> [!NOTE]
> These stream types are only available if the camera supports multiple streams and they are configured in Security Center. Check your camera documentation and Security Center configuration to determine which streams are available for each camera. Attempting to access an unsupported stream type will result in a connection error.

## Configuration options (MediaGateway.gconfig)

The Media Gateway can be configured using the `MediaGateway.gconfig` file located in:

```text
C:\Program Files (x86)\Genetec Security Center 5.X\ConfigurationFiles\
```

To change the Media Gateway configuration:

1. If the configuration file doesn't exist, create it.
2. Make the required changes to the configuration file.
3. In Config Tool, deactivate and reactivate the Media Gateway role for the changes to take effect.

The Media Gateway reads this file on the server hosting the role. When the role runs on multiple servers, the values from the role server's file apply to every agent. A `MediaGateway.gconfig` file saved on an individual agent server doesn't change `MaximumLiveSessionCount` or `MaximumPlaybackSessionCount` for that agent.

### Configuration file structure

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <MediaGateway
    RelativeSequenceLength="600"
    MaximumLiveSessionCount="50"
    MaximumPlaybackSessionCount="50"
    DisableLoadBalancing="false"
    UpperUdpPortBound="6900" />
</configuration>
```

### Available configuration options

| Option | Description | Default | Example |
|--------|-------------|---------|---------|
| `RelativeSequenceLength` | Default playback duration in seconds when no range is specified | 300 (5 minutes) | 600 (10 minutes) |
| `MaximumLiveSessionCount` | Maximum concurrent live sessions per agent. `0` means unlimited. See "About session-count limits" below. | 0 (unlimited) | 50 |
| `MaximumPlaybackSessionCount` | Maximum concurrent playback sessions per agent. `0` means unlimited. See "About session-count limits" below. | 0 (unlimited) | 50 |
| `DisableLoadBalancing` | Disables automatic load balancing across agents | false | true |
| `LowerUdpPortBound` | Lower bound of the UDP port range the agent uses to receive RTP from upstream sources, such as cameras and archivers. Not used for delivering streams to RTSP clients. | 6000 | 6000 |
| `UpperUdpPortBound` | Upper bound of the same upstream UDP receive range. | 6500 | 6900 |

### About session-count limits

`MaximumLiveSessionCount` and `MaximumPlaybackSessionCount` are enforced per agent, not at the role level. With N agents the cluster total is N times the configured value. When an agent reaches its limit, it rejects new sessions of the matching type with `RTSP 503 Service Unavailable`. A client that is rejected by one agent may succeed on another, since each agent counts only its own sessions.

> [!NOTE]
> Session limits apply to each stream type across all users, applications, clients, and connection interfaces.

An agent counts live sessions against `MaximumLiveSessionCount` and playback sessions against `MaximumPlaybackSessionCount`. Sessions opened through HTTP and WebSocket interfaces, including web-based players, count toward the same limits as RTSP sessions.

The Media Gateway does not provide session limits for individual users, credentials, source addresses, or consumers. A single role therefore cannot reserve different shares of its capacity for different consumers.

To give different consumers different limits, assign each consumer its own Media Gateway role. See [Deployment](#deployment). Then set that role's limits in its own `MediaGateway.gconfig`. Each role also has its own allowed-user list, which controls who may authenticate over RTSP when authentication is enabled. RTSPS authentication does not use this list.

Two constraints apply. Because the limits are enforced per agent, a role that runs on more than one server enforces the configured value on each server, so keep a consumer's role on a single server when the limit must be an exact number.

Because the gateway doesn't bind a consumer to a particular role, a client that can reach another role's agent can be served there. See [Bypassing load balancing](#bypassing-load-balancing). Restricting which clients can reach each role's endpoints is a network-layer task, not a Media Gateway setting.

### Configuration examples

Use these examples to adapt the configuration for common deployment needs.

#### Increase playback duration and set session limits

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <MediaGateway
    RelativeSequenceLength="600"
    MaximumLiveSessionCount="100"
    MaximumPlaybackSessionCount="50" />
</configuration>
```

#### Expand UDP port range for high-volume deployments

This range governs only the agent's upstream UDP reception, from a camera or archiver to the agent. The agent allocates one port per upstream UDP stream session it serves. The default range `6000-6500` therefore allows up to roughly 499 simultaneous upstream UDP streams: 501 positions in the range minus two ports (`6005` and `6006`) that the agent always excludes. RTSP delivery to clients doesn't draw from this range; client-bound sockets use OS-assigned ephemeral ports.

For deployments that need more simultaneous upstream UDP streams, increase the upper bound:

```xml
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <MediaGateway UpperUdpPortBound="6900" />
</configuration>
```

## Controlling playback speed and direction with the Scale header

The `Scale` header in RTSP controls the playback speed of the media stream.

### Supported Scale values

| Reverse  | Forward |
| -------- | ------- |
| -0.125\* | 0.125   |
| -0.25\*  | 0.25    |
| -0.333\* | 0.333   |
| -0.5\*   | 0.5     |
| -1\*     | 1       |
| -2\*     | 2       |
| -4\*     | 4       |
| -6\*     | 6\*     |
| -8\*     | 8\*     |
| -10\*    | 10\*    |
| -20\*    | 20\*    |
| -40\*    | 40\*    |
| -100\*   | 100\*   |

\* The gateway removes non-key frames from the stream.

#### Important notes

- All reverse playback is key-frame only.
- Forward speeds of 6x and above are key-frame only.
- If a Scale value is in the supported set's range but is not one of the listed values, for example `1.5` or `-3`, the Media Gateway snaps the request to the nearest supported value and serves playback at that adjusted speed.
- A Scale of `0` is rejected. The Media Gateway returns `RTSP 451 Parameter Not Understood` on `PLAY` instead of choosing a nearest-value substitute, because there is no meaningful "zero-speed playback".
- When using a negative scale with a `Range`, playback starts at the end of the range. Without a `Range`, reverse playback returns only the first frame and stops.
- Recordings with extremely low frame rates, for example one frame per minute, can't be played back.

### Example RTSP command for Scale

```text
PLAY rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/playback?range=2021-12-08T08:30:00 RTSP/1.0
CSeq: 3
Session: 12345678
Scale: 2
```

## Multicast configuration

The Media Gateway supports multicast streaming but doesn't allow clients to choose the multicast address. The role assigns one for each session from a configurable starting address.

### Requesting multicast

The client requests multicast in the standard RTSP way: include `multicast` in the `Transport:` header of the `SETUP` request.

```http
SETUP rtsp://<authority>:654/<cameraId>/live RTSP/1.0
CSeq: 3
Transport: RTP/AVP;multicast
```

If the client doesn't request multicast, the Media Gateway uses unicast. RTSP TCP-interleaved transport is also supported; both modes coexist in the same role.

### Receiving the assigned address

The Media Gateway returns the assigned multicast endpoint in the `Transport:` header of the `SETUP` response. The `destination=` parameter specifies the multicast IP, and the `port=` parameter specifies the RTP/RTCP port pair. The RTCP port is always the RTP port + 1.

```http
RTSP/1.0 200 OK
CSeq: 3
Transport: RTP/AVP/UDP;multicast;destination=224.116.117.1;port=51914-51915;client_port=51914-51915
```

The client must read this response header to learn where to listen. Do not assume a specific address; do not reuse an address from a previous session.

### Multicast endpoint configuration

Configure the starting multicast endpoint in the Media Gateway role's properties in Config Tool. Separate starting addresses are available for IPv4 and IPv6.

The port is fixed: every session uses the configured starting port for RTP and that port + 1 for RTCP. All multicast sessions share the same port pair on different addresses.

> [!IMPORTANT]
> The `destination=` and `port=` values in the `SETUP` response are authoritative for the lifetime of that session. If the gateway is restarted or the session is rebuilt, the client must re-issue `SETUP` and read the new values; it can't cache them across sessions.

## Authentication

The Media Gateway optionally supports authentication. When enabled, credentials are required to stream video.

> [!WARNING]
> When authentication is disabled on the role, the Media Gateway accepts every connection without checking credentials and treats each client as the built-in administrator account. Any client that can reach the RTSP listener can stream from every camera the role serves and is not subject to the allowed-user list, the **Log On Using SDK** privilege, or any per-user access rules. Disable authentication only on networks where every reachable client is already trusted.

### RTSP authentication

- **User credentials:** The username corresponds to a Security Center user. The Media Gateway role can define a password for that user explicitly, which may differ from their Security Center password. Authentication uses the RTSP digest mechanism.
- **Allowed users:** The role's allowed user list is a strict whitelist. The user's Security Center username must be present in the list before any RTSP digest authentication attempt can succeed. The username comparison is case-insensitive. If the list is empty, every RTSP authentication attempt is rejected, regardless of whether the user account is otherwise valid or has the **Log On Using SDK** privilege.
- **Account state:** Accounts in the allowed list must also be activated, must not be supervised, and must be allowed to log on at the current time according to the user's logon schedule. Accounts that fail any of these checks are rejected even when present in the allowed list.

> [!NOTE]
> The allowed-user list applies to RTSP only. RTSPS authentication doesn't consult it; see the RTSPS section below.

### RTSPS authentication

RTSPS provides secure, encrypted RTSP connections using TLS.

- **User credentials:** RTSPS connections require Security Center credentials, the username and password. Unlike RTSP, custom Media Gateway passwords are not used.
- **Privilege requirement:** Users must have the **Log On Using SDK** privilege.
- **Encryption:** RTSPS provides TLS encryption for secure transmission.
- **Protocol:** Use `rtsps://` instead of `rtsp://` in the connection URI.

> [!IMPORTANT]
> The Media Gateway can operate in either RTSP or RTSPS mode, but not both simultaneously. If you need to support both protocols, you must create two separate Media Gateway role instances.

## Load balancing

The Media Gateway can load-balance stream requests across its agents. To enable load balancing, assign two or more servers to the Media Gateway role under the **Resources** tab.

### How load balancing works

Load balancing is automatic. The role's RTSP listener responds to a client's `DESCRIBE` request with `RTSP 302 Found` and a `Location:` header pointing at the agent the gateway has selected. Most RTSP clients follow `302` automatically and the redirection is invisible. Clients that don't follow `302` see the redirect response and fail to start streaming.

The redirect target is an agent address that the gateway considers reachable for the client, typically the agent's public address. The path component preserves the original camera GUID and stream type, and the gateway appends a `redirected=true` query parameter as a loop-prevention marker. When an agent receives a connection that already carries `redirected=true`, it serves the request in place rather than issuing another `302`.

For live streams, the gateway prefers to direct new connections to an agent that is already serving the same camera, to avoid duplicating the upstream ingest.

```mermaid
sequenceDiagram
    participant Client as RTSP client
    participant Role as Media Gateway role listener
    participant Agent as Selected Media Gateway agent
    participant Video as Security Center video source

    Client->>Role: DESCRIBE rtsp://gateway/{camera}/live
    Role->>Role: Select reachable agent
    Role-->>Client: RTSP 302 Found (Location: rtsp://agent/{camera}/live?redirected=true)
    Client->>Agent: DESCRIBE redirected URL
    Agent->>Agent: Detect redirected=true
    Agent->>Video: Open upstream stream if needed
    Agent-->>Client: RTSP session response
    Agent-->>Client: RTP media stream
```

Example exchange:

```http
DESCRIBE rtsp://gateway.example.com:654/{camera-guid}/live RTSP/1.0
CSeq: 2

RTSP/1.0 302 Found
Location: rtsp://agent-host.example.com:654/{camera-guid}/live?redirected=true
CSeq: 2
```

### Failover behavior

When an agent fails:

1. The Media Gateway role stops redirecting new connections to the failed agent.
2. Existing streams on the failed agent are interrupted; clients must reconnect.
3. When clients reconnect, the Media Gateway redirects them to an available agent.
4. When the failed agent comes back online, the Media Gateway reintegrates it into the load-balancing pool for new connections.

### Bypassing load balancing

If a client can't follow `302` redirects, or if a client needs to pin a session to a specific agent, for example for session affinity or testing, use one of the following options:

- Add `?redirected=true` to the RTSP URL. The role's listener treats the request as already load-balanced and serves it in place, without issuing a `302`.

   ```text
   rtsp://<authority>:<port>/<cameraId>/live?redirected=true
   ```

- Connect to the agent's address directly. The agent's address is the same hostname or IP that the role's listener would have included in the `Location:` header of its `302` redirect. On single-agent deployments, connecting directly to that address typically avoids the redirect entirely. On multi-agent deployments, the redirect may still occur if the gateway selects a different agent for the request, so combine this with `?redirected=true` for guaranteed in-place serving.

- Disable load balancing system-wide by setting `DisableLoadBalancing="true"` in `MediaGateway.gconfig`:

   ```xml
   <?xml version="1.0" encoding="utf-8"?>
   <configuration>
     <MediaGateway DisableLoadBalancing="true" />
   </configuration>
   ```

   Restart the Media Gateway role from Config Tool for the change to take effect.

## Error responses

When a request is rejected, the Media Gateway returns a standard RTSP error code. The response is conveyed at the RTSP request layer (`DESCRIBE`, `SETUP`, or `PLAY`). The error codes a client implementation is most likely to encounter are described below.

### 500 Internal Server Error

Returned at `DESCRIBE` when the URL is structurally invalid, even before the gateway evaluates whether the camera or recording exists. Common causes:

- The stream segment is not one of `live`, `playback`, `remote`, `highres`, or `lowres`, for example `/recording` or `/bogus`.
- The camera-GUID portion of the URL is not a valid GUID.
- The URL has no stream segment after the camera GUID.
- The URL has an extra path segment after the stream name, for example `/live/extra`.

Treat `500` as a sign that the client built a malformed URL. Re-check the URL syntax against [How to access RTSP video streams](#how-to-access-rtsp-video-streams).

### 503 Service Unavailable

Returned when the URL is well-formed but the gateway can't serve the request. Common causes:

- The camera GUID doesn't exist in Security Center.
- The Media Gateway is in a transient unavailable state, for example during a role restart, a configuration change, or a brief load-distribution gap.
- The agent's per-session limit has been reached. When `MaximumLiveSessionCount` or `MaximumPlaybackSessionCount` is configured to a non-zero value, each agent rejects new sessions of the matching type with `503` once it is at capacity. The same client may succeed on a different agent in the cluster, since each agent enforces the limit independently.

Retry a `503` after a short delay if the cause is transient or capacity-driven. If a particular camera GUID returns `503` consistently, the camera doesn't exist or is no longer reachable through the gateway.

### 457 Invalid Range

Returned at `PLAY` when the requested playback time falls outside any recorded sequence on the camera. Common causes:

- A `range=` URL parameter that resolves to a moment with no recording. Note that an unzoned `range=` value is interpreted as the gateway server's local time before the lookup happens, so a UTC value passed without a `Z` suffix can resolve hours away from where you intended.
- A `Range:` request header whose `clock=` value is outside the camera's available history.
- A request for a moment older than the camera's archive retention.

To distinguish a wrong-time-zone problem from a genuine no-recording problem, query the camera's recorded sequences with the Web SDK's `/report/VideoSequence` and confirm a sequence covers the moment you are requesting.

### Stream segment is case-insensitive

Stream type segments are matched case-insensitively. `/live`, `/Live`, and `/LIVE` all resolve to the same stream. The same applies to `/playback`, `/remote`, `/highres`, and `/lowres`. The camera GUID is also matched without regard to case.

## Supported video formats

The Media Gateway delivers compressed video directly from Security Center to the RTSP client in its original format. The format depends on the camera or video stream configuration in Security Center. Supported formats are:

- **H.264 (AVC)**
- **H.265 (HEVC)**
- **MJPEG**
- **AV1** (Security Center 5.13.3.0 and later)

The third-party RTSP client is responsible for decoding the video stream. The client must support the codec configured on the camera in Security Center. If the client doesn't support the codec, reconfigure the camera stream to use a compatible codec.

## Transcoding

The Media Gateway doesn't transcode video streams for third-party RTSP clients. Transcoding requires significant computational resources, so the Media Gateway prioritizes efficient delivery of the original compressed stream to minimize latency. RTSP clients always receive the stream in the codec configured on the camera in Security Center.

Transcoding is available for Security Center Web Client and mobile client connections through the HTTP and WebSocket interfaces. Third-party integrations using RTSP are not affected by transcoding configuration.

## Camera HTTP endpoints

Use the camera HTTP endpoints to request a thumbnail from recorded video or obtain connection addresses for a Media Gateway agent. Send requests to the Media Gateway's configured HTTP or HTTPS endpoint. The paths below use the default `media` application path; replace it if your role uses a different path.

Include a Web token in the `Authorization` header, as described in [Authenticate the request](#authenticate-the-request). A missing or invalid token returns `401 Unauthorized`.

The requests below are syntax patterns. Replace `{camera-guid}` with a camera GUID, `{time}` with a recording timestamp, and `YOUR-WEB-TOKEN` with your Web token. These GET requests have no body.

### Thumbnail from recorded video

Retrieve one JPEG image from a camera's recorded video. Recorded video must be available for the requested time or search interval, and the Archiver role's **Enable thumbnail requests** advanced setting must be enabled.

```http
GET /media/api/v1/cameras/{camera-guid}/thumbnails/{time}?width=320&span=00:00:10
Authorization: Token YOUR-WEB-TOKEN
```

| Parameter | Location | Type | Required | Description |
|-----------|----------|------|----------|-------------|
| `camera-guid` | Path | GUID | Yes | The camera to retrieve the thumbnail from. Use a non-empty camera GUID. |
| `time` | Path | datetime | Yes | A timestamp in the recorded video. Include `Z` for UTC or an explicit UTC offset. See [Timestamp handling](#timestamp-handling). |
| `width` | Query | integer | No | Requested width in pixels. Defaults to `1024`. Positive values above `1024` are limited to `1024`. Use `-1` to request the source width. Use a positive value or `-1`; do not use `0`. |
| `span` | Query | duration | No | A positive search duration starting at `time`, such as `00:00:10` for 10 seconds. The request returns one image from that interval. Omit `span` to request a thumbnail at the specified time. |

For video frames, the height preserves the source aspect ratio and the image is not enlarged beyond the source resolution. The returned frame time can differ from the requested timestamp.

A successful response is `200 OK` with `Content-Type: application/jpeg`. The body contains JPEG bytes. The `Last-Modified` response header gives the timestamp associated with the returned image. If no image is available, the response is `204 No Content` with an empty body.

> [!NOTE]
> For encrypted recordings, the endpoint returns an encryption placeholder instead of a video frame, with `200 OK` and a non-empty JPEG body. The requested width does not resize the lock icon.

#### Timestamp handling

For example, `2026-06-13T03:20:00Z` and `2026-06-13T11:20:00+08:00` identify the same instant. Percent-encode the `+` in an offset as `%2B` when building the URL. A timestamp without an offset is interpreted in the Media Gateway server's local time zone.

A timestamp rejected as being in the future returns `400 Bad Request` with `time must be inside the recorded archive boundaries`.

> [!IMPORTANT]
> On servers whose local time zone is ahead of UTC, recent timestamps can return this error even when the requested recording exists. Removing `Z` from a UTC timestamp changes the requested instant; it is not a correction for this error.

### Agent selection for a camera

Request the HTTP or HTTPS addresses of an agent for live or playback video from a specified camera. The selected agent can differ from the one that receives the request. For live video, the selected agent can already be serving that camera.

```http
GET /media/api/v1/cameras/{camera-guid}/availableServer?isPlayback=false
Authorization: Token YOUR-WEB-TOKEN
```

| Parameter | Location | Type | Required | Description |
|-----------|----------|------|----------|-------------|
| `camera-guid` | Path | GUID | Yes | The camera you intend to view. Use a non-empty camera GUID. |
| `isPlayback` | Query | boolean | Yes | `false` for live video or `true` for playback. |

Always include `isPlayback` on this endpoint. Omitting it returns `404 Not Found`.

The response is `200 OK` with a JSON array of address strings. This response example shows the format:

```json
[
  "https://agent.example.com:443",
  "https://192.0.2.10:443"
]
```

The array describes one selected agent. Multiple entries are alternative network addresses for that same agent, such as IPv4 and IPv6 addresses. Use an address reachable from your application.

Returned addresses include the scheme and port, but not the Media Gateway application path. For example, append `/media` to `https://agent.example.com:443` when the application path is `media`. HTTPS requests return HTTPS addresses; HTTP requests return HTTP addresses.

With one assigned agent, or with load balancing disabled, the response identifies the agent that receives the request. The selection request does not start video; connect to the selected agent to open the stream.

### Agent selection without a camera

Request an agent address for live or playback video without providing a camera GUID.

```http
GET /media/api/v1/cameras/availableserver?isPlayback=false
Authorization: Token YOUR-WEB-TOKEN
```

| Parameter | Location | Type | Required | Description |
|-----------|----------|------|----------|-------------|
| `isPlayback` | Query | boolean | No | `false` for live video or `true` for playback. Defaults to `false` when omitted. |

The response is `200 OK` with a JSON array of address strings. For the response format, see [Agent selection for a camera](#agent-selection-for-a-camera). Multiple addresses still describe one selected agent. An omitted `isPlayback` parameter is valid on this endpoint.

## Exporting video over HTTP

In addition to RTSP streaming, the Media Gateway provides an HTTP API that exports recorded video from a camera to a downloadable file. The export runs asynchronously: you create an export, start it, optionally track its progress, and download the finished file. The API base path is `/media/api/v1/exports`, relative to the Media Gateway HTTP endpoint.

### Supported export formats

The export format is the last path segment of the create request (`/exports/{format}`). The Media Gateway supports the following formats.

| Format | Description | Download media type |
|--------|-------------|---------------------|
| `mp4` | MPEG-4 video, playable by standard media players. | `video/mp4` |
| `asf` | Advanced Systems Format, with optional burned-in date, time, and camera name overlays. | `video/x-ms-asf` |
| `g64` | Genetec™ format for a single camera and time range. | `video/vnd.genetec.g64` |
| `g64x` | Genetec format that supports multiple ranges, password protection, and re-export. | `video/vnd.genetec.g64x` |

A request for an unrecognized format returns `404 Not Found`. When the result is returned as a ZIP archive, the download media type is `application/zip` instead of the per-format type.

### Authenticate the request

Every export request requires a Web token in the `Authorization` header, using the `Token` scheme.

```http
Authorization: Token YOUR-WEB-TOKEN
```

Replace `YOUR-WEB-TOKEN` with a token from the Web SDK `GetWebTokenEncoded` endpoint. For more information about generating Web tokens, see [Querying system information](web-sdk-system-endpoints). A request with a missing or invalid token returns `401 Unauthorized`.

### Export workflow

Complete the export in the following steps. Replace `<authority>` with the Media Gateway host, `{format}` with an export format, and `{export-id}` with the identifier returned in step 1.

The rendering work happens in the background after the start request, so the progress stream and the download endpoint run concurrently with it: the data endpoint answers `202 Accepted` until the export succeeds.

```mermaid
sequenceDiagram
    participant Client as HTTP client
    participant Gateway as Media Gateway

    Client->>Gateway: POST /exports/mp4 (camera, time range)
    Gateway-->>Client: 201 Created (export identifier, Location header)
    Client->>Gateway: POST /exports/{export-id}/start
    Gateway-->>Client: 200 OK (rendering starts in the background)
    Client->>Gateway: GET /exports/{export-id}/progress
    Client->>Gateway: GET /exports/{export-id}/data
    Gateway-->>Client: 202 Accepted (still rendering)
    Gateway-->>Client: Progress event {"Status":0,"Progress":0.5}
    Gateway-->>Client: Final progress event {"Status":1,"Progress":1.0}
    Client->>Gateway: GET /exports/{export-id}/data
    Gateway-->>Client: 200 OK (exported video file)
```

1. Create the export. Send a `POST` to `/media/api/v1/exports/{format}` with a JSON body that describes the camera and time range.

   ```http
   POST https://<authority>/media/api/v1/exports/mp4
   Authorization: Token YOUR-WEB-TOKEN
   Content-Type: application/json

   {
     "CameraId": "00000001-0000-babe-0000-2bddb61cced4",
     "TimeRange": {
       "Start": "2026-06-13T03:20:00Z",
       "End": "2026-06-13T03:21:00Z"
     },
     "ExcludeAudio": true,
     "AlwaysZip": false
   }
   ```

   The response is `201 Created`. The body is the export identifier serialized as a JSON string, quotation marks included, so parse it as JSON rather than using the raw text. The `Location` header is the export's download URL.

   ```http
   HTTP/1.1 201 Created
   Content-Type: application/json; charset=utf-8
   Content-Length: 38
   Location: https://<authority>/media/api/v1/exports/c8ff678b-c25b-403c-83be-37c0765a8d71/data

   "c8ff678b-c25b-403c-83be-37c0765a8d71"
   ```

2. Start the export. Send a `POST` to `/media/api/v1/exports/{export-id}/start`. This request has no body and must include a `Content-Length: 0` header. The response is `200 OK`.

   ```http
   POST https://<authority>/media/api/v1/exports/{export-id}/start
   Authorization: Token YOUR-WEB-TOKEN
   Content-Length: 0
   ```

   > [!IMPORTANT]
   > The start request must include `Content-Length: 0`. Without it, the Media Gateway returns `411 Length Required` and the export never starts.

3. Optionally, to monitor the export, send a `GET` to `/media/api/v1/exports/{export-id}/progress`. The response is a `multipart/x-mixed-replace` stream that pushes a JSON event each time the export status changes and ends with a terminal status. Each event reports one of the export `Status` values below and a `Progress` value between 0 and 1.

   ```http
   GET https://<authority>/media/api/v1/exports/{export-id}/progress
   Authorization: Token YOUR-WEB-TOKEN
   ```

   Each event arrives as one multipart part: a boundary line, part headers, a blank line, and the JSON payload. Read the boundary name from the `Content-Type` response header. The stream ends after the terminal event.

   ```http
   HTTP/1.1 200 OK
   Content-Type: multipart/x-mixed-replace; boundary=ExportProgress
   Transfer-Encoding: chunked

   --ExportProgress
   Content-Type:application/json
   Content-Length:27

   {"Status":0,"Progress":0.0}
   --ExportProgress
   Content-Type:application/json
   Content-Length:28

   {"Status":0,"Progress":0.55}
   --ExportProgress
   Content-Type:application/json
   Content-Length:27

   {"Status":1,"Progress":1.0}
   ```

4. Download the file. Send a `GET` to `/media/api/v1/exports/{export-id}/data`. While the export is still rendering, the response is `202 Accepted`. When the file is ready, the response is `200 OK` and the body is the exported video, served as an attachment with a `Content-Disposition` filename.

   ```http
   GET https://<authority>/media/api/v1/exports/{export-id}/data
   Authorization: Token YOUR-WEB-TOKEN
   ```

   While the export is rendering:

   ```http
   HTTP/1.1 202 Accepted
   Content-Length: 0
   ```

   When the file is ready, the attachment file name is derived from the camera name:

   ```http
   HTTP/1.1 200 OK
   Content-Type: video/mp4
   Content-Length: 37900812
   Content-Disposition: attachment; filename="Main Entrance - Camera - 01.mp4"
   ```

   The file doesn't stay available indefinitely after the export completes; see [Export lifecycle and capacity](#export-lifecycle-and-capacity).

### Export status values

The `Status` field in a progress event is one of the following values. `0` and `1` are the normal progression, and `11` reports a queued export that has not started yet. The other values report why an export did not complete.

| Value | Name | Meaning |
|-------|------|---------|
| `0` | `Running` | The export is in progress. |
| `1` | `Success` | The export finished and the file is ready to download. |
| `2` | `NoVideoError` | No recorded video exists for the camera in the requested time range. |
| `3` | `EncryptedError` | The export failed because of an encryption problem. |
| `4` | `CodecNotSupportedError` | The recorded video uses a codec the requested format does not support. |
| `5` | `CameraNotFoundError` | The requested camera could not be found. |
| `6` | `TooManyConnectionsError` | The gateway has too many active connections to serve the export. |
| `7` | `InsufficientPrivilegeError` | The user doesn't have permission to export the camera, including when the requested camera can't be accessed. |
| `8` | `UnknownError` | The export failed for an unspecified reason. |
| `9` | `Cancelled` | The export was cancelled. |
| `10` | `TooManyConcurrentRequestsError` | The export failed because the agent's export queue is full. Retry after other exports finish. |
| `11` | `RequestIsThrottled` | The export is queued because the agent is already rendering its maximum number of concurrent exports. It starts automatically when a rendering slot frees. |
| `12` | `LegacyExportWithEncryptionNotSupported` | Encryption was requested for a legacy export configuration that does not support it. |

### Export lifecycle and capacity

An export is served by one agent, and the capacity limits below are enforced per agent, like the session-count limits.

Each agent renders up to four exports at the same time by default. A started export beyond that count waits in a queue that holds up to 20 entries by default.

A queued export reports status `11` with `Progress: 0` and starts automatically when a rendering slot becomes available; no client action is needed. If no slot becomes available within one hour, the export ends with status `9`.

When the queue itself is full, a started export fails with status `10`. These limits are enforced when the export runs, not when it is created, so the create request still returns `201 Created` and the capacity outcome appears in the progress statuses.

A finished export remains downloadable for 15 minutes by default after it reaches a terminal status. When that time elapses, the export and its file are deleted, and every request for that export identifier returns `404 Not Found`. Download the file within that window; to recover a missed download, create and start a new export. Exports also don't survive a Media Gateway restart.

The export runs with the privileges of the user behind the Web token. A user who holds the **Single user export** privilege on the camera can export alone. A user without it must supply `SecondUser` credentials of a different user who holds the **Export video** privilege on the camera; otherwise the export ends with status `7`.

### Request body

The create request body describes what to export. The following fields apply to every format.

| Name | Type | Required | Description |
|------|------|----------|-------------|
| `CameraId` | GUID | Yes | The camera to export video from. |
| `TimeRange` | object | Yes | The time range to export, with `Start` and `End` fields. Use UTC datetimes. |
| `AlwaysZip` | boolean | No | When `true` (the default), a single-file result is returned as a ZIP archive. When `false`, a single-file result is returned unzipped. A multiple-file result is always zipped. |
| `CanReExport` | boolean | No | When `true`, supported players allow the exported video to be exported again. Defaults to `false`. |
| `Description` | string | No | A description stored with the exported video. |
| `IsPrivacyProtected` | boolean | No | When set, applies or removes privacy protection on the exported video. |
| `SignalRConnectionId` | string | No | A SignalR connection identifier that receives push progress notifications. |
| `SecondUser` | object | No | A second set of credentials, for systems that require two users to authorize an export. |

The individual formats accept additional fields.

| Name | Type | Required | Applies to | Description |
|------|------|----------|------------|-------------|
| `ExcludeAudio` | boolean | No | `mp4`, `asf` | When `true`, removes audio from the result. |
| `IncludeDateTime` | boolean | No | `asf` | When `true`, burns the date and time onto the video frames. |
| `IncludeCameraName` | boolean | No | `asf` | When `true`, burns the camera name onto the video frames. |
| `EncryptionKey` | string | No | `g64`, `g64x` | A password that encrypts the exported file. Omit the field to disable encryption. |

## See also

- [About video in the Web SDK](web-sdk-video): Finding cameras, reading camera state, and finding the Media Gateway role and its endpoint through the Web SDK.
- [Genetec Web Player developer guide](gwp-developer-guide): Embedding the Genetec Web Player in browser-based applications.
- [About MediaExporter](media-sdk-export-archived-media): Exporting recorded video to G64 or G64x files with the Media SDK.
