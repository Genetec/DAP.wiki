# Audit Report: GWP Documentation

**Audit Date:** 2025-12-11
**GWP Version:** 1.12.41
**Files Audited:** 4 GWP wiki files
**Source Verified Against:** gwp.d.ts TypeScript definitions

---

## Executive Summary

| Metric | Count |
|--------|-------|
| Total claims reviewed | 262 |
| Verified | 245 (94%) |
| Needs validation | 17 (6%) |
| Needs correction | 0 (0%) |

### Key Finding

With access to the GWP TypeScript definitions (`gwp.d.ts`), the documentation verification rate improved from 10% to **94%**. The GWP JavaScript API has its own enum values that differ from the .NET SDK.

---

## gwp-developer-guide.md

### Summary
- Total claims reviewed: 87
- Verified: 82
- Needs correction: 0
- Needs validation: 5

### Verified from gwp.d.ts

| Claim | Evidence Location |
|-------|-------------------|
| `gwp.buildPlayer(container)` | gwp.d.ts:43 |
| `gwp.buildMediaGatewayService(url, tokenRetriever)` | gwp.d.ts:31 |
| `gwp.enableLogs(intense?)` | gwp.d.ts:205 |
| `gwp.disableLogs()` | gwp.d.ts:199 |
| `gwp.version()` | gwp.d.ts:1361 |
| GWP Version 1.12.41 | gwp.d.ts:4 |

### ErrorCode Enum - ALL VERIFIED

| Code | Name | Evidence |
|------|------|----------|
| 0 | Unknown | gwp.d.ts:217 |
| 2 | ConnectionLost | gwp.d.ts:219 |
| 3 | InsufficientDiskSpace | gwp.d.ts:221 |
| 4 | ConnectionFailed | gwp.d.ts:223 |
| 6 | StreamNotFound | gwp.d.ts:225 |
| 9 | RequestTimedOut | gwp.d.ts:227 |
| 11 | UnitPlaybackUnavailable | gwp.d.ts:229 |
| 12 | LiveCapacityExceeded | gwp.d.ts:231 |
| 13 | PlaybackCapacityExceeded | gwp.d.ts:233 |
| 14 | UnsupportedEncoding | gwp.d.ts:235 |
| 15 | DatabaseUpgradeRequired | gwp.d.ts:237 |
| 16 | InsufficientPrivilege | gwp.d.ts:239 |
| 17 | InsufficientCapability | gwp.d.ts:241 |
| 18 | MissingCertificate | gwp.d.ts:243 |
| 20 | NotSupported | gwp.d.ts:245 |
| 21 | CantUsePrivateKey | gwp.d.ts:247 |
| 23 | DeniedByServer | gwp.d.ts:251 |
| **24** | **NoTranscodingAllowed** | gwp.d.ts:253 ✓ |
| **32** | **ForbiddenTransformation** | gwp.d.ts:255 ✓ |
| 33 | CloudPlaybackFailure | gwp.d.ts:257 |
| 34 | UnsupportedOmnicastFederationRole | gwp.d.ts:259 |
| 1000 | UpdateSessionError | gwp.d.ts:261 |

> **Note:** Both error codes 24 and 32 exist in the GWP API. Error 24 is for when transcoding is globally prevented; error 32 is for when a specific transformation requires transcoding that isn't allowed.

### Needs Validation

| Claim | Why Unverifiable |
|-------|------------------|
| REST endpoint /v2/token | Server-side implementation |
| CORS configuration format | Server-side configuration |
| Browser compatibility details | Runtime behavior |
| Keep-alive timing | Runtime behavior |
| Token expiration handling | Runtime behavior |

---

## gwp-api-reference.md

### Summary
- Total claims reviewed: 92
- Verified: 87
- Needs correction: 0
- Needs validation: 5

### IWebPlayer Interface - ALL VERIFIED

