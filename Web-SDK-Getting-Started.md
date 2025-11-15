# Getting Started with Security Center Web SDK

The Security Center Web SDK is a REST API that allows applications to interact with Security Center over HTTP. It provides a language-agnostic interface for managing entities, monitoring events, and executing operations within your Security Center system.

## What is the Web SDK?

The Web SDK is a specialized Security Center role that acts as an HTTP API gateway. It allows http clients to interact with Security Center using standard HTTP requests.

**Key capabilities:**
- **Entity management**: Create, read, update, and delete Security Center entities (cameras, doors, cardholders, etc.)
- **Real-time events**: Subscribe to and receive live event streams
- **Report execution**: Query and filter large datasets with pagination support
- **Alarm operations**: Trigger and acknowledge alarms programmatically
- **Custom operations**: Execute actions, macros, and saved tasks

## Architecture Overview

Understanding how the Web SDK works will help you build robust integrations.

### Connection Flow

```
[Your Application] → HTTP/HTTPS → [Web SDK Role] → [Security Center Directory]
       ↓                              ↓                        ↓
  REST API calls              Session Management          Entity Storage
  JSON/XML responses          Entity Cache                Event System
```

**How it works:**

1. **Your application** makes HTTP requests to the Web SDK Role
2. **Web SDK Role** authenticates your requests and creates a session
3. **Session** maintains a connection to Security Center and caches data for performance
4. **Security Center** processes operations and returns results through the Web SDK

**Important:** Your application connects only to the Web SDK Role, not directly to the Security Center Directory server. The Web SDK handles all communication with Security Center on your behalf.

### Sessions Explained

When you make your first authenticated request, the Web SDK creates a **session** for you. This session:

- **Maintains your connection** to Security Center
- **Caches queried entities** in memory for faster subsequent access
- **Tracks subscriptions** to real-time events
- **Persists your context** like creation partition settings

**Session lifecycle:**

| Event | Behavior |
|-------|----------|
| **First request** | Session created, connection established to Security Center |
| **Subsequent requests** | Session reused, cached data returned when available |
| **5 minutes of inactivity** | Session expires and is cleaned up |
| **Any request** | Resets the 5-minute inactivity timer |
| **Event subscription active** | Automatic keep-alive every 1 minute (session never expires) |

**Critical concept:** Settings like `/creationpartition` are session-specific. When your session expires, these settings are lost. Always call `/creationpartition` before operations if your session may have expired.

**Best practices:**
- Keep sessions alive with periodic requests (e.g., `GET /` every 4 minutes)
- Subscribe to events for automatic keep-alive
- One session per application (avoid multiple users per app if possible)
- Handle session expiration gracefully in your code

## Web SDK Role Setup

Before using the Web SDK, you need to create an instance of the Web-based SDK role. The Web SDK role is the web API server.

### Procedure

1. From the Config Tool home page, open the **System** task and click the **Roles** view.
2. Click **Add an entity** and select **Web-based SDK**.
3. In the "Creating a role: Web-based SDK" dialog, specify the role information:

   1. Select the **Server** that will host the role.
   2. Click **Next**.
   3. Enter the **Entity name**.
   4. Enter the **Entity description**.
   5. If you use partitions, select a **Partition** for the role. Partitions are logical groupings used to control the visibility of entities. Only users of the specified partition can view or modify the role.
   6. Click **Next**.
   7. On the Creation summary page, review the information and then click **Create** or **Back** to make changes. The following message is displayed after creating the Web-based SDK role: *The operation was successful.*
   8. Click **Close**.

### Configuration tabs

You configure the settings of the Web-based SDK role from the **Roles** view of the System task in Security Center Config Tool.

#### Properties tab

Click the **Properties** tab to configure the web API server settings.

* **Port:** This port is used for API requests. The default value is 4590.
* **Streaming port:** This port is used to stream real-time events. The default value is 4591.
* **Base URI:** The base URL used for API requests. The default value is `WebSdk`.
* **Use SSL connection:** When enabled, the web service address uses HTTPS instead of HTTP. Although the label mentions SSL, the Web-based SDK role only supports TLS 1.2 and 1.3.

### Endpoint format

The configuration values determine the URL that applications use to connect to the Web SDK:

