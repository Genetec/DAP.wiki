# ReportManager query reference

This reference lists report types, filters, and returned `DataTable` columns for entity configuration, access control, intrusion, alarm, video, and archive-transfer queries. The filter tables focus on properties specific to each query family. See the Report Manager page in the See also section for query creation, execution, and common `ReportQuery` properties.

## Entity configuration queries

Entity configuration queries return entity identifiers and provide filters for entity configuration data.

### Result schema (all configuration queries)

| Column | Type | Description |
|--------|------|-------------|
| Guid | `System.Guid` | Entity unique identifier |

### EntityConfigurationQuery

Report type: `EntityConfiguration`

General-purpose entity search.

| Filter property | Type | Description |
|-----------------|------|-------------|
| `EntityTypeFilter` | `EntityTypeCollection` | Entity types to query |
| `EntityGuids` | `Collection<Guid>` | Specific entity GUIDs |
| `CustomEntityTypes` | `Collection<Guid>` | Custom entity type GUIDs |
| `Name` | `string` | Entity name filter |
| `NameSearchMode` | `StringSearchMode` | Name matching mode |
| `Description` | `string` | Description filter |
| `DescriptionSearchMode` | `StringSearchMode` | Description matching mode |
| `LogicalId` | `int?` | Logical ID filter |
| `Owner` | `Guid` | Owner/external system GUID |
| `Page` | `int` | Page number |
| `PageSize` | `int` | Requested rows per page. When another page exists, the result includes one additional row, which is the first row of the next page |
| `DownloadAllRelatedData` | `bool` | Download all properties, memberships, and related entities |
| `StrictResults` | `bool` | Exclude related entities from the result DataTable |
| `GuidsOnly` | `bool` | Return only GUIDs (faster) |

### CardholderConfigurationQuery

Report type: `CardholderConfiguration`

Search for cardholders with access control-specific filters.

| Filter property | Type | Description |
|-----------------|------|-------------|
| `FirstName` | `string` | First name filter |
| `FirstNameSearchMode` | `StringSearchMode` | First name matching mode |
| `FirstNameOrder` | `OrderByType` | First name sort order |
| `LastName` | `string` | Last name filter |
| `LastNameSearchMode` | `StringSearchMode` | Last name matching mode |
| `LastNameOrder` | `OrderByType` | Last name sort order |
| `FullName` | `string` | Full name (FirstName + LastName) filter |
| `FullNameSearchMode` | `StringSearchMode` | Full name matching mode |
| `Email` | `string` | Email filter |
| `EmailSearchMode` | `StringSearchMode` | Email matching mode |
| `MobilePhoneNumber` | `string` | Mobile phone filter |
| `MobilePhoneNumberSearchMode` | `StringSearchMode` | Mobile phone matching mode |
| `CardholderGroupIds` | `List<Guid>` | Cardholder groups to search in |
| `AccessStatus` | `ICollection<CardholderState>` | Filter by status (Active, Inactive, Expired) |
| `ActivationTimeRange` | `TimeRange` | Activation date range |
| `ExpirationTimeRange` | `TimeRange` | Expiration date range |
| `VisitorsOnly` | `bool?` | `true` = visitors only, `false` = cardholders only, `null` = both |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Sharing criteria filter |
| `MobileStatus` | `List<MobileStatus>` | Mobile credential statuses to include |
| `ProfileReference` | `string` | Mobile credential profile reference |

### CredentialConfigurationQuery

Report type: `CredentialConfiguration`

Search for credentials.

Inherits all `EntityConfigurationQuery` filters, plus:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `UniqueIds` | `CredentialUniqueIdCollection` | Credential unique IDs to search for |
| `FormatType` | `List<Guid>` | Credential format GUIDs to filter by |
| `UnassignedOnly` | `bool` | When explicitly set, `true` returns only unassigned credentials and `false` returns only assigned credentials. If you do not set the property, the query returns both, although the getter returns `false` |
| `MobileCredentialOnly` | `bool?` | `true` = mobile only, `false` = exclude mobile, `null` = both |
| `MobileStatus` | `List<MobileStatus>` | Filter by mobile credential status |
| `ProfileReference` | `string` | Profile reference filter |

### UserConfigurationQuery

Report type: `UserReport`

Search for Security Center users.

