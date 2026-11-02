# Genetec Web Player sample application

This sample application demonstrates the features of the Genetec Web Player (GWP). The sample serves three purposes:

- Demonstration: Show GWP capabilities in action.
- Testing: Verify camera functionality and features.
- Debugging: Troubleshoot issues with detailed logging and status displays.

## Download the sample application

See the [HTML source code](https://raw.githubusercontent.com/wiki/Genetec/DAP/samples/gwp-sample-application.html) on GitHub. Copy the code or use your browser's **Save As** command to download the file and run it locally.

## Features

The sample application includes:

- Player lifecycle management with proper initialization and cleanup.
- Playback controls: live playback, pause and resume, seeking (±10s, ±1m, specific time), and variable playback speed (-100x to +100x).
- PTZ controls: 9-directional pad for pan and tilt, zoom controls, preset positions, home position, lock and unlock, and low-latency mode.
- Digital zoom: client-side zoom from 1x to 20x with preview and snapshot capabilities.
- Fisheye dewarping with preview controls, when the camera is configured with a fisheye lens.
- Interactive timeline: HTML5 canvas showing recording sequences as green bars, bookmarks as blue lines, current time as a red line, and playback position as a purple line with a triangle. Click anywhere on the timeline to seek to that time. The timeline range adjusts from 0.5 to 72 hours in 30-minute increments.
- Advanced features: audio toggle, privacy protection, snapshot capture, debug overlay, stream-usage selection, and verbose logging.
- Real-time status monitoring with 10+ indicators showing connection state, player state, stream status, and more.
- Event logging: color-coded event log with timestamps for debugging.

## User interface

The application uses a three-panel layout:

```text
┌─────────────┬──────────────────┬─────────────┐
│   Controls  │   Video player   │   Status    │
│   (left)    │   and timeline   │   and logs  │
│             │   (center)       │   (right)   │
└─────────────┴──────────────────┴─────────────┘
```

- Left panel (350px): connection settings and control interfaces.
- Center panel with adjustable width: video player, timeline visualization, and advanced features.
- Right panel (300px): real-time status displays and event log.

The layout is responsive and adapts to mobile devices.

## Key implementation patterns

Use these patterns to structure the sample application and the event-handling flow.

### Event-handler registration

Register all event handlers **before** calling `player.start()`:

```javascript
// Register handlers first
player.onErrorStateRaised.register((error) => { /* ... */ });
player.onFrameRendered.register((time) => { /* ... */ });
// ... other handlers

// Then start the player
await player.start(cameraId, mediaGatewayUrl, getToken);
```

### Token retrieval function

The player requires a token function that returns a valid authentication token:

```javascript
async function getToken(cameraId) {
  const credentials = `${username};${appId}:${password}`;
  const response = await fetch(
    `https://${mediaGateway}/media/v2/token/${cameraId}`,
    {
      credentials: 'include',
      headers: { 'Authorization': `Basic ${btoa(credentials)}` }
    }
  );
  return await response.text();
}
```

### Cleanup

Stop and dispose of the player when the application no longer needs it:

```javascript
player.stop();
player.dispose();
player = null;
```

## See also

- [Genetec Web Player developer guide](gwp-developer-guide): Embedding the Genetec Web Player in browser-based applications.
- [GWP API reference](gwp-api-reference): TypeScript definitions and methods for Genetec Web Player.
- [GWP multiplexing sample](gwp-multiplexing-sample): Multi-camera GWP grid sharing one WebSocket connection.
- [Media Gateway developer guide](media-gateway-developer-guide): RTSP and HTTP video streaming through the Media Gateway role.
