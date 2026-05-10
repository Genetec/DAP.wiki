# About PtzCoordinatesManager

`PtzCoordinatesManager` controls one PTZ (pan-tilt-zoom) camera. It sends movement, preset, pattern, tour, menu, auxiliary, and coordinate commands, and it raises events when the camera reports coordinates or when movement starts and stops.

For workflows that control more than one PTZ camera from a single object, use `AggregatePtzCoordinatesManager` (covered below). The aggregate uses the same command arguments; every command method takes a camera GUID, and events carry the camera GUID so multi-tile UIs can route updates to the correct view.

## How PTZ control works

`PtzCoordinatesManager` connects to a camera through a Platform SDK `Engine` and a camera GUID. After `Initialize`, the manager can send commands in these categories:

- Discrete PTZ commands through `ControlPtz(PtzCommandType, arg1, arg2)`.
- Absolute or relative PTZ coordinates through `SetCoordinates(PtzCoordinatesType, pan, tilt, zoom)`.
- Normalized PTZ coordinates through `SetNormalizedCoordinates(PtzNormalizedCoordinates)`.
- View-space input through `MovePtzToPoint` and `MovePtzToRect`.

Coordinate updates flow back through `CoordinatesReceived` and `NormalizedCoordinatesReceived`.

## Check camera capabilities

Check PTZ capability on the `Camera` entity before sending commands. `PtzCoordinatesManager.ControlPtz` does not call `Camera.PtzCapabilities.IsSupportedCommand` for you.

```csharp
Camera camera = engine.GetEntity(cameraGuid) as Camera;
if (camera == null || !camera.IsPtz)
{
    return;
}

IPtzCapabilities capabilities = camera.PtzCapabilities;
if (!capabilities.IsSupportedCommand(PtzCommandType.StartPanTilt))
{
    return;
}
```

Use the count and base properties when a command needs a preset, pattern, or preset-tour identifier.

```csharp
if (capabilities.IsSupportedCommand(PtzCommandType.GoToPreset)
    && capabilities.NumberOfPresets > 0)
{
    int firstPreset = capabilities.PresetBase;
    int lastPreset = capabilities.PresetBase + capabilities.NumberOfPresets - 1;
    int preset = 4;
    if (preset < firstPreset || preset > lastPreset)
    {
        return;
    }

    manager.ControlPtz(PtzCommandType.GoToPreset, preset, 0);
}
```

`Camera.PtzCapabilities` returns `IPtzCapabilities`. The `PtzCapabilities` implementation also has auxiliary counts and coordinate range properties, such as `AuxiliaryBase`, `NumberOfAuxiliaries`, `IsSphericalSpacePanSupported`, `SphericalSpaceMinimumPan`, `SphericalSpaceMaximumPan`, `IsZoomFactorSupported`, `ZoomFactorMinimum`, and `ZoomFactorMaximum`.

```csharp
if (camera.PtzCapabilities is PtzCapabilities details
    && details.IsZoomFactorSupported)
{
    double minimumZoom = details.ZoomFactorMinimum;
    double maximumZoom = details.ZoomFactorMaximum;
}
```

## Create a manager

```csharp
using Genetec.Sdk;
using Genetec.Sdk.Entities;
using Genetec.Sdk.Media.Ptz;

using PtzCoordinatesManager manager = new PtzCoordinatesManager();

manager.CoordinatesReceived += OnCoordinatesReceived;
manager.NormalizedCoordinatesReceived += OnNormalizedCoordinatesReceived;
manager.PtzStopped += OnPtzStopped;
manager.UnhandledException += OnPtzException;

manager.Initialize(engine, cameraGuid);
```

`Initialize` requires a connected `Engine` and Media SDK access. `Initialize(engine, cameraGuid)` calls the overload that accepts a client subnet with `Guid.Empty`.

## Choose the client subnet