| Filter property | Type | Description |
|-----------------|------|-------------|
| `FirstName` | `string` | First name filter |
| `FirstNameSearchMode` | `StringSearchMode` | First name matching mode |
| `FirstNameOrder` | `OrderByType` | First name sort order |
| `LastName` | `string` | Last name filter |
| `LastNameSearchMode` | `StringSearchMode` | Last name matching mode |
| `LastNameOrder` | `OrderByType` | Last name sort order |
| `Email` | `string` | Email filter |
| `EmailSearchMode` | `StringSearchMode` | Email matching mode |
| `UserGroupIds` | `List<Guid>` | User groups to search in |
| `GroupRecursive` | `bool` | Search groups recursively |
| `Status` | `ICollection<UserStatus>` | Filter by status (Activated, Deactivated) |
| `SecurityLevelLowerBound` | `int` | Minimum security level |
| `SecurityLevelLowerBoundOperator` | `FieldRangeType` | Lower bound operator |
| `SecurityLevelUpperBound` | `int` | Maximum security level |
| `SecurityLevelUpperBoundOperator` | `FieldRangeType` | Upper bound operator |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Sharing criteria filter |

### UserGroupConfigurationQuery

Report type: `UserGroupReport`

Search for user groups.

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Email` | `string` | Email filter |
| `EmailSearchMode` | `StringSearchMode` | Email matching mode |
| `UserGroupIds` | `List<Guid>` | Parent user groups to search in |
| `GroupRecursive` | `bool` | Search groups recursively |
| `Status` | `ICollection<UserStatus>` | Filter by status |
| `SecurityLevelLowerBound` | `int` | Minimum security level |
| `SecurityLevelLowerBoundOperator` | `FieldRangeType` | Lower bound operator |
| `SecurityLevelUpperBound` | `int` | Maximum security level |
| `SecurityLevelUpperBoundOperator` | `FieldRangeType` | Upper bound operator |
| `EntitySharingCriteria` | `EntitySharingCriteria` | Sharing criteria filter |

### AccessRuleConfigurationQuery

Report type: `AccessRuleConfiguration`

Search for access rules.

| Filter property | Type | Description |
|-----------------|------|-------------|
| `AccessRuleType` | `AccessRuleType` | Type of access rule |

### CustomEntityConfigurationQuery

Report type: `CustomEntityConfiguration`

Search for custom entities. Inherits from `EntityConfigurationQuery`.

| Filter property | Type | Description |
|-----------------|------|-------------|
| `StateFlagFilters` | `List<int>` | State flag filters to apply |
| `StatusFlagFilters` | `List<int>` | Status flag filters to apply |
| `LastCustomEntityUpdateTimeRange` | `TimeRange` | Filter by last update time |

## Access control activity queries

Access control activity queries return access control events. They share the filters and result columns documented in this section.

### Common filters

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Events` | `Collection<EventType>` | Standard event types to include |
| `CustomEvents` | `Collection<int>` | Custom event IDs to include |
| `IncludedExpansionEntities` | `ICollection<Guid>` | Areas or entities whose related entities are included |
| `ExcludedExpansionEntities` | `ICollection<Guid>` | Areas or entities whose related entities are excluded |
| `OfflinePeriodTypes` | `ICollection<OfflinePeriodType>` | Offline period values to include. Assign a collection; the property cannot be read |
| `AccessDecisionAuthorities` | `ICollection<AccessDecisionAuthority>` | Access decision authorities to include. Assign a collection; the property cannot be read |
| `UseDeviceTimeZone` | `bool` | Whether the query uses each device's time zone |

### Common result schema

All Access Control activity queries return these columns:

| Column | Type | Description |
|--------|------|-------------|
| Timestamp | `DateTime` | Event time (UTC) |
| EventType | `int` | Event type code |
| UnitGuid | `Guid` | Access control unit |
| DeviceGuid | `Guid` | Device (reader, input) |
| APGuid | `Guid` | Access point (door side) |
| SourceGuid | `Guid` | Source entity |
| CredentialGuid | `Guid` | Primary credential |
| CardholderGuid | `Guid` | Cardholder |
| Credential2Guid | `Guid` | Secondary credential |
| TimeZone | `string` | Event timezone |
| OccurrencePeriod | `int` | Offline period type |
| AccessPointGroupGuid | `Guid` | Door or area |
| CustomEventMessage | `string` | Custom event description |

### DoorActivityQuery

Report type: `DoorActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Doors` | `Collection<Guid>` | Door GUIDs, Area GUIDs, or `SystemConfiguration.SystemConfigurationGuid` |

