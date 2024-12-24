### Media Gateway Developer Guide

#### **1. Introduction**
   - The Media Gateway (MG) role in Genetec Security Center is responsible for streaming and transcoding video and audio streams to various clients, such as Web Clients, Mobile devices, and third-party RTSP/RTSPS clients.
   - **Key Features**:
     - Support for live and playback video streaming.
     - Hardware-accelerated transcoding for improved performance.
     - Customizable configurations to optimize network and system resources.
   - **Prerequisites**:
     - Genetec Security Center installed and properly configured.
     - Administrative access to the Media Gateway Role and related configuration files.

#### **2. Configuration Files**
   - **MediaGateway.gconfig**:
     - Purpose: Central configuration file for MG-related settings, including video formats, session limits, hardware acceleration, and RTSP/RTSPS settings.
     - Location: `%ProgramFiles(x86)%\Genetec Security Center <version>\ConfigurationFiles`.
     - Steps to Apply Changes:
       1. Modify `MediaGateway.gconfig` using a text editor.
       2. Restart the MG Role or terminate the `Genetec.MediaGateway.exe` process to apply changes.
       3. Confirm the changes using diagnostic commands or logs.
     - Example Settings:
       - **Hardware Acceleration**:
         ```xml
         <MediaGateway UseHardwareAcceleration="true" />
         ```
       - **UDP Reception Port Range**:
         ```xml
         <MediaGateway UpperUdpPortBound="65535" />
         ```
       - **Preferred Video Format**:
         ```xml
         <PreferredVideoFormats>
           <SupportedFormat Video="Mjpeg" />
         </PreferredVideoFormats>
         ```

#### **3. Streaming Protocols**
   - **RTSP and RTSPS**:
     - Supported Codecs:
       - MJPEG
       - MPEG-4 Part 10 (H.264)
       - MPEG-H Part 2 (H.265)
     - URI Building:
       - Live Stream Example:
         ```
         rtsp://<server_ip>:<port>/<cameraId>/live
         ```
       - Playback Stream Example (last 5 minutes):
         ```
         rtsp://<server_ip>:<port>/<cameraId>/playback
         ```
       - Playback with Specified Time Range:
         ```
         rtsp://<server_ip>:<port>/<cameraId>/Playback?range=2021-12-08T08:30:00
         ```
     - Notes:
       - RTSP and RTSPS modes cannot be enabled simultaneously. Separate roles must be created for each protocol.
       - RTSPS requires `Log On using SDK` privilege for Security Center credentials.
   - **Multicast**:
     - The MG server assigns multicast addresses based on its configuration.
     - URI Example:
       ```
       rtsp://<server_ip>:<port>/<cameraId>/Playback?Range=clock=20211208T083000.000Z-20211208T084000.000Z
       ```

#### **4. Web Client Integration**
   - **Audio Streaming**:
     - Only AAC format is supported.
     - Enable audio by adding the following configuration:
       ```xml
       <MediaGateway EnableMarmotAudio="true" />
       ```
   - **Video Settings**:
     - Force MJPEG Transcoding:
       ```xml
       <PreferredVideoFormats>
         <SupportedFormat Video="Mjpeg" />
       </PreferredVideoFormats>
       ```
     - Disable Watermarking to Reduce Resource Usage:
       ```xml
       <MediaGateway DisableVideoWatermarkingServerSide="true" />
       ```

#### **5. Hardware Acceleration**
   - **Purpose**:
     - Leverages GPU resources for transcoding video streams to MJPEG, improving performance.
   - **Configuration**:
     - Enable HWA in `MediaGateway.gconfig`:
       ```xml
       <MediaGateway UseHardwareAcceleration="true" />
       ```
     - Ensure the server hardware supports GPU-based decoding.
   - **Debugging**:
     - Execute the following command from the Server Admin Console:
       ```
       Genetec.Media.Video.Decoding.HardwareManagementService Show Hardware Management Diagnostic
       ```

#### **6. Optimization Settings**
   - **UDP Port Range**:
     - Increase the range to handle more concurrent UDP streams:
       ```xml
       <MediaGateway UpperUdpPortBound="65535" />
       ```
   - **Video Cache Management**:
     - Set a maximum cache size for video buffering:
       ```xml
       <MediaGateway MaximumCacheSizeInGB="4" />
       ```
   - **Performance Counters**:
     - Disable performance counters to improve video call-up time:
       ```xml
       <GeneralSettings.PerformanceCounterSettings Enabled="false" />
       ```

#### **7. Advanced Customizations**
   - **Session Limits**:
     - Restrict live/playback sessions per agent:
       ```xml
       <MediaGateway MaximumLiveSessionCount="50" MaximumPlaybackSessionCount="50" />
       ```
   - **Live Session Sharing**:
     - Disable sharing for isolated testing:
       ```xml
       <MediaGateway DisableLiveSessionSharing="true" />
       ```
   - **RTSP Playback Range**:
     - Extend playback sequence length (default: 5 minutes):
       ```xml
       <MediaGateway RelativeSequenceLength="600" />
       ```

#### **8. Debugging and Troubleshooting**
   - **Common Commands**:
     - Check Role Status:
       ```
       Genetec.Media.Gateway.Role.MediaGatewayRole Role Status
       ```
     - Verify Configurations:
       ```
       Genetec.Media.Gateway.Agent.MediaGatewayAgent Agent Configuration
       ```
   - **Diagnostic Logs**:
     - Collect logs using the Diagnostic Data Collector:
       1. Open Tools > Diagnostic Data Collector.
       2. Select relevant nodes and application data.
       3. Save logs to the default location: `C:\ProgramData\Genetec Security Center 5.X\DiagnosticLogs`.

#### **9. References**
   - **Specifications**:
     - RTSP Documentation: [[RFC 2326](https://www.ietf.org/rfc/rfc2326.txt)](https://www.ietf.org/rfc/rfc2326.txt)
   - **Example Configurations**:
     - Hardware Acceleration:
       ```xml
       <MediaGateway UseHardwareAcceleration="true" />
       ```
     - Playback Sequence Length:
       ```xml
       <MediaGateway RelativeSequenceLength="600" />
       ```
   - **Useful Commands**:
     - Debug Commands:
       ```
       Genetec.Media.Video.Decoding.HardwareManagementService Show Hardware Management Diagnostic
       ```