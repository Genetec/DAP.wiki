# ReportManager query reference

## Entity configuration queries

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
| `PageSize` | `int` | Results per page |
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

### CredentialConfigurationQuery

Report type: `CredentialConfiguration`

Search for credentials.

Inherits all `EntityConfigurationQuery` filters, plus:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `UniqueIds` | `CredentialUniqueIdCollection` | Credential unique IDs to search for |
| `FormatType` | `List<Guid>` | Credential format GUIDs to filter by |
| `UnassignedOnly` | `bool` | `true` = unassigned only, `false` = assigned only |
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

Additional Result Columns:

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

### IntrusionAreaActivityQuery

Report type: `IntrusionAreaActivity`

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `IntrusionAreas` | `Collection<Guid>` | IntrusionArea GUIDs, Area GUIDs, or `SystemConfiguration.SystemConfigurationGuid` |

Result Columns:

| Column | Type | Description |
|--------|------|-------------|
| Timestamp | `DateTime` | Event time (UTC) |
| EventType | `int` | Event type code |
| IntrusionAreaId | `Guid` | Intrusion area GUID |
| IntrusionUnitId | `Guid` | Intrusion unit GUID |
| DeviceId | `Guid` | Device GUID |
| SourceGuid | `Guid` | Source entity |
| TimeZoneId | `string` | Timezone ID |
| OccurrencePeriod | `int` | Offline period type |
| InitiatorId | `Guid` | User or cardholder who initiated |

### IntrusionUnitQuery

Report type: `IntrusionUnitActivity`

Query intrusion unit activity events.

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
| `AckReason` | `ICollection<AckReason>` | Acknowledgement reasons |
| `InvestigatedBy` | `Collection<Guid>` | Users who investigated |
| `TriggerEntities` | `ICollection<Guid>` | Triggering entities |
| `TriggerEvents` | `ICollection<EventType>` | Triggering event types |
| `DynamicContext` | `string` | Dynamic context filter |
| `User` | `Guid` | Recipient user |

Result Columns:

| Column | Type | Description |
|--------|------|-------------|
| InstanceID | `int` | Alarm instance ID |
| Alarm | `Guid` | Alarm entity GUID |
| TriggerEntity | `Guid` | Entity that triggered |
| TriggerEvent | `int` | Triggering event type |
| TriggerTime | `DateTime` | Time triggered (UTC) |
| AckedTime | `DateTime` | Time acknowledged |
| AckedBy | `Guid` | User who acknowledged |
| CreationTime | `DateTime` | Alarm creation time |
| OfflinePeriod | `OfflinePeriodType` | Offline period |
| AckReason | `int` | Acknowledgement reason |
| ExternalInstanceID | `int` | External instance ID |
| InvestigatedBy | `Guid` | User who investigated |
| InvestigatedTime | `DateTime` | Investigation time |
| State | `byte` | Alarm state |
| Priority | `byte` | Alarm priority |
| DynamicContext | `string` | Dynamic context |

## Video queries

All video queries inherit the `Cameras` filter from the `VideoQuery` base class and the `TimeRange`, `MaximumResultCount`, `QueryTimeout`, and `SortOrder` filters from `ReportQuery`. Each section below documents only the class-specific filters.

### Common video event result schema

`BookmarkEventQuery`, `CameraEventQuery`, `MotionEventQuery`, `RecordingEventQuery`, `BlockingVideoEventQuery`, and `FileDeletionEventQuery` all inherit from `VideoEventQuery` and return the same result schema:

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera where the event occurred |
| ArchiveSourceGuid | `Guid` | Archiver Agent entity |
| EventTime | `DateTime` | Event time (UTC), ISO 8601 |
| EventType | `uint` | Event type code |
| Value | `uint` | Event-specific value |
| Notes | `string` | Event notes or description |
| XMLData | `string` | Additional XML data |
| Capabilities | `uint` | Event capabilities flags |
| TimeZone | `string` | Camera timezone |
| Thumbnail | `byte[]` | Thumbnail image bytes, base64-encoded in JSON responses |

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

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `StartRecordingFilter` | `bool` | Include recording-start events |
| `StopRecordingFilter` | `bool` | Include recording-stop events |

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

