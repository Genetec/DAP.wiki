# Genetec Web Player - Sample Application

This page provides a comprehensive sample application that demonstrates all features of the Genetec Web Player (GWP). The sample serves three purposes:

1. **Demonstration** - Shows all GWP capabilities in action
2. **Testing Tool** - Verify camera functionality and features
3. **Debugging Tool** - Troubleshoot issues with detailed logging and status displays

## Features

The sample application includes:

- **Player Lifecycle Management** - Start and stop the player with proper initialization and cleanup
- **Playback Controls** - Live playback, pause/resume, seeking (±10s, ±1m, specific time), and variable playback speed (-100x to +100x)
- **PTZ Controls** - 9-directional pad for pan/tilt, zoom controls, preset positions, home position, lock/unlock, and low-latency mode
- **Digital Zoom** - Client-side zoom from 1x to 20x with preview and snapshot capabilities
- **Dewarping** - Fisheye lens dewarping with preview controls (when camera is configured with fisheye)
- **Interactive Timeline** - HTML5 canvas showing recording sequences (green bars), bookmarks (blue lines), current time (red line), and playback position (purple line with triangle). Click anywhere on the timeline to seek to that time. Timeline range adjustable from 0.5 to 72 hours in 30-minute increments
- **Advanced Features** - Audio toggle, privacy protection, snapshot capture, debug overlay, stream usage selection, and verbose logging
- **Real-time Status Monitoring** - 10+ status indicators showing connection state, player state, stream status, and more
- **Event Logging** - Color-coded event log with timestamps for debugging

## User Interface

The application uses a three-panel layout:

```
┌─────────────┬──────────────────┬─────────────┐
│   Controls  │   Video Player   │   Status    │
│   (Left)    │   & Timeline     │   & Logs    │
│             │   (Center)       │   (Right)   │
└─────────────┴──────────────────┴─────────────┘
```

- **Left Panel (350px)** - Connection settings and all control interfaces
- **Center Panel (Flexible)** - Video player, timeline visualization, and advanced features
- **Right Panel (300px)** - Real-time status displays and event log

The layout is responsive and adapts to mobile devices.

## Complete Source Code

Save the following as an HTML file (e.g., `gwp-demo.html`) and open it in a web browser:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Genetec Web Player - Comprehensive Demo & Testing Tool</title>
  <style>
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      background-color: #f5f5f5;
      padding: 20px;
    }

    .container {
      max-width: 1600px;
      margin: 0 auto;
      background: white;
      border-radius: 8px;
      box-shadow: 0 2px 4px rgba(0,0,0,0.1);
      overflow: hidden;
    }

    header {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      padding: 20px 30px;
    }

    header h1 {
      font-size: 24px;
      margin-bottom: 5px;
    }

    header p {
      font-size: 14px;
      opacity: 0.9;
    }

    .main-content {
      display: grid;
      grid-template-columns: 350px 1fr 300px;
      gap: 20px;
      padding: 20px;
    }

    .panel {
      background: white;
      border: 1px solid #e0e0e0;
      border-radius: 6px;
      padding: 15px;
    }

    .panel h2 {
      font-size: 16px;
      margin-bottom: 15px;
      padding-bottom: 10px;
      border-bottom: 2px solid #667eea;
      color: #333;
    }

    .panel h3 {
      font-size: 14px;
      margin: 15px 0 10px 0;
      color: #555;
      font-weight: 600;
    }

    .form-group {
      margin-bottom: 15px;
    }

    label {
      display: block;
      font-size: 13px;
      font-weight: 500;
      margin-bottom: 5px;
      color: #555;
    }

    input[type="text"],
    input[type="password"],
    input[type="number"],
    input[type="datetime-local"],
    select {
      width: 100%;
      padding: 8px 10px;
      border: 1px solid #ddd;
      border-radius: 4px;
      font-size: 13px;
      font-family: inherit;
    }

    input[type="text"]:focus,
    input[type="password"]:focus,
    input[type="number"]:focus,
    input[type="datetime-local"]:focus,
    select:focus {
      outline: none;
      border-color: #667eea;
      box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
    }

    button {
      padding: 8px 16px;
      border: none;
      border-radius: 4px;
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.2s;
      font-family: inherit;
    }

    button:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }

    .btn-primary {
      background-color: #667eea;
      color: white;
    }

    .btn-primary:hover:not(:disabled) {
      background-color: #5568d3;
    }

    .btn-success {
      background-color: #4CAF50;
      color: white;
    }

    .btn-success:hover:not(:disabled) {
      background-color: #45a049;
    }

    .btn-danger {
      background-color: #f44336;
      color: white;
    }

    .btn-danger:hover:not(:disabled) {
      background-color: #da190b;
    }

    .btn-secondary {
      background-color: #6c757d;
      color: white;
    }

    .btn-secondary:hover:not(:disabled) {
      background-color: #5a6268;
    }

    .btn-small {
      padding: 4px 8px;
      font-size: 12px;
    }

    .btn-group {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }

    .btn-full {
      width: 100%;
      margin-bottom: 8px;
    }

    .player-container {
      background: #000;
      border-radius: 6px;
      overflow: hidden;
      min-height: 400px;
      position: relative;
    }

    #gwp {
      width: 100%;
      height: 100%;
      min-height: 400px;
    }

    .status-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin-bottom: 15px;
    }

    .status-item {
      background: #f8f9fa;
      padding: 10px;
      border-radius: 4px;
      border-left: 3px solid #667eea;
    }

    .status-label {
      font-size: 11px;
      color: #666;
      margin-bottom: 3px;
      text-transform: uppercase;
      font-weight: 600;
    }

    .status-value {
      font-size: 13px;
      color: #333;
      font-weight: 500;
    }

    .status-value.live {
      color: #4CAF50;
    }

    .status-value.error {
      color: #f44336;
    }

    .status-value.warning {
      color: #ff9800;
    }

    .collapsible {
      cursor: pointer;
      user-select: none;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .collapsible:hover h2 {
      color: #667eea;
    }

    .collapsible-content {
      max-height: 0;
      overflow: hidden;
      transition: max-height 0.3s ease;
    }

    .collapsible-content.active {
      max-height: 2000px;
    }

    .collapsible-icon {
      transition: transform 0.3s;
    }

    .collapsible-icon.active {
      transform: rotate(180deg);
    }

    .ptz-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 5px;
      margin: 10px 0;
    }

    .ptz-button {
      padding: 15px;
      font-size: 16px;
      aspect-ratio: 1;
    }

    .slider-container {
      margin: 10px 0;
    }

    input[type="range"] {
      width: 100%;
      margin: 10px 0;
    }

    .timeline-container {
      background: #f8f9fa;
      border-radius: 4px;
      padding: 10px;
      margin: 10px 0;
      min-height: 80px;
    }

    .timeline-canvas {
      width: 100%;
      height: 60px;
      background: white;
      border: 1px solid #ddd;
      border-radius: 3px;
      cursor: pointer;
    }

    .log-container {
      background: #1e1e1e;
      color: #d4d4d4;
      padding: 10px;
      border-radius: 4px;
      font-family: 'Courier New', monospace;
      font-size: 11px;
      max-height: 300px;
      overflow-y: auto;
    }

    .log-entry {
      margin-bottom: 5px;
      padding: 3px 0;
      border-bottom: 1px solid #333;
    }

    .log-time {
      color: #858585;
    }

    .log-error {
      color: #f48771;
    }

    .log-warning {
      color: #dcdcaa;
    }

    .log-info {
      color: #4fc1ff;
    }

    .log-success {
      color: #89d185;
    }

    .indicator {
      display: inline-block;
      width: 8px;
      height: 8px;
      border-radius: 50%;
      margin-right: 5px;
    }

    .indicator.green {
      background-color: #4CAF50;
    }

    .indicator.red {
      background-color: #f44336;
    }

    .indicator.yellow {
      background-color: #ff9800;
    }

    .indicator.gray {
      background-color: #9e9e9e;
    }

    @media (max-width: 1200px) {
      .main-content {
        grid-template-columns: 1fr;
      }
    }

    hr {
      border: none;
      border-top: 1px solid #e0e0e0;
      margin: 15px 0;
    }
  </style>
