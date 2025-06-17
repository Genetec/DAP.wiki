
### **How to Access RTSP Video Streams**
The URI format used for accessing live or playback streams via the Media Gateway is structured as follows:

```
rtsp://<username>:<password>@<authority>:<port>/<cameraId>/<stream>?<parameters>
```

- **username:** (Optional) Security Center user credential.
- **password:** (Optional) Password for the username.
- **authority:** The Media Gateway server IP address or hostname.
- **port:** The port number configured for the Media Gateway (default: 654).
- **cameraId:** The GUID (Global Unique Identifier) of the camera.
- **stream:** Specifies the stream type: `live`, `playback`, or any other configured streams (`remote`, `highres`, `lowres`).
- **parameters:** Optional. Used for specifying playback options such as time range.

### **Live Streaming**
For live streaming, the URI does not require parameters:

```
rtsp://<authority>/<cameraId>/live
```

#### **Example:**
```
rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/live
```

Some cameras may support additional streams, such as **Remote**, **High Resolution**, and **Low Resolution**.

- **Remote Stream:**
  ```
  rtsp://<authority>/<cameraId>/remote
  ```
- **High Resolution Stream (HighRes):**
  ```
  rtsp://<authority>/<cameraId>/highres
  ```
- **Low Resolution Stream (LowRes):**
  ```
  rtsp://<authority>/<cameraId>/lowres
  ```

Ensure that these streams are supported and configured in your system.

---

### **Playback Streaming**
Playback allows you to retrieve recorded video streams for a specific time range or from a specific start time.

#### **Supported Parameters**
- **Playback Range:**  
  The playback start time can be specified in two supported ways:

  - **As a URL Parameter** (start time only):  
    The `range` query parameter supports an ISO 8601 format without the `clock=` prefix.  
    ```
    rtsp://<authority>/<cameraId>/playback?range=YYYY-MM-DDTHH:MM:SS
    ```
    Example:  
    ```
    rtsp://10.200.78.109:654/00000001-0000-babe-0000-df7434997b3b/playback?range=2025-06-17T04:17:00
    ```

  - **As a Request Header** (start and optional end time):  
    For full control over the playback range, use the `Range` header in the RTSP `PLAY` request:
    ```
    Range: clock=YYYYMMDDTHHMMSSZ-YYYYMMDDTHHMMSSZ
    ```
    Example:  
    ```
    Range: clock=20250617T041700Z-20250617T042000Z
    ```

> Note: The URL-based `range` parameter accepts **only a single start time** in `YYYY-MM-DDTHH:MM:SS` format.  
> For specifying a full-time range (start and end), use the `Range` header instead.

#### **Configurable Playback Duration**
By default, playback is limited to the last **5 minutes**. However, this duration can be modified by adjusting the **MediaGateway.gconfig** configuration file.

##### **Modifying Playback Duration**
1. **Locate the Configuration File**  
   The `MediaGateway.gconfig` file is typically found in:
   ```
   C:\Program Files (x86)\Genetec Security Center 5.X\ConfigurationFiles\
   ```
   If this file does not exist, create it manually.

2. **Edit the Configuration File**  
   Open the file using a text editor and add or modify:
   ```xml
   <?xml version="1.0" encoding="utf-8"?>
   <configuration>
     <MediaGateway RelativeSequenceLength="600" /> <!-- 600 seconds (10 minutes) -->
   </configuration>
   ```

3. **Apply Changes**  
   - Open **Security Center Config Tool**.
   - Navigate to **Roles > Media Gateway**.
   - **Deactivate** and **Reactivate** the Media Gateway Role.

#### **Playback Examples:**
- **Default Playback of the Last Five Minutes**  
  ```
  rtsp://<authority>/<cameraId>/playback
  ```
- **Playback from a Specific Time**
  ```
  rtsp://<authority>/<cameraId>/playback?range=clock=<start>
  ```
- **Playback with a Defined Time Range**
  ```
  rtsp://<authority>/<cameraId>/playback?range=clock=<start>-<end>
  ```

#### **Example RTSP Command for Playback:**
```
PLAY rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/playback RTSP/1.0
CSeq: 3
Session: 12345678
Range: clock=20211208T083000Z-20211208T084000Z
```

---

## **Control the Speed and Direction Using the Scale Header**

The `Scale` header in RTSP controls the playback speed of the media stream.

#### **Supported Scale Values:**

| Reverse  | Forward |
| -------- | ------- |
| -0.125\* | 0.125   |
| -0.25    | 0.25    |
| -0.333   | 0.333   |
| -0.5     | 0.5     |
| -1\*     | 1       |
| -2\*     | 2       |
| -4\*     | 4       |
| -6\*     | 6\*     |
| -8\*     | 8\*     |
| -10\*    | 10\*    |
| -20\*    | 20\*    |
| -40\*    | 40\*    |
| -100\*   | 100\*   |

\* Non-key frames will be removed from the stream.  

If an unsupported scale value is requested, the Media Gateway will automatically adjust it to the nearest supported value.

#### **Example RTSP Command for Scale:**
```
PLAY rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/playback?range=clock=20211208T083000Z-20211208T084000Z RTSP/1.0
CSeq: 3
Session: 12345678
Scale: 2
```

---

## **Multicast Configuration**
The Media Gateway supports multicast streaming but does not allow clients to specify multicast addresses. Instead, the Media Gateway server **assigns the multicast address based on its configuration**.

---

## **Authentication**
The Media Gateway optionally supports authentication. When enabled, credentials are required to stream video.

### **RTSP Authentication**
- **User Credentials:** The username corresponds to a Security Center user, while the password must be explicitly set for the Media Gateway.
- **Privilege Requirement:** Users must have the **"Log On Using SDK"** privilege in Security Center.

### **RTSPS Authentication**
- **User Credentials:** RTSPS connections require Security Center credentials (username and password).
- **Privilege Requirement:** Users must have the **"Log On Using SDK"** privilege.
- **Encryption:** RTSPS provides TLS encryption.
