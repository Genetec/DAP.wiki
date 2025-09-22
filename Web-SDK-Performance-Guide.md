# Performance Optimization Tips

## Use JSON format.

Use JSON content type for smaller response size and shorter response time.
To do so, specify the "Accept" header in your request as "text/json."

Example:

``` http
Accept: text/json
 ```

## Specify only the necessary properties when retrieving an entity's details.

To improve the efficiency when retrieving the details of an entity, use the **`/entity?q=entity={entity}`** endpoint instead of the `/entity/:entityId` or `/entity/basic/:entityId` endpoints.

Specifying only the necessary members will minimize the response size.
A shorter payload size will speed up data transfer, reduce processing time, and lower latency, leading to faster and more efficient interactions with the web SDK.

For instance, if you only need to retrieve the following properties of a cardholder.

- FirstName
- LastName
- EmailAddress,
- MobilePhoneNumber


Send the following request.

```
GET /entity?q=entity={cardholder},FirstName,LastName,EmailAddress,MobilePhoneNumber
 ```

The response will be similar to the following:

``` json
{
  "Rsp": {
    "Status": "Ok",
    "Result": {
      "FirstName": "Patricia",
      "LastName": "Lynch",
      "EmailAddress": "Lea66@hotmail.com",
      "MobilePhoneNumber": "995-870-2733"
    }
  }
}
```

## Read and update multiple entities using a single request.

You can concatenate multiple entities in one request to read or update them.

### Reading multiple entities

The request below shows how to read multiple cardholders.

``` http
GET /entity?q=entity={cardholder1},FirstName,LastName,EmailAddress,MobilePhoneNumber,entity={cardholder2},FirstName,LastName,EmailAddress,MobilePhoneNumber,entity={cardholder3},FirstName,LastName,EmailAddress,MobilePhoneNumber
 ```

The response will be similar to the following:

``` json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "FirstName": "Patricia",
        "LastName": "Lynch",
        "EmailAddress": "Lea66@hotmail.com",
        "MobilePhoneNumber": "995-870-2733"
      },
      {
        "FirstName": "Carson",
        "LastName": "Jones",
        "EmailAddress": "Dandre52@hotmail.com",
        "MobilePhoneNumber": "682-979-5915"
      },
      {
        "FirstName": "Philip",
        "LastName": "Weissnat",
        "EmailAddress": "Lottie.Yost38@yahoo.com",
        "MobilePhoneNumber": "795-950-0829"
      }
    ]
  }
}
 ```

Note that you can specify different entity types and properties for each query.
For example, you could retrieve details about a cardholder and his credentials using a single request.

``` html
GET /entity?q=entity={cardholder},FirstName,LastName,EmailAddress,MobilePhoneNumber,entity={credential},Name,ActivationDate,ExpirationDate,State
 ```

The response will be similar to the following:

``` json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "FirstName": "Adrienne",
        "LastName": "Rowe",
        "EmailAddress": "adrienne.rowe@yahoo.com",
        "MobilePhoneNumber": "834-599-5070"
      },
      {
        "Name": "Adrienne Rowe",
        "ActivationDate": "2023-07-15T04:31:00.307Z",
        "ExpirationDate": "0001-01-01T00:00:00",
        "State": "Active"
      }
    ]
  }
}
 ```

### Updating multiple entities

The request below shows how to update multiple cardholders.

``` http
POST /entity?q=entity={cardholder1},FirstName=Janie,LastName=Ankunding,EmailAddress=Alisa58@hotmail.com,MobilePhoneNumber=330-336-6990,entity={cardholder2},FirstName=Waylon,LastName=Crona,EmailAddress=waylon.crona@hotmail.com,MobilePhoneNumber=452-578-6431,entity={cardholder3},FirstName=Ophelia,LastName=Hodkiewicz,EmailAddress=Otha_Conn91@hotmail.com,MobilePhoneNumber=754-644-9484
 ```

The only limitation is the query string length.
In other words, the number of entities depends on the maximum length of the query string.

Reading and updating multiple entities with a single request reduces network overhead and minimizes latency by consolidating requests and decreasing round trips.
It also improves server resource utilization, reduces data serialization, streamlines server-side processing, and increases throughput.

## Maximize the efficiency of entity query by setting "DownloadAllRelatedData" to true.

The following endpoint allows specifying the DownloadAllRelatedData parameter.

- /report/EntityConfiguration
- /report/CardholderConfiguration
- /report/CredentialConfiguration


When the DownloadAllRelatedData parameter is true, the query will load all entity details into the web SDK cache.

Therefore, subsequent calls to retrieve the entity detail will be faster.

For example, when retrieving the list of cardholders, send the following request.

``` http
GET /report/CardholderConfiguration?q=DownloadAllRelatedData=true
 ```

Please note that if you only need the basic information of an entity, it is not advisable to set the DownloadAllRelated parameter to true.

The basic details of an entity consist of the following properties.

- Application
- Behaviors
- CreatedOn
- CustomFields
- Description
- EntitySubType
- EntityType
- EventToActions
- Guid
- HiddenFromUI
- HierarchicalChildren
- HierarchicalParents
- IsInMaintenance
- IsMaintenanceSupported
- IsOnline
- LinkedMaps
- LogicalId
- MaintenanceEndTime
- MaintenanceReason
- Name
- OwnerRole
- OwnerRoleType
- RunningState
- SupportedCustomEvents
- SupportedEvents
- Synchronised


## Consider using paging when retrieving large amounts of entities.

The web SDK supports paging by specifying the "Page" and "PageSize" parameters.

``` http
GET /report/CardholderConfiguration?q=Page={page},PageSize={pageSize}
 ```

These parameters help control the number of entities retrieved in each request.

For example, this request will return the first 1000 cardholders.

``` http
GET /report/CardholderConfiguration?q=Page=1,PageSize=1000
 ```
If there are additional pages of results:
- The `Status` field in the response will be `"TooManyResults"`.
- The `Result` array will contain **`PageSize + 1`** entities. The extra entity signals that more pages are available.

If no additional pages exist:
- The `Status` field will be `"Ok"`.
- The `Result` array will contain fewer than **`PageSize + 1`** entities.

The following endpoints support paging.

- /report/EntityConfiguration
- /report/CardholderConfiguration
- /report/CredentialConfiguration

By using paging, you can retrieve large amounts of entities in a more manageable and efficient manner.

## Keep the session alive.

The web SDK server will initiate a session for each user and application ID combination upon receiving its first request.

Creating the session involves:

- Connecting to the Directory server.
- Authenticating the user.
- Validating the user privilege and application ID.


This session reduces subsequent request response times by eliminating the need to establish a new connection to the Directory server and re-validate the user and application ID.
It also maintains an internal entity cache that stores queried entities for faster retrieval.

Each session will remain active as long as it receives a request every five minutes or less.
Therefore, it is recommended to keep sessions active by sending a request to the base URL.

``` http
GET //{server}:{port}/{baseUrl}
```

Also, note that using a single user per application is advisable to prevent multiple entity caches from loading the same entities.