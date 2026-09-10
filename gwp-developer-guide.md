# Genetec Web Player developer guide

The Genetec Web Player (GWP) is a JavaScript/TypeScript library for displaying live and recorded Security Center video in web applications. It connects to a Media Gateway over WebSocket and provides controls for playback, audio, and PTZ.

This guide shows how to integrate GWP into your application, including setup, authentication, player lifecycle, PTZ control, timeline management, and diagnostics.

## Architecture

GWP uses a browser client, the Media Gateway role, and a token retrieval flow to stream video from Security Center.

### Client

GWP runs in the browser, using WebSockets and Media Source Extensions for streaming. The browser handles all video and audio decoding and uses hardware acceleration when available.

### Server

The Media Gateway role in Security Center streams video and audio and handles transcoding if needed. The browser must be able to reach the Media Gateway. Your application backend also needs access to the Media Gateway when it retrieves tokens on behalf of the browser. A web server that only hosts static application files does not need that connection.

### Authentication overview

GWP uses Security Center users for token retrieval. The Media Gateway enforces all user privileges.

### Data flow

1. The browser (GWP) establishes a secure WebSocket (WSS) connection to the Media Gateway.
2. A callback function handles token retrieval.
3. The Media Gateway delivers video and audio streams directly to the browser.

### Network access

For a direct connection to Media Gateway, allow access from each component that makes requests:

| Connection | Purpose |
| --- | --- |
| Browser to application web server | Load the application page and its assets. |
| Browser to Media Gateway | Load `gwp.js` when served by the gateway and establish the secure WebSocket streaming connection. |
| Browser to application backend | Request tokens when using backend token retrieval. |
| Application backend to Media Gateway | Retrieve tokens on behalf of the browser. |

Use the HTTPS port and application path configured for the selected Media Gateway endpoint. GWP preserves an explicit port when constructing the secure WebSocket URL. For example, `https://gateway.example.com:8443/media` produces `wss://gateway.example.com:8443/media/v2/ws`.

Port 443 applies when the HTTPS URL uses its default port. Port 80 is not required for this HTTPS/WSS connection path. Internet exposure is not required; the endpoint must be reachable from the networks where the browser and token-retrieval backend run.

The browser must also be able to reach every backup Media Gateway endpoint your application can select. If your backend retrieves tokens from those agents, it must be able to reach them as well.

## Features

- **Live and playback video streaming:** Access real-time and recorded video feeds.
- **Audio support:** Stream AAC audio where supported.
- **PTZ camera control:** Use low-latency pan-tilt-zoom (PTZ) control.
- **Dynamic stream selection:** Adapt resolution and bitrate based on player size.
- **Digital zoom:** Enhance video regions for detailed views.
- **Fisheye dewarping:** Correct fisheye distortions for a traditional PTZ-like experience.
- **Timeline API:** Access bookmarks and recorded video sequences.
- **Diagnostics:** Use tools for debugging and monitoring.

## Prerequisites

Before you build a GWP application, confirm the following:

