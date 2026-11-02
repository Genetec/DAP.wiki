# GWP API reference

Use the Genetec Web Player (GWP) API examples below to create players, control playback, and handle events. For conceptual information and getting started guides, see the [Genetec Web Player developer guide](gwp-developer-guide).

To check the GWP version bundled with your Media Gateway, call `gwp.version()` at runtime.

Use the `gwp.js` and `gwp.d.ts` files from the same Media Gateway that your application connects to.

## TypeScript definitions

For full type definitions, IDE autocomplete, and IntelliSense support, download the TypeScript definitions file directly from your Media Gateway:

```text
https://<MediaGatewayAddress>/media/v2/files/gwp.d.ts
```

For TypeScript and JavaScript projects:
```javascript
// Reference the type definitions from your Media Gateway
/// <reference path="https://<MediaGatewayAddress>/media/v2/files/gwp.d.ts" />

// Or download and include locally
import type { IWebPlayer, IPtzControl } from './gwp.d.ts';
```

> [!IMPORTANT]
> Always use the `gwp.d.ts` file from your Media Gateway to keep type definitions aligned with the `gwp.js` file served by that Media Gateway.

The TypeScript file contains:

- Complete interface definitions
- All method signatures with parameter types
- Inline documentation comments
- Enum definitions

This API reference complements the TypeScript definitions by providing:

- Practical code examples for common scenarios
- Explanations of when and why to use specific methods
- Usage notes for methods and events
- Compatibility notes and warnings

## Table of contents

