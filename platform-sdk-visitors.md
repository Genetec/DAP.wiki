# About visitors

In Security Center, a *visitor* is a temporary cardholder modeled as a `Visitor` entity (a subtype of `Cardholder`). The system retains an active visitor record while the visitor is checked in. When a visitor is no longer active, the system archives the visitor's data so it can be retrieved or used to recreate the visitor on a future visit. The Platform SDK exposes archived visitors through `Engine.VisitorManager`:

```csharp
VisitorManager manager = engine.VisitorManager;
```

Active visitors are queried like other entities through the report manager. Archived visitors are retrieved as `ArchivedVisitor` snapshots through the manager and can be recreated as new `Visitor` entities when a visitor returns.

## Querying visitors

Use `VisitorQuery` to search for active or archived visitors by state, name, contact information, or time range. Create the query through the report manager and execute it with `BeginQuery`/`EndQuery`:

```csharp
var query = (VisitorQuery)engine.ReportManager
    .CreateReportQuery(ReportType.Visitor);
query.VisitorStates.Add(VisitorState.Archived);
query.LastName = "Smith";
query.LastNameSearchMode = StringSearchMode.StartsWith;
query.MaximumResultCount = 50;

QueryCompletedEventArgs result = await Task.Factory.FromAsync(
    query.BeginQuery,
    query.EndQuery,
    null);

if (result.Success)
{
    foreach (DataRow row in result.Data.Rows)
    {
        Guid visitorGuid = row.Field<Guid>("Guid");
        VisitorState state = row.Field<VisitorState>("VisitorState");
        // ...
    }
}
```

`VisitorQuery.VisitorStates` is a collection: add either or both `VisitorState.Active` and `VisitorState.Archived` to filter on state.

> [!NOTE]
> `VisitorQuery` is not supported by `ReportManager.QueryAsync`. Use `BeginQuery`/`EndQuery` (shown above) or the synchronous `Query()` method.

Filter properties on `VisitorQuery`:

- Name filters: `FirstName`, `LastName`, `FullName`, each paired with a matching `*SearchMode` of `StringSearchMode`.
- Contact filters: `Email`, `MobilePhoneNumber`, also paired with `*SearchMode`.
- Time-range filters: `ActivationTimeRange`, `ArrivalTimeRange`, `DepartureTimeRange`, `ExpirationTimeRange`. Mutate each through its `SetTimeRange` methods.
- `EntityGuids` to restrict the result to specific visitor identifiers.
- `LastConfiguration` for the most recent configuration only.
- `MaximumResultCount` to cap the result set.

The result table includes these columns, in order:

- `Guid`
- `FirstName`
- `LastName`
- `Email`
- `CustomFields`
- `ActivationDate`
- `ExpirationDate`
- `Picture`
- `Thumbnail`
- `CheckinDate`
- `CheckoutDate`
- `Description`
- `Escort`
- `Escort2`
- `MandatoryEscort`
- `VisitDate`
- `MobilePhoneNumber`
- `VisitorState`

For active-visitor rows, only the `Guid` and `VisitorState` columns are populated. Resolve the live entity with `engine.GetEntity<Visitor>(visitorGuid)` to access the rest of its current state. Archived-visitor rows populate every column.

## Retrieving an archived visitor

`VisitorManager` exposes two lookup methods that return an `ArchivedVisitor` snapshot:

```csharp
ArchivedVisitor archived = engine.VisitorManager
    .GetArchivedVisitor(visitorGuid);

ArchivedVisitor archivedByCardholder = engine.VisitorManager
    .GetArchivedVisitorByCardholderId(cardholderGuid);
```

Both methods raise `SdkException` with `SdkError.InvalidValue` if no matching archived visitor is found.

`ArchivedVisitor` contains the archived visitor state. `Guid` and `CardholderId` are read-only. You can change these properties before calling `CreateVisitor`: `Name`, `FirstName`, `LastName`, `EmailAddress`, `MobilePhoneNumber`, `Description`, `ActivationDate`, `ExpirationDate`, `ExpirationMode`, `CheckinDate`, `CheckoutDate`, `CustomFields`, `Escort`, `Escort2`, `VisitDate`, `MandatoryEscort`, `VisitState`, `Picture`. Change them when the new visitor needs different contact details, escort assignments, or custom field values.

## Recreating a visitor

`CreateVisitor` produces a new `Visitor` entity from an `ArchivedVisitor` and persists it through a transaction. The new entity reuses the original `CardholderId`:

```csharp
ArchivedVisitor archived = engine.VisitorManager
    .GetArchivedVisitor(visitorGuid);

Visitor recreated = engine.VisitorManager.CreateVisitor(archived);
```

The following fields are copied from the archived visitor onto the new entity:

- `Name`, used as the new entity's name
- `FirstName`, `LastName`, `EmailAddress`, `Description`, `MobilePhoneNumber`
- `Escort` and `Escort2` (through `AssignEscorts`)
- `MandatoryEscort`
- `Picture`
- All visitor-type custom field values

The visitor's lifecycle dates and state are not copied: `ActivationDate`, `ExpirationDate`, `ExpirationMode`, `CheckinDate`, `CheckoutDate`, `VisitDate`, and `VisitState` start at their defaults on the new entity. Set them explicitly on the returned `Visitor` when you need them carried over.

## See also

- [About access control](platform-sdk-access-control): The access control hub.
- [About cardholders and credentials](platform-sdk-cardholders-and-credentials): Cardholder and credential lifecycle in depth.
