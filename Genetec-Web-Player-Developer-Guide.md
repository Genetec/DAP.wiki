# Genetec Web Player Developer Guide

## Overview

The **Genetec Web Player (GWP)** is a JavaScript/TypeScript library designed to embed live and playback video streams from Genetec Security Center™ into custom web applications. It offers advanced video streaming capabilities using WebSockets and Media Source Extensions, providing an easy-to-use API while abstracting the complexities of managing streams, codecs, and security.

This guide provides detailed instructions for integrating the GWP into your application, including setup, authentication, and usage examples for advanced features like PTZ control, timeline management, and diagnostics.

----------

## 2. Architecture

- **Client:**  
  - GWP runs in the browser, using WebSockets and Media Source Extensions for streaming.
  - All video/audio decoding is handled by the browser, leveraging hardware acceleration when available.

- **Server:**  
  - The **Media Gateway** role in Security Center streams video/audio and handles transcoding if needed.
  - The web server hosting your application must be able to reach the Media Gateway.

- **Authentication:**  
  - Uses Security Center users for secure token retrieval.
  - All user privileges are enforced by the Media Gateway.

- **Data Flow:**  
  1. Browser (GWP) establishes a secure WebSocket (WSS) to the Media Gateway.
  2. Token retrieval is handled via a callback function.
  3. Video/audio streams are delivered directly to the browser.

----------

## Features

-   **Live and Playback Video Streaming:** Access real-time and recorded video feeds.
-   **Audio Support:** Stream AAC audio where supported.
-   **PTZ Camera Control:** Low-latency Pan-Tilt-Zoom control.
-   **Dynamic Stream Selection:** Adaptive resolution and bitrate adjustment based on player size.
-   **Digital Zoom:** Enhance video regions for detailed views.
-   **Fisheye Dewarping:** Correct fisheye distortions for a traditional PTZ-like experience.
-   **Timeline API:** Access bookmarks and motion detection events.
-   **Diagnostics:** Tools for debugging and monitoring.

----------

## Prerequisites

1.  **Media Gateway Role:**
    
    -   The Media Gateway Role must be configured in Security Center.
    -   Open ports 80 and 443 for public access.
    -   Ensure the Media Gateway and GWP library versions are compatible.
2.  **Authentication:**
    
    -   Security Center user credentials.
3.  **Environment Requirements:**
    
    -   Supported Browsers: Chrome, Firefox, Edge, Safari, Internet Explorer 11.
4.  **Camera GUIDs:** Unique identifiers for the cameras you wish to stream.
    

----------

## Security Center Privileges

To use the Genetec Web Player, users must have the appropriate Security Center privileges configured.

**Important:** A local user account with the necessary privileges listed below will work. The user must also have access rights to the partition where the camera is located.

### Required Privileges

These privileges are required for all GWP applications:

#### Application Privileges

-   **Log on using the SDK:** Allows the user to run SDK applications and authenticate with the Media Gateway.

#### Administrative Privileges - Physical Entities

-   **View camera properties:** Allows the user to view camera configurations.

#### Web App Privileges

-   **Live hit monitoring:** Allows the user to open the Live hit monitoring task in the Web App.

### Optional Privileges (Feature-Specific)

These privileges are only required if your application uses the corresponding features:

#### Action Privileges - Cameras

-   **View live video:** Required to view live video streams from cameras (when using `playLive()`).
-   **View playback:** Required to view recorded/playback video from cameras (when using `seek()` or playback features).

#### PTZ Motor Privileges (under View live video)

For PTZ camera control functionality, the following table maps GWP PTZ methods to their required Security Center privileges:

| GWP PTZ Method(s) | Required Privilege | Description |
|-------------------|-------------------|-------------|
| `startPanTilt()`, `stopPanTilt()`, `startZoom()`, `stopZoom()`, `stop()`, `goHome()` | **Perform basic operations** | Allows basic PTZ operations (pan, tilt, zoom, and stop movements) |
| `goToPreset(preset)` | **Use presets** | Allows the user to move the camera to preset positions |
| `runPattern(pattern)` | **Use patterns** | Allows the user to run camera movement patterns |
| `lock()`, `unlock()` | **Lock PTZ** | Allows the user to lock and unlock PTZ controls |
| `startFocus()`, `stopFocus()`, `startIris()`, `stopIris()` | **Change focus and iris settings** | Allows the user to adjust camera focus and iris settings |