```
https://<server>:<port>/<baseURI>/
```

* `<server>` is the hostname or IP address of the server hosting the Web-based SDK role.
* `<port>` is the API port (default **4590**).
* `<baseURI>` is the Base URI (default `WebSdk`).

For example:

* Without TLS:
  `http://<server>:4590/WebSdk/`

* With TLS enabled:
  `https://<server>:4590/WebSdk/`

**Security recommendation:** Always use HTTPS (TLS) in production environments to protect authentication credentials and sensitive data.

### Resources tab

Click the **Resources** tab to configure the servers assigned to this role.

* **Servers:** Defines which servers host the Web-based SDK role. Assigning a single server means the role runs only on that machine, and the service becomes unavailable if that server goes offline. Assigning multiple servers enables failover: if the active server goes down, another assigned server can automatically take over hosting the role. This improves availability and resilience.

It is important to understand the limits of this mechanism. Failover does not provide automatic load balancing or request redirection. If the role fails over, client applications must reconnect to the new active server. Security Center does not distribute incoming Web SDK requests across multiple servers in parallel.

For scalability, you can create multiple Web-based SDK roles in the same system. Each role can be hosted on different servers and use different port numbers. This approach lets you handle higher volumes of API requests by spreading them across roles, but each role remains independent. Client application must connect to the correct role and port.

**Best practices:** Use failover when you want resilience in case of a server outage. Use multiple Web-based SDK roles when you need scalability to handle a higher volume of requests. Do not expect Security Center to balance requests automatically across servers; applications must be directed to the correct role and port.

## Authentication

The Web SDK uses HTTP Basic Authentication with a specific credential format that includes your SDK certificate.

### Authentication Format

Every request must include an Authorization header with the following format:

```
Authorization: Basic [Base64-encoded credentials]
```

The credentials before Base64 encoding must follow this format:

```
username;applicationId:password
```

Where:
- `username` = Security Center user's username
- `applicationId` = Your SDK certificate's Application ID
- `password` = Security Center user's password

### Requirements

**User account:**
- Must be a **local Security Center user** (Active Directory users cannot log on to the Web SDK)
- Must have the **"Log on using the SDK"** privilege enabled