Result Columns:

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera GUID |
| ArchiveSourceGuid | `Guid` | Archiver Agent entity |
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

Lists recorded video files on an Archiver.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `IsInfiniteProtection` | `bool` | Include only files with infinite protection |
| `ProtectionEndDate` | `DateTime` | Protection end-date filter |
| `SecondStartTime` | `DateTime` | Secondary time filter |
| `VideoProtectionStates` | `IList<VideoProtectionState>` | Filter by protection states |

Result Columns:

| Column | Type | Description |
|--------|------|-------------|
| CameraGuid | `Guid` | Camera GUID |
| ArchiveSourceGuid | `Guid` | Archiver Agent entity |
| StartTime | `DateTime` | File start (UTC) |
| EndTime | `DateTime` | File end (UTC) |
| FilePath | `string` | Absolute path on the Archiver |
| FileSize | `decimal` | File size in bytes |
| MetadataPath | `string` | Associated metadata path |
| ProtectionStatus | `uint` | Protection state code |
| InfiniteProtection | `bool` | Infinite protection flag |
| Drive | `string` | Drive letter |
| Error | `uint` | Error code if applicable |
| ProtectionEndDateTime | `DateTime` | Protection end time |

### VideoThumbnailQuery

Report type: `Thumbnail`

Returns thumbnail images for cameras at specific times. Uses only inherited filters.

### CameraConfigurationQuery

Report type: `CameraConfiguration`

Searches for cameras by configuration attributes.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Cameras` | `Collection<Guid>` | Camera GUIDs to include |

Result Columns:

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

## Archive and transfer queries

These queries return archiver events and statistics, and the history of archive transfer jobs. They use filters specific to Archiver roles and transfer groups rather than the `Cameras` filter used by video queries.

### ArchiverEventQuery

Report type: `ArchiverEvent`

Returns archiver status change events.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Archivers` | `List<Guid>` | Archiver role GUIDs |
| `Events` | `List<EventType>` | Event types to include |

### ArchiverStatisticsQuery

Report type: `ArchiverStatisticsReport`

Returns storage usage and performance statistics for an Archiver.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `Archivers` | `Collection<Guid>` | Archiver role GUIDs |

Result Columns:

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
| `TotalDuration` | `TimeSpan` | Duration filter |

### TransferHistoryQuery

Report type: `TransferHistoryReport`

Returns transfer job attempts and completion status.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `ResultsCount` | `int?` | Result count filter |
| `RowId` | `long?` | Row ID filter |
| `ResultsTimeRange` | `DateTimeRange` | Time range filter |
| `TransferGroupsToQuery` | `List<Guid>` | Transfer group GUIDs |
| `TransferResultsFilter` | `List<TransferResult>` | Filter by result values |
| `TransferTypeFilter` | `List<TransferType>` | Filter by transfer type |
| `TriggerReasonFilter` | `List<TriggerReason>` | Filter by trigger reason |

### TransferHistoryDetailsQuery

Report type: `TransferHistoryDetailsReport`

Returns individual file transfers with success or failure details.

Filters:

| Filter property | Type | Description |
|-----------------|------|-------------|
| `TransferGroupId` | `Guid` | Transfer group GUID |
| `TransferAttemptIds` | `List<long>` | Transfer attempt IDs |
| `CollectionIds` | `List<Guid>` | Collection GUIDs |

## See also

- [About the Report Manager](platform-sdk-report-manager): Running queries against the Directory and processing results.
- [Understanding DownloadAllRelatedData and StrictResults](platform-sdk-download-all-related-data-and-strict-results): How configuration queries control which entities load and which appear in the result.
- [About entities](platform-sdk-entities): Entity model and `IPartitionSupport`.