**Note:** PTZ privileges are hierarchical. The parent privilege "View live video" must be granted before any PTZ motor privileges can take effect.

----------

**Configuration Note:** All privileges can be configured in Security Center Config Tool under User Management. Ensure that users or user groups are granted the necessary privileges and have access rights to the partitions containing the cameras they need to access.

----------

## Installation

### 1. Add GWP to Your Project

The GWP library can be included in two ways:

#### Using a Script Tag

```html
<script src="https://<MediaGatewayAddress>/media/v2/files/gwp.js"></script>
```

#### Using a CommonJS Module

```javascript
const gwp = require('<MediaGatewayAddress>/media/v2/files/gwp');
```

**Important:** It is strongly recommended to load the GWP library directly from your Media Gateway server using the URLs shown above. Each Security Center version includes a specific `gwp.js` file designed for that version. While you can download and cache the `gwp.js` file separately, this approach is not recommended as using a mismatched GWP version (e.g., an older `gwp.js` with a newer Security Center version) may result in compatibility issues, broken functionality, or unexpected behavior. Always ensure the GWP library version matches your Media Gateway version.

### 2. Verify Version Compatibility

Ensure the GWP library version matches the Media Gateway version. To retrieve the version:

```javascript
console.log(gwp.version);
```

The version displayed should match your Security Center/Media Gateway version to ensure full compatibility.

----------

## Authentication

### Token-Based Authentication

To connect to the Media Gateway and stream video, the GWP requires a security token. This token is obtained by authenticating with Security Center user credentials (username, password, and SDK certificate). The token contains all Security Center user privileges, which are enforced by the Media Gateway. Only users with the correct Security Center permissions (such as "Log on using the SDK" and "View live video") can retrieve tokens and access video streams.

#### Obtaining a Token

Tokens can be obtained via the Media Gateway's `/v2/token/{cameraId}` endpoint.

**API Endpoint:**

```
GET /v2/token/{cameraId}
```

**Headers:**

-   `Authorization: Basic <Base64(username;sdkCertificate:password)>`

**Example:**

```javascript
const getTokenFct = async (cameraId) => {
    const response = await fetch(`${mediaGatewayEndpoint}/v2/token/${cameraId}`, {
        credentials: 'include',
        headers: {
            'Authorization': `Basic ${btoa(username + ";" + sdkCertificate + ":" + password)}`
        }
    });

    if (!response.ok) {
        throw new Error(`Failed to fetch token: ${response.statusText}`);
    }

    return await response.text();
};
```

#### Important Note

-   **Do Not Hardcode Credentials:** Use server-side logic to fetch tokens securely. The recommended approach is for your backend to handle token requests using Security Center user credentials, then pass the token to the browser.

**Summary:**  
- GWP relies on Security Center users for authentication and token retrieval.
- The token is what authorizes and scopes access to video streams.
- All user privileges are enforced by the Media Gateway based on the Security Center user account used for token generation.

----------

## Creating and Managing the Player

### 1. Instantiating the Player

Create a player instance by embedding it in a `div` element on your webpage:

```javascript
const divContainer = document.getElementById('playerContainer');
const webPlayer = gwp.buildPlayer(divContainer);
```

### 2. Starting the Player

To connect the player to a camera:

```javascript
await webPlayer.start(cameraGuid, mediaGatewayEndpoint, getTokenFct);
```

**Parameters:**

-   `cameraGuid`: The unique identifier of the camera.
-   `mediaGatewayEndpoint`: The Media Gateway’s public address.
-   `getTokenFct`: A callback function returning a token.

### 3. Playing a Live Stream

```javascript
webPlayer.playLive();
```

### 4. Playback Controls

**Seek to a Specific Time:**

```javascript
webPlayer.seek(new Date('2023-12-24T10:00:00Z'));
```

**Pause and Resume:**