### AreaActivityQuery

Report type: `AreaActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Areas` | `Collection<Guid>` | Area GUIDs or `SystemConfiguration.SystemConfigurationGuid` |

### CardholderActivityQuery

Report type: `CardholderActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Cardholders` | `Collection<Guid>` | Cardholder GUIDs |

### CredentialActivityQuery

Report type: `CredentialActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Credentials` | `Collection<Guid>` | Credential GUIDs |

### ElevatorActivityQuery

Report type: `ElevatorActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Elevators` | `Collection<Guid>` | Elevator GUIDs or `SystemConfiguration.SystemConfigurationGuid` |

### ZoneActivityQuery

Report type: `ZoneActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Zones` | `Collection<Guid>` | Zone GUIDs or `SystemConfiguration.SystemConfigurationGuid` |

Additional result columns:

| Column | Type | Description |
|--------|------|-------------|
| EventId | `int` | Zone event ID |
| TimeStampUtc | `DateTime` | Event time (UTC) |
| TimeStampLocal | `DateTime` | Event time (local) |
| TimeZoneId | `string` | Timezone ID |
| ZoneId | `Guid` | Zone entity GUID |
| OfflinePeriod | `int` | Offline period type |

### VisitorActivityQuery

Report type: `VisitorActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Visitor` | `Guid` | Visitor entity GUID |

### AccessControlUnitQuery

Report type: `AccessControlUnitActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Units` | `Collection<Guid>` | Access control unit GUIDs |

## Intrusion activity queries

`IntrusionAreaActivityQuery` and `IntrusionUnitQuery` return this result schema:

| Column | Type | Description |
|--------|------|-------------|
| Timestamp | `DateTime` | Event time in UTC |
| EventType | `int` | Event type code |
| IntrusionUnitId | `Guid` | Intrusion unit |
| IntrusionAreaId | `Guid` | Intrusion area |
| DeviceId | `Guid` | Device |
| SourceGuid | `Guid` | Source entity |
| OccurrencePeriod | `int` | Offline period type |
| TimeZoneId | `string` | Source time zone identifier |
| UserId | `Guid` | Obsolete user initiator column |
| CardholderId | `Guid` | Obsolete cardholder initiator column |
| InitiatorId | `Guid` | User or cardholder that initiated the event |

### Common filters

Both intrusion activity queries initialize `Events` with their supported standard event types and `CustomEvents` with custom events defined for the queried entity type. To restrict results to a subset, clear both collections, then add the standard and custom events to include. When both collections are empty, the query applies no event filter.

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Events` | `Collection<EventType>` | Standard event types to return |
| `CustomEvents` | `Collection<int>` | Custom event IDs to return |
| `IncludedExpansionEntities` | `ICollection<Guid>` | Area or intrusion area GUIDs to include through entity expansion. Supported only by `IntrusionAreaActivityQuery`. Assign a collection; the property cannot be read |
| `ExcludedExpansionEntities` | `ICollection<Guid>` | Area or intrusion area GUIDs to exclude from expansion. Applies only when `IncludedExpansionEntities` is set. Supported only by `IntrusionAreaActivityQuery` |

### IntrusionAreaActivityQuery

Report type: `IntrusionAreaActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `IntrusionAreas` | `Collection<Guid>` | Intrusion area GUIDs. To scope by area, assign the area GUIDs to `IncludedExpansionEntities` |

### IntrusionUnitQuery

Report type: `IntrusionUnitActivity`

Returns intrusion unit activity events.

`IntrusionUnitQuery` inherits the expansion properties but does not support entity expansion. Setting `IncludedExpansionEntities` causes the query to fail with `ReportError.DispatchFailed`; setting only `ExcludedExpansionEntities` has no effect. Use `IntrusionUnits` to filter the query.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `IntrusionUnits` | `Collection<Guid>` | Intrusion unit GUIDs |

## Alarm queries

This section covers queries that return alarm activity and history.

### AlarmActivityQuery

