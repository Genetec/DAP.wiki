# Getting Started with Security Center Web SDK

The Security Center Web SDK is a web API that allows interaction with Security Center.

## Web SDK role

Before using the Web SDK, you need to create an instance of the Web-based SDK role.
The Web SDK role is the web API server.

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

### Resources tab

Click the **Resources** tab to configure the servers assigned to this role.

* **Servers:** Defines which servers host the Web-based SDK role. Assigning a single server means the role runs only on that machine, and the service becomes unavailable if that server goes offline. Assigning multiple servers enables failover: if the active server goes down, another assigned server can automatically take over hosting the role. This improves availability and resilience.

It is important to understand the limits of this mechanism. Failover does not provide automatic load balancing or request redirection. If the role fails over, client applications must reconnect to the new active server. Security Center does not distribute incoming Web SDK requests across multiple servers in parallel.

For scalability, you can create multiple Web-based SDK roles in the same system. Each role can be hosted on different servers and use different port numbers. This approach lets you handle higher volumes of API requests by spreading them across roles, but each role remains independent. Client application must connect to the correct role and port.

**Best practices:** Use failover when you want resilience in case of a server outage. Use multiple Web-based SDK roles when you need scalability to handle a higher volume of requests. Do not expect Security Center to balance requests automatically across servers; applications must be directed to the correct role and port.

## Authentication

The Web SDK uses Basic Authentication. To authenticate, each request must include the Authorization header. The username for authentication is a Security Center user's username followed by a semicolon and the ApplicationId of an SDK certificate. The password is the Security Center user's password.

The Security Center user must have the Log on using the SDK privilege. Active Directory users cannot log on to the Web SDK.

An SDK certificate is required by client applications to connect to Security Center. The certificate must be included in the Security Center license.

Basic authentication does not provide confidentiality protection for transmitted credentials, as they are only encoded with Base64 in transit and not encrypted or hashed. It is highly recommended to use HTTPS for confidentiality.

## Accept header

The HTTP Accept header is a request header field clients use to specify the types of media content they can handle or accept in the server's response. If the Web SDK server cannot respond to the client's specified media types, it will send the default representation (application/jsonrequest).

The Web SDK supports the following MIME types:

| MIME             | Format | Note                              |
| ---------------- | ------ | --------------------------------- |
| */*              | XML    | Default and deprecated            |
| text/json        | JSON   | Recommended                       |
| application/json | JSON   | Deprecated, use text/json instead |
| text/xml         | XML    |                                   |
| application/xml  | XML    | Deprecated, use text/xml instead  |

**Note:** application/json and application/xml should only be used when using Security Center version 5.7 and lower, or for backward compatibility. For faster response time, using text/json is highly recommended.

## Status Codes

| Status code               | Description                                                                                                                                |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| 200 (OK)                  | Successful call to an API method. Even if the method itself experiences an error and returns a message, the HTTP status is still "200 OK". |
| 401 Unauthorized          | The request lacks valid authentication credentials. The client must authenticate to access the resource.                                   |
| 403 Forbidden             | The client is authenticated but does not have permission to access the requested resource.                                                 |
| 500 Internal Server Error | The server encountered an unexpected condition that prevented it from fulfilling the request.                                              |

## Rate limit

The Web SDK is not rate-limiting.

## Web SDK Endpoint Reference

The Security Center Web SDK provides multiple endpoint categories for different operations. This reference shows all available endpoints organized by functional area.

### Entity Operations

| Endpoint              | Method   | Purpose                                  |
| --------------------- | -------- | ---------------------------------------- |
| `/entity/exists/{id}` | GET      | Check if entity exists                   |
| `/entity/{id}`        | GET      | Get complete entity data                 |
| `/entity/basic/{id}`  | GET      | Get basic entity properties only         |
| `/entity?q={query}`   | GET/POST | Read, create, update and execute actions |
| `/entity/{id}`        | DELETE   | Delete entity                            |

### Event Operations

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

### Alarm Operations

| Endpoint           | Method | Purpose                                   |
| ------------------ | ------ | ----------------------------------------- |
| `/alarm?q={query}` | GET    | Trigger alarms, acknowledge, check status |
| `/activealarms`    | GET    | Get list of active alarms                 |

### Report Operations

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

### Action Operations

| Endpoint            | Method | Purpose                           |
| ------------------- | ------ | --------------------------------- |
| `/action?q={query}` | POST   | Execute action manager operations |

### Macro Operations

| Endpoint               | Method | Purpose                          |
| ---------------------- | ------ | -------------------------------- |
| `/activemacros`        | GET    | Get running macros list          |
| `/activemacrosdetails` | GET    | Get detailed running macros info |

### Incident Operations

| Endpoint                   | Method | Purpose               |
| -------------------------- | ------ | --------------------- |
| `/incident?q={query}`      | PUT    | Create incidents      |
| `/incident?q={query}`      | GET    | Read incidents        |
| `/incident/{incidentGuid}` | GET    | Get specific incident |

### Custom Field Operations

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

### CustomEntityType Operations

| Endpoint                                           | Method | Purpose                         |
| -------------------------------------------------- | ------ | ------------------------------- |
| `/customEntityType/all`                            | GET    | Get all custom entity types     |
| `/customEntityType/{customEntityTypeDescriptorId}` | GET    | Get specific custom entity type |
| `/customEntityType/{customEntityTypeDescriptorId}` | DELETE | Delete custom entity type       |

### Custom Card Format Operations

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

### License Usage Operations

| Endpoint                   | Method | Purpose                         |
| -------------------------- | ------ | ------------------------------- |
| `/licenseItemUsage`        | GET    | Get license usage information   |
| `/licenseItemUsage/{name}` | GET    | Get specific license item usage |