```javascript
webPlayer.pause();
webPlayer.resume();
```

**Adjust Playback Speed:**

```javascript
webPlayer.setPlaySpeed(2); // Fast-forward at 2x speed
```

### 5. Stopping and Disposing the Player

**Stop the Stream:**

```javascript
webPlayer.stop();
```

**Dispose the Player:**

```javascript
webPlayer.dispose();
```

This frees up resources and removes the player from the DOM.

----------

## Error Handling

### Overview

The GWP provides error events to help you handle issues such as network problems, invalid tokens, permission errors, or server outages. Proper error handling improves user experience and aids in troubleshooting.

### Listening for Errors

The player provides the `onErrorStateRaised` event that fires when an error occurs. Always register an error handler:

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

### Error Event Structure

The `ErrorStatusEvent` object contains:

-   **errorCode** (number): The error code from the `ErrorCode` enum
-   **value** (string): Textual description of the error (not localized)
-   **isFatal** (boolean): Indicates whether the error stops the player

### Error Codes

The GWP uses the following error codes (from the `ErrorCode` enum):

| Error Code | Value | Description | Suggested Action |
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
| `DeniedByServer` | 23 | Server rejected the request | Check permissions and configuration |
| `NoTranscodingAllowed` | 24 | Transcoding is prevented | Check Media Gateway configuration |
| `ForbiddenTransformation` | 32 | Stream transformation requires transcoding | Adjust stream settings or enable transcoding |
| `CloudPlaybackFailure` | 33 | Unable to play from cloud | Check cloud configuration |
| `UnsupportedOmnicastFederationRole` | 34 | Omnicast Federation Role not supported | Check federation configuration |
| `UpdateSessionError` | 1000 | Invalid stream state | Restart player session |

### Example: Handling Common Errors

```javascript
webPlayer.onErrorStateRaised.register((error) => {
    switch (error.errorCode) {
        case 16: // InsufficientPrivilege
            displayError('Access denied. You do not have permission to view this camera. Please contact your administrator.');
            break;

        case 2: // ConnectionLost
        case 4: // ConnectionFailed
            displayError('Network connection lost. Attempting to reconnect...');
            // Optionally implement retry logic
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

### Monitoring Connection Status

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

----------

## Advanced Features

### PTZ Control: Real-World Use Case

Consider a large retail store using PTZ cameras to monitor different sections. A user can program the PTZ to focus on high-traffic areas during peak hours and adjust manually when suspicious activity is detected:

```javascript
// Move the camera to monitor entrance
const ptz = webPlayer.ptzControl;
ptz.goToPreset(1); // Preset 1 is configured for the main entrance

// Follow a suspicious individual
ptz.startPanTilt(0.3, -0.2); // Pan right and tilt down
setTimeout(() => ptz.stopPanTilt(), 5000); // Stop after 5 seconds

// Zoom in for a closer look
ptz.startZoom(0.5); // Slowly zoom in
setTimeout(() => ptz.stopZoom(), 3000); // Stop after 3 seconds
```

### Timeline API: Real-World Use Case

A security operator in a corporate setting may want to review past events, such as motion detection in restricted areas:

```javascript
// Set a timeline range to view activity during the night shift
webPlayer.setTimelineRange(new Date('2023-12-23T22:00:00Z'), new Date('2023-12-24T06:00:00Z'));