Report type: `AlarmActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Alarms` | `Collection<Guid>` | Alarm entity GUIDs |
| `InstanceId` | `int` | Specific instance ID |
| `States` | `Collection<AlarmState>` | Alarm states |
| `TriggeredTimeRange` | `TimeRange` | Trigger time range |
| `AcknowlegedTimeRange` | `TimeRange` | Acknowledgement time range |
| `InvestigatedTimeRange` | `TimeRange` | Investigation time range |
| `AckBy` | `Collection<Guid>` | Users who acknowledged |
| `AckReason` | `ICollection<AckReason>` | Acknowledgement reasons. Assign a collection; the property cannot be read |
| `InvestigatedBy` | `Collection<Guid>` | Users who investigated |
| `TriggerEntities` | `ICollection<Guid>` | Triggering entities |
| `TriggerEvents` | `ICollection<EventType>` | Triggering event types. Assign a collection; the property cannot be read |
| `DynamicContext` | `string` | Dynamic context filter |
| `DynamicContextSearchMode` | `StringSearchMode` | Dynamic context matching mode |
| `User` | `Guid` | Recipient user |

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| InstanceID | `int` | Alarm instance ID |
| Alarm | `Guid` | Alarm entity GUID |
| TriggerEntity | `Guid` | Entity that triggered |
| TriggerEvent | `int` | Triggering event type |
| TriggerTime | `DateTime` | Time triggered (UTC) |
| AckedTime | `DateTime` | Time acknowledged in UTC |
| AckedBy | `Guid` | User who acknowledged |
| CreationTime | `DateTime` | Alarm creation time in UTC |
| OfflinePeriod | `OfflinePeriodType` | Offline period |
| AckReason | `int` | Acknowledgement reason |
| ExternalInstanceID | `int` | External instance ID |
| InvestigatedBy | `Guid` | User who investigated |
| InvestigatedTime | `DateTime` | Investigation time in UTC |
| State | `byte` | Alarm state |
| HasSourceCondition | `bool` | Whether the alarm has a source condition |
| Priority | `byte` | Alarm priority |
| DynamicContext | `string` | Dynamic context |

The completed query result is an `AlarmActivityQueryCompletedEventArgs`. It also exposes these result tables:

`DynamicAttachedEntitiesData`:

| Column | Type | Description |
|--------|------|-------------|
| InstanceID | `int` | Alarm instance |
| AttachedEntity | `Guid` | Entity attached to the alarm |

`DynamicUrlsData`:

| Column | Type | Description |
|--------|------|-------------|
| InstanceID | `int` | Alarm instance |
| DynamicUrl | `string` | URL attached to the alarm |

`ForwardsData`:

| Column | Type | Description |
|--------|------|-------------|
| InstanceID | `int` | Alarm instance |
| ForwardedID | `int` | Forward operation identifier |
| ForwardedBy | `Guid` | User that forwarded the alarm |
| ForwardedTime | `DateTime` | Forward time in UTC |

`ForwardedToData`:

| Column | Type | Description |
|--------|------|-------------|
| InstanceID | `int` | Alarm instance |
| ForwardedID | `int` | Forward operation identifier |
| ForwardRecipient | `Guid` | Forward recipient |

## Video queries

Video event, sequence, motion, file, thumbnail, and integrity queries inherit `Cameras` from `VideoQuery`. `CameraConfigurationQuery` declares its own `Cameras` filter. These queries also support the applicable properties inherited from `ReportQuery`, including `TimeRange`, `MaximumResultCount`, `QueryTimeout`, and `SortOrder`. Each section below documents only the class-specific filters.

### Common video event filter and result schema

`BookmarkEventQuery`, `CameraEventQuery`, `MotionEventQuery`, `RecordingEventQuery`, `BlockingVideoEventQuery`, and `FileDeletionEventQuery` all inherit from `VideoEventQuery`. They use the following common filter and return the same result schema.