- [TypeScript definitions](#typescript-definitions)
- [gwp module](#gwp-module)
- [IWebPlayer interface](#iwebplayer-interface)
- [IPtzControl interface](#iptzcontrol-interface)
- [IDigitalZoomControl interface](#idigitalzoomcontrol-interface)
- [IDewarperControl interface](#idewarpercontrol-interface)
- [ITimelineProvider interface](#itimelineprovider-interface)
- [IMediaGatewayService interface](#imediagatewayservice-interface)
- [Enumerations](#enumerations)
- [Event types](#event-types)
- [Type definitions](#type-definitions)
- [Notes](#notes)

## gwp module

The global GWP module provides factory methods for creating players and services.

### gwp.buildPlayer()

Creates a new web player instance.

Signature:
```typescript
buildPlayer(container: HTMLDivElement): IWebPlayer
```

Parameters:
- `container`: Empty HTML div element where the player is embedded

Returns: `IWebPlayer` instance

Example:
```javascript
const divContainer = document.getElementById('playerContainer');
const webPlayer = gwp.buildPlayer(divContainer);
```

### gwp.buildMediaGatewayService()

Creates a Media Gateway service for multiplexing multiple players over a single WebSocket connection.

Signature:
```typescript
buildMediaGatewayService(
    url: string,
    tokenRetriever: TokenRetrieverFct
): Promise<IMediaGatewayService>
```

Parameters:
- `url`: Media Gateway endpoint URL, such as `https://gateway.example.com/media`
- `tokenRetriever`: Function that retrieves tokens for cameras

Returns: Promise resolving to `IMediaGatewayService`

### gwp.enableLogs()

Enables GWP console logging for debugging.

Signature:
```typescript
enableLogs(intense?: boolean): string
```

Parameters:
- `intense` (optional): Enable verbose/debug level logging. Default: `false`

Returns: Confirmation string

Example:
```javascript
gwp.enableLogs();        // Standard logging
gwp.enableLogs(true);    // Verbose logging
```

### gwp.disableLogs()

Disables GWP console logging. Warnings and errors are still shown.

Signature:
```typescript
disableLogs(): string
```

Returns: Confirmation string

### gwp.version()

Returns the GWP library version number.

Signature:
```typescript
version(): string
```

Returns: Version string (for example, "1.12.125")

Example:
```javascript
console.log('GWP Version:', gwp.version());
```

## IWebPlayer interface

The main interface for controlling a video player instance.

### IWebPlayer methods

#### start()

Initializes connection to a Media Gateway for a specific camera.

Signature:
```typescript
start(
    camera: string,
    mediaGatewayEndpoint: string,
    tokenRetriever: TokenRetrieverFct,
    serverVersion?: string,
    throttlePtzCommands?: boolean
): Promise<void>
```

Parameters:
- `camera`: Camera GUID in 8-4-4-4-12 format.
- `mediaGatewayEndpoint`: Media Gateway URL.
- `tokenRetriever`: Function returning authentication token.
- `serverVersion` (optional): Security Center version.
- `throttlePtzCommands` (optional): Whether to throttle PTZ commands. Ignored for cameras that do not support PTZ commands.

Returns: Promise that resolves when connection is established

Throws: Error if connection fails

Example:
```javascript
await webPlayer.start(
    '00000001-0000-babe-0000-080023e940c6',
    'https://gateway.example.com/media',
    getTokenFct
);
```

#### startWithService()

Starts the player using an existing Media Gateway service for multiplexing.

Signature:
```typescript
startWithService(
    camera: string,
    mediaGatewayService: IMediaGatewayService,
    serverVersion?: string,
    throttlePtzCommands?: boolean
): Promise<void>
```

Parameters:
- `camera`: Camera GUID.
- `mediaGatewayService`: Existing Media Gateway service instance.
- `serverVersion` (optional): Security Center version.
- `throttlePtzCommands` (optional): Whether to throttle PTZ commands. Ignored for cameras that do not support PTZ commands.

Returns: Promise that resolves when connection is established

#### stop()

Stops the current stream and disconnects from the Media Gateway.

Signature:
```typescript
stop(): void
```

Notes:
- Player can be restarted with a different camera using `start()`
- Player resources are retained for reuse

#### dispose()

Stops and completely releases the player, removing it from the DOM.

Signature:
```typescript
dispose(): void
```

Notes:
- Player instance becomes unusable after disposal
- Unregister all event handlers before disposing
- DOM container is cleared

#### playLive()

Switches to live streaming mode.

Signature:
```typescript
playLive(): void
```

Notes:
- No effect if already playing live
- Play speed is always 1x in live mode
- PTZ controls are available in live mode

#### seek()

Seeks to a specific time in playback mode.

Signature:
```typescript
seek(seekTime: Date): void
```

Parameters:
- `seekTime`: Target playback time

Notes:
- Switches to playback mode if in live
- If no recording exists at seek time, plays nearest available recording
- Play speed and pause state are preserved

#### pause()

Pauses the player.

Signature:
```typescript
pause(): void
```

Notes:
- In live mode: switches to playback at current time
- Use `playLive()` to return to live, not `resume()`

#### resume()

Resumes playback from paused state.

Signature:
```typescript
resume(): void
```

Notes:
- Resumes at the last played frame
- Uses the last set play speed

#### setPlaySpeed()

Sets the playback speed.

Signature:
```typescript
setPlaySpeed(playSpeed: number): void
```

Parameters:
- `playSpeed`: Speed value. Valid ranges:
  - Forward: 0.01 to 100
  - Reverse: -100 to -0.01

Notes:
- Only works in playback mode
- Reverse playback uses keyframes only (recommend -6x minimum)
- High speeds (>6x) use keyframes only

Example:
```javascript
webPlayer.setPlaySpeed(2);    // 2x forward
webPlayer.setPlaySpeed(-6);   // 6x reverse
webPlayer.setPlaySpeed(0.5);  // Half speed
```

#### setAudioEnabled()

Enables or disables audio playback.

Signature:
```typescript
setAudioEnabled(isAudioEnabled: boolean): void
```

Parameters:
- `isAudioEnabled`: `true` to enable, `false` to disable

Notes:
- Only works if audio is available
- Call in response to a user action to meet the browser requirement

#### setPtzMode()

Enables or disables PTZ low-latency mode.

Signature:
```typescript
setPtzMode(ptzMode: boolean): void
```

Parameters:
- `ptzMode`: `true` to enable, `false` to disable

Notes:
- Reduces latency at the expense of stream quality
- May trigger transcoding
- Disable when PTZ control is not needed

#### togglePrivacy()

Toggles privacy protection on or off.

Signature:
```typescript
togglePrivacy(): void
```

Notes:
- Availability depends on camera configuration and user privileges

#### showDebugOverlay()

Shows or hides the diagnostic overlay.

Signature:
```typescript
showDebugOverlay(show: boolean): void
```

Parameters:
- `show`: `true` to show, `false` to hide

Alternative: Use Ctrl+Shift+A keyboard shortcut

#### getSnapshot()

Captures a snapshot of the currently displayed frame.

Signature:
```typescript
getSnapshot(): ImageData | null
```

Returns: `ImageData` object or `null` if no frame available

Notes:
- Includes video watermarking
- Does not include digital zoom or dewarping

#### getPlayerStats()

Gets a snapshot of the current player diagnostic statistics.

Signature:
```typescript
getPlayerStats(): Promise<IPlayerStats>
```

Returns: Promise resolving to `IPlayerStats`

### IWebPlayer properties

All properties are read-only.

| Property | Type | Description |
|----------|------|-------------|
| `isStarted` | `boolean` | Whether the player is started and ready |
| `ptzControl` | `IPtzControl` | PTZ control interface |
| `digitalZoomControl` | `IDigitalZoomControl \| null` | Digital zoom interface; `null` if not supported |
| `dewarperControl` | `IDewarperControl \| null` | Dewarping interface; `null` if not available |
| `timelineProvider` | `ITimelineProvider` | Timeline API interface |
| `isLive` | `boolean` | Whether playing in live mode |
| `isPaused` | `boolean` | Whether the player is paused |
| `playSpeed` | `number` | Current play speed |
| `lastFrameTime` | `Date` | Timestamp of the last rendered frame |
| `isAudioAvailable` | `boolean` | Whether audio is available |
| `isAudioEnabled` | `boolean` | Whether audio is currently enabled |
| `isPrivacyProtected` | `boolean` | Whether privacy protection is active |

### IWebPlayer events

All events use the `ILiteEvent<T>` interface for registration:

```typescript
interface ILiteEvent<T> {
    register(handler: (data: T) => void): void;
    unregister(handler: (data: T) => void): void;
}
```

#### onErrorStateRaised

Raised when an error occurs. Check `isFatal` to determine whether the error stops the player.

Event data: `ErrorStatusEvent`
```typescript
{
    errorCode: ErrorCode,    // Error code number
    value: string,           // Error description
    isFatal: boolean         // Whether error stops the player
}
```

Example:
```javascript
webPlayer.onErrorStateRaised.register((error) => {
    console.error(`Error ${error.errorCode}: ${error.value}`);
    if (error.isFatal) {
        // Handle fatal error
    }
});
```

#### onFrameRendered

Raised periodically when frames are rendered, throttled to approximately 250 ms.

Event data: `Date` - Frame timestamp

#### onStreamStatusChanged

Raised when the streaming connection status changes.

Event data: `StreamingConnectionStatusChangeEvent`
```typescript
{
    state: StreamingConnectionStatus,  // Status code
    value: string                       // Status description
}
```

#### onPlayerStateChanged

Raised when the player state changes.

Event data: `PlayerStateChangeEvent`
```typescript
{
    playerState: PlayerState,  // State code
    value: string              // State description
}
```

#### onPlaySpeedChanged

Raised when play speed changes.

Event data: `PlaySpeedChangeEvent`
```typescript
{
    playSpeed: number  // New play speed
}
```

#### onAudioStateChanged

Raised when audio playback state changes.

Event data: `AudioStateChangeEvent`
```typescript
{
    isAudioEnabled: boolean  // Whether audio is enabled
}
```

#### onAudioAvailabilityChanged

Raised when audio availability changes.

Event data: `AudioAvailabilityChangeEvent`
```typescript
{
    isAudioAvailable: boolean  // Whether audio is available
}
```

#### onPlayerModeChanged

Raised when switching between live and playback modes.

Event data: `PlayerModeChangeEvent`
```typescript
{
    playerMode: PlayerMode  // 'unknown', 'live', or 'playback'
}
```

#### onBufferingProgress

Raised during playback buffering.

Event data: `number` - Buffering progress (0-100%)

#### onPrivacyProtectionChanged

Raised when privacy protection state changes.

Event data: `void`

## IPtzControl interface

Interface for controlling PTZ cameras.

### Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `startPanTilt()` | `panSpeed: number, tiltSpeed: number` | Start pan/tilt movement (signed integer speeds in the `-100` to `100` range) |
| `stopPanTilt()` | None | Stop pan/tilt movement |
| `startZoom()` | `zoomSpeed: number` | Start zoom movement (signed integer speed in the `-100` to `100` range) |
| `stopZoom()` | None | Stop zoom movement |
| `goToPreset()` | `preset: number` | Move to preset position |
| `goHome()` | None | Move to home position |
| `runPattern()` | `pattern: number` | Run pattern by ID |
| `stop()` | None | Stop all PTZ movement |
| `lock()` | None | Lock PTZ controls |
| `unlock()` | None | Unlock PTZ controls |
| `startFocus()` | `distance: PtzFocusDistance, speed: number` | Adjust focus |
| `stopFocus()` | None | Stop focus adjustment |
| `startIris()` | `operation: PtzIrisOperation, speed: number` | Adjust iris |
| `stopIris()` | None | Stop iris adjustment |
| `goToImagePosition()` | `x: number, y: number, zoom: number` | Move to an image position using relative coordinates |

### Example

```javascript
const ptz = webPlayer.ptzControl;

// Pan and tilt
ptz.startPanTilt(50, 30);  // Pan right and tilt up
setTimeout(() => ptz.stopPanTilt(), 3000);

// Zoom
ptz.startZoom(80);  // Zoom in at 80% speed
setTimeout(() => ptz.stopZoom(), 2000);

// Presets
ptz.goToPreset(1);  // Go to preset #1
ptz.goHome();       // Return to home position

// Patterns
ptz.runPattern(1);  // Run pattern #1
ptz.stop();         // Stop all movement
```

## IDigitalZoomControl interface

Interface for digital zoom functionality.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `Zoom` | `number` | Current zoom factor (1-20) |
| `X` | `number` | X-coordinate of view center (normalized 0-1) |
| `Y` | `number` | Y-coordinate of view center (normalized 0-1) |
| `Preview` | `IDigitalZoomPreview` | Preview canvas interface |

`IDigitalZoomPreview` exposes:

| Property | Type | Description |
|----------|------|-------------|
| `Enabled` | `boolean` | Whether the digital zoom preview is displayed when zoomed |
| `Canvas` | `HTMLCanvasElement` | Canvas used for the preview |

### Events

| Event | Data Type | Description |
|-------|-----------|-------------|
| `onPositionChanged` | `void` | Raised when zoom position changes |

### Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `goTo()` | `x: number, y: number, zoomFactor: number` | Go to specific position and zoom |
| `zoom()` | `zoomFactor: number` | Zoom to factor (1-20) |
| `move()` | `x: number, y: number` | Move view (relative -1 to 1) |
| `zoomWithFocus()` | `x: number, y: number, zoomFactor: number` | Zoom while keeping point fixed |
| `stop()` | None | Reset to full image (1x zoom) |
| `snapshot()` | None | Returns `ImageData \| null` of zoomed view |

## IDewarperControl interface

Interface for fisheye dewarping.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `isDewarping` | `boolean` | Whether currently dewarping |
| `PanDegrees` | `number` | Pan angle in degrees |
| `TiltDegrees` | `number` | Tilt angle in degrees |
| `X` | `number` | X-coordinate (normalized -1 to 1) |
| `Y` | `number` | Y-coordinate (normalized -1 to 1) |
| `ZoomFactor` | `number` | Current zoom factor (1-20) |
| `Preview` | `IDewarperPreview` | Preview canvas interface |

`IDewarperPreview` exposes:

| Property | Type | Description |
|----------|------|-------------|
| `Enabled` | `boolean` | Whether the dewarping preview control is displayed |
| `Canvas` | `HTMLCanvasElement` | Canvas used for the preview |

### Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `gotoPanTilt()` | `panDegrees: number, tiltDegrees: number` | Navigate by pan/tilt degrees |
| `gotoXY()` | `x: number, y: number` | Navigate by X/Y coordinates |
| `gotoZoom()` | `zoomFactor: number` | Set zoom factor (1-20) |
| `stopDewarping()` | None | Return to original warped image |

## ITimelineProvider interface

Interface for accessing bookmarks and recording sequences on a timeline.

### Methods

#### setTimelineRange()

Sets the range of interest for timeline events.

Signature:
```typescript
setTimelineRange(startTime: Date, endTime: Date): void
```

Parameters:
- `startTime`: Start of range
- `endTime`: End of range, which can be in the future

Notes:
- Range cannot exceed 72 hours
- Recommended maximum: 24 hours
- If end time is in future, you receive periodic live updates

### Events

#### onTimelineContentUpdated

Raised when timeline content changes.

Event data: `TimelineContentEvent`
```typescript
{
    coverageStart: Date,           // Start of updated coverage
    coverageEnd: Date,             // End of updated coverage
    events: TimelineEvent[]        // Array of timeline events
}
```

`TimelineEvent` structure:
```typescript
{
    time: Date,                    // Event time
    duration?: number,             // Duration in seconds (if applicable)
    details?: string,              // Event details (optional)
    kind: TimelineEventKind        // 0 = RecordingSequence, 1 = Bookmark
}
```

Example:
```javascript
webPlayer.timelineProvider.setTimelineRange(
    new Date('2024-01-01T00:00:00Z'),
    new Date('2024-01-02T00:00:00Z')
);

webPlayer.timelineProvider.onTimelineContentUpdated.register((event) => {
    console.log(`Coverage: ${event.coverageStart} to ${event.coverageEnd}`);
    event.events.forEach(e => {
        if (e.kind === 1) {
            console.log(`Bookmark at ${e.time}: ${e.details}`);
        } else {
            console.log(`Recording: ${e.time}, duration: ${e.duration}s`);
        }
    });
});
```

## IMediaGatewayService interface

Represents a connection to a Media Gateway server for multiplexing multiple players.

> [!NOTE]
> This is an advanced feature. Most applications should use `webPlayer.start()` directly.

`IMediaGatewayService` has no methods for application code to call. Pass the service instance to `webPlayer.startWithService()` to start players on the shared Media Gateway connection.

## Enumerations

Use the enumeration values below to interpret errors, player states, and control options.

### ErrorCode

Error codes for fatal errors.

| Code | Value | Description |
|------|-------|-------------|
| `Unknown` | 0 | Unknown error |
| `ConnectionLost` | 2 | Connection lost |
| `InsufficientDiskSpace` | 3 | Server disk space issues |
| `ConnectionFailed` | 4 | Connection failed |
| `StreamNotFound` | 6 | Stream not found |
| `RequestTimedOut` | 9 | Request timed out |
| `UnitPlaybackUnavailable` | 11 | Video unit can't do playback |
| `LiveCapacityExceeded` | 12 | Live stream limit reached |
| `PlaybackCapacityExceeded` | 13 | Playback stream limit reached |
| `UnsupportedEncoding` | 14 | Unsupported codec |
| `DatabaseUpgradeRequired` | 15 | Media Router needs upgrade |
| `InsufficientPrivilege` | 16 | User lacks privileges |
| `InsufficientCapability` | 17 | Video unit can't process command |
| `MissingCertificate` | 18 | Can't decrypt encrypted stream |
| `NotSupported` | 20 | Command not supported |
| `CantUsePrivateKey` | 21 | Certificate missing private key |
| `Mp4CodecNotSupported` | 22 | Reserved value not used by GWP |
| `DeniedByServer` | 23 | Server rejected request |
| `NoTranscodingAllowed` | 24 | Transcoding prevented |
| `ForbiddenTransformation` | 32 | Transformation requires transcoding |
| `CloudPlaybackFailure` | 33 | Can't play from cloud |
| `UnsupportedOmnicastFederationRole` | 34 | Federation role not supported |
| `UpdateSessionError` | 1000 | Invalid stream state |
| `DeviceOffline` | 10000 | Device is offline |
| `ConnectionError` | 10001 | Signaling error |
| `HlsPlaybackError` | 10002 | HLS playback error |
| `NoVideoRecording` | 10003 | No video recording is available for HLS playback at the requested time |
| `OperationCanceled` | 10004 | Live or playback request was interrupted before it could start |
| `TooManyClients` | 10005 | Device reached the maximum number of concurrent live streams |
| `WebRtcStreamingDenied` | 10006 | WebRTC streaming is not allowed for this tenant |

### PlayerState

Player operational states.

| State | Value | Description |
|-------|-------|-------------|
| `Stopped` | 0 | Not ready to accept commands |
| `Buffering` | 1 | Buffering data |
| `Playing` | 2 | Actively playing |
| `Starting` | 3 | Starting up |
| `Paused` | 4 | Paused and ready to resume |
| `Stopping` | 5 | Stopping |
| `Rewinding` | 6 | Playing in reverse |
| `BeginReached` | 7 | No more content (reverse) |
| `EndReached` | 8 | No more content (forward) |
| `WaitingForArchiverData` | 9 | Waiting for archiver |
| `NoVideoSequenceAvailable` | 10 | No video recorded |
| `AwaitingSynchronizedTime` | 11 | Reserved |
| `Error` | 12 | Error occurred |
| `InsufficientSecurityInformation` | 13 | Stream encrypted, can't decrypt |

### StreamingConnectionStatus

Connection status values. See the TypeScript definitions for the complete list.

Common values:

| Status | Value | Description |
|--------|-------|-------------|
| `ConnectingToMediaGateway` | -1 | Connecting to Media Gateway |
| `Streaming` | 5 | Successfully streaming |
| `UnauthorizedToken` | 31 | Token denied |

### PlayerMode

Player mode enumeration.

| Mode | Value | Description |
|------|-------|-------------|
| `unknown` | "unknown" | Unknown mode |
| `live` | "live" | Live streaming mode |
| `playback` | "playback" | Playback mode |

### TimelineEventKind

Timeline event type enumeration.

| Kind | Value | Description |
|------|-------|-------------|
| `RecordingSequence` | 0 | Available archive sequence |
| `Bookmark` | 1 | User bookmark |

### PtzFocusDistance

Focus distance enumeration for PTZ focus control.

| Distance | Value | Description |
|----------|-------|-------------|
| `Near` | 0 | Focus near |
| `Far` | 1 | Focus far |

### PtzIrisOperation

Iris operation enumeration for PTZ iris control.

| Operation | Value | Description |
|-----------|-------|-------------|
| `Open` | 0 | Open iris |
| `Close` | 1 | Close iris |

## Event types

Event handlers receive the payloads listed below.

### ErrorStatusEvent

```typescript
{
    errorCode: ErrorCode,
    value: string,
    isFatal: boolean
}
```

### StreamingConnectionStatusChangeEvent

```typescript
{
    state: StreamingConnectionStatus,
    value: string
}
```

### PlayerStateChangeEvent

```typescript
{
    playerState: PlayerState,
    value: string
}
```

### PlaySpeedChangeEvent

```typescript
{
    playSpeed: number
}
```

### AudioStateChangeEvent

```typescript
{
    isAudioEnabled: boolean
}
```

### AudioAvailabilityChangeEvent

```typescript
{
    isAudioAvailable: boolean
}
```

### PlayerModeChangeEvent

```typescript
{
    playerMode: PlayerMode  // 'unknown', 'live', or 'playback'
}
```

### TimelineContentEvent

```typescript
{
    coverageStart: Date,
    coverageEnd: Date,
    events: TimelineEvent[]
}
```

### TimelineEvent

```typescript
{
    time: Date,
    duration?: number,       // Duration in seconds (optional)
    details?: string,        // Event details (optional)
    kind: TimelineEventKind  // 0 = RecordingSequence, 1 = Bookmark
}
```

## Type definitions

These types describe player statistics and the token retrieval callback.

### IPlayerStats

Snapshot of diagnostic statistics returned by `webPlayer.getPlayerStats()`.

| Property | Type | Description |
|----------|------|-------------|
| `id` | `number` | Player identifier |
| `version` | `string` | Player version |
| `mode` | `PlayerMode` | Current player mode |
| `state` | `PlayerState` | Current player state |
| `speed` | `number` | Current play speed |
| `streamStatus` | `string \| null` | Current streaming status |
| `lastErrorCode` | `number \| null` | Last error code |
| `lastErrorMessage` | `string \| null` | Last error message |
| `videoCodec` | `string \| null` | Video codec |
| `resolution` | `IResolution \| null` | Video resolution |
| `clockRate` | `number \| null` | Video clock rate |
| `fps` | `number \| null` | Video frame rate |
| `kfInterval` | `TimeSpan \| null` | Average time between keyframes |
| `videoBitrateKbps` | `number \| null` | Video bitrate in kbps |
| `audioBitrateKbps` | `number \| null` | Audio bitrate in kbps |
| `isPrivacyProtected` | `boolean` | Whether the stream is privacy protected |
| `playerStartTimestamp` | `string \| null` | Time when the player received the start command |
| `packetsReceived` | `number \| null` | Total packets received |
| `packetsLost` | `number \| null` | Total packets lost |
| `framesDecoded` | `number \| null` | Total frames decoded |
| `framesDropped` | `number \| null` | Total frames dropped |
| `networkLatency` | `TimeSpan \| null` | Live video network transmission time |
| `playerLatency` | `TimeSpan \| null` | Live video decode and render time |
| `firstDataReceivedDelay` | `TimeSpan \| null` | Time to receive first data after a user command |
| `firstDataReceivedTimestamp` | `string \| null` | Time when the player received first data after a user command |
| `firstFrameRenderDelay` | `TimeSpan \| null` | Time to render the first frame after a user command |
| `firstFrameRenderTimestamp` | `string \| null` | Time when the player rendered the first frame after a user command |
| `lastFrameReceived` | `string \| null` | Timestamp of the last frame received |
| `lastFrameRendered` | `string \| null` | Timestamp of the last frame rendered |
| `mediaTime` | `number` | Media time from MP4 frames |
| `zoomLevel` | `number` | Current zoom level |

### TokenRetrieverFct

Function type for retrieving authentication tokens.

```typescript
type TokenRetrieverFct = (camera: string) => Promise<string>
```

Parameters:
- `camera`: Camera GUID

Returns: Promise resolving to token string

Example:
```javascript
const getTokenFct = async (cameraId) => {
    const response = await fetch(`${mediaGateway}/v2/token/${cameraId}`, {
        credentials: 'include',
        headers: {
            'Authorization': `Basic ${btoa(credentials)}`
        }
    });
    return await response.text();
};
```

## Notes

- All interface definitions are available in `gwp.d.ts`.
- For detailed usage examples, see the [Genetec Web Player developer guide](gwp-developer-guide).
- Date and time values are in UTC.
- Coordinate units and ranges depend on the member. `gotoPanTilt`, `PanDegrees`, and `TiltDegrees` use degrees. Refer to each member's description for its units and range.
- Event handlers should be lightweight to avoid impacting video smoothness.
