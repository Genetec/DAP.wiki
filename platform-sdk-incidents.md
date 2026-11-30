# About incidents

Security Desk operators report incidents: records with a title, a category, notes, a timestamp, and references to the entities involved. The Platform SDK creates and manages these incident reports through `Engine.IncidentManager` and searches them with `IncidentSdkQuery`. Incidents are records, not entities: they have no entity type and are not part of the entity cache.

> [!NOTE]
> Incident reports are the classic Security Desk feature available through the *Report an incident* dialog and the *Incidents* task. They are not Genetec Mission Control incidents, which belong to the separately licensed Mission Control product with its own life cycle, tasks, and APIs. For the product features, find [Reporting incidents](https://techdocs.genetec.com/search/all?query=Reporting+incidents&content-lang=en-US) and [What is Mission Control](https://techdocs.genetec.com/search/all?query=What+is+Mission+Control&content-lang=en-US) on the Genetec TechDoc Hub.

## Creating an incident

`CreateIncident` returns a new `Incident`; it throws `SdkException` with `SdkError.UnsufficientPrivilege` when the logged-on user cannot create incidents. Set the incident's properties, add the entities it concerns to `References`, and persist it with `SaveIncident`:

```csharp
public Incident ReportIncident(
    Engine engine, Door door, string title, string notes)
{
    IncidentManager manager = engine.IncidentManager;

    Incident incident = manager.CreateIncident();
    incident.Title = title;
    incident.Notes = notes;
    incident.Timestamp = DateTime.UtcNow;
    incident.References.Add(door.Guid);

    manager.SaveIncident(incident);
    return incident;
}
```

`Category` can be empty; when set, it must match an existing incident category, or `SaveIncident` throws `SdkException` with `SdkError.InvalidOperation` and the message `Could not save incident: Unknown category`. The creation and modification metadata properties are read-only: `CreatedBy`, `CreationTime`, `LastModifiedBy`, and `LastModificationTime`.

## Managing categories

Incident categories are system-wide strings. `AddIncidentCategory` returns `false` for a null, empty, or existing name. `EditIncidentCategory` returns `false` if either name is null, empty, or whitespace-only, if the original name does not exist, or if the replacement name already exists. `RemoveIncidentCategory` returns `false` if the name is not in the list. `GetIncidentCategories` returns the current list:

```csharp
public void ConfigureCategories(Engine engine)
{
    IncidentManager manager = engine.IncidentManager;

    bool added = manager.AddIncidentCategory("Vandalism");
    bool renamed = manager.EditIncidentCategory(
        "Vandalism", "Property damage");
    Console.WriteLine(
        $"Added: {added}, renamed: {renamed}");

    foreach (string category in
        manager.GetIncidentCategories())
    {
        Console.WriteLine(category);
    }
}
```

The `SystemConfiguration` entity exposes the same four category methods.

## Retrieving incidents

`GetIncident` returns one incident and throws `SdkException` with `SdkError.InvalidValue` when no incident has the requested id. To search, run `IncidentSdkQuery`; it does not support `QueryAsync`, so run it with `BeginQuery`/`EndQuery`:

```csharp
public async Task ListRecentIncidentsAsync(Engine engine)
{
    var query = (IncidentSdkQuery)engine.ReportManager
        .CreateReportQuery(ReportType.Incident);
    query.IncidentTimeRange.SetTimeRange(
        DateTime.UtcNow.AddDays(-7), DateTime.UtcNow);

    QueryCompletedEventArgs results =
        await Task.Factory.FromAsync(
            query.BeginQuery, query.EndQuery, null);

    foreach (DataRow row in results.Data.Rows)
    {
        var guid = (Guid)row[
            IncidentSdkQuery.InstanceGuidColumnName];
        var title = (string)row[
            IncidentSdkQuery.TitleColumnName];
        Console.WriteLine($"{guid}: {title}");
    }
}
```

The filters and result columns are listed in the [query reference](platform-sdk-report-manager-query-reference#incident-queries).

## Detecting incident changes

Subscribe to `Engine.EventReceived` and use `SetEventFilter` to receive `EventType.UserModifiedincident`. Security Center raises this event when a classic incident is created, modified, or deleted. In the event handler, `EventReceivedEventArgs.Event` is a generic `SdkEvent`; it does not expose the incident GUID or indicate which operation occurred. For subscription and filter details, see [Working with Security Center events](platform-sdk-events).

After each event, use `IncidentSdkQuery` to retrieve incident records. Use `CreationTimeRange` to filter by creation time. Use `ModificationTimeRange` to filter by last modification time. To detect deletions, keep the GUIDs of incidents you track and query them with `Guids`; a tracked GUID that no longer returns a result identifies a deleted incident.

## Deleting an incident

`DeleteIncident` returns `true` on success and `false` when the incident does not exist or could not be deleted. It throws `SdkException` with `SdkError.InvalidValue` for an empty id, and with `SdkError.InvalidOperation` when the system rejects the operation, for example when the logged-on user lacks the **Delete incidents** privilege.

## Attaching a tile recording

Video sequences are attached to incidents from a Security Desk tile. In a Workspace SDK tile component, `TileState.StartIncidentRecording` begins collecting the tile's playback information, and `StopIncidentRecording` ends the collection and returns the recording; the collection it returns contains at most one `TileIncidentRecording`. Attach the result to an incident and save it:

```csharp
public void AttachRecording(
    Engine engine, Guid incidentGuid,
    TileIncidentRecording recording)
{
    IncidentManager manager = engine.IncidentManager;
    Incident incident = manager.GetIncident(incidentGuid);
    incident.SetAttachedRecordingData(recording);
    manager.SaveIncident(incident);
}
```

`GetTileRecording` reads the attached recording back from an incident.

## See also

- [Incidents in the Web SDK](web-sdk-incidents): Creating and managing the same incident records over the Web SDK.
- [Custom incident types](workspace-sdk-incidents): Extending Security Desk with custom incident types through the Workspace SDK.
- [About the ReportManager](platform-sdk-report-manager): Running queries and processing results.