Common filter:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Events` | `Collection<EventType>` | Event types to return. Except for `RecordingEventQuery`, a new query starts with its default event types. To request a subset, clear the collection and add at least one event type. If the collection is empty when the query executes, the existing event filter remains unchanged. `RecordingEventQuery` is described separately |

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera where the event occurred |
| ArchiveSourceGuid | `Guid` | Archive source identifier |
| EventTime | `DateTime` | Event time in UTC |
| EventType | `uint` | Event type code |
| Value | `uint` | Event-specific value |
| Notes | `string` | Event notes or description |
| XMLData | `string` | Additional XML data |
| Capabilities | `uint` | Event capabilities flags |
| TimeZone | `string` | Camera timezone |
| Thumbnail | `byte[]` | Thumbnail image bytes |

### BookmarkEventQuery

Report type: `Bookmark`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `DescriptionFilter` | `string` | Filter bookmarks by description, partial match |

### CameraEventQuery

Report type: `CameraEvent`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `DescriptionFilter` | `string` | Filter events by description, partial match |
| `ValueFilter` | `int` | Filter by event value |

### MotionEventQuery

Report type: `MotionEvent`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `MotionThreshold` | `int` | Minimum motion threshold |

### RecordingEventQuery

Report type: `RecordingEvent`

A newly created `RecordingEventQuery` has an empty `Events` collection. Add the recording `EventType` values to return. The relevant member names use the ArchivingStarted and ArchivingStopped prefixes, for example, `ArchivingStartedAutomatically`. If `Events` remains empty, the query returns no results.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `StartRecordingFilter` | `bool` | Does not restrict returned rows. Use `Events` instead |
| `StopRecordingFilter` | `bool` | Does not restrict returned rows. Use `Events` instead |

### BlockingVideoEventQuery

Report type: `BlockingVideoEvent`

Uses only inherited filters. Returns the common video event result schema.

### FileDeletionEventQuery

Report type: `FileDeletionEvent`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `DateTimeFilter` | `DateTime` | File-deletion date filter |
| `FileFilter` | `string` | File-name filter |

### SequenceQuery

Report type: `VideoSequence`

Returns time periods when recorded video is available for the selected cameras.

Uses only inherited filters.

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera GUID |
| ArchiveSourceGuid | `Guid` | Archive source identifier |
| StartTime | `DateTime` | Sequence start (UTC) |
| EndTime | `DateTime` | Sequence end (UTC) |
| Capabilities | `uint` | Sequence capabilities flags |
| TimeZone | `string` | Camera timezone |
| EncoderGuid | `Guid` | Video encoder (VideoUnit) |
| UsageGuid | `Guid` | Stream usage identifier |
| OriginGuid | `Guid` | Origin entity identifier |
| MediaTypeGuid | `Guid` | Media type identifier |
| OriginType | `int` | Origin type code |

### MotionQuery

Report type: `VideoMotion`

Returns video sequences that contain motion matching the filter. Inherits from `SequenceQuery` and returns the same result schema as `SequenceQuery`.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `ConsecutivesFrames` | `int` | Minimum consecutive frames of motion |
| `Mask` | `MotionMask` | Motion-detection mask |
| `MotionThreshold` | `int` | Motion threshold, 0 to 100 |
| `TimeBetweenFrames` | `int` | Minimum time between frames, in milliseconds |

### VideoFileQuery

Report type: `VideoFile`

Lists recorded video files available from archive sources.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `IsInfiniteProtection` | `bool` | Has an effect only when `VideoProtectionStates` contains at least one value and `ProtectionEndDate` is not set. When `true`, the query includes infinitely protected files in both the `Protected` and `ProtectedByAlarm` states, even if one or both states are absent from `VideoProtectionStates`, and excludes finitely protected files in those states. When `false`, the property has no effect |
| `ProtectionEndDate` | `DateTime` | Protection end-date filter |
| `SecondStartTime` | `DateTime` | Exclusive upper bound for file start times |
| `VideoProtectionStates` | `IList<VideoProtectionState>` | Filter by protection states |

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera GUID |
| ArchiveSourceGuid | `Guid` | Archive source identifier |
| StartTime | `DateTime` | File start (UTC) |
| EndTime | `DateTime` | File end (UTC) |
| FilePath | `string` | Absolute file path reported by the archive source |
| FileSize | `decimal` | File size in bytes |
| MetadataPath | `string` | Associated metadata path |
| ProtectionStatus | `uint` | Protection state code |
| InfiniteProtection | `bool` | Infinite protection flag |
| Drive | `string` | Drive letter |
| Error | `uint` | Error code if applicable |
| ProtectionEndDateTime | `DateTime` | Protection end time |

### VideoThumbnailQuery

Report type: `Thumbnail`

Returns thumbnail images for cameras at specific times. Configure the requested timestamps with `AddTimestamp`, `AddTimestampRange`, or `AddTimestamps`. Use `GetTimestamps` to retrieve the configured timestamp criteria for a camera.

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| Camera | `Guid` | Camera |
| Timestamp | `DateTime` | Requested timestamp in UTC |
| Thumbnail | `byte[]` | Thumbnail image bytes |
| Context | `Guid` | Context supplied with the request |
| LatestFrame | `DateTime` | Latest available frame time in UTC |

### CameraConfigurationQuery

Report type: `CameraConfiguration`

Searches for cameras by configuration attributes.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Cameras` | `Collection<Guid>` | Camera GUIDs to include |

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| Guid | `Guid` | Camera GUID |
| Manufacturer | `string` | Camera manufacturer |
| Model | `string` | Camera model |
| StreamUsage | `string` | Primary stream usage |
| Schedule | `string` | Associated schedule |
| VideoFormat | `string` | Video format |
| Resolution | `string` | Resolution, for example 1920x1080 |
| RecordingMode | `string` | Recording mode |
| Failover1RecordingMode | `string` | Failover 1 recording mode |
| Failover2RecordingMode | `string` | Failover 2 recording mode |
| NetworkSetting | `string` | Network setting |
| MulticastAddress | `string` | Multicast address |
| Port | `string` | Port |
| Trickling | `string` | Trickling configuration |
| BitRate | `int` | Bit rate, in kbps |
| ImageQuality | `int` | Image quality |
| KeyFrameInterval | `int` | Key frame interval |
| KeyFrameIntervalUnits | `int` | Key frame interval units |
| FrameRate | `int` | Frame rate |
| UnitFirmwareVersion | `string` | Unit firmware version |
| UnitIpAddress | `string` | Unit IP address |
| RetentionPeriod | `int` | Retention period |
| Failover1RetentionPeriod | `int` | Failover 1 retention period |
| Failover2RetentionPeriod | `int` | Failover 2 retention period |
| MotionDetection | `string` | Motion detection state |
| PrivacyProtection | `string` | Privacy protection state |
| BoostOnManualRecording | `string` | Quality boost on manual recording state |
| BoostOnMotionRecording | `string` | Quality boost on motion recording state |
| PostEventRecordingTime | `int` | Post-event recording time |
| PreEventRecordingTime | `int` | Pre-event recording time |
| PrimaryArchivingStreamUsage | `string` | Primary archiving stream usage |
| Failover1ArchivingStreamUsage | `string` | Failover 1 archiving stream usage |
| Failover2ArchivingStreamUsage | `string` | Failover 2 archiving stream usage |