The `clientSubnet` parameter is a Security Center network GUID used to resolve the PTZ RTSP route. It does not change the camera GUID, camera capabilities, command arguments, or privilege checks.

This matters when the SDK application, Media Router, Archiver, and camera are not all reachable through the same Security Center network. The value should identify the client network from which the SDK application consumes the PTZ stream. It is not a camera selector and it is not the camera entity GUID.

For a single camera, pass the network GUID as the third argument to `Initialize`. The manager uses it to resolve the PTZ route for that camera through the requested client network.

```csharp
Guid clientSubnet = networkGuid;

manager.Initialize(engine, cameraGuid, clientSubnet);
```

When `clientSubnet` is `Guid.Empty`, the route uses the local network from the Directory proxy. The effective consumer subnet in the RTSP URL is the local network GUID, not `Guid.Empty`.

If the camera is reached through another configured network and the SDK application uses the wrong `clientSubnet`, the PTZ route can be built for the wrong consumer network. Depending on the network configuration, this can produce a PTZ URL the SDK application cannot reach, or no PTZ URL at all. When that happens, the manager initializes but commands silently do not reach the camera: `CoordinatesReceived` does not fire, and the command methods return without a per-command delivery result.

For `AggregatePtzCoordinatesManager`, `Initialize(engine, clientSubnet)` stores the same value and uses it when cameras are added. The aggregate uses that network when it builds standalone PTZ URLs and shared agent PTZ URLs for the cameras in the aggregate.

Use the same `clientSubnet` for `MediaPlayer` and `PtzCoordinatesManager` when video playback and PTZ control must resolve routes as the same client network.

If the effective network cannot resolve a PTZ route to the camera, the manager initializes but no commands reach the camera. The command methods do not return a per-command route failure result, so validate the network GUID when PTZ commands appear to initialize but do not reach the camera.

## Choose the command method

| Method | Use it for |
|---|---|
| `ControlPtz(PtzCommandType, arg1, arg2)` | Discrete commands whose arguments are plain integers, such as movement, presets, patterns, tours, auxiliaries, menu navigation, lock commands, and device-specific commands. |
| `SetCoordinates(PtzCoordinatesType, pan, tilt, zoom)` | Absolute or relative pan/tilt/zoom coordinates. Use this instead of packing `GoToAbsolutePosition` or `GoToRelativePosition` arguments yourself. |
| `SetNormalizedCoordinates(PtzNormalizedCoordinates)` | Normalized position values. Use this instead of calling `ControlPtz(PtzCommandType.GoToNormalizedPosition, ...)`, because the normalized command needs an XML argument that `ControlPtz` does not accept. |
| `MovePtzToPoint(Point center, Size viewSize)` | Click-to-center: move the camera so the picked view point becomes the center. |
| `MovePtzToRect(Rect rect, Size viewSize)` | Box zoom: move and zoom so the picked view rectangle fills the camera view. |

## Movement commands

Continuous movement commands are start/stop pairs. Send the start command when input begins, then send the matching stop command when input ends.

```csharp
// Start panning right.
manager.ControlPtz(PtzCommandType.StartPanTilt, 50, 0);

// Stop pan and tilt when the button, key, or joystick input is released.
manager.ControlPtz(PtzCommandType.StopPanTilt, 0, 0);
```

```csharp
// Start zooming in.
manager.ControlPtz(PtzCommandType.StartZoom, 0, 30);

// Stop zooming.
manager.ControlPtz(PtzCommandType.StopZoom, 0, 0);
```

Security Center UI code throttles repeated start commands before sending them to a camera. `PtzCoordinatesManager` does not add that throttling, so joystick-style or drag-style controls should avoid sending every pointer update directly.

## Command arguments

`arg1` and `arg2` are interpreted by the command type. Check `IsSupportedCommand` before sending any command.