// Display bookmarks and motion detection events
webPlayer.onTimelineContentUpdated.register(({ events }) => {
    events.forEach(event => {
        if (event.kind === 1) { // Bookmark
            console.log(`Bookmark: ${event.details} at ${event.time}`);
        } else if (event.kind === 0) { // Recording sequence
            console.log(`Motion detected: starts at ${event.time} for ${event.duration}s`);
        }
    });
});
```

### PTZ Control

The GWP supports Pan-Tilt-Zoom (PTZ) control for compatible cameras.

```javascript
const ptz = webPlayer.ptzControl;
ptz.startPanTilt(0.5, 0.3);  // Start panning and tilting
ptz.stopPanTilt();          // Stop movement
ptz.startZoom(1);           // Zoom in
ptz.stopZoom();             // Stop zooming
ptz.goToPreset(1);          // Move to a preset position
```

### Timeline API

The Timeline API allows you to manage and display playback metadata, such as bookmarks and motion events.

**Set Timeline Range:**

```javascript
webPlayer.setTimelineRange(new Date('2023-12-24T00:00:00Z'), new Date('2023-12-25T00:00:00Z'));
```

**Handle Timeline Updates:**

```javascript
webPlayer.onTimelineContentUpdated.register(({ events }) => {
    console.log('Timeline updated:', events);
});
```

### Digital Zoom

Enable and control digital zoom:

```javascript
const zoom = webPlayer.digitalZoomControl;
zoom.goTo(0.5, 0.5, 2);  // Zoom to the center at 2x
zoom.zoom(3);            // Increase zoom factor
zoom.stop();             // Reset to the full image
```

### Diagnostic Overlay

Toggle diagnostic overlay for troubleshooting:

```javascript
webPlayer.showDebugOverlay();
```

Enable GWP logs:

```javascript
gwp.enableLogs();
```

----------

## Limitations

1.  **Audio:** Only AAC is supported.
2.  **Reverse Playback:** Only smooth for MJPEG streams.
3.  **Digital Zoom and Dewarping:** Limited by camera capabilities and configuration.
4.  **CORS:** Ensure the Media Gateway is configured to accept the web page's origin.

----------

## Cross-Origin Resource Sharing (CORS)

### Overview

Cross-Origin Resource Sharing (CORS) is a security mechanism enforced by web browsers that restricts how resources on a web server can be requested from a different origin. For Genetec Web Player (GWP), proper CORS configuration ensures that web applications can securely communicate with the Media Gateway while preventing unauthorized access.

### Configuring CORS Restrictions

To enforce CORS restrictions, administrators must modify the `MediaGateway.gconfig` file. This file is located in the `ConfigurationFiles` directory on the Media Gateway server. If the file does not exist, it must be created manually in this directory.

#### Location of ConfigurationFiles Directory

Typically, the `ConfigurationFiles` directory is found in:

```
C:\Program Files (x86)\Genetec Security Center X.X\
```

where `X.X` represents the version of Security Center installed on the server.

#### Restricting Access to Specific Domains

To limit CORS access exclusively to specific domains, create or modify the `MediaGateway.gconfig` file and include the following XML structure:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<Configuration>
    <MediaGateway EnforceStrictCrossOrigin="true"/>
</Configuration>
```

This setting prevents other web applications from making requests to the Media Gateway, allowing only official Security Center clients to access it.

#### Defining a Custom Allowed Origins List

For custom web applications that integrate GWP, administrators can specify allowed origins explicitly. To define specific origins, update the `MediaGateway.gconfig` file as follows:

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

In this configuration, only the domains `example1.com`, `example2.com`, and `web.example3.com` can request video streams from the Media Gateway.

----------

## Troubleshooting

This section covers common issues and their solutions when working with the Genetec Web Player.

### Most Common Issues

The following are the most frequently encountered issues by developers:

---

### 1. Browser Blocks Untrusted Certificate (Self-Signed Certificate)

**Symptoms:**
- Browser shows security warning or blocks connection
- "Your connection is not private" or "NET::ERR_CERT_AUTHORITY_INVALID" error
- Unable to load `gwp.js` or connect to Media Gateway
- Console shows certificate errors

**Cause:** The Media Gateway is using a self-signed SSL certificate that the browser doesn't trust.

**Solutions:**

1. **Accept the Certificate in Browser (Development/Testing Only)**
   - Navigate directly to the Media Gateway URL in your browser: `https://<MediaGatewayAddress>`
   - Browser will show security warning
   - Click "Advanced" and "Proceed to [site]" (or similar option depending on browser)
   - This adds a temporary exception for the certificate
   - **Note:** This only works for testing and must be done in each browser/device

2. **Install Valid SSL Certificate (Recommended for Production)**
   - Obtain an SSL certificate from a trusted Certificate Authority (CA)
   - Install the certificate on the Media Gateway server
   - Configure Media Gateway to use the valid certificate
   - This is the recommended approach for production environments

