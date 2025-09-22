# Getting Started with Security Center Web SDK

The Security Center web SDK is a web API that allows interaction with Security Center.

## Web SDK role

Before using the web SDK, you need to create an instance of the Web-based SDK role.
The Web SDK role is the web API server.
The default port is 4590.

### Procedure

1. From the Config Tool home page, open the System task and click the Roles view.

2. Click **Add an entity** and select **Web-based SDK**.

3. On the Properties page, specify the role information:

    1. Enter the **Entity name**.

    2. Enter the **Entity description**.

    3. If you use partitions, select a **Partition** for the role. Partitions are logical groupings used to control the visibility of entities. Only users of the specified partition can view or modify the role.

    4. Click **Next**.

4. On the Creation summary page, review the information, and then click Create or Back to make changes. The following message is displayed after creating the plugin role: _The operation was successful._

5. Click **Close**.


### Configuration tabs

You configure the settings of the Web-based SDK role from the **Roles** view of the System task in Security Center Config Tool.

#### Properties tab

Click the **Properties** tab to configure what the external developers need to know to use the web services.

- **Port + Base URI:** These two parameters are used to determine the address of the web service.

- **Streaming port:** Port used to stream the events. You can configure which events to listen to.

- **Use SSL connection:** Turn this option on (default=off) to use SSL encryption for communications with the web service. If you use SSL encryption, the web service address uses HTTPS instead of HTTP.


#### Resources tab

Click the **Resources** tab to configure the servers assigned to this role. The Web-based SDK role does not require a database.

- **Servers:** Servers hosting this role.


## Authentication

The web SDK uses Basic Authentication. To authenticate, each request must include the Authorization header.
The username for authentication is a Security Center user's username followed by a semicolon and the ApplicationId of an SDK certificate.
The password is the Security Center user's password.

The Security Center user must have the Log on using the SDK privilege.
Active directory users cannot log on to the Web SDK.

An SDK certificate is required by client applications to connect to Security Center. The certificate must be included in the Security Center license.

Basic authentication does not provide confidentiality protection for transmitted credentials, as they are only encoded with Base64 in transit and not encrypted or hashed. Hence, it's highly recommended that you use HTTPS for confidentiality.

Note: The Web SDK server supports TLS 1.0, 1.1, 1.2, and 1.3

## Accept header

The HTTP Accept header is a request header field clients use to specify the types of media content they can handle or accept in the server's response. It allows the client to communicate its preferences and capabilities to the server, enabling effective content negotiation between the two parties.

The Accept header consists of a list of media types, each with a specific format or structure. The server examines this header and tries to send a response that matches the client's preferences.

If the web SDK server cannot respond to the client's specified media types, it will send the default representation (application/jsonrequest).

The web SDK supports the following MIME

| MIME | Format | Note |
| --- | --- | --- |
| \*/\* | XML | Default and deprecated |
| text/json | JSON | Recommended |
| application/json | JSON | Deprecated, use text/json instead |
| text/xml | XML |  |
| application/xml | XML | Deprecated, use text/xml instead |

**NOTE:** application/json and application/xml should only be used when using Security Center version 5.7 and lower, or for backward compatibility. For faster response time, using text/json is highly recommended.

## Status Codes

| Status code | Description |
| --- | --- |
| 200 (OK) | Successful call to an API method. Even if the method itself experiences an error and returns a message, the HTTP status is still "200 OK". The HTTP transaction between the client and server was completed. |
| 206 (Partial Content) | A report query generated too many records. |
| 401 Unauthorized          | The request lacks valid authentication credentials. The client must authenticate to access the resource. |
| 403 Forbidden             | The client is authenticated but does not have permission to access the requested resource. |
| 500 Internal Server Error | The server encountered an unexpected condition that prevented it from fulfilling the request. |

## Rate limit

The web-SDK is not rate-limiting.