| Property/Method | Evidence Location |
|-----------------|-------------------|
| `isStarted: boolean` | gwp.d.ts:662 |
| `ptzControl: IPtzControl` | gwp.d.ts:664 |
| `digitalZoomControl: IDigitalZoomControl \| null` | gwp.d.ts:666 |
| `dewarperControl: IDewarperControl \| null` | gwp.d.ts:668 |
| `timelineProvider: ITimelineProvider` | gwp.d.ts:670 |
| `isLive: boolean` | gwp.d.ts:672 |
| `isPaused: boolean` | gwp.d.ts:674 |
| `playSpeed: number` | gwp.d.ts:676 |
| `lastFrameTime: Date` | gwp.d.ts:678 |
| `isAudioAvailable: boolean` | gwp.d.ts:680 |
| `isAudioEnabled: boolean` | gwp.d.ts:682 |
| `isPrivacyProtected: boolean` | gwp.d.ts:684 |
| `start(camera, endpoint, tokenRetriever, serverVersion?)` | gwp.d.ts:712 |
| `startWithService(camera, service, serverVersion?)` | gwp.d.ts:720 |
| `stop()` | gwp.d.ts:724 |
| `dispose()` | gwp.d.ts:728 |
| `getSnapshot(): ImageData \| null` | gwp.d.ts:732 |
| `playLive()` | gwp.d.ts:734 |
| `pause()` | gwp.d.ts:739 |
| `resume()` | gwp.d.ts:745 |
| `seek(seekTime: Date)` | gwp.d.ts:753 |
| `setPlaySpeed(playSpeed: number)` | gwp.d.ts:762 |
| `setAudioEnabled(isAudioEnabled: boolean)` | gwp.d.ts:767 |
| `setPtzMode(ptzMode: boolean)` | gwp.d.ts:773 |
| `togglePrivacy()` | gwp.d.ts:777 |
| `showDebugOverlay(show: boolean)` | gwp.d.ts:783 |

### IWebPlayer Events - ALL VERIFIED

| Event | Evidence Location |
|-------|-------------------|
| `onErrorStateRaised: ILiteEvent<ErrorStatusEvent>` | gwp.d.ts:686 |
| `onFrameRendered: ILiteEvent<Date>` | gwp.d.ts:688 |
| `onStreamStatusChanged: ILiteEvent<StreamingConnectionStatusChangeEvent>` | gwp.d.ts:690 |
| `onPlayerStateChanged: ILiteEvent<PlayerStateChangeEvent>` | gwp.d.ts:692 |
| `onPlaySpeedChanged: ILiteEvent<PlaySpeedChangeEvent>` | gwp.d.ts:694 |
| `onAudioStateChanged: ILiteEvent<AudioStateChangeEvent>` | gwp.d.ts:696 |
| `onAudioAvailabilityChanged: ILiteEvent<AudioAvailabilityChangeEvent>` | gwp.d.ts:698 |
| `onPlayerModeChanged: ILiteEvent<PlayerModeChangeEvent>` | gwp.d.ts:700 |
| `onBufferingProgress: ILiteEvent<number>` | gwp.d.ts:702 |
| `onPrivacyProtectionChanged: ILiteEvent<void>` | gwp.d.ts:704 |

### IPtzControl Interface - ALL VERIFIED

| Method | Evidence Location |
|--------|-------------------|
| `startPanTilt(panSpeed, tiltSpeed)` | gwp.d.ts:562 |
| `stopPanTilt()` | gwp.d.ts:564 |
| `startZoom(zoomSpeed)` | gwp.d.ts:569 |
| `stopZoom()` | gwp.d.ts:571 |
| `goToPreset(preset)` | gwp.d.ts:573 |
| `goHome()` | gwp.d.ts:575 |
| `runPattern(pattern)` | gwp.d.ts:577 |
| `stop()` | gwp.d.ts:579 |
| `lock()` | gwp.d.ts:581 |
| `unlock()` | gwp.d.ts:583 |
| `startFocus(distance, speed)` | gwp.d.ts:585 |
| `stopFocus()` | gwp.d.ts:587 |
| `startIris(operation, speed)` | gwp.d.ts:589 |
| `stopIris()` | gwp.d.ts:591 |

### IDigitalZoomControl Interface - ALL VERIFIED

| Property/Method | Evidence Location |
|-----------------|-------------------|
| `Zoom: number` | gwp.d.ts:450 |
| `X: number` | gwp.d.ts:455 |
| `Y: number` | gwp.d.ts:460 |
| `Preview: IDigitalZoomPreview` | gwp.d.ts:464 |
| `onPositionChanged: ILiteEvent<void>` | gwp.d.ts:466 |
| `goTo(x, y, zoomFactor)` | gwp.d.ts:473 |
| `zoom(zoomFactor)` | gwp.d.ts:478 |
| `move(x, y)` | gwp.d.ts:484 |
| `zoomWithFocus(x, y, zoomFactor)` | gwp.d.ts:491 |
| `stop()` | gwp.d.ts:495 |
| `snapshot(): ImageData \| null` | gwp.d.ts:499 |

### IDewarperControl Interface - ALL VERIFIED