- **Media Gateway role.** The Media Gateway role is configured in Security Center, and the Media Gateway and GWP library versions are compatible. See the [Media Gateway developer guide](media-gateway-developer-guide).
- **Network access.** The browser can reach the configured Media Gateway HTTPS endpoint and establish a secure WebSocket connection. See [Network access](#network-access) for backend and backup endpoint requirements.
- **Authentication.** You have Security Center user credentials.
- **Environment.** Users browse with Chrome, Firefox, Edge, or Safari.
- **Camera GUIDs.** You have the unique identifiers for the cameras you want to stream.

## Security Center privileges

To use the Genetec Web Player, users must have the appropriate Security Center privileges configured.

> [!IMPORTANT]
> A local user account with the necessary privileges listed below works. The user must also have access rights to the partition where the camera is located.

### Required privileges

These requirements apply before a GWP application can retrieve a token for a camera:

#### Authentication requirements

- A valid Security Center user name and password, or another supported authentication method.
- A valid SDK certificate.
- A Security Center system with a Media SDK license.

#### Application privileges

- **Web App:** Allows the user to connect to Security Center through a web application such as GWP.

#### Action privileges: cameras

The user must have at least one of these privileges on the requested camera:

- **View live video:** Required to view live video streams from cameras (when using `playLive()`).
- **View playback:** Required to view recorded and playback video from cameras (when using `seek()` or playback features).

### Optional privileges (feature-specific)

These privileges are only required if your application uses the corresponding features:

- **Audio (talk/listen):** Required to listen to camera audio.
- **Remove privacy protection:** Required to view unprotected video from a camera with privacy protection configured.

#### PTZ motor privileges (under View live video)

For PTZ camera control functionality, the following table maps GWP PTZ methods to their required Security Center privileges:

| GWP PTZ methods | Required privilege | Description |
|-------------------|-------------------|-------------|
| `startPanTilt()`, `stopPanTilt()`, `startZoom()`, `stopZoom()`, `stop()`, `goHome()` | **Perform basic operations** | Allows basic PTZ operations (pan, tilt, zoom, and stop movements) |
| `goToPreset(preset)` | **Use presets** | Allows the user to move the camera to preset positions |
| `runPattern(pattern)` | **Use patterns** | Allows the user to run camera movement patterns |
| `lock()`, `unlock()` | **Lock PTZ** | Allows the user to lock and unlock PTZ controls |
| `startFocus()`, `stopFocus()`, `startIris()`, `stopIris()` | **Change focus and iris settings** | Allows the user to adjust camera focus and iris settings |

> [!NOTE]
> PTZ privileges are hierarchical. The parent privilege **View live video** must be granted before any PTZ motor privileges can take effect.

Configure privileges in Security Center Config Tool under **User management**. Grant users or user groups the necessary privileges and access rights to the partitions containing the cameras they need to access.

## Quick start

This section provides a minimal working example to get you started quickly. For detailed explanations, see the subsequent sections.

### Include GWP in your HTML

```html
<!DOCTYPE html>
<html>
<head>
    <title>GWP Quick Start</title>
</head>
<body>
    <div id="playerContainer" style="width: 640px; height: 480px;"></div>
    <script src="https://<YourMediaGatewayAddress>/media/v2/files/gwp.js"></script>
    <script src="app.js"></script>
</body>
</html>
```

### Create your application (app.js)

> [!WARNING]
> This example places Security Center credentials in browser code for local testing only. Anyone who can access the page can inspect those credentials. In production, retrieve tokens through your application backend and keep Security Center credentials out of browser code. See [Authentication](#authentication).

```javascript
// Configuration
const mediaGatewayEndpoint = 'https://<YourMediaGatewayAddress>/media';
const cameraGuid = '00000000-0000-0000-0000-000000000000'; // Replace with your camera GUID
const username = 'admin';
const sdkCertificate = 'YourSDKCertificate'; // From Security Center license
const password = 'yourPassword';

// Token retrieval function
const getTokenFct = async (cameraId) => {
    const response = await fetch(`${mediaGatewayEndpoint}/v2/token/${cameraId}`, {
        credentials: 'include',
        headers: {
            'Authorization': `Basic ${btoa(username + ";" + sdkCertificate + ":" + password)}`
        }
    });

    const responseText = await response.text();

    if (!response.ok) {
        throw new Error(`Failed to fetch token: ${response.status} ${responseText || response.statusText}`);
    }

    return responseText;
};

// Initialize player
async function startPlayer() {
    try {
        // Create player instance
        const divContainer = document.getElementById('playerContainer');
        const webPlayer = gwp.buildPlayer(divContainer);

        // Register error handler
        webPlayer.onErrorStateRaised.register((error) => {
            console.error(`Error ${error.errorCode}: ${error.value}`);
        });

        // Start and connect to camera
        await webPlayer.start(cameraGuid, mediaGatewayEndpoint, getTokenFct);

        // Play live video
        webPlayer.playLive();

        console.log('Player started successfully!');
    } catch (error) {
        console.error('Failed to start player:', error);
    }
}

// Start when page loads
startPlayer();
```

### Configure CORS (if needed)

If you see CORS errors, first verify that your application calls the GWP endpoints exposed by Media Gateway under the configured application path. If your application calls endpoints that require an explicit origin policy, configure Media Gateway to allow your origin. For diagnostics, see [Fix CORS errors](gwp-troubleshooting#fix-cors-errors).

Continue reading for details about authentication, privileges, PTZ control, playback, and advanced features.

## Installation

For the initial connection, load the GWP library from the same Media Gateway that your application uses for token retrieval and streaming.

### Add GWP to your project

Load GWP with an HTML script tag or create the script element from JavaScript. Use one approach per page.

#### Using a script tag

```html
<script src="https://<MediaGatewayAddress>/media/v2/files/gwp.js"></script>
```

#### Loading the script from JavaScript

Use this approach when your application selects the Media Gateway endpoint at runtime. Pass its HTTPS endpoint, including the configured application path, to `loadGwp()`. Wait for the script to load before calling GWP methods. Handle a rejected Promise as a library-loading failure.

```javascript
function loadGwp(mediaGatewayEndpoint) {
    return new Promise((resolve, reject) => {
        const script = document.createElement('script');
        script.src = `${mediaGatewayEndpoint.replace(/\/$/, '')}/v2/files/gwp.js`;
        script.onload = () => resolve();
        script.onerror = () => {
            script.remove();
            reject(new Error('Failed to load gwp.js'));
        };
        document.body.appendChild(script);
    });
}

async function initializeGwp(mediaGatewayEndpoint) {
    try {
        await loadGwp(mediaGatewayEndpoint);
        console.log('GWP version:', gwp.version());
    } catch (error) {
        console.error('GWP library could not be loaded:', error);
    }
}
```

> [!IMPORTANT]
> It is strongly recommended to load the GWP library directly from the Media Gateway server that your application connects to. While you can download and cache the `gwp.js` file separately, this approach is not recommended because using a stale or mismatched GWP library may result in compatibility issues, broken functionality, or unexpected behavior.

### Record the GWP library version

Use `gwp.version()` to retrieve the GWP library version when troubleshooting or reporting an issue:

```javascript
console.log(gwp.version());
```

For the initial connection, load `gwp.js` from the same Media Gateway endpoint that your application uses for token retrieval and streaming.

Switching Media Gateway endpoints during failover does not reload `gwp.js`. Compatibility between different versions is not guaranteed.

## Media Gateway configuration

GWP connects to a specific Media Gateway agent. Your application must choose the endpoint that should serve each player.

### Roles and agents

In Security Center, a **Role** represents a specific task with its configuration, while **Agents** are servers assigned to perform that role's work. When you create a Media Gateway role in Security Center, every agent assigned to this role shares the same configuration.

The Genetec Web Player connects to a specific Media Gateway **agent**. In the `start()` method, provide the agent's HTTPS endpoint reachable from the browser.

### Load balancing (multiple agents)

If you have multiple Media Gateway agents, you are responsible for implementing load balancing logic in your application. The GWP does not automatically load balance between agents.

One approach is to alternate between agents in a round-robin sequence.

When you implement more advanced load balancing, consider these factors:

- **Current server load:** Distribute connections evenly across all agents.
- **Resource sharing:** Streaming the same camera twice from the same agent is more efficient than using two different agents.
- **Network topology:** Avoid long-distance redirection; prefer geographically closer agents.
- **Agent health:** Monitor agent availability and route away from unhealthy agents.

Example:

```javascript
const mediaGatewayAgents = [
    'https://gateway1.example.com/media',
    'https://gateway2.example.com/media',
    'https://gateway3.example.com/media'
];

let currentAgentIndex = 0;

function getNextMediaGatewayAgent() {
    const agent = mediaGatewayAgents[currentAgentIndex];
    currentAgentIndex = (currentAgentIndex + 1) % mediaGatewayAgents.length;
    return agent;
}

// Use when starting player
const mediaGatewayEndpoint = getNextMediaGatewayAgent();
await webPlayer.start(cameraGuid, mediaGatewayEndpoint, getTokenFct);
```

## Authentication

GWP uses a token callback to authorize access to each camera stream.

### Token-based authentication

To connect to the Media Gateway and stream video, the GWP requires a security token. This token is obtained by authenticating with Security Center user credentials and a valid SDK certificate. Media Gateway issues the token only when the user has the **Web App** application privilege and at least one of the camera privileges **View live video** or **View playback** on the requested camera.

#### Obtaining a token

Tokens can be obtained via the Media Gateway's `/v2/token/{cameraId}` endpoint.

Endpoint:

```http
GET /v2/token/{cameraId}
```

Headers:

- `Authorization: Basic <Base64(username;sdkCertificate:password)>`

Example token retriever:

```javascript
const getTokenFct = async (cameraId) => {
    const response = await fetch(`${mediaGatewayEndpoint}/v2/token/${cameraId}`, {
        credentials: 'include',
        headers: {
            'Authorization': `Basic ${btoa(username + ";" + sdkCertificate + ":" + password)}`
        }
    });

    const responseText = await response.text();

    if (!response.ok) {
        throw new Error(`Failed to fetch token: ${response.status} ${responseText || response.statusText}`);
    }

    return responseText;
};
```

> [!IMPORTANT]
> Do not hardcode credentials in browser-side code. Use server-side logic to fetch tokens securely: have your backend handle token requests with Security Center user credentials, then pass the token to the browser.

The token flow has these effects:

- GWP relies on Security Center users for authentication and token retrieval.
- The token authorizes and scopes access to video streams.
- The Media Gateway enforces all user privileges based on the Security Center user account used for token generation.

### Handle token renewal

GWP calls the token callback during startup and again when renewal is required. Keep the callback available throughout the player session and return a valid token for the requested camera using the same user and application identity.

Multiple players can invoke the callback concurrently, including when they share a Media Gateway connection.

If token retrieval fails during renewal, GWP retries. Media Gateway closes the streaming session if the token expires before a replacement is accepted. Handle token retrieval failures in your callback so your application can report authentication or backend connectivity problems.

## Creating and managing the player

Create an `IWebPlayer`, register event handlers, start playback, and stop or dispose of the player when done.

### Player life cycle

A player (or `IWebPlayer`) represents a single video stream displayed in your web page. The player goes through distinct states during its lifetime:

#### Instantiate the player

Players are anchored in an existing empty HTML `div` element on your web page.

```javascript
const divContainer = document.getElementById('playerContainer');
const webPlayer = gwp.buildPlayer(divContainer);
```

At this stage:
- The player displays a black background
- No connection to Media Gateway has been established
- The player tries to use as much space as possible in the div element
- **Now is the time to register event handlers** before starting the player

After you instantiate the player, either start it or dispose of it.

#### Start the player

The `start()` method initializes the connection with a Media Gateway for a specific camera, but does not play anything until you call `playLive()` or `seek()`.

```javascript
await webPlayer.start(cameraGuid, mediaGatewayEndpoint, getTokenFct);
```

Parameters:

- `cameraGuid`: The unique identifier of the camera in 8-4-4-4-12 format (for example, `"00000001-0000-babe-0000-080023e940c6"`)
- `mediaGatewayEndpoint`: The Media Gateway's HTTPS endpoint reachable from the browser, for example, `"https://hostname.com/media"`
- `getTokenFct`: A callback function returning a token

This call returns a Promise:
- The promise succeeds once initialization and connection to Media Gateway are complete.
- The promise fails if the connection cannot be established because of invalid parameters, network issues, or token problems.
- You cannot use the player until the promise completes.

Use `startWithService()` for WebSocket multiplexing. For details, see [Multiplex multiple players](#multiplex-multiple-players).

#### Use the player

Once started, you can call player commands. The player accepts commands immediately and processes them asynchronously.

Play a live stream:

```javascript
webPlayer.playLive();
```

Control playback:

```javascript
// Seek to a specific time
webPlayer.seek(new Date('2023-12-24T10:00:00Z'));

// Pause and Resume
webPlayer.pause();
webPlayer.resume();

// Adjust playback speed (0.01 to 100, or -100 to -0.01 for reverse)
webPlayer.setPlaySpeed(2);    // Fast-forward at 2x speed
webPlayer.setPlaySpeed(-6);   // Reverse playback at 6x speed
```

Use other player controls:

```javascript
// Enable audio
webPlayer.setAudioEnabled(true);

// Enable PTZ low-latency mode
webPlayer.setPtzMode(true);

// Toggle privacy protection
webPlayer.togglePrivacy();

// Show diagnostic overlay
webPlayer.showDebugOverlay(true);
```

When playback is complete, stop the player or dispose of it.

#### Stop the player

Calling `stop()` on a started player stops and clears any stream currently being displayed.

```javascript
webPlayer.stop();
```

After stopping:
- No video is displayed; the background is black.
- You can call `start()` again with a different camera or Media Gateway.
- Reusing a player is generally better for performance and avoids changing the web page layout.

#### Dispose the player

Disposing releases the player's resources and clears its HTML `div` element. For players started with `startWithService()`, the supplied shared connection remains open.

```javascript
webPlayer.dispose();
```

> [!IMPORTANT]
> - The player instance becomes completely unusable after disposal.
> - Unregister all event handlers before disposing.
> - The DOM container is cleared.

## Error handling

The GWP provides error events to help you handle issues such as network problems, invalid tokens, permission errors, or server outages. Proper error handling improves user experience and aids in troubleshooting.

### Listen for errors

The player provides the `onErrorStateRaised` event, which is raised when an error occurs. Always register an error handler:

```javascript
webPlayer.onErrorStateRaised.register((error) => {
    console.error(`Error ${error.errorCode}: ${error.value}`);

    if (error.isFatal) {
        // Fatal errors stop the player
        handleFatalError(error);
    } else {
        // Non-fatal errors may allow continued operation
        handleNonFatalError(error);
    }
});
```

### Error event structure

The `ErrorStatusEvent` object contains:

- `errorCode` (number): The error code from the `ErrorCode` enum
- `value` (string): Textual description of the error (not localized)
- `isFatal` (boolean): Indicates whether the error stops the player

### Error codes

The GWP uses the following error codes (from the `ErrorCode` enum):

| Error code | Value | Description | Suggested action |
|------------|-------|-------------|------------------|
| `Unknown` | 0 | Unknown error | Display generic error message and retry |
| `ConnectionLost` | 2 | Connection lost | Attempt to reconnect or notify user |
| `InsufficientDiskSpace` | 3 | Server has disk space issues | Notify user, contact administrator |
| `ConnectionFailed` | 4 | Connection failed | Check network connectivity, retry |
| `StreamNotFound` | 6 | Stream not found | Verify camera GUID, check camera availability |
| `RequestTimedOut` | 9 | Request timed out | Retry operation |
| `UnitPlaybackUnavailable` | 11 | Video unit can't do playback | Notify user that playback is unavailable |
| `LiveCapacityExceeded` | 12 | Live stream limit reached | Notify user, try again later |
| `PlaybackCapacityExceeded` | 13 | Playback stream limit reached | Notify user, try again later |
| `UnsupportedEncoding` | 14 | Unsupported codec | Check camera configuration |
| `DatabaseUpgradeRequired` | 15 | Media Router database needs upgrade | Contact administrator |
| `InsufficientPrivilege` | 16 | User lacks required privileges | Check Security Center privileges, contact administrator |
| `InsufficientCapability` | 17 | Video unit cannot process command | Check camera/server capabilities |
| `MissingCertificate` | 18 | Cannot decrypt encrypted stream | Check encryption certificates |
| `NotSupported` | 20 | Command not supported | Check feature availability |
| `CantUsePrivateKey` | 21 | Certificate missing private key | Check certificate configuration |
| `Mp4CodecNotSupported` | 22 | Reserved value not used by GWP | No action required |
| `DeniedByServer` | 23 | Server rejected the request | Check permissions and configuration |
| `NoTranscodingAllowed` | 24 | Transcoding is prevented | Check Media Gateway configuration |
| `ForbiddenTransformation` | 32 | Stream transformation requires transcoding | Adjust stream settings or enable transcoding |
| `CloudPlaybackFailure` | 33 | Unable to play from cloud | Check cloud configuration |
| `UnsupportedOmnicastFederationRole` | 34 | Omnicast Federation Role not supported | Check federation configuration |
| `UpdateSessionError` | 1000 | Invalid stream state | Restart player session |
| `DeviceOffline` | 10000 | Device is offline | Verify that the camera or video unit is online |
| `ConnectionError` | 10001 | Signaling error | Check network connectivity and retry |
| `HlsPlaybackError` | 10002 | HLS playback error | Retry playback or check browser and stream compatibility |
| `NoVideoRecording` | 10003 | No video recording is available for HLS playback at the requested time | Select a time with recorded video |
| `OperationCanceled` | 10004 | Live or playback request was interrupted before it could start | Retry the requested operation |
| `TooManyClients` | 10005 | Device reached the maximum number of concurrent live streams | Close another stream or try again later |
| `WebRtcStreamingDenied` | 10006 | WebRTC streaming is not allowed for this tenant | Check tenant or Media Gateway configuration |

### Coordinate error handling

Catch rejections from `start()` and `startWithService()` directly. Use `onErrorStateRaised` to report failures and `onStreamStatusChanged` to track connection progress.

When `isFatal` is true, GWP has already called `stop()` before raising the error event. Route any restart through your application's recovery controller. When `isFatal` is false, use the error details and connection status to determine the next action; the flag does not guarantee automatic recovery.

A failure can produce multiple notifications, such as an error event and an Error player-state event. Update one error display per player and coordinate retries through a single controller. Correct access or configuration problems before retrying. After an established connection is lost, allow GWP to reconnect when it reports `ConnectingToMediaGateway`. See [Coordinate recovery attempts](#coordinate-recovery-attempts).

### Handle common errors

```javascript
webPlayer.onErrorStateRaised.register((error) => {
    switch (error.errorCode) {
        case 16: // InsufficientPrivilege
            displayError('Access denied. You do not have permission to view this camera. Please contact your administrator.');
            break;

        case 2: // ConnectionLost
        case 4: // ConnectionFailed
            displayError('The streaming connection failed or was lost.');
            break;

        case 6: // StreamNotFound
            displayError('Camera not found. Please verify the camera is online and try again.');
            break;

        case 9: // RequestTimedOut
            displayError('Request timed out. Please check your network connection and try again.');
            break;

        case 12: // LiveCapacityExceeded
        case 13: // PlaybackCapacityExceeded
            displayError('Server capacity limit reached. Please try again later.');
            break;

        default:
            displayError(`An error occurred: ${error.value}`);
            console.error('Error details:', error);
    }
});

function displayError(message) {
    const errorDiv = document.getElementById('errorDiv');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
}
```

### Monitor connection status

In addition to error events, you can monitor the streaming connection status:

```javascript
webPlayer.onStreamStatusChanged.register((status) => {
    console.log(`Connection status: ${status.state} - ${status.value}`);

    // Handle specific connection states
    if (status.state === 5) { // Streaming
        console.log('Successfully streaming');
    } else if (status.state === 31) { // UnauthorizedToken
        console.error('Token was denied - check user privileges');
    }
});
```

Refer to the `StreamingConnectionStatus` enum in the TypeScript definitions for a complete list of connection status codes.

### Track playback readiness

Register `onFrameRendered` before starting playback. Use it to update playback UI, such as hiding an initial loading indicator after GWP reports a frame time. Completion of `start()` and the `Streaming` connection status do not confirm that a frame has been displayed.

Frame notifications are periodic. Do not use their frequency to measure frame rate or treat a missing notification as proof of disconnection, particularly while playback is paused.

During recovery, monitor connection status together with frame notifications. A frame notification alone does not confirm that fresh video has arrived after reconnection.

## Connection life cycle and recovery

The player must be connected to the Media Gateway to stream video. Various situations can prevent or interrupt streaming, and the GWP handles connection issues differently depending on whether they are recoverable.

### Handle initial connection failures

When you call `start()`, the player establishes a connection to the Media Gateway. This method returns a Promise:

```javascript
try {
    await webPlayer.start(cameraGuid, mediaGatewayEndpoint, getTokenFct);
    console.log('Player started successfully');
} catch (error) {
    console.error('Failed to start player:', error);
    // Possible causes: invalid parameters, network issues, invalid token
    // You can periodically retry if connectivity might be restored
}
```

### Understand automatic reconnection

After a successfully established Media Gateway connection is lost, GWP automatically attempts to reconnect to the same configured endpoint. When reconnection succeeds, it attempts to restore the stream's previous state, such as playing live video. Directory failover does not change the Media Gateway endpoint used by GWP.

The `onStreamStatusChanged` event is raised with the value `ConnectingToMediaGateway`, status code -1, when GWP detects that the streaming session is lost:

```javascript
webPlayer.onStreamStatusChanged.register((status) => {
    if (status.state === -1) {
        console.log('Connection lost, attempting to reconnect...');
    } else if (status.state === 5) {
        console.log('Successfully streaming');
    }
});
```

### Restore player settings after recovery

GWP attempts to restore the previous stream state after automatic reconnection. Calling `stop()` and then `start()` creates a new session and requires your application to reapply some settings. The following comparison applies to GWP 1.12.137 using the default Media Gateway playback path.

| Setting | Automatic reconnection | `stop()` followed by `start()` on the same player |
| --- | --- | --- |
| Live or playback mode | GWP attempts to restore the previous mode. | Call `playLive()` or `seek()` again. |
| Playback position | GWP attempts to restore playback from the last rendered frame time, with the previous seek time as a fallback. | Save the desired position before stopping and call `seek()` after startup. |
| Speed and paused state | GWP includes these settings in the restoration request. | Reapply the desired speed and paused state. |
| Audio | GWP retains and attempts to restore the requested audio state. Browser playback restrictions still apply. | Reapply the desired audio setting. |
| Stream selection | GWP recalculates the selection using the Media Gateway configuration returned for the re-established session. An explicit selection is not guaranteed to survive. | Reapply an explicit stream selection if required. |
| Timeline range | GWP includes the range in the restoration request. | GWP retains and reapplies the range when you reuse the same player instance. |
| Digital zoom and dewarping view | Existing controls remain in place during automatic reconnection. | Controls are recreated. Obtain the new controls and reapply the desired view if available. |

Live recovery resumes live video. It does not automatically replay video missed during the outage.

A reused player retains its timeline range even when you change cameras. Set a new range if the previous one is no longer appropriate. A newly created player does not inherit that range.

### Recover when a Media Gateway server fails

Your application must select another available Media Gateway agent to resume video when the configured endpoint remains unavailable. Assigning multiple servers to the Media Gateway role does not make GWP automatically switch between their endpoints.

For example, server A hosts the main Directory and the Media Gateway agent used by GWP. Server B hosts the failover Directory. If the entire server A goes down, GWP loses its Media Gateway connection and continues retrying A's endpoint, even after B takes over the Directory role. To resume video through B, B must also run an available Media Gateway agent, and your application must restart the player against B's Media Gateway endpoint. You can also select an available agent on another server. If A hosts the only Media Gateway agent, video cannot resume until a Media Gateway endpoint becomes available.

Implement the endpoint switch in your application:

1. Monitor `onStreamStatusChanged` and allow automatic reconnection for the recovery period defined by your application.
2. If the endpoint remains unavailable, select another Media Gateway agent that the browser can reach and that can serve the requested camera.
3. Call `stop()` on the player.
4. Call `start()` with the camera GUID, the selected agent's endpoint, and a token callback configured to retrieve tokens from that endpoint. Handle a rejected `start()` Promise before retrying or selecting another agent.
5. After `start()` succeeds, restore the desired live or playback state, including the playback position if needed.

Switching endpoints establishes a new streaming session and interrupts video during recovery.

### Restart after non-recoverable stream states

Most streaming problems are recoverable. The player automatically goes back to a valid state when these issues are resolved:

- Connection timeouts
- Network interruptions
- Temporary server issues
- Camera temporarily offline

Some errors require you to manually restart the player by calling `stop()`, then `start()` again:

| Status | Code | Description | Required action |
|--------|------|-------------|-----------------|
| `NotEnoughBandwidth` | 19 | Bandwidth limit reached | Stop and restart player when bandwidth is available |
| `MediaRouterStreamNotFound` | 22 | Media Router couldn't find stream | Verify camera configuration, restart player |
| `StreamUnreachable` | 25 | No route found for stream | Check network topology, restart player |
| `UnauthorizedToken` | 31 | Token was denied | Verify user privileges and token, restart player |

This example displays the error and stops the player. Correct token or privilege problems before retrying. Coordinate any restart through the application recovery controller described in the next section.

```javascript
webPlayer.onStreamStatusChanged.register((status) => {
    const nonRecoverableStates = [19, 22, 25, 31];

    if (nonRecoverableStates.includes(status.state)) {
        console.error('Non-recoverable error:', status.value);

        // Display error to user
        displayError(`Cannot stream: ${status.value}`);

        // Cleanup and prepare for restart
        webPlayer.stop();

    }
});
```

### Coordinate recovery attempts

Track startup and recovery operations in your application so only one operation controls each player at a time. Await the existing `start()` Promise before starting another attempt; `isStarted` does not indicate that startup is pending.

After an established connection is lost, allow GWP to reconnect during your application's recovery period. Schedule only one endpoint-switch attempt, cancel it if streaming resumes, and cancel pending application retry timers when the user stops viewing.

Before switching an established player to another endpoint, call `stop()`, then await the new `start()` call. Calling `stop()` or allowing an application timeout to expire does not cancel a pending `start()` call.

### Handle connection recovery in your application

Use these patterns together when you add recovery logic:

- Always wrap `start()` in a try-catch block.
- Register to `onStreamStatusChanged` to track connection health.
- Display meaningful messages during reconnection attempts.
- For non-recoverable errors, consider an exponential backoff retry.
- Do not automatically retry when the error is caused by insufficient privileges or invalid configuration.

## Advanced features

These features build on a started player and depend on camera capabilities, user privileges, and Media Gateway configuration.

### Use PTZ control

The GWP supports pan-tilt-zoom (PTZ) control for compatible cameras. Use `webPlayer.ptzControl` to move the camera, zoom, stop movement, and move to preset positions.

```javascript
const ptz = webPlayer.ptzControl;

// Move the camera to a preset position
ptz.goToPreset(1); // Preset 1 is configured for the main entrance

// Start and stop manual movement
ptz.startPanTilt(50, 30); // Start panning and tilting
ptz.stopPanTilt();        // Stop movement
ptz.startZoom(100);       // Zoom in
ptz.stopZoom();           // Stop zooming

// Pan and tilt, then stop after 5 seconds
ptz.startPanTilt(30, -20); // Pan right and tilt down
setTimeout(() => ptz.stopPanTilt(), 5000); // Stop after 5 seconds

// Zoom, then stop after 3 seconds
ptz.startZoom(50); // Slowly zoom in
setTimeout(() => ptz.stopZoom(), 3000); // Stop after 3 seconds
```

### Use the Timeline API

The Timeline API allows you to query and display playback metadata, including recorded video sequences and user bookmarks. The API is designed for graphical timeline representations and focuses on a "range of interest" (the visible portion of the timeline).

This example sets a range and displays bookmarks and recorded video sequences:

```javascript
// Display bookmarks and recorded video sequences
webPlayer.timelineProvider.onTimelineContentUpdated.register(({ events }) => {
    events.forEach(event => {
        if (event.kind === 1) { // Bookmark
            console.log(`Bookmark: ${event.details} at ${event.time}`);
        } else if (event.kind === 0) { // Recording sequence
            console.log(`Recorded video sequence: starts at ${event.time} for ${event.duration}s`);
        }
    });
});

// Set a timeline range to view activity during the night shift
webPlayer.timelineProvider.setTimelineRange(new Date('2023-12-23T22:00:00Z'), new Date('2023-12-24T06:00:00Z'));
```

#### Timeline limitations

- **Maximum range:** 72 hours between start and end time
- **Recommended range:** 24 hours or less for optimal performance
- Use the Web SDK for operations such as adding bookmarks.

#### Set the timeline range

You must set a range of interest before receiving timeline updates. The range can include future times for live updates:

```javascript
// Set a 24-hour range
const startTime = new Date('2023-12-24T00:00:00Z');
const endTime = new Date('2023-12-25T00:00:00Z');
webPlayer.timelineProvider.setTimelineRange(startTime, endTime);
```

> [!IMPORTANT]
> Register your event handler before calling `setTimelineRange()` to avoid missing initial data.

#### Handle timeline updates

The `onTimelineContentUpdated` event is raised whenever the timeline content changes within your range of interest:

```javascript
webPlayer.timelineProvider.onTimelineContentUpdated.register((event) => {
    console.log('Coverage:', event.coverageStart, 'to', event.coverageEnd);
    console.log('Events:', event.events);

    event.events.forEach((timelineEvent) => {
        if (timelineEvent.kind === 0) {
            // RecordingSequence
            console.log('Recording from', timelineEvent.time,
                       'duration:', timelineEvent.duration, 'seconds');
        } else if (timelineEvent.kind === 1) {
            // Bookmark
            console.log('Bookmark at', timelineEvent.time,
                       'details:', timelineEvent.details);
        }
    });
});
```

#### Timeline event structure

```typescript
interface TimelineContentEvent {
    coverageStart: Date;    // Start of updated range
    coverageEnd: Date;      // End of updated range
    events: TimelineEvent[]; // Full event list retrieved for the requested range
}

interface TimelineEvent {
    time: Date;                        // Event time or start time
    duration?: number;                 // Duration in seconds (for sequences)
    details?: string;                  // User-provided details (for bookmarks)
    kind: 0 | 1;                      // 0 = RecordingSequence, 1 = Bookmark
}
```

#### Understand coverage

The `coverageStart` and `coverageEnd` fields identify the updated portion of the timeline. The first update covers the requested range. Later updates can identify a smaller portion where events changed, but `events` still contains the full event list retrieved for the requested range.

For example, if you request 00:00 to 24:00 and an update reports coverage from 10:00 to 14:00, the event list can also contain recordings and bookmarks outside those coverage times. Use the complete `events` list to refresh the displayed data for the requested range.

#### Replace timeline data on each update

Replace your stored event list when `onTimelineContentUpdated` is raised. Appending or merging successive updates can retain outdated recordings or bookmarks that are absent from the latest list.

This example stores the latest events and displays them in the browser console. In your application, redraw the timeline using the replacement list:

```javascript
let timelineEvents = [];

webPlayer.timelineProvider.onTimelineContentUpdated.register(({ events }) => {
    timelineEvents = [...events];
    console.table(timelineEvents);
});
```

An empty event list clears the displayed timeline data, but does not prove that recordings were deleted. Timeline retrieval failures or timeouts can also produce an empty list.

#### Receive live updates

If the `endTime` is in the future, you'll periodically receive updates for new live recordings:

```javascript
// Set range including future time for live updates
const now = new Date();
const future = new Date(now.getTime() + (60 * 60 * 1000)); // +1 hour
webPlayer.timelineProvider.setTimelineRange(now, future);

// You'll receive updates as new recordings become available
```

#### Account for timeline dynamics

Timeline content can change in real-time:

- Sequences may get shorter, longer, or disappear
- Archivers going offline or online affects sequence availability
- Retention policies may delete old archives
- Multiple sources (camera, auxiliary archivers) create overlapping sequences

#### Understand the near-live gap

A small gap (a few seconds) typically exists between the last recorded sequence and "live" time. This is the time it takes for live frames to be written to the archiver and become available for playback. This gap is called the "near-live" period.

### Digital zoom

The GWP supports digital zoom when available (check if `webPlayer.digitalZoomControl` is non-null). Digital zoom allows users to magnify specific regions of the video for detailed viewing.

Digital zoom supports these capabilities:

- Zoom factor from 1x (no zoom) to 20x maximum
- Navigate around the zoomed image
- Optional preview canvas showing the zoomed region
- Can zoom into black bars when video aspect ratio doesn't match container

#### Use digital zoom

```javascript
const zoom = webPlayer.digitalZoomControl;

if (zoom) {
    // Zoom to a specific point
    zoom.goTo(0.5, 0.5, 2);  // x, y (normalized 0-1), zoom factor

    // Zoom into the center of current view
    zoom.zoom(3);  // Zoom factor 3x

    // Move around at current zoom level
    zoom.move(0.2, -0.1);  // Move right and up (normalized -1 to 1)

    // Zoom with focus point (keeps point at same location)
    zoom.zoomWithFocus(0.3, 0.3, 5);  // x, y, zoom factor

    // Reset to full image
    zoom.stop();

    // Get current position
    console.log(`Position: (${zoom.X}, ${zoom.Y}), Zoom: ${zoom.Zoom}x`);
}
```

#### Use the digital zoom preview

The optional preview canvas shows an overview of the full image with the zoomed region highlighted:

```javascript
const preview = zoom.Preview;

// Enable or disable the preview
preview.Enabled = true;

// Access the preview canvas for customization
const canvas = preview.Canvas;
canvas.style.position = 'absolute';
canvas.style.top = '10px';
canvas.style.left = '10px';
canvas.style.border = '2px solid white';
```

#### Default digital zoom interactions

The GWP provides built-in mouse/touch interactions for convenience:

On the player canvas:

- **Click and drag:** Moves the zoomed view - the center follows the cursor position
- **Mouse wheel:** Not implemented by default (you must implement this yourself if needed)

On the preview canvas:

- **Click:** Centers the zoomed view on the clicked point
- **Drag:** Continuously updates the center as you drag

#### Override digital zoom interactions

You can override default interactions by intercepting JavaScript events during the capture phase:

```javascript
// Example: Disable default drag behavior
divContainer.addEventListener('mousedown', (event) => {
    event.stopPropagation();  // Prevents GWP's default handler
    // Implement your custom behavior here
}, true);  // true = capture phase
```

#### Add mouse wheel zoom

The GWP doesn't handle mouse wheel by default. Here's a complete implementation:

```javascript
const zoom = webPlayer.digitalZoomControl;

divContainer.addEventListener('wheel', (event) => {
    event.preventDefault();

    if (!zoom) return;

    const delta = event.deltaY > 0 ? -0.5 : 0.5;  // Scroll direction
    const newZoom = Math.max(1, Math.min(20, zoom.Zoom + delta));

    zoom.zoom(newZoom);
}, { passive: false });
```

#### Take snapshots of the zoomed view

```javascript
// Snapshot of the zoomed portion only
const imageData = zoom.snapshot();
if (imageData) {
    // Convert to downloadable image
    const canvas = document.createElement('canvas');
    canvas.width = imageData.width;
    canvas.height = imageData.height;
    const ctx = canvas.getContext('2d');
    ctx.putImageData(imageData, 0, 0);

    const link = document.createElement('a');
    link.download = 'zoomed-snapshot.png';
    link.href = canvas.toDataURL();
    link.click();
}
```

### Fisheye dewarping

When a fisheye lens is configured for a camera in Security Center, the GWP can dewarp the image to simulate a PTZ camera experience. This feature is available when Media Gateway provides dewarper configuration for the camera and `webPlayer.dewarperControl` is non-null.

Fisheye dewarping has these constraints:

- Dewarping is performed in the browser and can be resource-intensive
- Availability depends on the camera's lens configuration in Security Center
- `webPlayer.dewarperControl` is null when dewarping is not available for the current camera or session
- Replaces digital zoom when available

#### Use fisheye dewarping

```javascript
const dewarper = webPlayer.dewarperControl;

if (dewarper) {
    // Check if currently dewarping
    console.log('Is dewarping:', dewarper.isDewarping);

    // Navigate using pan/tilt (in degrees)
    dewarper.gotoPanTilt(45, -20);  // Pan 45° right, tilt 20° down

    // Navigate using X/Y coordinates (normalized -1 to 1)
    dewarper.gotoXY(0.3, 0.3);  // Move to upper-right quadrant

    // Zoom (1x to 20x)
    dewarper.gotoZoom(3);  // 3x zoom

    // Get current position
    console.log(`Pan: ${dewarper.PanDegrees}°, Tilt: ${dewarper.TiltDegrees}°`);
    console.log(`Position: (${dewarper.X}, ${dewarper.Y}), Zoom: ${dewarper.ZoomFactor}x`);

    // Stop dewarping and return to original warped image
    dewarper.stopDewarping();
}
```

#### Use the dewarping preview

The preview shows the full fisheye image with the dewarped region highlighted. By default, it appears in the upper-left corner:

```javascript
const preview = dewarper.Preview;

// Enable or disable preview
preview.Enabled = true;

// Access and customize the preview canvas
const canvas = preview.Canvas;

// Position and style the preview
canvas.style.position = 'absolute';
canvas.style.top = '10px';
canvas.style.left = '10px';
canvas.style.width = '200px';
canvas.style.height = '200px';

// Customize colors using CSS properties
canvas.style.color = 'rgba(255, 255, 0, 0.3)';      // Yellow tint inside visible zone
canvas.style.borderColor = 'red';                    // Red border around visible zone
```

#### Customize dewarping preview colors

| CSS property | Effect |
|--------------|--------|
| `color` (on preview canvas) | Color/tint inside the visible dewarped zone |
| `border-color` (on preview canvas) | Color of the border outlining the visible zone |
| `color` (on main dewarper canvas) | Background color outside the fisheye circle |

#### Default dewarping interactions

The dewarper provides built-in mouse interactions for both preview and main canvas:

On the preview canvas:
- **Mouse wheel up:** Increases zoom by 0.5x (up to maximum of 20x).
- **Mouse wheel down:** Decreases zoom by 0.5x (down to minimum of 1x). Reducing zoom to 1.0x automatically calls `stopDewarping()` and returns to the original warped stream.
- **Left-click:** Calls `gotoXY()` to center the dewarped view at the clicked point.
- **Click and drag:** Continuously updates center position. The dewarped view follows the cursor.

On the main dewarped video canvas:
- **Mouse wheel:** Zoom in or out (same behavior as preview).
- **Click and drag:** Simulates `gotoPanTilt()`. Horizontal movement sets pan degrees, vertical movement sets tilt degrees.

#### Override dewarping interactions

All default interactions can be overridden by intercepting events during the capture phase:

```javascript
// Example: Disable zoom on mouse wheel
divContainer.addEventListener('wheel', (event) => {
    event.stopPropagation();  // Prevents GWP's default zoom behavior
    // Implement custom behavior or do nothing
}, true);  // true = capture phase
```

### Snapshot

Capture still images from the video stream using the `getSnapshot()` method. This returns an `ImageData` object containing the last displayed frame, or `null` if no frame is available.

#### Capture a snapshot

```javascript
// Get snapshot from main player (includes watermarking, no zoom/dewarping)
const imageData = webPlayer.getSnapshot();

if (imageData) {
    // Convert ImageData to downloadable image
    const canvas = document.createElement('canvas');
    canvas.width = imageData.width;
    canvas.height = imageData.height;
    const ctx = canvas.getContext('2d');
    ctx.putImageData(imageData, 0, 0);

    // Download as PNG
    const link = document.createElement('a');
    link.download = `snapshot-${new Date().toISOString()}.png`;
    link.href = canvas.toDataURL('image/png');
    link.click();
}
```

#### Compare snapshot sources

Different snapshot sources include different elements:

| Source | Includes watermark | Includes zoom and dewarping |
|--------|-------------------|-------------------------|
| `webPlayer.getSnapshot()` | Yes | No |
| `digitalZoomControl.snapshot()` | No | Yes (zoomed view only) |
| `dewarperControl.snapshot()` | No | Yes (dewarped view only) |

#### Display a snapshot in the page

```javascript
function displaySnapshot(imageData) {
    const canvas = document.createElement('canvas');
    canvas.width = imageData.width;
    canvas.height = imageData.height;
    const ctx = canvas.getContext('2d');
    ctx.putImageData(imageData, 0, 0);

    const img = new Image();
    img.src = canvas.toDataURL();
    img.style.maxWidth = '300px';
    document.getElementById('snapshotContainer').appendChild(img);
}

// Take and display snapshot
const snapshot = webPlayer.getSnapshot();
if (snapshot) {
    displaySnapshot(snapshot);
}
```

### Privacy protection

Toggle privacy protection on the video stream to mask sensitive content. When enabled, video is obscured based on Security Center privacy settings.

Removing protection requires the **Remove privacy protection** privilege. `isPrivacyProtected` reports the protection state; it does not indicate whether the user can remove protection. `togglePrivacy()` requests a change. Update your controls from `isPrivacyProtected` when `onPrivacyProtectionChanged` is raised, rather than assuming the request succeeded when the method returns.

```javascript
// Check current privacy protection state
console.log('Privacy protected:', webPlayer.isPrivacyProtected);

// Monitor privacy protection changes
webPlayer.onPrivacyProtectionChanged.register(() => {
    console.log('Privacy protection changed to:', webPlayer.isPrivacyProtected);

    // Update UI to reflect state
    if (webPlayer.isPrivacyProtected) {
        console.log('Video is now privacy protected');
    } else {
        console.log('Video is now unprotected');
    }
});

// Request a change after registering the handler
webPlayer.togglePrivacy();
```

### Audio playback

The GWP supports audio streaming when the camera provides an AAC audio codec stream.

Audio playback requires:

- **Codec:** Only AAC audio is currently supported
- **Live audio:** Camera must have a microphone
- **Playback audio:** "Audio recording" must be enabled in the camera configuration (disabled by default in Security Center)
- **User privileges:** User must have the **Audio (talk/listen)** privilege

#### Check audio availability

```javascript
// Check if audio is available for this camera
console.log('Audio available:', webPlayer.isAudioAvailable);

// Monitor audio availability changes
webPlayer.onAudioAvailabilityChanged.register((event) => {
    console.log('Audio availability changed:', event.isAudioAvailable);

    if (event.isAudioAvailable) {
        console.log('Audio is now available - you can enable it');
    } else {
        console.log('Audio is not available at this time');
    }
});
```

`isAudioAvailable` is true when the user has the **Audio (talk/listen)** privilege and the media source supports audio. A false value does not distinguish missing privileges from unavailable audio. A true value does not guarantee that audio is present at the current moment. Enabling audio with `setAudioEnabled(true)` does not confirm that audio is available or audible.

#### Enable audio playback

```javascript
// Enable audio playback
webPlayer.setAudioEnabled(true);

// Disable audio
webPlayer.setAudioEnabled(false);

// Check if audio is currently enabled
console.log('Audio enabled:', webPlayer.isAudioEnabled);

// Monitor audio state changes
webPlayer.onAudioStateChanged.register((event) => {
    console.log('Audio state changed:', event.isAudioEnabled);

    // Update UI (for example, toggle mute button)
    updateMuteButton(event.isAudioEnabled);
});
```

> [!IMPORTANT]
> Modern browsers prevent audio from playing automatically without user interaction. If you try to enable audio on page load or without a user action, the browser likely blocks it.

Enable audio only from a user action:

1. **Only enable audio in response to user actions** (button click, touch event, and so on).
2. **Never auto-enable audio** on page load or player start.
3. **Provide UI controls** for users to explicitly enable or disable audio.

Example audio toggle button:

```javascript
// HTML: <button id="toggleAudioBtn">Unmute</button>

const audioBtn = document.getElementById('toggleAudioBtn');

audioBtn.addEventListener('click', () => {
    // User action triggers audio - browser allows this
    const currentState = webPlayer.isAudioEnabled;
    webPlayer.setAudioEnabled(!currentState);

    // Update button text
    audioBtn.textContent = !currentState ? 'Mute' : 'Unmute';
});

// Keep button in sync with audio state
webPlayer.onAudioStateChanged.register((event) => {
    audioBtn.textContent = event.isAudioEnabled ? 'Mute' : 'Unmute';
});
```

#### Handle browser autoplay restrictions

If audio does not play after enabling it, check `isAudioAvailable`, the user's **Audio (talk/listen)** privilege, and the camera's audio configuration. For recorded video, also check that audio recording was enabled. Check browser playback permissions and enable audio from a user action, such as clicking an audio button. Silence alone does not identify browser blocking as the cause.

### Stream usage and resolution selection

In Security Center, cameras can provide multiple stream configurations labeled by "stream usage":

1. **Live** - Default live viewing stream
2. **Recording** - Stream being recorded to archiver
3. **Remote** - Optimized for remote/WAN viewing
4. **Low Resolution** - Lower quality for bandwidth savings
5. **High Resolution** - Highest quality available

#### Use automatic stream selection

When Media Gateway uses automatic stream selection in live mode, GWP selects the stream usage based on the player width and height and the thresholds configured in Media Gateway. With the default thresholds, GWP selects the stream usage as follows:

| Player dimensions (pixels) | Selected stream usage |
|---|---|
| Width below 640 or height below 480 | Low Resolution |
| Width at least 640 and height at least 480, but width below 1280 or height below 720 | Live |
| Width at least 1280 and height at least 720 | High Resolution |

GWP reevaluates the selection when the player is resized and switches stream usage when the selected usage changes. Administrators can change the thresholds in the Media Gateway configuration.

#### Configure stream selection

Stream selection is configured in the Media Gateway configuration page in Config Tool. You can choose:

- Specific stream usage (for example, always use High Resolution)
- Automatic mode with custom thresholds

#### Configure transcoding

If the browser doesn't support the camera's codec, the Media Gateway can transcode the stream. Transcoding configuration in Media Gateway settings:

- **Never:** No transcoding. Some streams may be unplayable.
- **For PTZ Only:** Transcode only when PTZ mode is enabled.
- **Always:** Allow transcoding for unsupported codecs.

#### Enable PTZ low-latency mode

Enable PTZ mode to prioritize low latency over stream quality (may trigger transcoding):

```javascript
// Enable PTZ mode for low-latency control
webPlayer.setPtzMode(true);

// Perform PTZ operations with reduced latency
const ptz = webPlayer.ptzControl;
ptz.startPanTilt(50, 0);

// Disable when done to reduce server load
webPlayer.setPtzMode(false);
```

> [!NOTE]
> Transcoding is computationally expensive for the Media Gateway server. Configure maximum output resolution and frame rate limits in Media Gateway settings to control resource usage.

### Diagnostic overlay

The GWP includes a built-in diagnostic overlay for troubleshooting stream issues. The overlay displays player and stream diagnostics for the current state, such as stream status, timing, format, buffering, or error information.

#### Show or hide the overlay

```javascript
// Show the diagnostic overlay
webPlayer.showDebugOverlay(true);

// Hide the diagnostic overlay
webPlayer.showDebugOverlay(false);

// Toggle with keyboard shortcut: Ctrl+Shift+A (when player canvas has focus)
```

> [!IMPORTANT]
> The diagnostic overlay's appearance and content can change between versions and can vary by player state. It is intended for troubleshooting only, not for production use.

#### Enable GWP console logs

For detailed debugging information in the browser console:

```javascript
// Enable standard GWP logs
gwp.enableLogs();

// Enable verbose/intense logging
gwp.enableLogs(true);

// Disable logs (warnings and errors still shown)
gwp.disableLogs();
```

#### Filter GWP logs

All GWP logs are prefixed with the 🐹 emoji for filtering in the browser console.

Use your browser console filters to show informational and verbose log messages. Warnings and errors can still appear after you call `gwp.disableLogs()`.

> [!WARNING]
> Intense logging (`gwp.enableLogs(true)`) generates a large volume of output and can impact performance. Use it only when necessary for troubleshooting, and disable it when done.

### Multiplex multiple players

By default, each player creates its own WebSocket connection to the Media Gateway. If you need to display many players simultaneously, you can multiplex them over a single WebSocket connection for better performance and resource efficiency.

> [!NOTE]
> This is an advanced feature. A communication failure of the shared socket affects all players using it.

#### Creating a Media Gateway service

First, create a shared Media Gateway service:

```javascript
const mediaGatewayService = await gwp.buildMediaGatewayService(
    mediaGatewayEndpoint,
    getTokenFct
);
```

#### Starting players with the service

Use `startWithService()` instead of `start()` for each player:

```javascript
// Create multiple players
const player1 = gwp.buildPlayer(document.getElementById('player1'));
const player2 = gwp.buildPlayer(document.getElementById('player2'));
const player3 = gwp.buildPlayer(document.getElementById('player3'));

// Start all players with the same service
await player1.startWithService(camera1Guid, mediaGatewayService);
await player2.startWithService(camera2Guid, mediaGatewayService);
await player3.startWithService(camera3Guid, mediaGatewayService);

// Control each player independently
player1.playLive();
player2.playLive();
player3.seek(new Date('2023-12-24T10:00:00Z'));
```

#### Complete example

Pass `cameras` as an array of objects with a camera GUID in `id` and an existing player container element ID in `container`. Supply the Media Gateway endpoint and a token callback for that endpoint. The returned object provides the players and a `dispose()` function for removing the grid. If startup fails, the example disposes every player created so far.

```javascript
async function setupMultiplePlayers(cameras, mediaGatewayEndpoint, getTokenFct) {
    const players = [];
    const errorHandlers = new Map();

    function disposePlayers() {
        for (const player of players) {
            const handler = errorHandlers.get(player);
            if (handler) {
                player.onErrorStateRaised.unregister(handler);
            }
            player.dispose();
        }
        players.length = 0;
        errorHandlers.clear();
    }

    try {
        // Create shared service
        const mediaGatewayService = await gwp.buildMediaGatewayService(
            mediaGatewayEndpoint,
            getTokenFct
        );

        // Create and start all players
        for (const cam of cameras) {
            const player = gwp.buildPlayer(document.getElementById(cam.container));
            players.push(player);

            // Register error handler
            const onError = (error) => {
                console.error(`Player ${cam.container} error:`, error.value);
            };
            errorHandlers.set(player, onError);
            player.onErrorStateRaised.register(onError);

            await player.startWithService(cam.id, mediaGatewayService);
            player.playLive();
        }

        console.log(`Started ${players.length} players over single WebSocket`);

        return { players, dispose: disposePlayers };
    } catch (error) {
        disposePlayers();
        console.error('Failed to setup multiplexed players:', error);
        throw error;
    }
}
```

#### Manage the shared connection

Stopping or disposing a player started with `startWithService()` cleans up that player's session without closing the supplied shared connection. Other players can continue using the connection. Stopping the last player does not automatically close it either.

In GWP 1.12.137, `IMediaGatewayService` provides no declared method for closing the shared connection. The example's `dispose()` function releases the players and their event handlers; it does not close the shared connection. Avoid repeatedly creating replacement services as a cleanup strategy.

#### Move the grid to another Media Gateway agent

Coordinate endpoint switching for the entire grid so individual players do not each create a replacement shared connection:

1. Wait for pending player startup operations to settle and cancel application retry timers for the grid.
2. Save the desired settings for each player and call `stop()` on the affected players.
3. Create one shared service with `buildMediaGatewayService()` using the replacement agent's endpoint and its token callback.
4. Restart each affected player with `startWithService()` using the replacement service, then restore its desired settings. Handle failed startup attempts before retrying.

Moving the players does not close the old shared connection. Account for the shared-connection cleanup limitation when designing repeated failover in a long-running page.

#### Evaluate multiplexing tradeoffs

Benefits:

- Reduced number of WebSocket connections.
- Lower network overhead.
- Better resource utilization.
- Improved performance with many simultaneous players.

Considerations:

- Single point of failure: if the shared WebSocket connection fails, all players are affected.
- More complex error handling.
- Players must connect to the same Media Gateway agent.

## Limitations

- **Audio:** Only AAC audio codec is supported. For playback, "audio recording" must be enabled in the camera configuration (disabled by default in Security Center).
- **Reverse playback:** Smooth reverse playback is only supported for MJPEG streams. Other codecs play keyframes only during reverse playback (recommended minimum speed: -6x).
- **Browser codec support:** Some codecs may require transcoding on the Media Gateway server. Currently, most browsers support H.264 and MJPEG decoding natively.
- **Dewarping availability:** Dewarping is available only when Media Gateway provides dewarper configuration for the camera and `webPlayer.dewarperControl` is non-null.
- **Dewarping performance:** Dewarping is performed in the browser and can be resource-intensive. Test performance with the browsers and camera configurations that your application supports.
- **CORS configuration:** Media Gateway includes CORS handling for GWP endpoint paths. Configure origin restrictions only when your application calls endpoints that require an explicit origin policy. See [Cross-origin resource sharing (CORS)](#cross-origin-resource-sharing-cors).

## Cross-origin resource sharing (CORS)

Cross-Origin Resource Sharing (CORS) is a security mechanism enforced by web browsers that restricts how resources on a web server can be requested from a different origin. Media Gateway includes CORS handling for the GWP endpoint paths under the Media Gateway application path, such as `/media/v2/token`, `/media/v2/files`, and `/media/v2/ws` when the application path is `media`.

If you see CORS errors while using GWP, first verify that your application is calling the GWP endpoints on the Media Gateway application path. Custom CORS configuration is mainly needed when your browser application calls Media Gateway endpoints that are not handled as GWP endpoints, or when your deployment needs an explicit allowlist for other cross-origin requests.

### Configure CORS restrictions

To configure CORS restrictions beyond the default GWP endpoint handling, administrators can modify the `MediaGateway.gconfig` file. This file is located in the `ConfigurationFiles` directory on the Media Gateway server. If the file does not exist, create it manually in this directory.

#### Location of the `ConfigurationFiles` directory

Typically, the `ConfigurationFiles` directory is found in:

```text
C:\Program Files (x86)\Genetec Security Center X.X\
```

where `X.X` represents the version of Security Center installed on the server.

#### Enforce strict origin checks

To enforce strict CORS checks for endpoints that are subject to Media Gateway origin restrictions, create or modify the `MediaGateway.gconfig` file and include the following XML structure:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Configuration>
    <MediaGateway EnforceStrictCrossOrigin="true"/>
</Configuration>
```

This setting denies origins that are neither recognized Security Center web role origins nor explicitly allowed. GWP endpoint paths remain handled by Media Gateway's GWP endpoint CORS behavior.

#### Defining a custom allowed-origins list

For deployments that require an explicit origin allowlist for endpoints subject to strict origin checks, administrators can specify allowed origins. To define specific origins, update the `MediaGateway.gconfig` file as follows:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Configuration>
    <MediaGateway EnforceStrictCrossOrigin="true">
        <AllowedOrigin Origin="https://example1.com" />
        <AllowedOrigin Origin="https://example2.com" />
        <AllowedOrigin Origin="https://web.example3.com" />
    </MediaGateway>
</Configuration>
```

In this configuration, the configured origin policy allows those exact origins for endpoints subject to strict origin checks.

## See also

- [GWP troubleshooting](gwp-troubleshooting): Diagnose startup, authentication, CORS, and library-loading issues.

- [GWP API reference](gwp-api-reference): Genetec Web Player API reference (TypeScript definitions and methods).
- [Web Player sample application](gwp-sample-application): Single-player GWP sample with playback, PTZ, and dewarping controls.
- [GWP multiplexing sample](gwp-multiplexing-sample): Multi-camera GWP grid sharing one WebSocket connection.