| Command | `arg1` | `arg2` |
|---|---|---|
| `StartPanTilt` | Horizontal speed. Negative values pan left, positive values pan right, and `0` does not pan on that axis. Security Center UI and gateway paths use signed values in the `-100` to `100` range. | Vertical speed. Negative values tilt down, positive values tilt up, and `0` does not tilt on that axis. Security Center UI and gateway paths use signed values in the `-100` to `100` range. |
| `StopPanTilt` | `0` | `0` |
| `StartZoom` | `0` for zoom in, `1` for zoom out. | Speed. Security Center UI and gateway paths use values up to `100`. |
| `StopZoom` | `0` | `0` |
| `StartFocus` | `0` for near focus, `1` for far focus. | Speed. |
| `StopFocus` | `0` | `0` |
| `StartIris` | `0` to open the iris, `1` to close the iris. | Speed. |
| `StopIris` | `0` | `0` |
| `GoToPreset`, `SetPreset`, `ClearPreset` | Preset ID. Use `PresetBase` and `NumberOfPresets` to calculate the valid range. | `0` |
| `StartPattern`, `StopPattern`, `RunPattern`, `ClearPattern` | Pattern ID. Use `PatternBase` and `NumberOfPatterns` to calculate the valid range. | `0` |
| `StartPresetTour`, `StopPresetTour` | Preset-tour ID. Use `PresetTourBase` and `NumberOfPresetTours` to calculate the valid range. | `0` |
| `SetAuxiliary`, `ClearAuxiliary` | Auxiliary ID. If the capability object is `PtzCapabilities`, use `AuxiliaryBase` and `NumberOfAuxiliaries` to calculate the valid range. | `0` |
| `Home`, `Flip`, `Enter` | `0` | `0` |
| Menu commands | `0`, unless the device integration documents a command-specific value. | `0`, unless the device integration documents a command-specific value. |
| `SetPositionZero` | `1` restores the default zero position. `0` uses the current position as zero. | `0` |
| `Lock`, `OverrideLock` | `0` | `0` |
| `GoToAbsolutePosition`, `GoToRelativePosition` | Packed coordinate argument. Use `SetCoordinates` instead. | Packed coordinate argument. Use `SetCoordinates` instead. |
| `GoToNormalizedPosition` | `0` when sent through `SetNormalizedCoordinates`. | `0` when sent through `SetNormalizedCoordinates`. |
| `GoToImagePosition` | Packed image-position argument. Use `MovePtzToPoint` or `MovePtzToRect` instead. | Packed image-position argument. Use `MovePtzToPoint` or `MovePtzToRect` instead. |
| `SpecificCommand`, VCR commands, Kalatel commands, `GoToPosition`, `RunTour`, `RunSequence` | Device-specific value. | Device-specific value. |

`ControlPtz` has no third argument. Commands that require a string payload, such as the normalized-position XML payload, must use a helper method that builds that payload internally.

## PtzCommandType groups

`PtzCommandType` contains common commands and device-specific commands. Support is per camera.

| Group | Command values |
|---|---|
| Do not send | `InvalidCommand`, `LastCommand` |
| Continuous movement | `StartZoom`, `StopZoom`, `StartPanTilt`, `StopPanTilt`, `StartIris`, `StopIris`, `StartFocus`, `StopFocus` |
| Presets | `GoToPreset`, `SetPreset`, `ClearPreset` |
| Patterns | `StartPattern`, `StopPattern`, `RunPattern`, `ClearPattern` |
| Preset tours | `StartPresetTour`, `StopPresetTour` |
| Position commands | `GoToPosition`, `GoToAbsolutePosition`, `GoToRelativePosition`, `GoToNormalizedPosition`, `GoToImagePosition`, `GetPosition`, `SetPositionZero` |
| Basic actions | `Flip`, `Enter`, `Home`, `Lock`, `OverrideLock` |
| Menu commands | `MenuOn`, `MenuOff`, `MenuUp`, `MenuDown`, `MenuLeft`, `MenuRight`, `MenuNext`, `MenuPrevious`, `MenuStop`, `MenuCancel`, `MenuTextMode`, `MenuUpUp`, `MenuDownUp`, `MenuLeftUp`, `MenuRightUp`, `MenuUpDown`, `MenuDownDown`, `MenuLeftDown`, `MenuRightDown`, `MenuBank`, `MenuStart`, `MenuNumber`, `MenuExit`, `MenuScrollLeft`, `MenuScrollRight`, `MenuScrollUp`, `MenuScrollDown` |
| Auxiliary commands | `SetAuxiliary`, `ClearAuxiliary` |
| VCR or media-transport commands | `Vcr`, `Eject`, `Stop`, `Record`, `Pause`, `Play`, `Rewind`, `Fastfoward`, `NextFrame`, `PrevKeyFrame` |
| Device-specific commands | `SpecificCommand`, `RunTour`, `RunSequence`, `Alarm`, `Sequence`, `Clear`, `Set`, `First` |

