#### Authentication in Media Gateway
The Media Gateway optionally supports authentication. When this feature is enabled, credentials are required to stream video.

---

#### RTSP Authentication
- **User Credentials**: RTSP connections require a username and password when authentication is enabled. The username must correspond to a Security Center user, and the password must be set specifically for the Media Gateway.
- **Password Uniqueness**: RTSP connection passwords differ from the user’s Security Center password. This separation enhances security by isolating RTSP access credentials.
- **Privilege Requirement**: User must have the **"Log On Using SDK"** privilege in Security Center to authenticate.
---

#### RTSPS Authentication
- **Secure Connection**: RTSPS uses Transport Layer Security (TLS) to encrypt communication between the client and the Media Gateway.
- **Authentication Configuration**: RTSPS connections require standard Security Center credentials (username and password).
- **Privilege Requirement**: User must have the **"Log On Using SDK"** privilege in Security Center to authenticate.

---

#### Behavior Summary
| Feature               | RTSP                          | RTSPS                        |
|-----------------------|-------------------------------|------------------------------|
| **Authentication**    | Optional                     | Optional                     |
| **Credentials Used**  | Custom password for Media Gateway | Security Center credentials  |
| **Encryption**        | None                         | TLS Encryption               |
| **Privilege Required**| "Log On Using SDK" privilege  | "Log On Using SDK" privilege | 

---