**SDK certificate:**
- Required for all Web SDK connections
- Must be included in your Security Center license
- Application ID must match your environment type:
  - **Development systems**: Use development certificate
  - **Demo/Production systems**: Use production certificate (request via [DAP program](https://www.genetec.com/partners/sdk-dap))

**Certificate mismatch:** Using a development certificate on a production system (or vice versa) will always result in HTTP 403 Forbidden errors.

### Step-by-Step Authentication

**1. Obtain your credentials:**
- Username: `apiuser`
- Password: `mypassword`
- Application ID: `KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv`

**2. Combine into credential string:**
```
apiuser;KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv:mypassword
```

**3. Base64 encode the string:**
```
YXBpdXNlcjtLeHNEMTF6NzQzSGY1R3E5bXYzKzVla3h6ZW1sQ2lVWGtURlk1YmExTk9HY0xDbUdzdHQybjB6WUU5TnNOaW12Om15cGFzc3dvcmQ=
```

**4. Include in HTTP header:**
```
Authorization: Basic YXBpdXNlcjtLeHNEMTF6NzQzSGY1R3E5bXYzKzVla3h6ZW1sQ2lVWGtURlk1YmExTk9HY0xDbUdzdHQybjB6WUU5TnNOaW12Om15cGFzc3dvcmQ=
```

### Example Authentication Requests

**Using curl:**
```bash
curl -X GET "https://server:4590/WebSdk/" \
  -H "Authorization: Basic YXBpdXNlcjtLeHNEMTF6NzQzSGY1R3E5bXYzKzVla3h6ZW1sQ2lVWGtURlk1YmExTk9HY0xDbUdzdHQybjB6WUU5TnNOaW12Om15cGFzc3dvcmQ=" \
  -H "Accept: text/json"
```

**Using Python:**
```python
import requests
import base64

# Your credentials
username = "apiuser"
app_id = "KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv"
password = "mypassword"

# Combine and encode
credentials = f"{username};{app_id}:{password}"
encoded = base64.b64encode(credentials.encode()).decode()

# Make request
headers = {
    "Authorization": f"Basic {encoded}",
    "Accept": "text/json"
}

response = requests.get("https://server:4590/WebSdk/", headers=headers)
print(response.status_code)  # Should be 200
```

**Using JavaScript (Node.js):**
```javascript
const axios = require('axios');

const username = 'apiuser';
const appId = 'KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv';
const password = 'mypassword';

const credentials = Buffer.from(`${username};${appId}:${password}`).toString('base64');

axios.get('https://server:4590/WebSdk/', {
  headers: {
    'Authorization': `Basic ${credentials}`,
    'Accept': 'text/json'
  }
}).then(response => {
  console.log(response.status); // Should be 200
});
```

### Security Considerations

**Credential protection:**
- Basic Authentication only Base64-encodes credentials (not encrypted)
- **Always use HTTPS** in production to protect credentials in transit
- Never log or expose credentials in client-side code
- Store credentials securely (environment variables, secret management systems)

**Session security:**
- Sessions are tied to username + application ID combination
- Multiple applications sharing credentials will share the same session
- Use separate user accounts for different applications when isolation is needed

## Your First API Call

Let's walk through making your first Web SDK request to verify your setup.

### Step 1: Test Connectivity

The simplest API call tests if the Web SDK role is online:

```bash
curl -X GET "https://your-server:4590/WebSdk/" \
  -H "Authorization: Basic [your-encoded-credentials]" \
  -H "Accept: text/json"
```

**Expected response (HTTP 200):**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

**Common errors:**
- **Connection refused**: Web SDK role is not running or firewall blocking port 4590
- **HTTP 401**: Invalid credentials or incorrect Base64 encoding
- **HTTP 403**: User lacks "Log on using the SDK" privilege, or certificate type mismatch

### Step 2: Query an Entity

Let's retrieve information about a specific cardholder:

```bash
curl -X GET "https://your-server:4590/WebSdk/entity?q=entity={cardholder-guid},Name,FirstName,LastName,EmailAddress" \
  -H "Authorization: Basic [your-encoded-credentials]" \
  -H "Accept: text/json"
```

**Response:**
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

**What this demonstrates:**
- Field projection (requesting specific fields)
- Entity querying by GUID
- Session creation (first request creates your session)
- Response format

### Step 3: Search for Entities

Search for all active cardholders whose first name contains "John":

```bash
curl -X GET "https://your-server:4590/WebSdk/report/CardholderConfiguration?q=FirstName=John,FirstNameSearchMode=Contains,AccessStatus@Active,Page=1,PageSize=10" \
  -H "Authorization: Basic [your-encoded-credentials]" \
  -H "Accept: text/json"
```

**Response:**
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

**What this demonstrates:**
- Report endpoint usage
- Filtering and search modes
- Pagination
- Returns GUIDs (use with `/entity` endpoint to get full details)

## Response Format

All Web SDK responses follow a consistent structure.

### Standard Response Structure

```json
{
  "Rsp": {
    "Status": "Ok|Fail|TooManyResults",
    "Result": { /* response data */ },
    "Message": "Optional error description"
  }
}
```

**Status values:**
- `Ok` - Request succeeded
- `Fail` - Request failed (check ErrorMessage)
- `TooManyResults` - Query returned more than PageSize results (pagination available)

### Content Types

The Web SDK supports both JSON and XML responses. Control the format using the Accept header:

| Accept Header    | Format | Performance | Recommendation |
|-----------------|--------|-------------|----------------|
| `text/json`     | JSON   | **Fastest** | ✅ **Use this** |
| `application/json` | JSON | Slower | For legacy compatibility (SC 5.7 and earlier) |
| `text/xml`      | XML    | Slower | When XML required |
| `application/xml` | XML  | Slower | For legacy compatibility |
| `*/*`           | XML    | Slower | Default (not recommended) |

**Recommendation:** Always use `Accept: text/json` for best performance.

## HTTP Status Codes

The Web SDK uses standard HTTP status codes:

| Status Code | Description |
|------------|-------------|
| **200 OK** | Request succeeded. Note: Even if the operation encounters an error, HTTP status is 200; check `Rsp.Status` field |
| **401 Unauthorized** | Invalid credentials, missing Authorization header, or incorrect format |
| **403 Forbidden** | Authentication succeeded but user lacks required privileges or certificate type mismatch |
| **414 URI Too Long** | Query string exceeds maximum URL length |
| **500 Internal Server Error** | Unexpected server error (check Web SDK role logs) |

**Important:** Operational errors return HTTP 200 with `Rsp.Status = "Fail"`. Always check the response body, not just HTTP status.

## Rate Limiting

The Web SDK does not implement rate limiting. Your request throughput is limited only by:
- Network bandwidth
- Web SDK server resources (CPU, memory)
- Security Center Directory capacity

**Recommendations:**
- Use batch operations to reduce request count
- Monitor server resource usage
- Scale horizontally with multiple Web SDK roles if needed

## Tools and Resources

### Postman Collection

We provide a comprehensive Postman collection with example requests for all Web SDK endpoints:

**Documentation:** https://documenter.getpostman.com/view/26277955/2s9YeK5VtN

The collection includes:
- Pre-configured authentication
- Examples for all endpoint categories
- Request templates you can customize
- Collection variables for easy configuration

### Testing Tools

**Recommended tools:**
- **Postman** - Full-featured API client with collection support
- **curl** - Command-line testing and scripting

### Next Steps

Now that you understand the basics, explore these topics:

- **[Entity Operations](Web-SDK-Entity-Operations.md)** - CRUD operations, batch updates, multi-value fields
- **[Events and Alarms](Web-SDK-Events-and-Alarms.md)** - Real-time event streaming and alarm monitoring
- **[Entity Reference](Web-SDK-Entity-Reference.md)** - Complete entity type and property documentation
- **[Performance Guide](Web-SDK-Performance-Guide.md)** - Optimization strategies and caching
- **[Troubleshooting](Web-SDK-Troubleshooting.md)** - Common issues and solutions

## Web SDK Endpoint Reference

The Security Center Web SDK provides multiple endpoint categories for different operations. This reference shows all available endpoints organized by functional area.

### Entity Endpoints

| Endpoint              | Method   | Purpose                                  |
| --------------------- | -------- | ---------------------------------------- |
| `/entity/exists/{id}` | GET      | Check if entity exists                   |
| `/entity/{id}`        | GET      | Get complete entity data                 |
| `/entity/basic/{id}`  | GET      | Get basic entity properties only         |
| `/entity?q={query}`   | GET/POST | Read, create, update and execute actions |
| `/entity/{id}`        | DELETE   | Delete entity                            |

### Events Endpoints

| Endpoint                                                        | Method | Purpose                         |
| --------------------------------------------------------------- | ------ | ------------------------------- |
| `/events`                                                       | GET    | Open event streaming connection |
| `/events/subscribe?q={query}`                                   | GET    | Subscribe to events             |
| `/events/subscribed`                                            | GET    | List current subscriptions      |
| `/events/unsubscribe?q={query}`                                 | GET    | Unsubscribe from events         |
| `/events/closeconnection/{connectionId}`                        | POST   | Close streaming connection      |
| `/events/RaiseEvent/{eventType}/{entityId}`                     | POST   | Raise system event              |
| `/events/RaiseCustomEvent/{customEventId}/{entityId}/{message}` | POST   | Raise custom event              |
| `/events/alarmMonitoring/{onOrOff}`                             | POST   | Toggle alarm monitoring         |

### Alarm Endpoints

| Endpoint           | Method | Purpose                                   |
| ------------------ | ------ | ----------------------------------------- |
| `/alarm?q={query}` | GET    | Trigger alarms, acknowledge, check status |
| `/activealarms`    | GET    | Get list of active alarms                 |

### Report Endpoints

| Endpoint                         | Method | Purpose                      |
| -------------------------------- | ------ | ---------------------------- |
| `/report/{reportType}?q={query}` | GET    | Execute reports with filters |

### Task Operations

| Endpoint                                       | Method | Purpose                    |
| ---------------------------------------------- | ------ | -------------------------- |
| `/tasks/public`                                | GET    | Get public saved tasks     |
| `/tasks/private`                               | GET    | Get private saved tasks    |
| `/tasks/execute/{guid}`                        | POST   | Execute saved task by GUID |
| `/tasks/public/execute/{taskType}/{taskName}`  | POST   | Execute public saved task  |
| `/tasks/private/execute/{taskType}/{taskName}` | POST   | Execute private saved task |

### Action Endpoints

| Endpoint            | Method | Purpose                           |
| ------------------- | ------ | --------------------------------- |
| `/action?q={query}` | POST   | Execute action manager operations |

### Macro Endpoints

| Endpoint               | Method | Purpose                          |
| ---------------------- | ------ | -------------------------------- |
| `/activemacros`        | GET    | Get running macros list          |
| `/activemacrosdetails` | GET    | Get detailed running macros info |

### Incident Endpoints

| Endpoint                   | Method | Purpose               |
| -------------------------- | ------ | --------------------- |
| `/incident?q={query}`      | PUT    | Create incidents      |
| `/incident?q={query}`      | GET    | Read incidents        |
| `/incident/{incidentGuid}` | GET    | Get specific incident |

### Custom Field Endpoints

| Endpoint                                                                        | Method | Purpose                       |
| ------------------------------------------------------------------------------- | ------ | ----------------------------- |
| `/customField/{entityId}/{customFieldName}`                                     | GET    | Get custom field value        |
| `/customField/{entityId}/{customFieldName}/{value}`                             | PUT    | Set custom field value        |
| `/customField/{entityType}/{customFieldName}/{dataType}/{defaultValue}`         | POST   | Create custom field           |
| `/customField/{entityType}/{customFieldName}/Encrypt/{dataType}/{defaultValue}` | POST   | Create encrypted custom field |
| `/customField/{entityType}/{customFieldName}`                                   | DELETE | Delete custom field           |

### Configuration Operations

| Endpoint                            | Method | Purpose                         |
| ----------------------------------- | ------ | ------------------------------- |
| `/`                                 | GET    | Test service online status      |
| `/GetWebTokenEncoded`               | GET    | Get encoded web token           |
| `/GetWebTokenDecoded`               | GET    | Get decoded web token           |
| `/creationpartition/{partitionIds}` | POST   | Set default creation partitions |
| `/ignoreremoteexception/{state}`    | POST   | Configure exception handling    |

### CustomEntityType Endpoints

| Endpoint                                           | Method | Purpose                         |
| -------------------------------------------------- | ------ | ------------------------------- |
| `/customEntityType/all`                            | GET    | Get all custom entity types     |
| `/customEntityType/{customEntityTypeDescriptorId}` | GET    | Get specific custom entity type |
| `/customEntityType/{customEntityTypeDescriptorId}` | DELETE | Delete custom entity type       |

### Custom Card Format Endpoints

| Endpoint                                         | Method | Purpose                             |
| ------------------------------------------------ | ------ | ----------------------------------- |
| `/customCardFormats/all`                         | GET    | Get all custom card formats         |
| `/customCardFormats/getByName/{name}`            | GET    | Get card format by name             |
| `/customCardFormats/getByFormatId/{formatId}`    | GET    | Get card format by format ID        |
| `/customCardFormats/getById/{id}`                | GET    | Get card format by ID               |
| `/customCardFormats/add`                         | POST   | Create new custom card format       |
| `/customCardFormats/updateByName/{name}`         | PUT    | Update card format by name          |
| `/customCardFormats/updateByFormatId/{formatId}` | PUT    | Update card format by format ID     |
| `/customCardFormats/updateById/{id}`             | PUT    | Update card format by ID            |
| `/customCardFormats/deleteByName/{name}`         | DELETE | Delete card format by name          |
| `/customCardFormats/deleteByFormatId/{formatId}` | DELETE | Delete card format by format ID     |
| `/customCardFormats/deleteById/{id}`             | DELETE | Delete card format by ID            |
| `/customCardFormats/exportByName/{name}`         | POST   | Export card format XML by name      |
| `/customCardFormats/exportByFormatId/{formatId}` | POST   | Export card format XML by format ID |
| `/customCardFormats/exportById/{id}`             | POST   | Export card format XML by ID        |

### License Usage Endpoints

| Endpoint                   | Method | Purpose                         |
| -------------------------- | ------ | ------------------------------- |
| `/licenseItemUsage`        | GET    | Get license usage information   |
| `/licenseItemUsage/{name}` | GET    | Get specific license item usage |