### CameraIntegrityQuery

Report type: `CameraIntegrity`

Returns video tampering detection events. Uses only inherited filters. Requires the camera-integrity feature to be enabled on the target cameras.

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera |
| EventTime | `DateTime` | Event time in UTC |
| EventType | `uint` | Event type code |
| Notes | `string` | Event description |
| Thumbnail | `byte[]` | Thumbnail image bytes |
| Value | `uint` | Event-specific value |

## Archive and transfer queries

These queries return archiver events and statistics, and the history of archive transfer jobs. They use filters specific to Archiver roles and transfer groups rather than the `Cameras` filter used by video queries.

### ArchiverEventQuery

Report type: `ArchiverEvent`

Returns archiver status change events.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Archivers` | `List<Guid>` | Archiver role GUIDs |
| `Events` | `List<EventType>` | Event types to return. The collection starts empty, but a new query uses its default Archiver event types. Adding one or more values replaces the current event filter. Executing with an empty collection leaves the current event filter unchanged |

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| ArchiveSourceGuid | `Guid` | Archive source identifier |
| EventTime | `DateTime` | Event time in UTC |
| EventType | `uint` | Event type code |

### ArchiverStatisticsQuery

Report type: `ArchiverStatisticsReport`

Returns storage usage and performance statistics for an Archiver.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Archivers` | `Collection<Guid>` | Archiver role GUIDs |

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| RoleId | `Guid` | Archiver role GUID |
| ServerId | `Guid` | Server hosting the role |
| ActiveCameras | `int` | Active camera count |
| ArchivingCameras | `int` | Archiving camera count |
| LoadPercent | `double` | Load percentage |
| ReceivingRate | `ulong` | Receiving rate |
| WritingRate | `ulong` | Writing rate |
| ArchivingSpan | `TimeSpan` | Archiving span |
| AvailableSpace | `long` | Available storage bytes |
| FreeSpace | `long` | Free storage bytes |
| UsedSpace | `long` | Used storage bytes |
| ComputerNetworkTrafficIn | `ulong` | Computer inbound network traffic |
| ComputerNetworkTrafficOut | `ulong` | Computer outbound network traffic |
| CloudArchivesUploadSpeedInBytesPerSecond | `ulong` | Cloud upload speed in bytes per second |
| CloudArchivesUploadSpeedStartTime | `DateTime` | Cloud upload speed measurement start |
| CloudArchivesUploadSpeedEndTime | `DateTime` | Cloud upload speed measurement end |
| CloudArchivesBacklogFilesCount | `ulong` | Cloud backlog file count |
| CloudArchivesBacklogOldestFileStartTime | `DateTime` | Cloud backlog oldest file time |
| CloudArchivesBacklogSizeInBytes | `ulong` | Cloud backlog size in bytes |