3. **Install Self-Signed Certificate in Operating System (Development)**
   - Export the self-signed certificate from the Media Gateway
   - Install it in the operating system's trusted root certificate store
   - Restart browser after installation
   - More permanent than browser exceptions but still not recommended for production

**Important:** Self-signed certificates should only be used in development/testing environments. Production environments should always use certificates from trusted Certificate Authorities.

---

### 2. 401 Unauthorized - Invalid Credentials, Privileges, or Access Rights

**Symptoms:**
- HTTP 401 Unauthorized error when retrieving token
- Error code 16 (InsufficientPrivilege)
- Video player fails to start or shows permission error
- "Access denied" messages

**Cause:** Authentication failure due to incorrect credentials, missing privileges, or lack of partition access.

**Solutions:**

**A. Check Credentials**
1. Verify username and password are correct
2. Verify SDK certificate string is correct
3. Check Authorization header format: `Basic <Base64(username;sdkCertificate:password)>`
4. Ensure no extra spaces or special characters in credentials
5. Test login in Security Center Config Tool to confirm credentials work

**B. Check Security Center Privileges**

Required privileges for all GWP applications:
1. **"Log on using the SDK"** (Application privileges)
2. **"View camera properties"** (Administrative privileges - Physical entities)
3. **"Live hit monitoring"** (Web App privileges)

Additional privileges depending on features used:
4. For live video: **"View live video"** (Action privileges - Cameras)
5. For playback: **"View playback"** (Action privileges - Cameras)
6. For PTZ: Check PTZ motor privileges (requires "View live video" first)

