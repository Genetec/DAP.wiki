## Authentication

#### The Media Gateway optionally supports authentication. When this feature is enabled, credentials are required to stream video.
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