</head>
<body>

  <div class="container">
    <header>
      <h1>🎥 Genetec Web Player - Comprehensive Demo</h1>
      <p>Complete testing and debugging tool for GWP integration</p>
    </header>

    <div class="main-content">
      <!-- Left Panel: Configuration & Controls -->
      <div class="left-panel">
        <!-- Connection Configuration -->
        <div class="panel">
          <h2>🔌 Connection</h2>

          <div class="form-group">
            <label for="camera">Camera GUID</label>
            <input type="text" id="camera" placeholder="00000000-0000-0000-0000-000000000000">
          </div>

          <div class="form-group">
            <label for="mediaGateway">Media Gateway Address</label>
            <input type="text" id="mediaGateway" placeholder="localhost or IP" value="127.0.0.1">
          </div>

          <div class="form-group">
            <label for="username">Username</label>
            <input type="text" id="username" value="admin">
          </div>

          <div class="form-group">
            <label for="appId">SDK Certificate</label>
            <input type="text" id="appId" value="KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv">
          </div>

          <div class="form-group">
            <label for="password">Password</label>
            <input type="password" id="password">
          </div>

          <div class="btn-group">
            <button id="startPlayerBtn" class="btn-primary btn-full">Start Player</button>
            <button id="stopPlayerBtn" class="btn-danger btn-full" disabled>Stop Player</button>
          </div>
        </div>

        <!-- Playback Controls -->
        <div class="panel" id="playbackPanel">
          <h2>▶️ Playback</h2>

          <div class="btn-group">
            <button id="playLiveBtn" class="btn-success btn-full" disabled>Play Live</button>
            <button id="pauseBtn" class="btn-secondary btn-full" disabled>Pause</button>
          </div>

          <h3>Seek Controls</h3>
          <div class="btn-group">
            <button id="seekBack10Btn" class="btn-secondary" disabled>-10s</button>
            <button id="seekBack60Btn" class="btn-secondary" disabled>-1m</button>
            <button id="seekForward60Btn" class="btn-secondary" disabled>+1m</button>
            <button id="seekForward10Btn" class="btn-secondary" disabled>+10s</button>
          </div>

          <div class="form-group">
            <label for="seekToTime">Seek to Specific Time</label>
            <input type="datetime-local" id="seekToTime">
            <button id="seekToBtn" class="btn-secondary btn-full" style="margin-top: 5px;" disabled>Seek</button>
          </div>

          <h3>Playback Speed</h3>
          <div class="slider-container">
            <label>Speed: <span id="speedValue">1.0</span>x</label>
            <input type="range" id="speedSlider" min="-100" max="100" step="0.5" value="1" disabled>
            <div class="btn-group">
              <button id="speed-4xBtn" class="btn-small btn-secondary" disabled>-4x</button>
              <button id="speed-1xBtn" class="btn-small btn-secondary" disabled>-1x</button>
              <button id="speed1xBtn" class="btn-small btn-secondary" disabled>1x</button>
              <button id="speed4xBtn" class="btn-small btn-secondary" disabled>4x</button>
              <button id="speed16xBtn" class="btn-small btn-secondary" disabled>16x</button>
            </div>
          </div>
        </div>

        <!-- PTZ Controls -->
        <div class="panel" id="ptzPanel">
          <div class="collapsible" onclick="toggleCollapsible(this)">
            <h2>🎮 PTZ Controls</h2>
            <span class="collapsible-icon">▼</span>
          </div>
          <div class="collapsible-content">
            <div class="form-group">
              <label>
                <input type="checkbox" id="ptzModeToggle" disabled>
                Enable Low-Latency PTZ Mode
              </label>
            </div>

            <h3>Pan & Tilt</h3>
            <div class="ptz-grid">
              <button class="ptz-button btn-secondary" id="ptzNW" disabled>↖</button>
              <button class="ptz-button btn-secondary" id="ptzN" disabled>↑</button>
              <button class="ptz-button btn-secondary" id="ptzNE" disabled>↗</button>
              <button class="ptz-button btn-secondary" id="ptzW" disabled>←</button>
              <button class="ptz-button btn-danger" id="ptzStop" disabled>⏹</button>
              <button class="ptz-button btn-secondary" id="ptzE" disabled>→</button>
              <button class="ptz-button btn-secondary" id="ptzSW" disabled>↙</button>
              <button class="ptz-button btn-secondary" id="ptzS" disabled>↓</button>
              <button class="ptz-button btn-secondary" id="ptzSE" disabled>↘</button>
            </div>

            <h3>Zoom</h3>
            <div class="btn-group">
              <button id="zoomInBtn" class="btn-secondary btn-full" disabled>Zoom In (+)</button>
              <button id="zoomOutBtn" class="btn-secondary btn-full" disabled>Zoom Out (-)</button>
            </div>

            <h3>Presets & Patterns</h3>
            <div class="form-group">
              <label for="presetSelect">Go to Preset</label>
              <select id="presetSelect" disabled>
                <option value="">Select Preset...</option>
                <option value="1">Preset 1</option>
                <option value="2">Preset 2</option>
                <option value="3">Preset 3</option>
                <option value="4">Preset 4</option>
                <option value="5">Preset 5</option>
              </select>
            </div>

            <div class="btn-group">
              <button id="ptzHomeBtn" class="btn-secondary btn-full" disabled>Go Home</button>
              <button id="ptzLockBtn" class="btn-secondary" disabled>Lock PTZ</button>
              <button id="ptzUnlockBtn" class="btn-secondary" disabled>Unlock PTZ</button>
            </div>
          </div>
        </div>

        <!-- Digital Zoom -->
        <div class="panel" id="digitalZoomPanel">
          <div class="collapsible" onclick="toggleCollapsible(this)">
            <h2>🔍 Digital Zoom</h2>
            <span class="collapsible-icon">▼</span>
          </div>
          <div class="collapsible-content">
            <div class="slider-container">
              <label>Zoom: <span id="dzoomValue">1.0</span>x</label>
              <input type="range" id="dzoomSlider" min="1" max="20" step="0.5" value="1" disabled>
            </div>

            <div class="form-group">
              <label>
                <input type="checkbox" id="dzoomPreviewToggle" disabled>
                Show Preview
              </label>
            </div>

            <div class="btn-group">
              <button id="dzoomResetBtn" class="btn-secondary btn-full" disabled>Reset Zoom</button>
              <button id="dzoomSnapshotBtn" class="btn-secondary btn-full" disabled>Snapshot Zoomed View</button>
            </div>
          </div>
        </div>

        <!-- Dewarping -->
        <div class="panel" id="dewarpPanel">
          <div class="collapsible" onclick="toggleCollapsible(this)">
            <h2>🌐 Dewarping</h2>
            <span class="collapsible-icon">▼</span>
          </div>
          <div class="collapsible-content">
            <p style="font-size: 12px; color: #666; margin-bottom: 10px;">
              Available only for cameras with fisheye lens configured
            </p>
            <div class="form-group">
              <label>
                <input type="checkbox" id="dewarpPreviewToggle" disabled>
                Show Preview
              </label>
            </div>
            <div class="btn-group">
              <button id="dewarpStopBtn" class="btn-secondary btn-full" disabled>Stop Dewarping</button>
            </div>
          </div>
        </div>
      </div>

      <!-- Center Panel: Video Player -->
      <div class="center-panel">
        <div class="panel" style="padding: 0;">
          <div class="player-container">
            <div id="gwp"></div>
          </div>
        </div>

        <!-- Timeline -->
        <div class="panel" id="timelinePanel">
          <h2>📊 Timeline</h2>
          <div class="timeline-container">
            <canvas id="timelineCanvas" class="timeline-canvas"></canvas>
          </div>
          <div class="slider-container">
            <label>Timeline Range: <span id="timelineRangeValue">24</span> hours</label>
            <input type="range" id="timelineRange" min="0.5" max="72" step="0.5" value="24" disabled>
          </div>
        </div>

        <!-- Advanced Features -->
        <div class="panel">
          <h2>⚙️ Advanced Features</h2>

          <div class="btn-group">
            <button id="audioToggleBtn" class="btn-secondary" disabled>Enable Audio</button>
            <button id="privacyToggleBtn" class="btn-secondary" disabled>Toggle Privacy</button>
            <button id="snapshotBtn" class="btn-secondary" disabled>Capture Snapshot</button>
            <button id="debugOverlayBtn" class="btn-secondary" disabled>Show Debug Overlay</button>
          </div>

          <div class="form-group">
            <label for="streamUsageSelect">Stream Usage</label>
            <select id="streamUsageSelect" disabled>
              <option value="auto">Automatic (default)</option>
              <option value="0">Live</option>
              <option value="1">Recording</option>
              <option value="2">Remote</option>
              <option value="3">Low Resolution</option>
              <option value="4">High Resolution</option>
            </select>
          </div>

          <div class="btn-group">
            <button id="enableLogsBtn" class="btn-secondary btn-full">Enable Logging</button>
          </div>
        </div>
      </div>

      <!-- Right Panel: Status & Logs -->
      <div class="right-panel">
        <!-- Player Status -->
        <div class="panel">
          <h2>📈 Player Status</h2>

          <div class="status-grid">
            <div class="status-item">
              <div class="status-label">Connection</div>
              <div class="status-value" id="connectionStatus">
                <span class="indicator gray"></span>Disconnected
              </div>
            </div>

            <div class="status-item">
              <div class="status-label">Player State</div>
              <div class="status-value" id="playerState">Stopped</div>
            </div>

            <div class="status-item">
              <div class="status-label">Player Mode</div>
              <div class="status-value" id="playerMode">-</div>
            </div>

            <div class="status-item">
              <div class="status-label">Stream Status</div>
              <div class="status-value" id="streamStatus">-</div>
            </div>

            <div class="status-item">
              <div class="status-label">Play Speed</div>
              <div class="status-value" id="playSpeedStatus">-</div>
            </div>

            <div class="status-item">
              <div class="status-label">Is Live</div>
              <div class="status-value" id="isLiveStatus">-</div>
            </div>

            <div class="status-item">
              <div class="status-label">Is Paused</div>
              <div class="status-value" id="isPausedStatus">-</div>
            </div>

            <div class="status-item">
              <div class="status-label">Audio Available</div>
              <div class="status-value" id="audioAvailableStatus">-</div>
            </div>

            <div class="status-item">
              <div class="status-label">Audio Enabled</div>
              <div class="status-value" id="audioEnabledStatus">-</div>
            </div>

            <div class="status-item">
              <div class="status-label">Privacy Protected</div>
              <div class="status-value" id="privacyStatus">-</div>
            </div>
          </div>

          <hr>

          <div class="status-item">
            <div class="status-label">Frame Time (Local)</div>
            <div class="status-value" id="frameTime">-</div>
          </div>

          <div class="status-item">
            <div class="status-label">Frame Time (UTC)</div>
            <div class="status-value" id="frameTimeUTC">-</div>
          </div>

          <div class="status-item">
            <div class="status-label">GWP Version</div>
            <div class="status-value" id="gwpVersion">-</div>
          </div>
        </div>

        <!-- Logs -->
        <div class="panel">
          <h2>📝 Event Log</h2>
          <div class="log-container" id="eventLog">
            <div class="log-entry">
              <span class="log-time">[--:--:--]</span>
              <span class="log-info">Ready to start player...</span>
            </div>
          </div>
          <button id="clearLogBtn" class="btn-secondary btn-full" style="margin-top: 10px;">Clear Log</button>
        </div>
      </div>
    </div>
  </div>

  <script>
    // ============================================================================
    // GLOBAL STATE
    // ============================================================================
    let player = null;
    let gwpScript = null;
    let timelineUpdateInterval = null;
    let lastTimelineData = null;

    // ============================================================================
    // CONSTANTS & ENUMS
    // ============================================================================
    const PlayerState = {
      0: "Stopped",
      1: "Buffering",
      2: "Playing",
      3: "Starting",
      4: "Paused",
      5: "Stopping",
      6: "Rewinding",
      7: "BeginReached",
      8: "EndReached",
      9: "WaitingForArchiverData",
      10: "NoVideoSequenceAvailable",
      11: "AwaitingSynchronizedTime",
      12: "Error",
      13: "InsufficientSecurityInformation"
    };

    const StreamStatus = {
      [-1]: "ConnectingToMediaGateway",
      0: "Initializing",
      1: "ConnectingToMediaRouter",
      2: "ConnectingToArchiver",
      3: "RequestingLiveStream",
      4: "AnalyzingStream",
      5: "Streaming",
      6: "WaitingForDownload",
      7: "RequestingPlaybackStream",
      8: "ResumingPlaybackStream",
      9: "ConnectingToUnit",
      10: "GettingDataFromUnit",
      11: "CouldNotGetData",
      12: "CouldNotGetDataFromUnit",
      13: "SearchingArchives",
      14: "ReadingArchives",
      15: "Buffering",
      16: "BufferingCompleted",
      17: "VirtualCameraNoOutput",
      18: "RequestTimedOut",
      19: "NotEnoughBandwidth",
      20: "AwaitingSynchronizedTime",
      21: "DatabaseUpgradeRequired",
      22: "MediaRouterStreamNotFound",
      23: "CameraNotRunning",
      24: "ArchiverNotRunning",
      25: "StreamUnreachable",
      26: "Blocked",
      27: "StreamLost",
      28: "RequestingEncryption",
      29: "DecodingStream",
      30: "ConnectionNotSuccessful",
      31: "UnauthorizedToken"
    };

    // ============================================================================
    // UTILITY FUNCTIONS
    // ============================================================================

    /**
     * Add entry to event log
     */
    function addLog(message, type = 'info') {
      const logContainer = document.getElementById('eventLog');
      const timestamp = new Date().toLocaleTimeString();
      const entry = document.createElement('div');
      entry.className = 'log-entry';
      entry.innerHTML = `
        <span class="log-time">[${timestamp}]</span>
        <span class="log-${type}">${message}</span>
      `;
      logContainer.appendChild(entry);
      logContainer.scrollTop = logContainer.scrollHeight;
    }

    /**
     * Update status display
     */
    function updateStatus(elementId, value, indicator = null) {
      const element = document.getElementById(elementId);
      if (element) {
        if (indicator) {
          element.innerHTML = `<span class="indicator ${indicator}"></span>${value}`;
        } else {
          element.textContent = value;
        }
      }
    }

    /**
     * Enable/disable control buttons based on player state
     */
    function updateControlStates() {
      const isStarted = player?.isStarted || false;
      const isPaused = player?.isPaused || false;
      const isLive = player?.isLive || false;

      // Playback controls
      document.getElementById('playLiveBtn').disabled = !isStarted;
      document.getElementById('pauseBtn').disabled = !isStarted;
      document.getElementById('pauseBtn').textContent = isPaused ? 'Resume' : 'Pause';

      // Seek controls
      document.querySelectorAll('#seekBack10Btn, #seekBack60Btn, #seekForward60Btn, #seekForward10Btn, #seekToBtn').forEach(btn => {
        btn.disabled = !isStarted;
      });

      // Speed controls
      document.getElementById('speedSlider').disabled = !isStarted || isLive;
      document.querySelectorAll('#speed-4xBtn, #speed-1xBtn, #speed1xBtn, #speed4xBtn, #speed16xBtn').forEach(btn => {
        btn.disabled = !isStarted || isLive;
      });

      // Advanced features
      document.getElementById('audioToggleBtn').disabled = !isStarted;
      document.getElementById('privacyToggleBtn').disabled = !isStarted;
      document.getElementById('snapshotBtn').disabled = !isStarted;
      document.getElementById('debugOverlayBtn').disabled = !isStarted;
      document.getElementById('streamUsageSelect').disabled = !isStarted;

      // Timeline
      document.getElementById('timelineRange').disabled = !isStarted;

      // PTZ controls
      const hasPtz = isStarted && player?.ptzControl;
      document.querySelectorAll('#ptzPanel button, #ptzPanel select, #ptzPanel input[type="checkbox"]').forEach(el => {
        el.disabled = !hasPtz;
      });

      // Digital Zoom controls
      const hasDigitalZoom = isStarted && player?.digitalZoomControl;
      document.querySelectorAll('#digitalZoomPanel button, #digitalZoomPanel input').forEach(el => {
        el.disabled = !hasDigitalZoom;
      });

      // Dewarping controls
      const hasDewarper = isStarted && player?.dewarperControl;
      document.querySelectorAll('#dewarpPanel button, #dewarpPanel input').forEach(el => {
        el.disabled = !hasDewarper;
      });

      // Player lifecycle
      document.getElementById('startPlayerBtn').disabled = isStarted;
      document.getElementById('stopPlayerBtn').disabled = !isStarted;
    }

    /**
     * Toggle collapsible sections
     */
    function toggleCollapsible(element) {
      const content = element.nextElementSibling;
      const icon = element.querySelector('.collapsible-icon');
      content.classList.toggle('active');
      icon.classList.toggle('active');
    }

    /**
     * Token retrieval function (required by GWP)
     */
    async function getToken(cameraId) {
      const username = document.getElementById('username').value.trim();
      const appId = document.getElementById('appId').value.trim();
      const password = document.getElementById('password').value.trim();
      const mediaGateway = document.getElementById('mediaGateway').value.trim();
      const credentials = `${username};${appId}:${password}`;

      try {
        const response = await fetch(`https://${mediaGateway}/media/v2/token/${cameraId}`, {
          credentials: 'include',
          headers: { 'Authorization': `Basic ${btoa(credentials)}` }
        });

        if (!response.ok) {
          throw new Error(`Token request failed: ${response.status} ${response.statusText}`);
        }

        const token = await response.text();
        addLog('Token retrieved successfully', 'success');
        return token;
      } catch (error) {
        addLog(`Token retrieval failed: ${error.message}`, 'error');
        throw error;
      }
    }

    // ============================================================================
    // PLAYER LIFECYCLE
    // ============================================================================

    /**
     * Start the player
     */
    async function startPlayer() {
      const cameraId = document.getElementById('camera').value.trim();
      const mediaGateway = document.getElementById('mediaGateway').value.trim();

      if (!cameraId || !mediaGateway) {
        alert('Please enter Camera GUID and Media Gateway address');
        return;
      }

      addLog('Loading GWP library...', 'info');

      // Remove old script if exists
      if (gwpScript) {
        document.body.removeChild(gwpScript);
        gwpScript = null;
      }

      // Load gwp.js from Media Gateway
      gwpScript = document.createElement('script');
      gwpScript.src = `https://${mediaGateway}/media/v2/files/gwp.js`;

      try {
        await new Promise((resolve, reject) => {
          gwpScript.onload = resolve;
          gwpScript.onerror = () => reject(new Error('Failed to load gwp.js'));
          document.body.appendChild(gwpScript);
        });

        addLog('GWP library loaded', 'success');

        // Get GWP version
        if (typeof gwp !== 'undefined') {
          const version = gwp.version();
          updateStatus('gwpVersion', version);
          addLog(`GWP Version: ${version}`, 'info');
        }

        // Build player
        const gwpDiv = document.getElementById('gwp');
        player = gwp.buildPlayer(gwpDiv);
        addLog('Player instance created', 'success');

        // Register all event handlers BEFORE starting
        registerEventHandlers();

        // Start the player
        addLog(`Starting player for camera: ${cameraId}`, 'info');
        await player.start(cameraId, `https://${mediaGateway}/media`, getToken);
        addLog('Player started successfully', 'success');
        updateStatus('connectionStatus', 'Connected', 'green');

        // Play live automatically
        player.playLive();
        addLog('Playing live stream', 'info');

        updateControlStates();

        // Initialize timeline if player started successfully
        initializeTimeline();

      } catch (error) {
        addLog(`Failed to start player: ${error.message}`, 'error');
        updateStatus('connectionStatus', 'Error', 'red');
        alert(`Error: ${error.message}`);
      }
    }

    /**
     * Stop the player
     */
    function stopPlayer() {
      if (!player) return;

      addLog('Stopping player...', 'info');

      // Clear timeline interval
      if (timelineUpdateInterval) {
        clearInterval(timelineUpdateInterval);
        timelineUpdateInterval = null;
      }

      player.stop();
      player.dispose();
      player = null;

      addLog('Player stopped and disposed', 'success');
      updateStatus('connectionStatus', 'Disconnected', 'gray');

      // Reset all status displays
      updateStatus('playerState', 'Stopped');
      updateStatus('playerMode', '-');
      updateStatus('streamStatus', '-');
      updateStatus('playSpeedStatus', '-');
      updateStatus('isLiveStatus', '-');
      updateStatus('isPausedStatus', '-');
      updateStatus('audioAvailableStatus', '-');
      updateStatus('audioEnabledStatus', '-');
      updateStatus('privacyStatus', '-');
      updateStatus('frameTime', '-');
      updateStatus('frameTimeUTC', '-');

      updateControlStates();
    }

    /**
     * Register all player event handlers
     */
    function registerEventHandlers() {
      // Error handler - CRITICAL
      player.onErrorStateRaised.register((error) => {
        addLog(`ERROR ${error.errorCode}: ${error.value}`, 'error');
        updateStatus('playerState', `Error: ${error.value}`, 'error');
        alert(`Player Error ${error.errorCode}: ${error.value}`);
      });

      // Frame rendered - updates current time and timeline position
      player.onFrameRendered.register((time) => {
        updateStatus('frameTime', time.toLocaleString());
        updateStatus('frameTimeUTC', time.toUTCString());

        // Update timeline playback marker periodically (throttled to every 500ms)
        if (!player._lastTimelineUpdate || Date.now() - player._lastTimelineUpdate > 500) {
          player._lastTimelineUpdate = Date.now();
          if (lastTimelineData) {
            drawTimeline(lastTimelineData);
          }
        }
      });

      // Player state changes
      player.onPlayerStateChanged.register((event) => {
        const stateName = PlayerState[event.playerState] || event.playerState;
        updateStatus('playerState', stateName);
        addLog(`Player state: ${stateName}`, 'info');
        updateControlStates();
      });

      // Stream status changes
      player.onStreamStatusChanged.register((event) => {
        const statusName = StreamStatus[event.state] || event.state;
        updateStatus('streamStatus', statusName);

        // Update connection indicator based on stream status
        if (event.state === 5) { // Streaming
          updateStatus('connectionStatus', 'Streaming', 'green');
        } else if (event.state === -1) { // Connecting
          updateStatus('connectionStatus', 'Connecting...', 'yellow');
        } else if ([19, 22, 25, 31].includes(event.state)) { // Non-recoverable errors
          updateStatus('connectionStatus', 'Error', 'red');
          addLog(`Non-recoverable error: ${statusName}`, 'error');
        }
      });

      // Player mode changes (live/playback)
      player.onPlayerModeChanged.register((event) => {
        updateStatus('playerMode', event.playerMode);
        updateStatus('isLiveStatus', event.playerMode === 'live' ? 'Yes' : 'No');
        addLog(`Player mode: ${event.playerMode}`, 'info');
        updateControlStates();
      });

      // Play speed changes
      player.onPlaySpeedChanged.register((event) => {
        updateStatus('playSpeedStatus', `${event.playSpeed}x`);
        document.getElementById('speedValue').textContent = event.playSpeed.toFixed(1);
        document.getElementById('speedSlider').value = event.playSpeed;
      });

      // Audio availability
      player.onAudioAvailabilityChanged.register((event) => {
        updateStatus('audioAvailableStatus', event.isAudioAvailable ? 'Yes' : 'No');
        addLog(`Audio available: ${event.isAudioAvailable}`, 'info');
      });

      // Audio state changes
      player.onAudioStateChanged.register((event) => {
        updateStatus('audioEnabledStatus', event.isAudioEnabled ? 'Yes' : 'No');
        document.getElementById('audioToggleBtn').textContent =
          event.isAudioEnabled ? 'Disable Audio' : 'Enable Audio';
      });

      // Privacy protection changes
      player.onPrivacyProtectionChanged.register(() => {
        updateStatus('privacyStatus', player.isPrivacyProtected ? 'Yes' : 'No');
        addLog(`Privacy protection: ${player.isPrivacyProtected}`, 'info');
      });

      // Buffering progress
      player.onBufferingProgress.register((progress) => {
        addLog(`Buffering: ${Math.round(progress)}%`, 'info');
      });

      // Update paused status periodically
      setInterval(() => {
        if (player?.isStarted) {
          updateStatus('isPausedStatus', player.isPaused ? 'Yes' : 'No');
        }
      }, 500);
    }

    // ============================================================================
    // PLAYBACK CONTROLS
    // ============================================================================

    function playLive() {
      if (player?.isStarted) {
        player.playLive();
        addLog('Playing live', 'info');
      }
    }

    function togglePause() {
      if (!player?.isStarted) return;

      if (player.isPaused) {
        player.resume();
        addLog('Resumed playback', 'info');
      } else {
        player.pause();
        addLog('Paused playback', 'info');
      }
    }

    function seekRelative(seconds) {
      if (!player?.isStarted || !(player.lastFrameTime instanceof Date)) return;

      const newTime = new Date(player.lastFrameTime.getTime() + (seconds * 1000));
      player.seek(newTime);
      addLog(`Seeking ${seconds > 0 ? '+' : ''}${seconds}s`, 'info');
    }

    function seekToSpecificTime() {
      if (!player?.isStarted) return;

      const timeInput = document.getElementById('seekToTime').value;
      if (!timeInput) {
        alert('Please select a time');
        return;
      }

      const seekTime = new Date(timeInput);
      player.seek(seekTime);
      addLog(`Seeking to ${seekTime.toLocaleString()}`, 'info');
    }

    function setPlaySpeed(speed) {
      if (!player?.isStarted || player.isLive) return;

      // Speed must be between -100 to -0.01 or 0.01 to 100
      if (speed === 0 || (speed > -0.01 && speed < 0.01)) {
        alert('Speed cannot be between -0.01 and 0.01');
        return;
      }

      player.setPlaySpeed(speed);
      addLog(`Play speed set to ${speed}x`, 'info');
    }

    // ============================================================================
    // PTZ CONTROLS
    // ============================================================================

    function ptzPanTilt(panSpeed, tiltSpeed) {
      if (!player?.ptzControl) return;
      player.ptzControl.startPanTilt(panSpeed, tiltSpeed);
      addLog(`PTZ Pan/Tilt: ${panSpeed}, ${tiltSpeed}`, 'info');
    }

    function ptzStopPanTilt() {
      if (!player?.ptzControl) return;
      player.ptzControl.stopPanTilt();
      addLog('PTZ stopped', 'info');
    }

    function ptzZoom(speed) {
      if (!player?.ptzControl) return;
      player.ptzControl.startZoom(speed);
      addLog(`PTZ Zoom: ${speed}`, 'info');
    }

    function ptzStopZoom() {
      if (!player?.ptzControl) return;
      player.ptzControl.stopZoom();
      addLog('PTZ zoom stopped', 'info');
    }

    function ptzGoHome() {
      if (!player?.ptzControl) return;
      player.ptzControl.goHome();
      addLog('PTZ going home', 'info');
    }

    function ptzGoToPreset(preset) {
      if (!player?.ptzControl || !preset) return;
      player.ptzControl.goToPreset(parseInt(preset));
      addLog(`PTZ going to preset ${preset}`, 'info');
    }

    function ptzLock() {
      if (!player?.ptzControl) return;
      player.ptzControl.lock();
      addLog('PTZ locked', 'info');
    }

    function ptzUnlock() {
      if (!player?.ptzControl) return;
      player.ptzControl.unlock();
      addLog('PTZ unlocked', 'info');
    }

    function togglePtzMode() {
      if (!player?.isStarted) return;
      const enabled = document.getElementById('ptzModeToggle').checked;
      player.setPtzMode(enabled);
      addLog(`PTZ low-latency mode: ${enabled}`, 'info');
    }

    // ============================================================================
    // DIGITAL ZOOM
    // ============================================================================

    function setDigitalZoom(zoomFactor) {
      if (!player?.digitalZoomControl) return;
      player.digitalZoomControl.zoom(parseFloat(zoomFactor));
      document.getElementById('dzoomValue').textContent = parseFloat(zoomFactor).toFixed(1);
      addLog(`Digital zoom: ${zoomFactor}x`, 'info');
    }

    function resetDigitalZoom() {
      if (!player?.digitalZoomControl) return;
      player.digitalZoomControl.stop();
      document.getElementById('dzoomSlider').value = 1;
      document.getElementById('dzoomValue').textContent = '1.0';
      addLog('Digital zoom reset', 'info');
    }

    function toggleDigitalZoomPreview() {
      if (!player?.digitalZoomControl) return;
      const enabled = document.getElementById('dzoomPreviewToggle').checked;
      player.digitalZoomControl.Preview.Enabled = enabled;
      addLog(`Digital zoom preview: ${enabled}`, 'info');
    }

    function captureZoomedSnapshot() {
      if (!player?.digitalZoomControl) return;

      const imageData = player.digitalZoomControl.snapshot();
      if (imageData) {
        downloadSnapshot(imageData, 'zoomed-snapshot');
      } else {
        alert('No snapshot available');
      }
    }

    // ============================================================================
    // DEWARPING
    // ============================================================================

    function toggleDewarpPreview() {
      if (!player?.dewarperControl) return;
      const enabled = document.getElementById('dewarpPreviewToggle').checked;
      player.dewarperControl.Preview.Enabled = enabled;
      addLog(`Dewarping preview: ${enabled}`, 'info');
    }

    function stopDewarping() {
      if (!player?.dewarperControl) return;
      player.dewarperControl.stopDewarping();
      addLog('Dewarping stopped', 'info');
    }

    // ============================================================================
    // ADVANCED FEATURES
    // ============================================================================

    function toggleAudio() {
      if (!player?.isStarted) return;
      const newState = !player.isAudioEnabled;
      player.setAudioEnabled(newState);
      addLog(`Audio: ${newState ? 'enabled' : 'disabled'}`, 'info');
    }

    function togglePrivacy() {
      if (!player?.isStarted) return;
      player.togglePrivacy();
      addLog('Privacy protection toggled', 'info');
    }

    function captureSnapshot() {
      if (!player?.isStarted) return;

      const imageData = player.getSnapshot();
      if (imageData) {
        downloadSnapshot(imageData, 'snapshot');
      } else {
        alert('No snapshot available');
      }
    }

    function downloadSnapshot(imageData, filename) {
      const canvas = document.createElement('canvas');
      canvas.width = imageData.width;
      canvas.height = imageData.height;
      const ctx = canvas.getContext('2d');
      ctx.putImageData(imageData, 0, 0);

      const link = document.createElement('a');
      link.download = `${filename}-${new Date().toISOString()}.png`;
      link.href = canvas.toDataURL('image/png');
      link.click();

      addLog(`Snapshot captured: ${filename}`, 'success');
    }

    function toggleDebugOverlay() {
      if (!player?.isStarted) return;
      const btn = document.getElementById('debugOverlayBtn');
      const show = btn.textContent.includes('Show');
      player.showDebugOverlay(show);
      btn.textContent = show ? 'Hide Debug Overlay' : 'Show Debug Overlay';
      addLog(`Debug overlay: ${show ? 'shown' : 'hidden'}`, 'info');
    }

    function toggleLogging() {
      if (typeof gwp === 'undefined') {
        alert('Please start the player first');
        return;
      }

      const btn = document.getElementById('enableLogsBtn');
      const enable = btn.textContent.includes('Enable');

      if (enable) {
        gwp.enableLogs(true);
        btn.textContent = 'Disable Logging';
        addLog('GWP verbose logging enabled', 'success');
      } else {
        gwp.disableLogs();
        btn.textContent = 'Enable Logging';
        addLog('GWP logging disabled', 'info');
      }
    }

    // ============================================================================
    // TIMELINE
    // ============================================================================

    /**
     * Handle timeline canvas click to seek to that time
     */
    function handleTimelineClick(event) {
      if (!player?.isStarted) return;

      const canvas = document.getElementById('timelineCanvas');
      const rect = canvas.getBoundingClientRect();
      const clickX = event.clientX - rect.left;

      // Calculate the time based on click position
      const hours = parseFloat(document.getElementById('timelineRange').value) || 24;
      const now = new Date();
      const startTime = new Date(now.getTime() - (hours * 60 * 60 * 1000));
      const timeRange = now.getTime() - startTime.getTime();

      const clickRatio = clickX / canvas.width;
      const clickedTime = new Date(startTime.getTime() + (clickRatio * timeRange));

      // Seek to the clicked time
      player.seek(clickedTime);
      addLog(`Timeline clicked: seeking to ${clickedTime.toLocaleString()}`, 'info');

      // Add visual feedback - briefly show an orange marker at click position
      const ctx = canvas.getContext('2d');
      ctx.strokeStyle = '#ff9800';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(clickX, 0);
      ctx.lineTo(clickX, canvas.height);
      ctx.stroke();

      // Remove the orange marker after 500ms by redrawing the timeline
      setTimeout(() => {
        // Trigger a timeline redraw using the last saved timeline data
        if (lastTimelineData) {
          drawTimeline(lastTimelineData);
        }
      }, 500);
    }

    function initializeTimeline() {
      if (!player?.isStarted) return;

      const hours = parseInt(document.getElementById('timelineRange').value) || 24;
      const now = new Date();
      const startTime = new Date(now.getTime() - (hours * 60 * 60 * 1000));

      // Set timeline range
      player.timelineProvider.setTimelineRange(startTime, now);

      // Register timeline update handler
      player.timelineProvider.onTimelineContentUpdated.register((event) => {
        addLog(`Timeline updated: ${event.events.length} events`, 'info');
        lastTimelineData = event;
        drawTimeline(event);
      });

      addLog(`Timeline initialized: ${hours}h range`, 'info');
    }

    function updateTimelineRange() {
      if (!player?.isStarted) return;

      // Clear old interval
      if (timelineUpdateInterval) {
        clearInterval(timelineUpdateInterval);
      }

      initializeTimeline();
    }

    function drawTimeline(timelineData) {
      const canvas = document.getElementById('timelineCanvas');
      const ctx = canvas.getContext('2d');

      // Set canvas size
      canvas.width = canvas.offsetWidth;
      canvas.height = 60;

      // Clear canvas
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      if (!timelineData || !timelineData.events.length) {
        ctx.fillStyle = '#999';
        ctx.font = '12px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('No timeline data', canvas.width / 2, canvas.height / 2);
        return;
      }

      // Draw timeline events
      const hours = parseInt(document.getElementById('timelineRange').value) || 24;
      const now = new Date();
      const startTime = new Date(now.getTime() - (hours * 60 * 60 * 1000));
      const timeRange = now.getTime() - startTime.getTime();

      timelineData.events.forEach(event => {
        if (event.kind === 0) { // Recording sequence
          const eventStart = new Date(event.time);
          const eventEnd = new Date(eventStart.getTime() + (event.duration * 1000));

          const x1 = ((eventStart.getTime() - startTime.getTime()) / timeRange) * canvas.width;
          const x2 = ((eventEnd.getTime() - startTime.getTime()) / timeRange) * canvas.width;

          ctx.fillStyle = '#4CAF50';
          ctx.fillRect(x1, 10, x2 - x1, 30);
        } else if (event.kind === 1) { // Bookmark
          const eventTime = new Date(event.time);
          const x = ((eventTime.getTime() - startTime.getTime()) / timeRange) * canvas.width;

          ctx.fillStyle = '#667eea';
          ctx.fillRect(x - 1, 5, 2, 40);
        }
      });

      // Draw current time marker (red - represents "now")
      const currentX = ((now.getTime() - startTime.getTime()) / timeRange) * canvas.width;
      ctx.strokeStyle = '#f44336';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(currentX, 0);
      ctx.lineTo(currentX, canvas.height);
      ctx.stroke();

      // Draw playback position marker (purple - represents current video frame time)
      if (player?.lastFrameTime instanceof Date) {
        const frameTime = player.lastFrameTime.getTime();
        // Only draw if within the timeline range
        if (frameTime >= startTime.getTime() && frameTime <= now.getTime()) {
          const playbackX = ((frameTime - startTime.getTime()) / timeRange) * canvas.width;
          ctx.strokeStyle = '#9C27B0'; // Purple
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(playbackX, 0);
          ctx.lineTo(playbackX, canvas.height);
          ctx.stroke();

          // Add a small triangle at the top to make it more visible
          ctx.fillStyle = '#9C27B0';
          ctx.beginPath();
          ctx.moveTo(playbackX, 0);
          ctx.lineTo(playbackX - 5, 10);
          ctx.lineTo(playbackX + 5, 10);
          ctx.closePath();
          ctx.fill();
        }
      }
    }

    // ============================================================================
    // EVENT LISTENERS
    // ============================================================================

    document.addEventListener('DOMContentLoaded', () => {
      // Player lifecycle
      document.getElementById('startPlayerBtn').addEventListener('click', startPlayer);
      document.getElementById('stopPlayerBtn').addEventListener('click', stopPlayer);

      // Playback controls
      document.getElementById('playLiveBtn').addEventListener('click', playLive);
      document.getElementById('pauseBtn').addEventListener('click', togglePause);
      document.getElementById('seekBack10Btn').addEventListener('click', () => seekRelative(-10));
      document.getElementById('seekBack60Btn').addEventListener('click', () => seekRelative(-60));
      document.getElementById('seekForward60Btn').addEventListener('click', () => seekRelative(60));
      document.getElementById('seekForward10Btn').addEventListener('click', () => seekRelative(10));
      document.getElementById('seekToBtn').addEventListener('click', seekToSpecificTime);

      // Speed controls
      document.getElementById('speedSlider').addEventListener('input', (e) => {
        const speed = parseFloat(e.target.value);
        document.getElementById('speedValue').textContent = speed.toFixed(1);
      });
      document.getElementById('speedSlider').addEventListener('change', (e) => {
        setPlaySpeed(parseFloat(e.target.value));
      });
      document.getElementById('speed-4xBtn').addEventListener('click', () => setPlaySpeed(-4));
      document.getElementById('speed-1xBtn').addEventListener('click', () => setPlaySpeed(-1));
      document.getElementById('speed1xBtn').addEventListener('click', () => setPlaySpeed(1));
      document.getElementById('speed4xBtn').addEventListener('click', () => setPlaySpeed(4));
      document.getElementById('speed16xBtn').addEventListener('click', () => setPlaySpeed(16));

      // PTZ controls
      document.getElementById('ptzNW').addEventListener('mousedown', () => ptzPanTilt(-0.5, 0.5));
      document.getElementById('ptzN').addEventListener('mousedown', () => ptzPanTilt(0, 0.5));
      document.getElementById('ptzNE').addEventListener('mousedown', () => ptzPanTilt(0.5, 0.5));
      document.getElementById('ptzW').addEventListener('mousedown', () => ptzPanTilt(-0.5, 0));
      document.getElementById('ptzE').addEventListener('mousedown', () => ptzPanTilt(0.5, 0));
      document.getElementById('ptzSW').addEventListener('mousedown', () => ptzPanTilt(-0.5, -0.5));
      document.getElementById('ptzS').addEventListener('mousedown', () => ptzPanTilt(0, -0.5));
      document.getElementById('ptzSE').addEventListener('mousedown', () => ptzPanTilt(0.5, -0.5));
      document.getElementById('ptzStop').addEventListener('click', ptzStopPanTilt);

      // Stop pan/tilt on mouseup
      document.querySelectorAll('.ptz-button').forEach(btn => {
        if (btn.id !== 'ptzStop') {
          btn.addEventListener('mouseup', ptzStopPanTilt);
          btn.addEventListener('mouseleave', ptzStopPanTilt);
        }
      });

      document.getElementById('zoomInBtn').addEventListener('mousedown', () => ptzZoom(0.5));
      document.getElementById('zoomInBtn').addEventListener('mouseup', ptzStopZoom);
      document.getElementById('zoomInBtn').addEventListener('mouseleave', ptzStopZoom);
      document.getElementById('zoomOutBtn').addEventListener('mousedown', () => ptzZoom(-0.5));
      document.getElementById('zoomOutBtn').addEventListener('mouseup', ptzStopZoom);
      document.getElementById('zoomOutBtn').addEventListener('mouseleave', ptzStopZoom);

      document.getElementById('ptzHomeBtn').addEventListener('click', ptzGoHome);
      document.getElementById('ptzLockBtn').addEventListener('click', ptzLock);
      document.getElementById('ptzUnlockBtn').addEventListener('click', ptzUnlock);
      document.getElementById('presetSelect').addEventListener('change', (e) => ptzGoToPreset(e.target.value));
      document.getElementById('ptzModeToggle').addEventListener('change', togglePtzMode);

      // Digital zoom
      document.getElementById('dzoomSlider').addEventListener('input', (e) => {
        document.getElementById('dzoomValue').textContent = parseFloat(e.target.value).toFixed(1);
      });
      document.getElementById('dzoomSlider').addEventListener('change', (e) => {
        setDigitalZoom(e.target.value);
      });
      document.getElementById('dzoomResetBtn').addEventListener('click', resetDigitalZoom);
      document.getElementById('dzoomPreviewToggle').addEventListener('change', toggleDigitalZoomPreview);
      document.getElementById('dzoomSnapshotBtn').addEventListener('click', captureZoomedSnapshot);

      // Dewarping
      document.getElementById('dewarpPreviewToggle').addEventListener('change', toggleDewarpPreview);
      document.getElementById('dewarpStopBtn').addEventListener('click', stopDewarping);

      // Advanced features
      document.getElementById('audioToggleBtn').addEventListener('click', toggleAudio);
      document.getElementById('privacyToggleBtn').addEventListener('click', togglePrivacy);
      document.getElementById('snapshotBtn').addEventListener('click', captureSnapshot);
      document.getElementById('debugOverlayBtn').addEventListener('click', toggleDebugOverlay);
      document.getElementById('enableLogsBtn').addEventListener('click', toggleLogging);

      // Timeline
      document.getElementById('timelineRange').addEventListener('input', (e) => {
        const hours = parseFloat(e.target.value);
        document.getElementById('timelineRangeValue').textContent = hours;
      });
      document.getElementById('timelineRange').addEventListener('change', (e) => {
        updateTimelineRange();
      });
      document.getElementById('timelineCanvas').addEventListener('click', handleTimelineClick);

      // Logs
      document.getElementById('clearLogBtn').addEventListener('click', () => {
        document.getElementById('eventLog').innerHTML = '';
        addLog('Log cleared', 'info');
      });

      // Initialize
      addLog('Demo initialized - ready to start', 'success');
    });
  </script>