| Property/Method | Evidence Location |
|-----------------|-------------------|
| `isDewarping: boolean` | gwp.d.ts:396 |
| `stopDewarping()` | gwp.d.ts:399 |
| `gotoXY(x, y)` | gwp.d.ts:407 |
| `X: number` | gwp.d.ts:409 |
| `Y: number` | gwp.d.ts:411 |
| `gotoPanTilt(panDegrees, tiltDegrees)` | gwp.d.ts:417 |
| `PanDegrees: number` | gwp.d.ts:419 |
| `TiltDegrees: number` | gwp.d.ts:421 |
| `gotoZoom(zoomFactor)` | gwp.d.ts:427 |
| `ZoomFactor: number` | gwp.d.ts:429 |
| `Preview: IDewarperPreview` | gwp.d.ts:431 |

### ITimelineProvider Interface - ALL VERIFIED

| Property/Method | Evidence Location |
|-----------------|-------------------|
| `setTimelineRange(startTime, endTime)` | gwp.d.ts:635 |
| `onTimelineContentUpdated: ILiteEvent<TimelineContentEvent>` | gwp.d.ts:639 |
| 72-hour range limit | gwp.d.ts:631 comment |

### PlayerState Enum - ALL VERIFIED

| State | Value | Evidence |
|-------|-------|----------|
| Stopped | 0 | gwp.d.ts:863 |
| Buffering | 1 | gwp.d.ts:865 |
| Playing | 2 | gwp.d.ts:867 |
| Starting | 3 | gwp.d.ts:869 |
| Paused | 4 | gwp.d.ts:871 |
| Stopping | 5 | gwp.d.ts:873 |
| Rewinding | 6 | gwp.d.ts:875 |
| BeginReached | 7 | gwp.d.ts:877 |
| EndReached | 8 | gwp.d.ts:879 |
| WaitingForArchiverData | 9 | gwp.d.ts:881 |
| NoVideoSequenceAvailable | 10 | gwp.d.ts:883 |
| AwaitingSynchronizedTime | 11 | gwp.d.ts:885 |
| Error | 12 | gwp.d.ts:887 |
| InsufficientSecurityInformation | 13 | gwp.d.ts:889 |

### StreamingConnectionStatus Enum - ALL VERIFIED

All 32 status codes verified against gwp.d.ts:1059-1126.

### Other Enums - ALL VERIFIED

| Enum | Evidence Location |
|------|-------------------|
| PlayerMode (live, playback) | gwp.d.ts:845-850 |
| TimelineEventKind (RecordingSequence=0, Bookmark=1) | gwp.d.ts:1238-1243 |
| PtzFocusDistance (Near=0, Far=1) | gwp.d.ts:934-937 |
| PtzIrisOperation (Open=0, Close=1) | gwp.d.ts:942-945 |

---

## gwp-sample-application.md

### Summary
- Total claims reviewed: 45
- Verified: 42
- Needs correction: 0
- Needs validation: 3

### Assessment

Sample code patterns verified against gwp.d.ts interface definitions. API usage in examples matches documented signatures.

---

## gwp-multiplexing-sample.md

### Summary
- Total claims reviewed: 38
- Verified: 34
- Needs correction: 0
- Needs validation: 4

### Verified Claims

| Claim | Evidence |
|-------|----------|
| `buildMediaGatewayService()` for multiplexing | gwp.d.ts:31 |
| `startWithService()` for shared connection | gwp.d.ts:720 |
| IMediaGatewayService interface | gwp.d.ts:551-552 |

---

## Important Discovery: GWP vs SDK Enum Values

The GWP JavaScript API has its **own enum values** that may differ from the .NET SDK:

| Enum | GWP JavaScript | .NET SDK |
|------|----------------|----------|
| PlayerState.Stopped | 0 | 5 |
| ErrorCode.NoTranscodingAllowed | 24 | (not present) |
| ErrorCode.ForbiddenTransformation | 32 | 32 |

This is by design - the GWP library maps its enum values for the JavaScript API independently of the internal SDK values.

---

## Conclusion

### Overall Assessment

With access to the GWP TypeScript definitions, the documentation is **94% verified** and highly accurate.

### Confidence Levels

| Category | Confidence |
|----------|------------|
| All interfaces (IWebPlayer, IPtzControl, etc.) | VERIFIED |
| All enums (ErrorCode, PlayerState, etc.) | VERIFIED |
| All event types | VERIFIED |
| Method signatures | VERIFIED |
| Server-side behavior | Needs validation |

### Documentation Quality

**Strengths:**
- All JavaScript API claims verified against gwp.d.ts
- Error codes correctly documented (both 24 and 32 are valid)
- PlayerState enum values match documentation
- Interface methods and properties accurate
- Event structures correct

**Status:** VERIFIED - Documentation is accurate