Use `CoordinatesReceived` or `NormalizedCoordinatesReceived` to receive camera position updates. `GetPosition` exists in the enum, but the coordinate manager is already initialized to request coordinate updates.

## Absolute and relative coordinates

Use `SetCoordinates` for `GoToAbsolutePosition` and `GoToRelativePosition`.

```csharp
manager.SetCoordinates(
    PtzCoordinatesType.Absolute,
    pan: 45.25,
    tilt: -10.0,
    zoom: 2.0);
```

```csharp
manager.SetCoordinates(
    PtzCoordinatesType.Relative,
    pan: 5.0,
    tilt: 0.0,
    zoom: 1.0);
```

For absolute coordinates, pan and tilt must be in the `-360.00` to `360.00` range, and zoom must be greater than or equal to `1.0000`.

For relative coordinates, pan and tilt use the same `-360.00` to `360.00` range. The relative-coordinate builder encodes zoom, but it does not apply the absolute zoom minimum check.

The coordinate helper packs pan, tilt, and zoom into the integer arguments expected by the PTZ command. Pan and tilt are packed at two decimal places of precision, and zoom is packed at four decimal places of precision.

## Normalized coordinates

`PtzNormalizedCoordinates` is a sparse container. Set only the coordinate values you want to send.

```csharp
var coordinates = new PtzNormalizedCoordinates
{
    SphericalSpacePanValue = 30.0,
    SphericalSpaceTiltValue = -5.0,
    ZoomFactorValue = 4.0
};

manager.SetNormalizedCoordinates(coordinates);
```

Supported keys are:

- `SphericalSpacePan`
- `SphericalSpaceTilt`
- `ZoomFactor`
- `UnknownSpacePan`
- `UnknownSpaceTilt`
- `UnknownSpaceZoom`

Spherical-space pan and tilt values are in degrees. `ZoomFactorValue` is a magnification factor, such as `1.0` or `32.0`. Unknown-space values use device-specific units.

Use `ContainsSphericalSpacePanValue`, `ContainsSphericalSpaceTiltValue`, `ContainsZoomFactorValue`, the other `Contains...` properties, `ContainsKey`, or `TryGetValue` before reading values that the camera might not provide. The typed double getters return `double.NaN` when the value is missing or cannot be parsed. The string indexer throws if the key is missing.

`SetNormalizedCoordinates` serializes the populated keys into a `PtzNormalizedPosition` XML payload and sends it with `GoToNormalizedPosition`. `PtzNormalizedCoordinates` does not validate the values against the camera ranges. Use the range properties on `PtzCapabilities` when they are available.

## View-space commands

`MovePtzToPoint` and `MovePtzToRect` convert WPF view coordinates into the `GoToImagePosition` command.

```csharp
Point mousePosition = Mouse.GetPosition(videoView);
Size viewSize = new Size(videoView.ActualWidth, videoView.ActualHeight);

manager.MovePtzToPoint(mousePosition, viewSize);
```

