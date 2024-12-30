### How to access RTSP video streams
The URI format used for accessing live or playback streams via the Media Gateway is structured as follows:
```
rtsp://<username>:<password>@<authority>:<port>/<cameraId>/<stream>?<parameters>
```

- **username:** Optional. Security Center user credential.
- **password:** Optional. Corresponding password for the username.
- **authority:** The Media Gateway server IP or hostname.
- **port:** The port number configured for the Media Gateway (default: 654).
- **cameraId:** A unique identifier for the camera.
- **stream:** Specifies the stream type: `live`, `playback`, or other configured streams.
- **parameters:** Optional. Used for specifying playback options such as time range.

#### Supported Parameters

- **range:** Specifies the playback time range. Uses the `clock` format for absolute time-based range.

#### Examples

#### Live Streaming
For live streaming, the URI does not require parameters:
```
rtsp://<authority>/<cameraId>/live
```
Example:
```
rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/live
```

#### Playback Streaming
Playback streaming (last five minutes)
```
rtsp://<authority>/<cameraId>/playback
```

Playback streaming from a specific time
```
rtsp://<authority>/<cameraId>/playback?range=clock=<start>
```

- **start:** UTC timestamp indicating the start of the playback range (format: YYYYMMDDTHHMMSSZ).

Example for playback from a specific time
```
rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/playback?range=clock=20211208T083000Z
```

#### Ability to control the speed of the RTSP playback stream using the Scale Header

The Scale header in RTSP is used to control the playback speed of the media stream. It specifies a ratio indicating the speed at which the media should be played relative to its normal speed.

- Values for `scale` include positive numbers (for forward playback) and negative numbers (for reverse playback).
- A value of `0` is invalid.
- Reverse playback is limited to keyframes only.
- All speeds greater than 4x are in key-frame only
- Playback of streams recorded at extremely low frame rates (as one frame every minute) will not work.

#### Supported Scale Values
| Reverse           | Forward           |
|-------------------|-------------------|
| -0.125*          | 0.125             |
| -0.25            | 0.25              |
| -0.333           | 0.333             |
| -0.5             | 0.5               |
| -1*              | 1                 |
| -2*              | 2                 |
| -4*              | 4                 |
| -6*              | 6*                |
| -8*              | 8*                |
| -10*             | 10*               |
| -20*             | 20*               |
| -40*             | 40*               |
| -100*            | 100*              |

*Non key frames will be removed from the stream.

#### Example RTSP Command
```
PLAY rtsp://192.168.1.10:654/00000001-0000-babe-0000-00408ca1eb95/playback RTSP/1.0
CSeq: 3
Session: 12345678
Range: clock=20211208T083000Z-20211208T084000Z
Scale: 2
```

#### Other Stream
The Media Gateway may support additional streams such as **Remote**, **HighRes**, and **LowRes** if configured:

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

Ensure that these modes are supported and configured in your system.


### Authentication
The Media Gateway optionally supports authentication. When this feature is enabled, credentials are required to stream video.

---

#### RTSP Authentication
- **User Credentials** The username corresponds to a Security Center user, while the password must be set explicitly for the Media Gateway. 
- **Privilege Requirement**: User must have the **"Log On Using SDK"** privilege in Security Center to authenticate.


#### RTSPS Authentication
- **User Credentials**: RTSPS connections require Security Center credentials (username and password).
- **Privilege Requirement**: User must have the **"Log On Using SDK"** privilege in Security Center to authenticate.

#### Summary
| Feature               | RTSP                          | RTSPS                        |
|-----------------------|-------------------------------|------------------------------|
| **Authentication**    | Optional                     | Optional                     |
| **Credentials Used**  | Custom password for Media Gateway | Security Center credentials  |
| **Encryption**        | None                         | TLS Encryption               |
| **Privilege Required**| "Log On Using SDK" privilege  | "Log On Using SDK" privilege | 