</body>
</html>
```

## Usage Instructions

### Getting Started

1. **Enter Connection Details**
   - Camera GUID - The unique identifier of your camera
   - Media Gateway Address - The hostname or IP address of your Media Gateway (e.g., `localhost`, `127.0.0.1`, or `mediagw.yourdomain.com`)
   - Username - Your Security Center username
   - SDK Certificate - Your application's SDK certificate string
   - Password - Your Security Center password

2. **Start the Player**
   - Click "Start Player" to initialize and connect
   - The player will automatically play live video once connected
   - Watch the Event Log for connection status

3. **Explore Features**
   - Use the playback controls to pause, seek, or change playback speed
   - Click anywhere on the timeline to seek to that specific time
   - Try PTZ controls if your camera supports it (controls will be enabled automatically)
   - Experiment with digital zoom, timeline visualization, and advanced features
   - Monitor the status panel to see real-time player information

### User Interactions

**Keyboard Shortcuts:**
- **Ctrl+Shift+A** - Toggle audio (when player has focus)

**Mouse Interactions:**
- **Timeline Canvas** - Click anywhere to seek to that specific time
- **PTZ Controls** - Mouse down/up for directional control, click for stop/presets
- **Zoom Sliders** - Drag to adjust zoom levels

### Troubleshooting

Use the Event Log panel to monitor:
- Connection attempts and status changes
- Player state transitions
- Errors and warnings
- Feature usage and confirmations

Enable "GWP Logging" in the Advanced Features section to see detailed internal GWP logs in the browser console.

## Code Structure

The sample application is organized into logical sections:

1. **Global State** - Player instance, script references, and timers
2. **Constants & Enums** - PlayerState and StreamStatus mappings for readable status displays
3. **Utility Functions** - Logging, status updates, and control state management
4. **Player Lifecycle** - Start, stop, and event handler registration
5. **Feature Controls** - Playback, PTZ, digital zoom, dewarping, timeline, and advanced features
6. **Event Listeners** - DOM event bindings for all UI controls

### Key Implementation Patterns

**Event Handler Registration**
All event handlers must be registered **before** calling `player.start()`:

```javascript
// Register handlers first
player.onErrorStateRaised.register((error) => { /* ... */ });
player.onFrameRendered.register((time) => { /* ... */ });
// ... other handlers

// Then start the player
await player.start(cameraId, mediaGatewayUrl, getToken);
```

**Token Retrieval Function**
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

**Proper Cleanup**
Always stop and dispose of the player when done:

```javascript
player.stop();
player.dispose();
player = null;
```

## See Also

- [Genetec Web Player Developer Guide](Genetec-Web-Player-Developer-Guide) - Comprehensive guide to GWP features
- [GWP API Reference](GWP-API-Reference) - Complete API documentation
- [GWP Multiplexing Sample](GWP-Multiplexing-Sample) - Multi-camera grid demo with shared WebSocket
- [Media Gateway Developer Guide](Media-Gateway-Developer-Guide) - Setting up Media Gateway