```csharp
Rect selectedRectangle = new Rect(x, y, width, height);
Size viewSize = new Size(videoView.ActualWidth, videoView.ActualHeight);

manager.MovePtzToRect(selectedRectangle, viewSize);
```

View-space coordinates use the top-left corner as the origin. The conversion divides the point or rectangle by `viewSize`, so `(0, 0)` maps to the top-left of the image and `(1, 1)` maps to the bottom-right after normalization.

Pass the current size of the view that produced the input. If the view resizes between mouse down and mouse up, calculate the rectangle against the current view size before calling the manager.

`MovePtzToPoint` rejects negative `X` or `Y` values. `MovePtzToRect` rejects negative `X`, `Y`, `Width`, or `Height` values. The manager does not clamp points or rectangles to the view bounds, and it does not check for a zero `viewSize`; keep the input inside the video view and pass a non-zero size.

For click-to-center, the helper sends a point-sized rectangle and uses a zoom value of `1.0`. For box zoom, the helper centers on the rectangle and uses the inverse of the rectangle width ratio as the zoom value.

## Permissions and errors

The PTZ send path checks the Security Center privilege associated with the command before sending it to the camera.

| Commands | Required privilege |
|---|---|
| `StartZoom`, `StopZoom`, `StartPanTilt`, `StopPanTilt`, `Flip`, `Home`, `GoToAbsolutePosition`, `GoToRelativePosition`, `GoToNormalizedPosition`, `GoToImagePosition` | `BasicPtzOperations` |
| `GoToPreset` | `UsePtzPresets` |
| `SetPreset`, `ClearPreset` | `EditPtzPreset` |
| `StartIris`, `StopIris`, `StartFocus`, `StopFocus` | `ChangeFocusAndIris` |
| `SetAuxiliary`, `ClearAuxiliary` | `UsePtzAuxiliaries` |
| `RunPattern`, `StartPresetTour`, `StopPresetTour` | `UsePtzPatterns` |
| `StartPattern`, `StopPattern`, `ClearPattern` | `SetPtzPattern` |
| `Lock`, `OverrideLock` | `LockPtz` before the command is sent. The override path may apply additional checks after this privilege passes, and an override request can still be rejected at that later stage. |
| `GetPosition` | No privilege is associated by the PTZ command mapping. Use coordinate events for position updates. |
| All other valid command values | `UseSpecificCommands` |

Do not send `InvalidCommand` or `LastCommand`.

Common validation and error behavior:

- Calling command methods before `Initialize`, or after the engine is disconnected, throws `InvalidOperationException`.
- `Initialize` throws if the engine is null, not connected, or does not have Media SDK access.
- Passing an undefined `PtzCommandType` value throws `InvalidOperationException`.
- `SetCoordinates` throws `ArgumentOutOfRangeException` for pan, tilt, or absolute zoom values outside the accepted ranges.
- `MovePtzToPoint` and `MovePtzToRect` throw `ArgumentOutOfRangeException` for negative view-space values.
- `SetUserId` throws when the user GUID is empty, does not identify a `User` entity, or identifies a user with a higher security level than the logged-on SDK user.
- Subscribe to `UnhandledException` for asynchronous PTZ failures, and read `ErrorDetails` when it is not null.

## Events

| Event | Args | When it fires |
|---|---|---|
| `CoordinatesReceived` | `PtzCoordinatesEventArgs` | The camera reported non-normalized coordinates. |
| `NormalizedCoordinatesReceived` | `PtzNormalizedCoordinatesEventArgs` | The camera reported normalized coordinates. |
| `PtzStarted` | `PtzCoordinatesEventArgs` | Non-normalized PTZ movement started. |
| `PtzStopped` | `PtzCoordinatesEventArgs` | Non-normalized PTZ movement stopped. |
| `NormalizedPtzStarted` | `PtzNormalizedCoordinatesEventArgs` | Normalized PTZ movement started. |
| `NormalizedPtzStopped` | `PtzNormalizedCoordinatesEventArgs` | Normalized PTZ movement stopped. |
| `UnhandledException` | `UnhandledExceptionEventArgs` | A PTZ operation raised an unhandled exception. |