See the complete [Security Center Privileges](#security-center-privileges) section for details

**C. Check Partition Access Rights**
1. Verify the user has access rights to the partition containing the camera
2. In Security Center Config Tool:
   - Go to User Management
   - Select the user
   - Check "Access rights" tab
   - Ensure the user has access to the camera's partition
3. **Common mistake:** User has all privileges but no partition access

**D. Check Camera Configuration**
1. Verify the camera GUID is correct
2. Ensure the camera exists and is online in Security Center
3. Check that the camera is assigned to a partition the user can access

**Testing Steps:**
```javascript
// Test token retrieval
const testToken = async () => {
    try {
        const response = await fetch(`${mediaGatewayEndpoint}/v2/token/${cameraId}`, {
            credentials: 'include',
            headers: {
                'Authorization': `Basic ${btoa(username + ";" + sdkCertificate + ":" + password)}`
            }
        });

        console.log('Status:', response.status);
        if (response.ok) {
            console.log('Token retrieved successfully');
        } else {
            console.error('Failed:', response.status, response.statusText);
        }
    } catch (error) {
        console.error('Error:', error);
    }
};
```

---

### 3. CORS (Cross-Origin Resource Sharing) Errors

**Symptoms:**
- Browser console shows CORS errors
- "Access to fetch/XMLHttpRequest blocked by CORS policy" error
- "No 'Access-Control-Allow-Origin' header is present"
- Token retrieval or WebSocket connection fails

**Cause:** The Media Gateway is not configured to allow requests from your web application's origin.

**Solutions:**

1. **Configure Media Gateway CORS Settings**

   Modify the `MediaGateway.gconfig` file located in the ConfigurationFiles directory:

   ```
   C:\Program Files (x86)\Genetec Security Center X.X\ConfigurationFiles\MediaGateway.gconfig
   ```

   **Option A: Allow specific origins (Recommended)**
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <Configuration>
       <MediaGateway EnforceStrictCrossOrigin="true">
           <AllowedOrigin Origin="https://yourapp.example.com" />
           <AllowedOrigin Origin="http://localhost:3000" />
       </MediaGateway>
   </Configuration>
   ```

   **Option B: Allow all origins (Development only - NOT recommended for production)**
   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <Configuration>
       <MediaGateway EnforceStrictCrossOrigin="false"/>
   </Configuration>
   ```

2. **Restart the Media Gateway Role** after modifying the configuration file

3. **Verify Your Application's Origin**
   - Origin includes protocol, domain, and port
   - Examples: `https://app.example.com`, `http://localhost:3000`, `https://192.168.1.100:8080`
   - Make sure the exact origin is listed in the configuration

4. **Check for Multiple Origins**
   - If testing from multiple locations (localhost, staging, production), add all origins

**Common CORS Mistakes:**
- Forgetting to restart Media Gateway after config change
- Origin mismatch (e.g., `http` vs `https`, different port numbers)
- Trailing slashes in origin URLs
- Using IP address in code but domain name in CORS config (or vice versa)

See the complete [CORS Configuration](#cross-origin-resource-sharing-cors) section for more details.

---

### 4. GWP.js Version Mismatch

**Symptoms:**
- Unexpected errors or exceptions
- Missing methods or properties
- Features not working as documented
- "undefined is not a function" errors
- Inconsistent behavior

**Cause:** The `gwp.js` file version doesn't match the Media Gateway/Security Center version.

**Solutions:**

1. **Always Load from Media Gateway**

   **Correct approach:**
   ```html
   <script src="https://<MediaGatewayAddress>/media/v2/files/gwp.js"></script>
   ```

   **Incorrect approaches:**
   - ❌ Using a downloaded/cached copy from a different Security Center version
   - ❌ Hosting `gwp.js` on your own server
   - ❌ Loading from a different Media Gateway than you're connecting to

2. **Verify Version Match**
   ```javascript
   // Check GWP version
   console.log('GWP Version:', gwp.version());
   // This should match your Security Center/Media Gateway version
   ```

3. **Clear Browser Cache**
   - Browser may be caching an old version of `gwp.js`
   - Hard refresh: Ctrl+F5 (Windows) or Cmd+Shift+R (Mac)
   - Clear browser cache completely
   - Try in incognito/private browsing mode

4. **Check for Multiple Script Tags**
   - Ensure you're not loading `gwp.js` multiple times
   - Check that no other libraries are loading an older version

5. **After Security Center Upgrade**
   - If Security Center was upgraded, the `gwp.js` file changes automatically
   - Users with cached versions will have mismatches
   - Consider cache-busting strategies:
     ```html
     <script src="https://<MediaGatewayAddress>/media/v2/files/gwp.js?v=5.12"></script>
     ```

**Prevention:**
- Always reference `gwp.js` from the Media Gateway server
- Don't download and host `gwp.js` separately
- Document the Security Center version your application is tested with
- Test thoroughly after Security Center upgrades

See the [Installation](#installation) section for more details.

---

### Using Browser Developer Tools

Enable GWP logs and use browser developer tools to diagnose issues:

```javascript
// Enable detailed GWP logging
gwp.enableLogs(true);
```

**Check the Browser Console:**
1. Open Developer Tools (F12)
2. Go to Console tab
3. Look for error messages, warnings, or GWP logs
4. Note error codes and descriptions

**Check Network Tab:**
1. Open Developer Tools (F12)
2. Go to Network tab
3. Filter for WebSocket connections (WS/WSS)
4. Check for failed requests or CORS errors
5. Verify token retrieval requests succeed

**Check the Debug Overlay:**

```javascript
// Show diagnostic overlay on the player
webPlayer.showDebugOverlay(true);
```

The debug overlay displays real-time information about:
- Connection status
- Stream statistics
- Frame rate and codec information
- Buffering status

### Getting Additional Help

If issues persist after trying the solutions above:

1. **Enable verbose logging:**
   ```javascript
   gwp.enableLogs(true); // Enable intense logging
   ```

2. **Gather diagnostic information:**
   - GWP version: `gwp.version()`
   - Security Center version
   - Browser and OS version
   - Error codes from console
   - Network tab screenshots showing failed requests

3. **Contact Genetec Support** with the diagnostic information

----------

### Additional Debugging Tips

-   **Use Logs:** Enable GWP logs to gather detailed information:

    ```javascript
    gwp.enableLogs();
    ```

-   **Check Network Accessibility:** Ensure the Media Gateway is reachable from your network.
-   **Validate Configuration:** Confirm the Media Gateway role and permissions are properly configured in Security Center.
