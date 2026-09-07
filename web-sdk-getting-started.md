# Getting started with the Security Center Web SDK

This page covers authentication, your first API call, response formats, and Web SDK role setup. For the conceptual model (what the Web SDK is, how sessions work), see [About the Security Center Web SDK](web-sdk-overview).

## Authentication

The Web SDK uses HTTP Basic Authentication with a specific credential format that includes your SDK certificate.

### Authentication format

Every request must include an Authorization header in this format:

```http
Authorization: Basic [Base64-encoded credentials]
```

The credentials before Base64 encoding must follow this format:

```text
username;applicationId:password
```

Where:
- `username`: Security Center user's username.
- `applicationId`: Your SDK certificate's Application ID.
- `password`: Security Center user's password.

### Requirements

Web SDK access requires both an authorized user account and a registered SDK certificate.

#### User account

- Must be a **local Security Center user** (Active Directory users cannot log on to the Web SDK).
- Must have the **Log on using the SDK** privilege enabled.

#### SDK certificate

- Required for all Web SDK connections
- Must be included in your Security Center license
- Application ID must match your environment type:
  - **Development systems**: Use development certificate
  - **Demo/Production systems**: Use production certificate (request via [DAP program](https://www.genetec.com/partners/sdk-dap))

Certificate mismatch: Using a development certificate on a production system, or a production certificate on a development system, always results in HTTP 403 Forbidden errors.

### Step-by-step authentication

1. Obtain your credentials:

    - Username: `apiuser`
    - Password: `mypassword`
    - Application ID: `KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv`

2. Combine into credential string:

    ```text
    apiuser;KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv:mypassword
    ```

3. Base64 encode the string:

    ```text
    YXBpdXNlcjtLeHNEMTF6NzQzSGY1R3E5bXYzKzVla3h6ZW1sQ2lVWGtURlk1YmExTk9HY0xDbUdzdHQybjB6WUU5TnNOaW12Om15cGFzc3dvcmQ=
    ```

4. Include in HTTP header:

    ```http
    Authorization: Basic YXBpdXNlcjtLeHNEMTF6NzQzSGY1R3E5bXYzKzVla3h6ZW1sQ2lVWGtURlk1YmExTk9HY0xDbUdzdHQybjB6WUU5TnNOaW12Om15cGFzc3dvcmQ=
    ```

### Example authentication request

Command-line example:
```bash
curl -X GET "https://server:4590/WebSdk/" \
  -H "Authorization: Basic YXBpdXNlcjtLeHNEMTF6NzQzSGY1R3E5bXYzKzVla3h6ZW1sQ2lVWGtURlk1YmExTk9HY0xDbUdzdHQybjB6WUU5TnNOaW12Om15cGFzc3dvcmQ=" \
  -H "Accept: text/json"
```

> [!IMPORTANT]
> For `POST` or `PUT` requests without a request body, send `Content-Length: 0` or an explicit empty body. Otherwise, some request builders produce a request shape that triggers HTTP 411 `Length Required`.

Example:

```bash
curl -X POST "https://server:4590/WebSdk/action?q=UnlockDoor({door-guid})" \
  -H "Authorization: Basic ..." \
  -H "Accept: text/json" \
  -H "Content-Length: 0"
```

### Security considerations

Two topics affect every Web SDK integration: how credentials are protected in transit, and how sessions are scoped to credentials and instances.

#### Credential protection

- Basic Authentication only Base64-encodes credentials (not encrypted)
- **Always use HTTPS** in production to protect credentials in transit

#### Session security

- Sessions are tied to the `credentials, Application ID, and Web SDK instance` combination
- Multiple applications using the same credentials and connecting to the **same Web SDK instance** will share the same session
- Shared sessions mean shared state and shared settings (like `/creationpartition`)
- Use separate user accounts or different Application IDs when session isolation is needed on the same instance


## Your first API call

This section walks through making your first Web SDK request to verify your setup.

### Test connectivity

The basic API call tests if the Web SDK role is online:

```bash
curl -X GET "https://your-server:4590/WebSdk/" \
  -H "Authorization: Basic [YOUR-ENCODED-CREDENTIALS]" \
  -H "Accept: text/json"
```

Expected response (HTTP 200):
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

Common errors:
- **Connection refused**: Web SDK role is not running, or the firewall is blocking port 4590
- **HTTP 401**: Missing Authorization header or unsupported authentication scheme
- **HTTP 403**: Invalid credentials, malformed `username;applicationId:password` content, user lacks "Log on using the SDK" privilege, or certificate type mismatch

**Having connection or authentication issues?** See the [Troubleshooting Guide](web-sdk-troubleshooting) for detailed solutions.

### Query an entity

Retrieve information about a specific cardholder:

```bash
curl -X GET "https://your-server:4590/WebSdk/entity?q=entity={cardholder-guid},Name,FirstName,LastName,EmailAddress" \
  -H "Authorization: Basic [YOUR-ENCODED-CREDENTIALS]" \
  -H "Accept: text/json"
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "Name": "John Doe",
      "FirstName": "John",
      "LastName": "Doe",
      "EmailAddress": "john.doe@example.com"
    }
  }
}
```

This request demonstrates these Web SDK features:
- Field projection (requesting specific fields)
- Entity querying by GUID
- Session creation (first request creates your session)
- Response format

### Search for entities

Search for all active cardholders whose first name contains "John":

```bash
curl -X GET "https://your-server:4590/WebSdk/report/CardholderConfiguration?q=FirstName=John,FirstNameSearchMode=Contains,AccessStatus@Active,Page=1,PageSize=10" \
  -H "Authorization: Basic [YOUR-ENCODED-CREDENTIALS]" \
  -H "Accept: text/json"
```

Response:
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {"Guid": "12345678-1234-1234-1234-123456789abc"},
      {"Guid": "87654321-4321-4321-4321-cba987654321"}
    ]
  }
}
```

This request demonstrates these Web SDK features:
- Report endpoint usage
- Filtering and search modes
- Pagination
- Returns GUIDs (use with `/entity` endpoint to get full details)

## Response format

All Web SDK responses follow a consistent structure.
The examples below use `Accept: text/json`. Legacy media types such as `application/jsonrequest` use a different response structure.

### Standard response structure

```json
{
  "Rsp": {
    "Status": "Ok|Partial|Fail|TooManyResults",
    "Result": { /* response data or error details */ }
  }
}
```

Status values:

| Status | Description |
|--------|-------------|
| `Ok` | Request completed successfully |
| `Partial` | Request partially succeeded (for example, in a federated system, one server did not respond) |
| `Fail` | Request failed. Check the `Result` object for details |
| `TooManyResults` | Query exceeded the result limit. For entity configuration queries, use pagination to retrieve remaining results. For activity reports, refine your search criteria (narrower time range, more specific filters) or increase `MaximumResultCount` |

> [!IMPORTANT]
> The Web SDK returns HTTP 200 for most requests, including failures. Always check `Rsp.Status` in the response body to determine the actual result of your request. Do not rely solely on the HTTP status code.

Failure response example:

```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "UnableToRetrieveEntity",
      "Message": "Could not get the entity, does it exists? Guid: 00000000-0000-0000-0000-000000000099"
    }
  }
}
```

### Content types

The Web SDK supports both JSON and XML responses. Control the format using the Accept header:

| Accept Header    | Format | Performance | Recommendation |
|-----------------|--------|-------------|----------------|
| `text/json`     | JSON   | **Fastest** | Recommended |
| `application/jsonrequest` | JSON (legacy) | Slower | For legacy compatibility (SC 5.7 and earlier) |
| `text/xml`      | XML    | Slower | When XML required |
| `application/xml` | XML  | Slower | For legacy compatibility |
| `*/*`           | XML    | Slower | Default (not recommended) |

Recommendation: Always use `Accept: text/json` for best performance.

> [!NOTE]
> The legacy JSON media type is `application/jsonrequest`, not `application/json`. If you send `Accept: application/json`, the server can fall back to XML.

## HTTP status codes

The Web SDK uses HTTP status codes primarily for transport-level errors. Business logic errors return HTTP 200 with failure details in the response body.

| Status code | When returned |
|------------|---------------|
| `200 OK` | All successful requests and most business logic failures. Check `Rsp.Status` for actual result |
| `301 Moved Permanently` | `GET /events` redirects to the streaming endpoint. The `Location` header uses `http://{server}:{streaming-port}/{base-uri}/streaming/events/sessionid={session-id}`. |
| `401 Unauthorized` | Missing Authorization header or unsupported authentication scheme |
| `403 Forbidden` | Invalid credentials, malformed `username;applicationId:password` content, user lacks required privileges, certificate type mismatch, or license connection limit exceeded |
| `404 Not Found` | Resource not found (for example, task with unknown type or name) |
| `411 Length Required` | A body-less POST or PUT request that omitted `Content-Length: 0` or an empty body |
| `414 URI Too Long` | Query string exceeds maximum URL length |
| `500 Internal Server Error` | Catastrophic server error (check Web SDK role logs) |

> [!IMPORTANT]
> The Web SDK intentionally returns HTTP 200 for most operations, even failures. This design ensures callers still receive a parseable response body with error details. Always check `Rsp.Status` in the response body to determine success or failure.

## Web SDK role setup

Before using the Web SDK, you need to create an instance of the Web-based SDK role. The Web SDK role is the web API server.

### Procedure

1. From the Config Tool home page, open the **System** task and click the **Roles** view.
2. Click **Add an entity** and select **Web-based SDK**.
3. In the "Creating a role: Web-based SDK" dialog, specify the role information:

   1. Select the **Server** that will host the role.
   2. Click **Next**.
   3. Type the **Entity name**.
   4. Type the **Entity description**.
   5. If you use partitions, select a **Partition** for the role. Partitions are logical groupings used to control the visibility of entities. Only users of the specified partition can view or modify the role.
   6. Click **Next**.
   7. On the Creation summary page, review the information, then click **Create** or **Back** to make changes. After the role is created, Config Tool displays "The operation was successful."
   8. Click **Close**.

### Configuration tabs

You configure the settings of the Web-based SDK role from the **Roles** view of the System task in Security Center Config Tool.

#### Properties tab

Click the **Properties** tab to configure the web API server settings.

- **Port:** This port is used for API requests. The default value is 4590.
- **Streaming port:** This port is used to stream real-time events. The default value is 4591.
- **Base URI:** The base URL used for API requests. The default value is `WebSdk`.
- **Use SSL connection:** When enabled, the web service address uses HTTPS instead of HTTP. Although the label mentions SSL, the Web-based SDK role only supports TLS 1.2 and newer.

#### TLS certificate

The Web SDK uses the same TLS certificate as the Security Center server hosting the role. By default, Security Center installs with a self-signed certificate.

> [!TIP]
> To use a different TLS certificate for the Web SDK without changing the main server certificate, host the Web SDK role on a dedicated expansion server and configure that server with the desired certificate through Server Admin.

##### Self-signed certificate behavior

> [!WARNING]
> If SSL is enabled, the first HTTPS connection attempt will almost certainly fail until the certificate is trusted or verification is explicitly disabled for testing. Read this section before writing any connection code.

Because the default certificate is self-signed, no public Certificate Authority has verified it. Most HTTP libraries and tools reject a server that presents an untrusted certificate, so the connection fails before any data is exchanged.

This is expected behavior. It is not a problem with Security Center. It requires a deliberate configuration step on your side before you can connect.

###### Option 1: Disable certificate verification for testing

Most HTTP libraries and tools expose a way to skip certificate verification. Use this only on a private, isolated network.

curl:

```bash
curl -k https://YOUR-SERVER:4590/WebSdk/
```

Python:

```python
requests.get("https://YOUR-SERVER:4590/WebSdk/", verify=False)
```

C# (.NET):

```csharp
using System.Net.Http;

var handler = new HttpClientHandler();
handler.ServerCertificateCustomValidationCallback = (message, cert, chain, errors) => true;
var client = new HttpClient(handler);
```

Java:

```java
SSLContext sslContext = SSLContext.getInstance("TLS");
sslContext.init(null, new TrustManager[]{new X509TrustManager() {
    public void checkClientTrusted(X509Certificate[] chain, String authType) {}
    public void checkServerTrusted(X509Certificate[] chain, String authType) {}
    public X509Certificate[] getAcceptedIssuers() { return new X509Certificate[0]; }
}}, new SecureRandom());
HttpClient client = HttpClient.newBuilder().sslContext(sslContext).build();
```

Node.js:

```javascript
const https = require("node:https");

https.get("https://YOUR-SERVER:4590/WebSdk/", { rejectUnauthorized: false }, (response) => {
    response.resume();
}).on("error", console.error);
```

> [!NOTE]
> Disabling certificate verification means the calling application does not verify the identity of the server. If your network is exposed to the internet, consider installing the certificate in a trusted store or replacing it with a CA-signed certificate instead.

###### Option 2: Install the Security Center certificate in a trusted store

Export the certificate from the Security Center server and install it in the trusted certificate store on every machine that connects to the Web SDK. Once installed, applications on that machine treat the certificate as trusted and connect without errors.

Installing the certificate on the Security Center server does not make other machines trust it. You must install it on each connecting device, or distribute it through a device management tool.

###### Option 3: Replace the default certificate with a CA-signed certificate

Replace the default self-signed certificate on the Security Center server with one issued by a trusted Certificate Authority. Configure the TLS certificate through Server Admin on the machine hosting the Security Center server. Once you replace the certificate, applications connect without any additional trust override.

###### Common certificate error messages

These errors indicate that the client could not validate the server certificate. Check certificate trust, validity dates, hostname matching, and the certificate chain. Depending on the cause, correct the request hostname, update the client trust configuration, or replace the server certificate.

- `SSL certificate problem: self-signed certificate`
- `SEC_E_UNTRUSTED_ROOT (0x80090325) - The certificate chain was issued by an authority that is not trusted.`
- `The remote certificate is invalid according to the validation procedure`
- `NET::ERR_CERT_AUTHORITY_INVALID`
- `Your connection is not private`

#### Resources tab

Click the **Resources** tab to configure the servers assigned to this role.

- **Servers:** Defines which servers host the Web-based SDK role. You can assign one or more servers to provide failover capability.

### Endpoint format

The configuration values determine the URL that applications use to connect to the Web SDK:

```text
https://{server}:{port}/{base-uri}/
```

- `{server}` is the hostname or IP address of the server hosting the Web SDK role.
- `{port}` is the API port (default **4590**).
- `{base-uri}` is the base URI (default `WebSdk`).

For example:

- Without TLS:
  `http://{server}:4590/WebSdk/`

- With TLS enabled:
  `https://{server}:4590/WebSdk/`

Security recommendation: Always use HTTPS (TLS) in production environments to protect authentication credentials and sensitive data.

> [!NOTE]
> The base URI is required. Requests to `http://server:4590/` without the base URI path return HTTP 404 Not Found.

## SDK connection licensing

Your Security Center license specifies the number of concurrent SDK connections allowed. Security Center counts each unique combination of credentials, Application ID, and Web SDK instance as one connection. Understand this to plan license capacity and stay compliant.

How connections are counted:

Each **unique combination** of credentials, Application ID, and Web SDK instance counts as **one concurrent connection** against your license.

> [!IMPORTANT]
> The same user + Application ID connecting to different Web SDK instances counts as multiple connections.

Example scenarios:

### Scenario 1: Multiple applications, same credentials, same Web SDK instance

```text
Application A: user1 + appID1 → http://server:4590/WebSdk/
Application B: user1 + appID1 → http://server:4590/WebSdk/

Total = 1 connection (shared session)
```

Both applications share the same session.

### Scenario 2: Single application, load balancing across 3 Web SDK instances

```text
user1 + appID1 → http://server1:4590/WebSdk/ = 1 connection
user1 + appID1 → http://server2:4590/WebSdk/ = 1 connection
user1 + appID1 → http://server3:4590/WebSdk/ = 1 connection

Total = 3 connections (separate sessions)
```

Even though you're using the same credentials, each Web SDK instance has its own session.

### Scenario 3: Different users on the same instance

```text
user1 + appID1 → http://server:4590/WebSdk/ = 1 connection
user2 + appID1 → http://server:4590/WebSdk/ = 1 connection

Total = 2 connections (separate sessions)
```

### Scenario 4: Different Application IDs on the same instance

```text
user1 + appID1 → http://server:4590/WebSdk/ = 1 connection
user1 + appID2 → http://server:4590/WebSdk/ = 1 connection

Total = 2 connections (separate sessions)
```

Session and connection comparison:

| Scenario | Sessions | Connections |
|----------|----------|-------------|
| 2 applications, same credentials, same instance | 1 shared | 1 |
| 2 applications, same credentials, different instances | 2 separate | 2 |
| 2 applications, different users, same instance | 2 separate | 2 |
| 2 applications, different Application IDs, same instance | 2 separate | 2 |

License capacity planning:

If your license allows 5 concurrent SDK connections, you can have up to 5 different (user + Application ID + Web SDK instance) combinations connected simultaneously.

Load balancing impact:

When implementing load balancing with multiple Web SDK instances:
- Each instance connected with the same credentials consumes one license connection
- If you load balance across 3 instances with the same user + Application ID, you consume 3 connections
- Plan your license capacity accordingly when deploying multiple Web SDK instances

Connection limit exceeded:

When the license connection limit is reached, new connection attempts will fail with **HTTP 403 Forbidden**.

Example:
- License allows 5 concurrent connections
- 5 connections are currently active
- A 6th connection attempt returns HTTP 403


## High availability and load balancing

Security Center supports role failover and multiple Web SDK instances for high availability and scalability. However, **your integration is responsible for managing connections** in both scenarios.

### Failover

How failover works:

Role failover is a backup operating mode managed by the Security Center Directory. When you assign multiple servers to a Web SDK role:

1. **Primary server** - The role normally runs on this server
2. **Secondary servers** - Standby servers that can take over if the primary fails
3. **Automatic switchover** - When the primary server goes down (failure or maintenance), the Directory automatically transfers the role to the next available secondary server in the failover list

> [!IMPORTANT]
> Security Center does not automatically redirect your API requests to the failover server. Your integration must detect the connection failure and reconnect to the new active server.

#### Implementation requirements

Your integration must implement:
- Connection retry logic to detect when the primary server is unavailable
- Discovery mechanism to identify which server is currently hosting the active role
- Automatic reconnection to the new active server
- Session re-establishment (re-authentication, re-subscribe to events, and other entities)

### Load balancing

You can scale Web SDK throughput by running multiple Web SDK role instances and distributing requests across them. Security Center does not perform request distribution itself; that responsibility sits in your integration.

#### Multiple Web SDK role instances

For scalability, you can create multiple independent Web-based SDK roles in the same Security Center system:

##### Same server with different ports

- Role 1: `http://server:4590/WebSdk/` (streaming on 4591)
- Role 2: `http://server:4600/WebSdk/` (streaming on 4601)
- Role 3: `http://server:4700/WebSdk/` (streaming on 4701)

##### Different expansion servers

- Role 1: `http://server1:4590/WebSdk/`
- Role 2: `http://server2:4590/WebSdk/`
- Role 3: `http://server3:4590/WebSdk/`

##### Combination of both

- Role 1: `http://server1:4590/WebSdk/` (streaming on 4591)
- Role 2: `http://server1:4600/WebSdk/` (streaming on 4601)
- Role 3: `http://server2:4590/WebSdk/`

Each Web SDK role on the same server needs its own API port and its own streaming port. The default streaming port is `4591`, so assigning another role's API port to `4591` conflicts with Role 1's default streaming listener.

> [!IMPORTANT]
> Security Center does not automatically distribute or load balance requests across multiple Web SDK roles. Each role is completely independent. Your integration must decide which Web SDK role instance to connect to, distribute requests across multiple instances if needed, implement its own load balancing strategy, and manage separate sessions for each role instance.

### Failover and load balancing responsibilities

Use this comparison to separate what Security Center handles for you from what your integration must handle.

| Feature | What Security Center Does | What Your Integration Must Do |
|---------|--------------------------|--------------------------|
| **Failover** | Directory automatically switches role to secondary server when primary fails | Detect connection failure, discover new active server, reconnect, and re-authenticate |
| **Load Balancing** | Nothing - each Web SDK role is independent | Choose which role instance to connect to, distribute requests, implement load balancing strategy |

Security Center provides the infrastructure (failover mechanism, multiple role support), but **your integration is responsible for all connection management and request distribution logic**.

## Rate limiting

The Web SDK does not implement rate limiting. Your request throughput is limited only by:
- Network bandwidth
- Web SDK server resources (CPU, memory)
- Security Center Directory capacity

## Tools and resources

Use these resources when you want working requests or a fast way to validate your setup.

### Postman collection

A Postman collection with example requests is available for the Web SDK endpoints.

For complete request examples, see the [Security Center Web SDK collection on Postman](https://documenter.getpostman.com/view/26277955/2s9YeK5VtN).

Before sending a request, configure the collection variables for the Security Center system that hosts the Web SDK role.

| Variable | Description | Example |
|---|---|---|
| `scheme` | The connection protocol used by the Web SDK role. Use `http` or `https`. | `https` |
| `host` | The IP address or hostname of the Security Center server or expansion server that hosts the Web SDK role. | `192.0.2.10` |
| `port` | The port configured for the Web SDK role. | `4590` |
| `baseUrl` | The Web SDK URL path. | `webSdk` |
| `url` | The base URL used by the collection requests. The collection composes this value from `scheme`, `host`, `port`, and `baseUrl`. | `{{scheme}}://{{host}}:{{port}}/{{baseUrl}}` |
| `accept` | The response format requested by the collection. | `text/json` |
| `username` | The local Security Center username used to connect to the Web SDK. | `YOUR_USERNAME` |
| `password` | The password for the Security Center user. | `YOUR_PASSWORD` |
| `applicationID` | The Application ID from the SDK certificate used for the connection. | `YOUR_APPLICATION_ID` |

> [!NOTE]
> If the Web SDK role runs on an expansion server, set `host` to the expansion server's IP address or hostname. Use the Security Center server address only when that server hosts the Web SDK role.

The collection includes:
- Pre-configured authentication
- Examples for all endpoint categories
- Request templates you can customize

### Testing tools

- **Postman**: full-featured API tool with collection support.
- **curl**: command-line testing and scripting.

## See also

- [About the Security Center Web SDK](web-sdk-overview): Web SDK conceptual model, architecture, and session lifecycle.
- [Web SDK reference](web-sdk-reference): Well-known GUIDs, card format identifiers, and enumerations.
- [The /entity endpoint](web-sdk-entity-operations): The `/entity` endpoint and shared `q=` query syntax.
- [Monitoring events and alarms](web-sdk-events-and-alarms): Event subscriptions, real-time streaming, and alarm operations.
- [Referencing entities](web-sdk-referencing-entities): Entity discovery, search, and parameter formats.
- [Optimizing Web SDK performance](web-sdk-performance-guide): Optimizing Web SDK performance.