`PtzStarted` and `PtzStopped` are based on coordinate changes. A movement is considered started when new coordinates differ from the previous coordinates after the manager was stopped. A movement is considered stopped when two consecutive coordinate updates are equal while the manager was moving.

## SetUserId

`SetUserId(Guid userId)` runs subsequent PTZ commands under a specific Security Center user identity. Leave it unset when the signed-in SDK user is the right command context.

The selected user must:

- Not be `Guid.Empty`.
- Resolve to a `User` entity.
- Not have a higher security level than the logged-on SDK user.

## AggregatePtzCoordinatesManager

`AggregatePtzCoordinatesManager` controls several PTZ cameras from one object. It exposes the same command surface as `PtzCoordinatesManager`, but every method takes a camera GUID as the first argument, and every event carries the camera GUID.

```csharp
using AggregatePtzCoordinatesManager aggregate =
    new AggregatePtzCoordinatesManager();

aggregate.CoordinatesReceived += OnAggregateCoordinates;
aggregate.Initialize(engine);

await aggregate.AddCameraAsync(cameraGuid);

aggregate.ControlPtz(
    cameraGuid,
    PtzCommandType.GoToPreset,
    arg1: 4,
    arg2: 0);

aggregate.RemoveCamera(new List<Guid> { cameraGuid });
```

`Initialize` must be called once. It requires a connected `Engine` and Media SDK access. The overload that accepts `clientSubnet` uses the route behavior described in [Choose the client subnet](#choose-the-client-subnet).

| Aggregate-only method | Description |
|---|---|
| `AddCameraAsync(Guid cameraGuid)` | Adds one camera. The returned task completes after the camera connection task completes. |
| `AddCameraAsync(List<Guid> cameraGuids)` | Adds several cameras and returns `true` after all connection tasks complete. The return value is not a per-camera result. Cameras that cannot be found in the proxy are removed from the platform add list before connection tasks are created. |
| `RemoveCamera(List<Guid> cameraGuids)` | Removes one or more cameras. |

Wait for `AddCameraAsync` before sending commands. `ControlPtz` returns `void`, so a command sent before the camera connection is established produces no return-value signal. While a camera connection is pending, only `RunPattern`, `GoToPreset`, `SetAuxiliary`, and `ClearAuxiliary` are queued and replayed once the camera connects; every other command type is dropped until the camera is connected.

Sending a command for a camera that was never added throws `ArgumentException`.

Aggregate events use aggregate event-arg types that carry the camera GUID alongside the coordinate data: `AggregatePtzCoordinatesEventArgs`, `AggregatePtzNormalizedCoordinatesEventArgs`, and the corresponding started/stopped variants.

## PTZ through MediaPlayer

`MediaPlayer` also has a PTZ command path. Use the same command types and `arg1`/`arg2` meanings when controlling PTZ through a player. Use `PtzCoordinatesManager` when the workflow needs coordinate events, normalized-coordinate helpers, absolute/relative coordinate helpers, click-to-center, or box zoom.

The player command path checks privileges and camera PTZ capabilities before sending. When the streaming connection is in a not-enough-bandwidth state, only the four stop commands `StopZoom`, `StopPanTilt`, `StopIris`, and `StopFocus` are still sent. Every other PTZ command is dropped, including stop commands for patterns, preset tours, and auxiliaries.

## Disposing

Both PTZ managers implement `IDisposable`. Dispose the manager when the workflow ends. Dispose the existing manager before switching a single-camera UI from one selected camera to another.

```csharp
using PtzCoordinatesManager manager = new PtzCoordinatesManager();
manager.Initialize(engine, cameraGuid);
```

## See also

- [About MediaPlayer](media-sdk-play-video): MediaPlayer WPF control for live, recorded, and local-file playback.