### ArchiveTransferQuery

Report type: `ArchiveTransferReport`

Lists archive transfers that are scheduled, running, or completed.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `TransferGroupIds` | `Collection<Guid>` | Transfer group GUIDs |
| `OnlyActiveTransfers` | `bool` | Include only active transfers |
| `TotalDuration` | `TimeSpan` | How long the query remains active and receives periodic transfer-state updates. The default is 10 minutes. Values above one hour cause the query to fail |

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| TransferGroupId | `Guid` | Transfer group |
| Name | `string` | Transfer group name |
| Type | `TransferGroupType` | Transfer group type |
| Recurrence | `string` | Currently returns a zero-duration value |
| Status | `TransferStateStatus` | Current transfer status |
| TransferDataSize | `ulong` | Currently returns `0` |
| LastTransferStart | `DateTime` | Last transfer start time |
| LastTransferEnd | `DateTime` | Last transfer end time |
| LastTransferState | `TransferStateStatus` | Last transfer status |
| NextTransfer | `DateTime` | Next scheduled transfer time |
| ArchiveSourceId | `Guid` | Archive source |

### TransferHistoryQuery

Report type: `TransferHistoryReport`

Returns transfer job attempts and completion status.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `ResultsCount` | `int?` | Maximum number of most recent attempts returned for each transfer group after the applicable filters |
| `RowId` | `long?` | Exact transfer-attempt row identifier. When set, the other row filters are not applied; `TransferGroupsToQuery` must still contain the owning transfer group |
| `ResultsTimeRange` | `DateTimeRange` | Include attempts whose `InitialStartTime` is on or after the start and whose `EndTransferTime` is on or before the end |
| `TransferGroupsToQuery` | `List<Guid>` | Transfer group GUIDs |
| `TransferResultsFilter` | `List<TransferResult>` | Does not work as a filter. A nonempty collection causes the query to return no results |
| `TransferTypeFilter` | `List<TransferType>` | Does not work as a filter. A nonempty collection causes the query to return no results |
| `TriggerReasonFilter` | `List<TriggerReason>` | Does not restrict returned rows |

Leave `TriggerReasonFilter`, `TransferResultsFilter`, and `TransferTypeFilter` empty, then filter the corresponding result columns after the query completes.

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| TransferGroupId | `Guid` | Transfer group |
| InitialStartTime | `DateTime` | Initial transfer start time |
| EndTransferTime | `DateTime` | Transfer end time |
| TriggerReason | `TriggerReason` | Reason the transfer started |
| TransferType | `TransferType` | Transfer type |
| TransferResult | `TransferResult` | Transfer result |
| PartialFailure | `bool` | Whether part of the transfer failed |
| RetryCount | `int` | Number of retries |
| RowId | `long` | Transfer-attempt row identifier |

### TransferHistoryDetailsQuery

Report type: `TransferHistoryDetailsReport`

Returns individual file transfers with success or failure details.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `TransferGroupId` | `Guid` | Transfer group used to locate the requested attempt details. If empty or unknown, the query returns no results |
| `TransferAttemptIds` | `List<long>` | Transfer attempt IDs |
| `CollectionIds` | `List<Guid>` | Collection GUIDs |

Result columns:

| Column | Type | Description |
|--------|------|-------------|
| TransferGroupAttemptId | `long` | Transfer group attempt |
| CollectionId | `Guid` | Transferred collection |
| TransferResult | `TransferStateStatus` | Collection transfer status |
| ErrorCode | `TransferResultCode` | Transfer error code |
| TransferredDataSize | `long` | Amount of transferred data |

## See also

- [About the Report Manager](platform-sdk-report-manager): Running queries against the Directory and processing results.
- [Understanding DownloadAllRelatedData and StrictResults](platform-sdk-download-all-related-data-and-strict-results): How configuration queries control which entities load and which appear in the result.
- [About entities](platform-sdk-entities): Entity types, identifiers, configuration queries, and entity operations.
