# Web SDK enumerations

The Web SDK uses these enumerations in requests and responses.

> [!NOTE]
> Use these names exactly as shown when constructing requests and parsing responses. Some identifiers use unconventional spellings that must be preserved.

## ActivityType enumeration

This enumeration lists system activity and audit trail types in Security Center. Use these names in activity trail reports and queries (`Activities@...`).

| ActivityType | Value | Description |
|--------------|------:|-------------|
| None | 0 | Not specified |
| EntityConnection | 1 | Live streaming started |
| EntityDisconnection | 2 | Live streaming stopped |
| Playback | 3 | Video playback started |
| PrintSnapshot | 4 | Snapshot printed |
| SaveSnapshot | 5 | Snapshot saved |
| PtzCommands | 6 | Pan-tilt-zoom (PTZ) command sent |
| VideoExport | 7 | Video export started |
| EnableVisualTracking | 8 | Visual tracking enabled |
| DisableVisualTracking | 9 | Visual tracking disabled |
| PlaybackBookmarkModified | 10 | Playback bookmark modified |
| PlaybackBookmarkDeleted | 11 | Playback bookmark deleted |
| RebootVideoUnit | 12 | Video unit rebooted |
| IdentifyVideoUnit | 13 | Video unit identified |
| GenerateReport | 14 | Report generated |
| PrintReport | 15 | Report printed |
| ExportReport | 16 | Report exported |
| PrintHitEvidenceReport | 17 | Hit evidence report printed |
| ApplicationUpdate | 20 | Application updated |
| PlateFiltering | 21 | Plate filtering modified |
| PlateEditor | 22 | Plate list edited |
| CardholderCredentialRequested | 23 | Credential requested for cardholder |
| CardholderCredentialRequestCancelled | 24 | Cardholder credential request canceled |
| CardholderCredentialRequestCompleted | 25 | Cardholder credential request completed |
| BadgePrinted | 26 | Badge printed |
| AnalogMonitorConnected | 27 | Analog monitor connected |
| AnalogMonitorDisconnected | 28 | Analog monitor disconnected |
| ThreatLevelSet | 29 | Threat level set |
| ThreatLevelReset | 30 | Threat level reset |
| SubscribedToRemoteSecurityDesk | 31 | Subscribed to remote Security Desk |
| UnsubscribedFromRemoteSecurityDesk | 32 | Unsubscribed from remote Security Desk |
| UserLoggedOn | 33 | User logged on |
| UserLoggedOff | 34 | User logged off |
| CameraBlocked | 35 | Camera blocked |
| CameraUnblocked | 36 | Camera unblocked |
| VideoArchiveDeleted | 37 | Video archive deleted |
| OutputTriggered | 38 | Output triggered |
| AlarmAcknowledged | 39 | Alarm acknowledged |
| ForciblyAcknowledgedAlarm | 40 | Alarm forcibly acknowledged |
| ForciblyAcknowledgedAllAlarm | 41 | All alarms forcibly acknowledged |
| AlarmTriggered | 42 | Alarm triggered |
| AlarmSnoozed | 43 | Alarm snoozed |
| AlarmForwarded | 44 | Alarm forwarded |
| ArchiveDuplicationStarted | 45 | Archive duplication started |
| ArchiveDuplicationStopped | 46 | Archive duplication stopped |
| UnitTricklingStarted | 47 | Unit trickling started |
| UnitTricklingStopped | 48 | Unit trickling stopped |
| ArchiveBackupStarted | 49 | Archive backup started |
| ArchiveBackupStopped | 50 | Archive backup stopped |
| ArchiveRestoreStarted | 51 | Archive restore started |
| ArchiveRestoreStopped | 52 | Archive restore stopped |
| ArmZone | 53 | Zone armed |
| DisarmZone | 54 | Zone disarmed |
| MasterArmIntrusionArea | 55 | Intrusion area master armed |
| PerimeterArmIntrusionArea | 56 | Intrusion area perimeter armed |
| DisarmIntrusionArea | 57 | Intrusion area disarmed |
| TriggerIntrusionArea | 58 | Intrusion area triggered |
| ShuntDevice | 59 | Device shunted |
| ForgiveAntipassbackViolation | 60 | Antipassback violation forgiven |
| DoorManuallyUnlocked | 61 | Door manually unlocked |
| DoorMaintenanceModeSet | 62 | Door maintenance mode enabled |
| DoorMaintenanceModeCancelled | 63 | Door maintenance mode canceled |
| LockingOverrideOfDoorUnlockSchedule | 64 | Locking override of door schedule |
| UnlockingOverrideOfDoorUnlockingSchedule | 65 | Unlocking override of door schedule |
| UnlockScheduleOverrideCancelled | 66 | Unlock schedule override canceled |
| PrintReadEvidenceReport | 67 | Read evidence report printed |
| ReconnectVideoUnit | 68 | Video unit reconnected |
| EditRead | 69 | License plate read edited |
| LprUnitTriggerRead | 70 | License plate recognition (LPR) unit read triggered |
| UserLogonFailed | 71 | User logon failed |
| VideoRequestNotSuccessful | 72 | Video request failed |
| ProtectLprEvent | 73 | LPR event protected |
| UnprotectLprEvent | 74 | LPR event unprotected |
| ArchiveConsolidationStarted | 75 | Archive consolidation started |
| ArchiveConsolidationStopped | 76 | Archive consolidation stopped |
| PrivacyProtectionRemoved | 77 | Privacy protection removed |
| ImageExported | 78 | Image exported |
| PivmCardExtractionStarted | 79 | Personal identity verification module (PIVM) card extraction started |
| PivmCardAuthenticationFailed | 80 | PIVM card authentication failed |
| PivmCardExtractionCompleted | 81 | PIVM card extraction completed |
| PivmCardExtractionCancelled | 82 | PIVM card extraction canceled |
| MobileCredentialBatchEnrollmentStarted | 83 | Mobile credential batch enrollment started |
| MobileCredentialInvitationResent | 84 | Mobile credential invitation resent |
| MobileCredentialInvitationCanceled | 85 | Mobile credential invitation canceled |
| PivmCardBiometricsValidationFailed | 86 | PIVM biometrics validation failed |
| PivmCardBiometricsValidationSucceeded | 87 | PIVM biometrics validation succeeded |
| AlprAnalysisReportGenerated | 88 | Automatic license plate recognition (ALPR) analysis report generated |
| ElevatorSystemExportStarted | 89 | Elevator system export started |
| TemporaryCardAssigned | 90 | Temporary card assigned |
| TemporaryCardReturned | 91 | Temporary card returned |
| LockingOverrideOfFloorAccessSchedule | 92 | Locking override of floor access schedule |
| UnlockingOverrideOfFloorAccessSchedule | 93 | Unlocking override of floor access schedule |
| OverrideOfFloorAccessScheduleCancelled | 94 | Floor access schedule override canceled |
| EvacuationStartedActionSent | 95 | Evacuation started action sent |
| EvacuationStoppedActionSent | 96 | Evacuation stopped action sent |
| MobileCredentialStatusRefreshed | 97 | Mobile credential status refreshed |
| MobileCredentialRevoked | 98 | Mobile credential revoked |

## ApplicationType enumeration

This enumeration identifies the Security Center application associated with an activity trail entry. Use these names in activity trail report queries (`Applications@...`).

| ApplicationType | Value | Description |
|-----------------|------:|-------------|
| None | 0 | No application type |
| ConfigTool | 1 | Config Tool application |
| AccessManager | 2 | Access Manager application |
| AccessDatastore | 3 | Access datastore application |
| Sdk | 4 | SDK application |
| SecurityDesk | 5 | Security Desk application |
| IntegrationService | 6 | Integration service application |
| MobileServer | 7 | Security Center Mobile server application |
| MobileServerSlave | 8 | Security Center Mobile slave server application |
| WebClient | 9 | Security Center Mobile Web Client |
| MobileClient | 10 | Security Center Mobile client |
| Federation | 11 | Monitoring Federation |
| RoamingFederation | 12 | Roaming Federation |
| AccessDatastoreMacroManager | 13 | Macro application |
| GcsRemote | 14 | GCS role controller |
| SaasOperation | 15 | SaaS operation application |
| SaasConfiguration | 16 | SaaS configuration application |
| WebConfiguration | 17 | Web configuration application |

## CameraFeatureCapabilities enumeration

This enumeration lists the camera feature capabilities supported by video units in Security Center. Use these values with `SetFeatureSupported`.

| Capability | Value | Description |
|------------|------:|-------------|
| Trickling | 0 | Video trickling from edge |
| Backup | 1 | Archive backup |
| Restore | 2 | Archive restore |
| EdgeTrickling | 3 | Edge trickling |
| Thumbnails | 4 | Video thumbnail generation |
| Bookmarks | 5 | Video bookmarks |
| MotionSearch | 6 | Motion search |
| DegradeVideo | 7 | Video stream degradation |
| BlockCamera | 8 | Camera blocking |
| LiveVideo | 9 | Live video streaming |
| StreamUsage | 10 | Stream usage reporting |
| DigitalZoom | 11 | Digital zoom |
| Snapshot | 12 | Video snapshot capture |
| LiveCache | 13 | Live cache |
| VideoInfo | 14 | Video stream information |
| ProtectVideoFile | 15 | Video file protection |
| Transparency | 16 | Video stream transparency |
| Playback | 17 | Recorded video playback |
| NetworkTrace | 18 | Network tracing |
| Ping | 19 | Unit ping diagnostic |
| Ptz | 20 | Pan-tilt-zoom control |
| LockPtz | 21 | PTZ locking |
| EnhancedPtz | 22 | Enhanced PTZ features |
| PtzCoordinates | 23 | Absolute PTZ coordinate positioning |
| Lens | 24 | Lens control |
| CustomIcons | 25 | Custom camera icons |
| PtzPriority | 26 | PTZ priority management |
| CopyConfig | 27 | Camera configuration copy |
| MotionDetection | 28 | Motion detection |
| CameraColor | 29 | Camera color adjustment |
| CameraStreams | 30 | Multiple camera streams |
| Hardware | 31 | Hardware capabilities |
| Recording | 32 | Video recording |
| VisualTracking | 33 | Visual tracking between cameras |
| ArchiveStorageDetails | 34 | Archive storage details |
| VideoPage | 35 | Video configuration page |
| SystemStatus | 36 | System status monitoring |
| RecordOnAuxArc | 37 | Recording on Auxiliary Archiver |
| RecordOnEdge | 38 | Recording on edge storage |
| ForensicSearch | 39 | Forensic video search |
| Overlay | 40 | Metadata and text overlay |
| Encrypted | 41 | Encrypted video stream |
| PtzConnectionShareable | 42 | Shareable PTZ connection |
| DeniedRetrieveCloudArchives | 43 | Cloud archive retrieval denied |
| CameraConfigurationReport | 44 | Camera configuration report |
| CameraEventReport | 45 | Camera event report |
| Location | 46 | Geographic location |
| LocationEdit | 47 | Location editing |
| PrivacyProtection | 48 | Privacy protection and pixelation |
| CameraSwap | 49 | Camera swapping |
| MaintenanceMode | 50 | Maintenance mode |
| CloudForensicSearch | 51 | Cloud forensic search |
| StillFrames | 52 | Still frame extraction |

## CameraPlaybackCapabilities enumeration

Playback capabilities supported by cameras in Security Center. Use these names with `SetPlaybackCapabilitiesSupported`.

| Capability | Value | Description |
|------------|------:|-------------|
| Play | 0 | Playback |
| Pause | 1 | Pause playback |
| SmoothRewind | 2 | Smooth rewind |
| FastRewind | 3 | Fast rewind |
| FastForward | 4 | Fast forward |
| Slow | 5 | Slow-motion playback |
| Loop | 6 | Looping playback |
| Audio | 7 | Audio playback |
| Speed_1_8X | 8 | 1/8x playback speed |
| Speed_1_4X | 9 | 1/4x playback speed |
| Speed_1_3X | 10 | 1/3x playback speed |
| Speed_1_2X | 11 | 1/2x playback speed |
| Speed_1X | 12 | Normal 1x playback speed |
| Speed_2X | 13 | 2x playback speed |
| Speed_4X | 14 | 4x playback speed |
| Speed_6X | 15 | 6x playback speed |
| Speed_8X | 16 | 8x playback speed |
| Speed_10X | 17 | 10x playback speed |
| Speed_20X | 18 | 20x playback speed |
| Speed_40X | 19 | 40x playback speed |
| Speed_100X | 20 | 100x playback speed |
| Speed_R1_8X | 21 | Reverse 1/8x playback speed |
| Speed_R1_4X | 22 | Reverse 1/4x playback speed |
| Speed_R1_3X | 23 | Reverse 1/3x playback speed |
| Speed_R1_2X | 24 | Reverse 1/2x playback speed |
| Speed_R1X | 25 | Reverse 1x playback speed |
| Speed_R2X | 26 | Reverse 2x playback speed |
| Speed_R4X | 27 | Reverse 4x playback speed |
| Speed_R6X | 28 | Reverse 6x playback speed |
| Speed_R8X | 29 | Reverse 8x playback speed |
| Speed_R10X | 30 | Reverse 10x playback speed |
| Speed_R20X | 31 | Reverse 20x playback speed |
| Speed_R40X | 32 | Reverse 40x playback speed |
| Speed_R100X | 33 | Reverse 100x playback speed |
| Export | 34 | Video export |
| ExportFormat_G64 | 35 | Export in G64 format |
| ExportFormat_G64x | 36 | Export in G64x format |
| ExportFormat_ASF | 37 | Export in ASF format |
| ExportFormat_Other | 38 | Export in custom format |
| Export_SpecifyName | 39 | Specify export file name |
| ExportFormat_Mp4 | 40 | Export in MP4 format |

## EntityType enumeration

This enumeration lists all entity types available in Security Center. Use these values in queries, filters, and entity creation operations.

| EntityType | Value | Create | Delete | Description |
|------------|-------|--------|--------|-------------|
| None | 0 | No | No | Not specified |
| AccessPoint | 1 | No | Yes | Access point entity |
| AccessRule | 2 | Yes | Yes | Access rule entity |
| Alarm | 3 | Yes | Yes | Alarm entity |
| Application | 4 | No | No | Application entity |
| Area | 5 | Yes | Yes | Area entity |
| Camera | 6 | Yes | Yes | Camera entity |
| Cardholder | 7 | Yes | Yes | Cardholder entity |
| CardholderGroup | 8 | Yes | Yes | Cardholder group entity |
| Credential | 9 | Yes | Yes | Credential entity |
| Device | 10 | No | Yes | Device entity |
| Door | 11 | Yes | Yes | Door entity |
| Elevator | 12 | Yes | Yes | Elevator entity |
| Role | 13 | Yes | No | Role entity for units, servers, and plugins |
| OutputBehavior | 14 | No | No | Output behavior entity |
| Partition | 15 | Yes | Yes | Partition entity |
| SystemConfiguration | 16 | No | No | System configuration entity |
| Schedule | 18 | Yes | Yes | Schedule entity |
| Unit | 19 | Yes | Yes | Access control unit entity |
| User | 20 | Yes | Yes | User entity |
| UserGroup | 21 | Yes | Yes | User group entity |
| Visitor | 22 | Yes | Yes | Visitor entity |
| Zone | 23 | Yes | Yes | Zone entity |
| Macro | 24 | Yes | Yes | Macro entity |
| CashRegister | 25 | Yes | Yes | Cash register entity |
| ReportTemplate | 26 | No | No | Legacy report template entity, now obsolete |
| LprUnit | 27 | Yes | Yes | License plate recognition unit entity |
| Patroller | 28 | Yes | Yes | Patroller entity |
| Permit | 29 | Yes | Yes | Permit entity |
| HotlistRule | 30 | Yes | Yes | LPR hotlist rule entity |
| OvertimeRule | 31 | No | No | LPR overtime rule entity |
| PermitRule | 32 | No | No | LPR permit rule entity |
| SharedPermitRule | 33 | No | No | LPR shared permit rule entity |
| UserTask | 34 | No | No | User task entity |
| IntrusionArea | 35 | No | Yes | Intrusion area entity |
| IntrusionUnit | 36 | Yes | Yes | Intrusion unit entity |
| Server | 37 | No | No | Server entity |
| Asset | 38 | Yes | Yes | Asset entity |
| VideoUnit | 39 | No | No | Video unit entity |
| File | 40 | No | No | File entity for audio, pictures, and other file types |
| Monitor | 41 | No | No | Monitor entity in Security Desk |
| ThreatLevel | 43 | Yes | Yes | Threat level entity |
| Stream | 44 | No | No | Stream entity |
| Network | 45 | Yes | No | Network entity |
| Agent | 46 | No | No | Agent entity |
| Route | 47 | No | No | Route entity |
| Badge | 48 | No | No | Badge template entity |
| Sequence | 49 | No | No | Camera sequence entity |
| TilePlugin | 50 | Yes | Yes | Tile plugin entity |
| LprMlpiRule | 51 | No | No | LPR parking facility rule entity |
| ScheduledTask | 52 | Yes | Yes | Scheduled task entity |
| AnalogMonitor | 53 | Yes | Yes, when `RunningState` is `NotRunning` | Analog monitor entity |
| AnalogMonitorGroup | 54 | Yes | Yes | Analog monitor group entity |
| Map | 55 | No | No | Map entity |
| ParkingZone | 56 | Yes | Yes | Parking zone entity in the AutoVu solution |
| ParkingRule | 57 | Yes | Yes | Parking rule entity for the AutoVu solution |
| CustomEntity | 58 | Yes | Yes | Custom entity defined by plugin |
| TileLayout | 59 | Yes | Yes | Tile layout entity |
| DoorTemplate | 60 | Yes | Yes | Door template entity |
| InterfaceModuleDeviceDefinition | 61 | No | No | Interface module device definition entity |
| InterfaceModule | 62 | No | Yes | Access control interface module entity |
| TransferGroup | 63 | Yes | Yes | Transfer group entity |
| EventFilterConfiguration | 64 | No | No | Event filter configuration entity |

## EventType enumeration

This enumeration lists system event types in Security Center. Use these IDs when subscribing to events or filtering event streams. To raise a custom event, use the custom event ID with `/events/RaiseCustomEvent` (see [Monitoring events and alarms](web-sdk-events-and-alarms#custom-events)).

The `Can raise` column shows whether you can raise the event type through the Web SDK `/events/RaiseEvent` endpoint. Check the source entity’s `SupportedEvents` property to identify the events it generates. For details, see [Raise a system event](web-sdk-events-and-alarms#raise-a-system-event).

| Event name | ID | Can raise | Description |
|------------|---:|:---------:|-------------|
| ManualAction | 1 | No | Manual action event |
| AlarmTriggered | 2 | No | Alarm triggered |
| AlarmAcknowledged | 3 | No | Alarm acknowledged |
| ApplicationConnected | 4 | No | Application connected |
| ApplicationDisconnected | 5 | No | Application disconnected |
| CameraLiveBookmarkAdded | 6 | No | Camera live bookmark added |
| CameraPlaybackBookmarkAdded | 7 | No | Camera playback bookmark added |
| CameraMotionOn | 8 | Yes | Camera motion detected |
| CameraMotionOff | 9 | Yes | Camera motion stopped |
| CardholderAccessGranted | 10 | Yes | Cardholder access granted |
| CardholderAccessRefused | 11 | Yes | Cardholder access refused |
| CardholderInactive | 13 | No | Cardholder inactive |
| CardholderAntipassback | 14 | No | Cardholder antipassback violation |
| CustomEvent | 15 | Yes | Custom event |
| UnitConnected | 16 | No | Unit connected |
| UnitDisconnected | 17 | No | Unit disconnected |
| UnitACFail | 18 | No | Unit AC power failure |
| UnitBatFail | 19 | No | Unit battery failure |
| UserLoggedOn | 20 | No | User logged on |
| UserLoggedOff | 21 | No | User logged off |
| DoorRexOn | 22 | Yes | Request-to-exit (REX) sensor activated |
| DoorRexOff | 23 | Yes | Request-to-exit (REX) sensor deactivated |
| DoorOpenedForTooLong | 24 | No | Door opened for too long |
| DoorPullStationActivated | 25 | No | Door pull station activated |
| DoorPullStationNormal | 26 | No | Door pull station normal |
| DoorOpen | 27 | No | Door opened |
| DoorClose | 28 | No | Door closed |
| DoorForcedOpen | 29 | No | Obsolete. Use DoorOpenWhileLockSecure |
| DoorLock | 30 | No | Door locked |
| DoorUnlock | 31 | No | Door unlocked |
| DoorOpenWhileLockSecure | 32 | No | Door opened while lock secure |
| AccessUnknownCredential | 33 | Yes | Access with unknown credential |
| AccessUnassignedCredential | 34 | Yes | Access with unassigned credential |
| AccessGranted | 35 | Yes | Access granted |
| AccessRefused | 36 | Yes | Access refused |
| AccessExpiredCredential | 37 | Yes | Access with expired credential |
| AccessStolenCredential | 38 | Yes | Access with stolen credential |
| AccessLostCredential | 39 | Yes | Access with lost credential |
| AccessInactiveCredential | 40 | Yes | Access with inactive credential |
| AccessInactivePerson | 41 | Yes | Access by inactive person |
| DoorTamper | 42 | No | Door tampered |
| InputTroubleShort | 43 | No | Input trouble caused by a short circuit |
| InputTroubleOpen | 44 | No | Input trouble caused by an open circuit |
| AreaFirstManIn | 45 | No | Area first person in |
| AreaLastManOut | 46 | No | Area last person out |
| AreaAntipassbackDetected | 47 | No | Area antipassback detected |
| AreaAntipassbackForgiven | 48 | No | Area antipassback forgiven |
| CredentialUnassigned | 49 | No | Credential unassigned |
| CredentialExpired | 50 | No | Credential expired |
| CredentialStolen | 51 | No | Credential stolen |
| CredentialLost | 52 | No | Credential lost |
| CredentialInactive | 53 | No | Credential inactive |
| ZoneGlassBreak | 54 | No | Zone glass break |
| ZoneWindowOpened | 55 | No | Zone window opened |
| ZoneWindowClosed | 56 | No | Zone window closed |
| ZoneDeadBoltLocked | 57 | No | Zone deadbolt locked |
| ZoneDeadBoltUnlocked | 58 | No | Zone deadbolt unlocked |
| ZoneKnobInplace | 59 | No | Zone knob in place |
| ZoneKnobRotated | 60 | No | Zone knob rotated |
| ZoneLockSecured | 61 | No | Zone lock secured |
| ZoneLockReleased | 62 | No | Zone lock released |
| MacroStarted | 63 | No | Macro started |
| MacroCompleted | 64 | No | Macro completed |
| MacroAborted | 65 | No | Macro aborted |
| PeopleCountReset | 66 | No | People count reset |
| AreaCardholderRemoved | 68 | No | Cardholder removed from area |
| AreaMaxOccupancyReached | 69 | Yes | Area max occupancy reached |
| AreaMaxOccupancyExceeded | 70 | Yes | Area max occupancy exceeded |
| AreaBelowMaxOccupancy | 71 | Yes | Area below max occupancy |
| AreaDuressPinEntered | 72 | Yes | Duress PIN entered at area |
| CardholderDuressPinEntered | 73 | Yes | Duress PIN entered by cardholder |
| AreaEvacuationStarted | 74 | Yes | Area evacuation started |
| AreaEvacuationEnded | 75 | Yes | Area evacuation ended |
| AreaMusteringStarted | 76 | Yes | Area mustering started |
| AreaMusteringEnded | 77 | Yes | Area mustering ended |
| AreaCardholderAdded | 80 | No | Cardholder added to area |
| AlarmAcknowledgedAlternate | 81 | No | Alternate alarm acknowledgment |
| AlarmConditionCleared | 82 | No | Alarm condition cleared |
| AlarmContextChanged | 83 | No | Alarm context changed |
| LprRead | 256 | No | License plate read |
| LprHit | 257 | No | License plate hit |
| ProcessMlpiResultsResultEvent | 258 | No | Machine learning plate interpretation (MLPI) results processed |
| LprOffloadSucceeded | 259 | No | LPR offload succeeded |
| LprOffloadFailed | 260 | No | LPR offload failed |
| LprNoMatch | 261 | No | License plate no match |
| LprHotlistChanged | 262 | No | LPR hotlist changed |
| IntrusionAreaDuress | 512 | No | Intrusion area duress |
| IntrusionAreaEntryDelay | 513 | No | Intrusion area entry delay |
| IntrusionAreaAlarmActivated | 514 | No | Intrusion area alarm activated |
| IntrusionAreaArming | 515 | No | Intrusion area arming |
| IntrusionAreaArmingPostponed | 516 | No | Intrusion area arming postponed |
| IntrusionAreaMasterArmed | 517 | No | Intrusion area master armed |
| IntrusionAreaPerimeterArmed | 518 | No | Intrusion area perimeter armed |
| IntrusionAreaDisarmed | 519 | No | Intrusion area disarmed |
| IntrusionAreaInputTrouble | 520 | No | Intrusion area input trouble |
| IntrusionAreaInputBypassActivated | 521 | No | Intrusion area input bypass activated |
| IntrusionAreaInputBypassDeactivated | 522 | No | Intrusion area input bypass deactivated |
| IntrusionAreaForcedArming | 523 | No | Intrusion area forced arming |
| IntrusionAreaCanceledAlarm | 524 | No | Intrusion area alarm canceled |
| IntrusionAreaAlarmSilenced | 530 | No | Intrusion area alarm silenced |
| ZoneArmed | 768 | No | Zone armed |
| ZoneDisarmed | 769 | No | Zone disarmed |
| ZoneMaintenanceOn | 770 | No | Zone maintenance on |
| ZoneMaintenanceOff | 771 | No | Zone maintenance off |
| ZoneWarningUnitOffline | 772 | No | Zone warning unit offline |
| ZoneWarningUnitOnline | 773 | No | Master unit controlling the zone is online |
| DoorMaintenanceOff | 848 | No | Door maintenance off |
| DoorMaintenanceOn | 849 | No | Door maintenance on |
| DoorScheduledLock | 850 | No | Door scheduled lock |
| DoorScheduledUnlock | 851 | No | Door scheduled unlock |
| DoorWarningUnitOffline | 852 | No | Door warning unit offline |
| DoorManuallyUnlocked | 853 | No | Door manually unlocked |
| DoorDoubleBadgeOn | 854 | Yes | Door double badge activated |
| DoorDoubleBadgeOff | 855 | Yes | Door double badge deactivated |
| CardholderDoubleBadgeOn | 856 | Yes | Cardholder double badge activated |
| CardholderDoubleBadgeOff | 857 | Yes | Cardholder double badge deactivated |
| CredentialDoubleBadgeOn | 864 | Yes | Credential double badge activated |
| CredentialDoubleBadgeOff | 865 | Yes | Credential double badge deactivated |
| SupervisorInAccessRuleActivated | 866 | No | Supervisor in access rule activated |
| SupervisorInUnlockingScheduleActivated | 867 | No | Supervisor in unlocking schedule activated |
| DoorOnline | 868 | No | Door online |
| InterfaceOnline | 869 | No | Interface online |
| InterfaceOffline | 870 | No | Interface offline |
| DoorUnsecured | 871 | No | Door unsecured |
| DoorSecured | 872 | No | Door secured |
| EmergencyDoorRex | 873 | No | Emergency door REX |
| EmergencyDoorUnlockPostponed | 874 | No | Emergency door unlock postponed |
| EmergencyDoorUnlocked | 875 | No | Emergency door unlocked |
| EmergencyDoorUnlockedOperatorUnlock | 876 | No | Emergency door unlocked by operator |
| EmergencyDoorUnlockedReleaseDelayTimeExpired | 877 | No | Emergency door unlocked after the release delay expired |
| EmergencyDoorUnlockedExtensionGuardLockingExpired | 878 | No | Emergency door unlocked after extension guard locking expired |
| EmergencyDoorUnlockedMaximumLockingTimeExpired | 879 | No | Emergency door unlocked after the maximum locking time expired |
| EmergencyDoorUnlockedHostConnectionTimeout | 880 | No | Emergency door unlocked after the host connection timed out |
| EmergencyDoorReset | 881 | No | Emergency door reset |
| EmergencyDoorResetRemoteOperator | 882 | No | Emergency door reset by remote operator |
| EmergencyDoorResetPhysicalButton | 883 | No | Emergency door reset by physical button |
| EmergencyDoorResetAuto | 884 | No | Emergency door auto reset |
| AccessControlUnitWarningActivated | 885 | No | Access control unit warning activated |
| AccessControlUnitWarningDeactivated | 886 | No | Access control unit warning deactivated |
| EmergencyDoorTestStarted | 887 | No | Emergency door test started |
| EmergencyDoorTestSucceeded | 888 | No | Emergency door test succeeded |
| EmergencyDoorTestFailed | 889 | No | Emergency door test failed |
| EmergencyDoorTestFailedAborted | 891 | No | Emergency door test aborted |
| EmergencyDoorTestFailedReaderShunted | 892 | No | Emergency door test failed because the reader is shunted |
| EmergencyDoorTestFailedDoorNotSecured | 893 | No | Emergency door test failed because the door is not secured |
| EmergencyDoorTestFailedError | 894 | No | Emergency door test failed because of an error |
| EmergencyDoorTestFailedUnlockFailed | 895 | No | Emergency door test failed because the door did not unlock |
| EmergencyDoorTestFailedRelockFailed | 896 | No | Emergency door test failed because the door did not relock |
| VideoAnalyticsAudioAlarm | 1024 | Yes | Video analytics audio alarm |
| VideoAnalyticsLicensePlateInSight | 1025 | Yes | Video analytics license plate in sight |
| VideoAnalyticsLicensePlateOutofSight | 1026 | Yes | Video analytics license plate out of sight |
| VideoAnalyticsLicensePlateReading | 1027 | Yes | Video analytics license plate reading |
| VideoAnalyticsObjectConditionChange | 1028 | Yes | Video analytics object condition changed |
| VideoAnalyticsObjectCrossedLine | 1029 | Yes | Video analytics object crossed line |
| VideoAnalyticsObjectEntered | 1030 | Yes | Video analytics object entered |
| VideoAnalyticsObjectExited | 1031 | Yes | Video analytics object exited |
| VideoAnalyticsObjectFall | 1032 | Yes | Video analytics object fell |
| VideoAnalyticsObjectFollowingRoute | 1033 | Yes | Video analytics object following route |
| VideoAnalyticsObjectInField | 1034 | Yes | Video analytics object in field |
| VideoAnalyticsObjectLeft | 1035 | Yes | Video analytics object left |
| VideoAnalyticsObjectLoitering | 1036 | Yes | Video analytics object loitering |
| VideoAnalyticsObjectMerged | 1037 | Yes | Video analytics object merged |
| VideoAnalyticsObjectRemoved | 1038 | Yes | Video analytics object removed |
| VideoAnalyticsObjectRun | 1039 | Yes | Video analytics object ran |
| VideoAnalyticsObjectSlide | 1040 | Yes | Video analytics object slid |
| VideoAnalyticsObjectSplit | 1041 | Yes | Video analytics object split |
| VideoAnalyticsObjectStopped | 1042 | Yes | Video analytics object stopped |
| VideoAnalyticsTailgating | 1043 | Yes | Video analytics tailgating |
| VideoAnalyticsTampering | 1044 | Yes | Video analytics tampering |
| VideoAnalyticsUndefined | 1045 | Yes | Video analytics undefined |
| VideoAnalyticsFaceDetected | 1046 | Yes | Video analytics face detected |
| VideoAnalyticsDirectionAlarm | 1047 | Yes | Video analytics direction alarm |
| VideoAnalyticsAdaptiveMotion | 1048 | Yes | Video analytics adaptive motion |
| VideoAnalyticsObjectCountReached | 1049 | Yes | Video analytics object count reached |
| VideoAnalyticsCrowdDetected | 1051 | Yes | Video analytics crowd detected |
| VideoAnalyticsFaceRecognized | 1052 | Yes | Video analytics face recognized |
| VideoAnalyticsObjectDetected | 1053 | Yes | Video analytics object detected |
| VideoAnalyticsHeatMapChanged | 1054 | Yes | Video analytics heat map changed |
| VideoAnalyticsObjectVelocityChanged | 1055 | Yes | Video analytics object velocity changed |
| VideoAnalyticsObjectDirectionChanged | 1056 | Yes | Video analytics object direction changed |
| VideoAnalyticsObjectCountChanged | 1057 | Yes | Video analytics object count changed |
| VideoAnalyticsPeopleCounting | 1058 | Yes | Video analytics people counting |
| VideoAnalyticsPeopleCountingAlarm | 1059 | Yes | Video analytics people counting alarm |
| VideoAnalyticsTamperingOff | 1060 | Yes | Video analytics tampering off |
| VideoAnalyticsTemperatureDetectionOn | 1061 | No | Video analytics temperature detection on |
| VideoAnalyticsTemperatureDetectionOff | 1062 | No | Video analytics temperature detection off |
| VideoAnalyticsTemperatureDetectionAlarm | 1063 | No | Video analytics temperature detection alarm |
| VideoAnalyticsCrowdSize | 1064 | Yes | Video analytics crowd size |
| FloorAccess | 1104 | Yes | Floor access |
| AccessPointAccessGrantConfirmationRequested | 1105 | Yes | Access point access grant confirmation requested |
| IdentityValidationSucceeded | 1106 | No | Identity validation succeeded |
| IdentityValidationSucceededBiometric | 1107 | Yes | Identity validation succeeded through biometric matching |
| IdentityValidationSucceededManual | 1108 | Yes | Identity validation succeeded through operator confirmation |
| IdentityValidationFailed | 1109 | No | Identity validation failed |
| IdentityValidationFailedBiometricMismatch | 1110 | Yes | Identity validation failed because of a biometric mismatch |
| IdentityValidationFailedBiometricMissing | 1111 | Yes | Identity validation failed because the biometric profile is missing |
| IdentityValidationFailedManual | 1112 | Yes | Identity validation failed after operator confirmation |
| IdentityValidationFailedTimeout | 1113 | Yes | Identity validation failed because the request timed out |
| AssetMoved | 1280 | No | Asset moved |
| AssetLowBattery | 1281 | No | Asset low battery |
| AssetOffline | 1282 | No | Asset offline |
| AssetOnline | 1283 | No | Asset online |
| ArchivingStartedAutomatically | 1360 | No | Archiving started automatically |
| ArchivingStoppedAutomatically | 1361 | No | Archiving stopped automatically |
| ArchivingStartedManually | 1362 | No | Archiving started manually |
| ArchivingStoppedManually | 1363 | No | Archiving stopped manually |
| ArchivingStartedOnMotionEvent | 1364 | Yes | Archiving started on motion event |
| ArchivingStoppedOnMotionEvent | 1365 | Yes | Archiving stopped on motion event |
| ArchivingStartedByExternalSource | 1366 | No | Archiving started by external source |
| ArchivingStoppedByExternalSource | 1367 | No | Archiving stopped by external source |
| ArchivingStartedByAlarm | 1368 | No | Archiving started by alarm |
| ArchivingStoppedByAlarm | 1369 | No | Archiving stopped by alarm |
| ArchiveFileDeleted | 1370 | No | Archive file deleted |
| CameraSignalLost | 1371 | No | Camera signal lost |
| CameraSignalRecovered | 1372 | No | Camera signal recovered |
| ArchivingQueueFull | 1373 | No | Archiving queue full |
| CameraNotArchiving | 1374 | No | Camera not archiving |
| CameraTransmissionLost | 1375 | No | Camera transmission lost |
| CameraRtpPacketsLost | 1376 | No | Camera RTP packets lost |
| CameraMultipleSourceDetected | 1377 | No | Camera multiple source detected |
| CameraStartBlock | 1378 | No | Camera start block |
| CameraStopBlock | 1379 | No | Camera stop block |
| CameraTransmissionRecovered | 1380 | No | Camera transmission recovered |
| CameraEdgeRecordingCommandTimeout | 1381 | No | Camera edge recording command timeout |
| CameraEdgestorageFailure | 1382 | No | Camera edge storage failure |
| CameraMotion | 1383 | Yes | Camera motion |
| CameraEdgestorageEnabled | 1384 | No | Camera edge storage enabled |
| UnitDiskActionError | 1393 | No | Unit disk action error |
| UnitDiskFormatted | 1394 | No | Unit disk formatted |
| UnitDiskLocked | 1395 | No | Unit disk locked |
| UnitDiskMounted | 1396 | No | Unit disk mounted |
| UnitDiskUnlocked | 1397 | No | Unit disk unlocked |
| UnitDiskUnmounted | 1398 | No | Unit disk unmounted |
| CameraArchiveTransferSequenceImported | 1399 | No | Camera archive transfer sequence imported |
| CameraStartLiveStreaming | 1400 | No | Camera start live streaming |
| CameraStopLiveStreaming | 1401 | No | Camera stop live streaming |
| CameraFilesDeletedBeforeUploadBecauseDiskFull | 1402 | No | Camera files deleted before upload because the disk is full |
| CameraFilesDeletedBeforeUploadBecauseRetention | 1403 | No | Camera files deleted before upload because of retention |
| CameraOldBwcRecordingUploaded | 1404 | No | Security Center unit uploaded old recordings to BwcManager |
| PtzActivated | 1536 | No | PTZ activated |
| PtzStopped | 1537 | No | PTZ stopped |
| PtzZoomByUserStarted | 1538 | No | PTZ zoom by user started |
| PtzZoomByUserStopped | 1539 | No | PTZ zoom by user stopped |
| PtzLocked | 1540 | No | PTZ locked |
| HealthMonitoringEventActiveAlarms | 1793 | No | Health monitoring active alarms |
| HealthMonitoringEventActiveAlarmsRecovered | 1794 | No | Health monitoring active alarms recovered |
| HealthMonitoringEventAgentStarted | 1795 | No | Health monitoring agent started |
| HealthMonitoringEventAgentStopped | 1796 | No | Health monitoring agent stopped |
| HealthMonitoringEventAgentStoppedUnexpectedly | 1797 | No | Health monitoring agent stopped unexpectedly |
| HealthMonitoringEventAllArchivingRestarted | 1798 | No | Health monitoring all archiving restarted |
| HealthMonitoringEventAllArchivingStopped | 1799 | No | Health monitoring all archiving stopped |
| HealthMonitoringEventApplicationConnected | 1800 | No | Application connection established |
| HealthMonitoringEventVideoSignalLoss | 1801 | No | Health monitoring video signal loss |
| HealthMonitoringEventApplicationDisconnectedByUser | 1802 | No | Application disconnected by user |
| HealthMonitoringEventApplicationDisconnectedUnexpectedly | 1803 | No | Application disconnected unexpectedly |
| HealthMonitoringEventUnVideoSignalRecovered | 1804 | No | Video signal recovered |
| HealthMonitoringEventApplicationStarted | 1805 | No | Application started |
| HealthMonitoringEventApplicationStoppedByUser | 1806 | No | Application stopped by user |
| HealthMonitoringEventApplicationStoppedUnexpectedly | 1807 | No | Application stopped unexpectedly |
| HealthMonitoringEventArchiveBackupFailure | 1808 | No | Archive backup failed |
| HealthMonitoringEventArchiveBackupSuccess | 1809 | No | Archive backup succeeded |
| HealthMonitoringEventArchiveConsolidationFailure | 1810 | No | Archive consolidation failed |
| HealthMonitoringEvenArchiveConsolidationPartialFailuret | 1811 | No | Archive consolidation partially failed |
| HealthMonitoringEventArchiveConsolidationSuccess | 1812 | No | Archive consolidation succeeded |
| HealthMonitoringEventArchiverTricklingFailure | 1813 | No | Archiver trickling failed |
| HealthMonitoringEventArchiverTricklingPartialFailure | 1814 | No | Archiver trickling partially failed |
| HealthMonitoringEventArchiverTricklingSuccess | 1815 | No | Archiver trickling succeeded |
| HealthMonitoringEventCameraConnectionEstablished | 1816 | No | Camera connection established |
| HealthMonitoringEventCameraConnectionStoppedByUser | 1817 | No | Camera connection stopped by user |
| HealthMonitoringEventCameraConnectionStoppedUnexpectedly | 1818 | No | Camera connection stopped unexpectedly |
| HealthMonitoringEventCameraRecordingProblem | 1819 | No | Camera recording problem |
| HealthMonitoringEventCameraRecordingProblemRecovered | 1820 | No | Camera recording problem recovered |
| HealthMonitoringEventUnitTimeDrift | 1821 | No | Unit time drift detected |
| HealthMonitoringEventUnitTimeDriftRecovered | 1822 | No | Unit time drift recovered |
| HealthMonitoringEventConnectionFailed | 1823 | No | Connection failed |
| HealthMonitoringEventConnectionRestored | 1824 | No | Connection restored |
| HealthMonitoringEventDatabaseAutomaticBackupFailed | 1825 | No | Automatic database backup failed |
| HealthMonitoringEventDatabaseAutomaticBackupRecovered | 1826 | No | Automatic database backup recovered |
| HealthMonitoringEventDatabaseFailoverMasterLost | 1827 | No | Database failover master lost |
| HealthMonitoringEventDatabaseFailoverMasterRecovered | 1828 | No | Database failover master recovered |
| HealthMonitoringEventDatabaseLost | 1829 | No | Database connection lost |
| HealthMonitoringEventDatabaseRecovered | 1830 | No | Database connection recovered |
| HealthMonitoringEventDatabaseRestoreFailure | 1831 | No | Database restore failed |
| HealthMonitoringEventDatabaseRestoreSuccess | 1832 | No | Database restore succeeded |
| HealthMonitoringEventDirectoryStarted | 1833 | No | Directory started |
| HealthMonitoringEventDirectoryStoppedByUser | 1834 | No | Directory stopped by user |
| HealthMonitoringEventDirectoryStoppedUnexpectedly | 1835 | No | Directory stopped unexpectedly |
| HealthMonitoringEventHighCPUUsage | 1836 | No | High CPU usage |
| HealthMonitoringEventHighCPUUsageRecovered | 1837 | No | High CPU usage recovered |
| HealthMonitoringEventHighMemoryUsage | 1838 | No | High memory usage |
| HealthMonitoringEventHighMemoryUsageRecovered | 1839 | No | High memory usage recovered |
| HealthMonitoringEventLiveHealthMonitoringRecovered | 1840 | No | Live health monitoring recovered |
| HealthMonitoringEventLiveHealthMonitoringStopped | 1841 | No | Live health monitoring stopped |
| HealthMonitoringEventLowArchiveSpace | 1842 | No | Low archive space |
| HealthMonitoringEventLowArchiveSpaceRecovered | 1843 | No | Low archive space recovered |
| HealthMonitoringEventLowDatabaseSpace | 1844 | No | Low database space |
| HealthMonitoringEventLowDatabaseSpaceRecovered | 1845 | No | Low database space recovered |
| HealthMonitoringEventOffloadFailed | 1846 | No | Offload failed |
| HealthMonitoringEventSynchronizationRecovered | 1847 | No | Synchronization recovered |
| HealthMonitoringEventOffloadRecovered | 1848 | No | Offload recovered |
| HealthMonitoringEventPatrollerOffline | 1849 | No | Patroller offline |
| HealthMonitoringEventPatrollerOnline | 1850 | No | Patroller online |
| HealthMonitoringEventPOSDatabaseLost | 1851 | No | Point-of-sale database lost |
| HealthMonitoringEventPOSDatabaseRecovered | 1852 | No | Point-of-sale database recovered |
| HealthMonitoringEventRoleStarted | 1853 | No | Role started |
| HealthMonitoringEventRoleStoppedByUser | 1854 | No | Role stopped by user |
| HealthMonitoringEventRoleStoppedUnexpectedly | 1855 | No | Role stopped unexpectedly |
| HealthMonitoringEventRTPPacketLoss | 1856 | No | RTP packet loss |
| HealthMonitoringEventRTPPacketLossRecovered | 1857 | No | RTP packet loss recovered |
| HealthMonitoringEventServiceStarted | 1858 | No | Service started |
| HealthMonitoringEventServiceStoppedByUser | 1859 | No | Service stopped by user |
| HealthMonitoringEventServiceStoppedUnexpectedly | 1860 | No | Service stopped unexpectedly |
| HealthMonitoringEventSynchronizationFailed | 1861 | No | Synchronization failed |
| HealthMonitoringEventTransmissionLost | 1862 | No | Transmission lost |
| HealthMonitoringEventTransmissionRecovered | 1863 | No | Transmission recovered |
| HealthMonitoringEventUnauthorizedDisk | 1864 | No | Unauthorized disk |
| HealthMonitoringEventUnauthorizedDiskRecovered | 1865 | No | Unauthorized disk recovered |
| HealthMonitoringEventUnitConnectionFailed | 1866 | No | Unit connection failed |
| HealthMonitoringEventUnitConnectionRestored | 1867 | No | Unit connection restored |
| HealthMonitoringEventUnitConnectionStopped | 1868 | No | Unit connection stopped |
| HealthMonitoringEventUnitTricklingFailure | 1869 | No | Unit trickling failed |
| HealthMonitoringEventUnitTricklingPartialFailure | 1870 | No | Unit trickling partially failed |
| HealthMonitoringEventUnitTricklingSuccess | 1871 | No | Unit trickling succeeded |
| HealthMonitoringEventEdgeStorageRecovered | 1872 | No | Edge storage recovered |
| HealthMonitoringEventEdgeStorageFailure | 1873 | No | Edge storage failed |
| HealthMonitoringEventEdgeStorageRecordingRecovered | 1874 | No | Edge storage recording recovered |
| HealthMonitoringEventEdgeStorageRecordingFailure | 1875 | No | Edge storage recording failed |
| HealthMonitoringEventArchiverTricklingRetry | 1876 | No | Archiver trickling retry |
| HealthMonitoringEventArchiverTricklingCancel | 1877 | No | Archiver trickling canceled |
| HealthMonitoringEventCertificateValid | 1878 | No | Certificate valid |
| HealthMonitoringEventCertificateWarning | 1879 | No | Certificate warning |
| HealthMonitoringEventCertificateError | 1880 | No | Certificate error |
| HealthMonitoringEventValidDriverPack | 1881 | No | Valid driver pack |
| HealthMonitoringEventInvalidDriverPack | 1882 | No | Invalid driver pack |
| HealthMonitoringEventArchivingNotMonitored | 1883 | No | Archiving not monitored |
| HealthMonitoringEventApplicationConnectionNotMonitored | 1884 | No | Application connection not monitored |
| HealthMonitoringEventApplicationNotMonitored | 1885 | No | Application not monitored |
| HealthMonitoringEventConnectionNotMonitored | 1886 | No | Connection not monitored |
| HealthMonitoringEventUnitConnectionNotMonitored | 1887 | No | Unit connection not monitored |
| HealthMonitoringEventDatabaseAutomaticBackupNotMonitored | 1888 | No | Automatic database backup not monitored |
| HealthMonitoringEventDatabaseNotMonitored | 1889 | No | Database not monitored |
| HealthMonitoringEventHighCPUUsageNotMonitored | 1890 | No | High CPU usage not monitored |
| HealthMonitoringEventHighMemoryUsageNotMonitored | 1891 | No | High memory usage not monitored |
| HealthMonitoringEventLowDatabaseSpaceNotMonitored | 1892 | No | Low database space not monitored |
| HealthMonitoringEventOffloadNotMonitored | 1893 | No | Offload not monitored |
| HealthMonitoringEventPatrollerNotMonitored | 1894 | No | Patroller not monitored |
| HealthMonitoringEventPOSDatabaseNotMonitored | 1895 | No | Point-of-sale database not monitored |
| HealthMonitoringEventRoleNotMonitored | 1896 | No | Role not monitored |
| HealthMonitoringEventRTPPacketNotMonitored | 1897 | No | RTP packet loss not monitored |
| HealthMonitoringEventServiceNotMonitored | 1898 | No | Service not monitored |
| HealthMonitoringEventSynchronizationNotMonitored | 1899 | No | Synchronization not monitored |
| HealthMonitoringEventVideoSignalNotMonitored | 1900 | No | Video signal not monitored |
| HealthMonitoringEventUnauthorizedDiskNotMonitored | 1901 | No | Unauthorized disk not monitored |
| HealthMonitoringEventActiveAlarmsNotMonitored | 1902 | No | Active alarms not monitored |
| HealthMonitoringEventDirectoryNotMonitored | 1903 | No | Directory not monitored |
| HealthMonitoringEventLowArchiveSpaceNotMonitored | 1904 | No | Low archive space not monitored |
| HealthMonitoringEventLiveHealthMonitoringNotMonitored | 1905 | No | Live health monitoring not monitored |
| HealthMonitoringEventDatabaseFailoverMasterNotMonitored | 1906 | No | Database failover master not monitored |
| HealthMonitoringEventDatabaseRestoreNotMonitored | 1907 | No | Database restore not monitored |
| HealthMonitoringEventUnitTricklingNotMonitored | 1908 | No | Unit trickling not monitored |
| HealthMonitoringEventArchiveBackupNotMonitored | 1909 | No | Archive backup not monitored |
| HealthMonitoringEventAgentNotMonitored | 1910 | No | Agent not monitored |
| HealthMonitoringEventArchiveConsolidationNotMonitored | 1911 | No | Archive consolidation not monitored |
| HealthMonitoringEventCameraRecordingNotMonitored | 1912 | No | Camera recording not monitored |
| HealthMonitoringEventCameraConnectionNotMonitored | 1913 | No | Camera connection not monitored |
| HealthMonitoringEventUnitTimeDriftNotMonitored | 1914 | No | Unit time drift not monitored |
| HealthMonitoringEventTransmissionNotMonitored | 1915 | No | Transmission not monitored |
| HealthMonitoringEventEdgeStorageNotMonitored | 1916 | No | Edge storage not monitored |
| HealthMonitoringEventEdgeStorageRecordingNotMonitored | 1917 | No | Edge storage recording not monitored |
| HealthMonitoringEventArchiverTricklingNotMonitored | 1918 | No | Archiver trickling not monitored |
| HealthMonitoringEventCertificateNotMonitored | 1919 | No | Certificate not monitored |
| HealthMonitoringEventDriverPackNotMonitored | 1920 | No | Driver pack not monitored |
| HealthMonitoringEventScTokenValid | 1921 | No | Valid Security Center token health event |
| HealthMonitoringEventScTokenError | 1922 | No | Security Center token error health event |
| HealthMonitoringEventScTokenNotMonitored | 1923 | No | Security Center token not monitored health event |
| HealthMonitoringEventEntityOnline | 1924 | No | Entity online health event |
| HealthMonitoringEventEntityOffline | 1925 | No | Entity offline health event |
| HealthMonitoringEventEntityNotMonitored | 1926 | No | Entity not monitored health event |
| HealthMonitoringEventOptimizedDirectoryStartupSucceeded | 1927 | No | Optimized Directory startup succeeded |
| HealthMonitoringEventOptimizedDirectoryStartupFailed | 1928 | No | Optimized Directory startup failed |
| HealthMonitoringEventOptimizedDirectoryStartupNotMonitored | 1929 | No | Optimized Directory startup not monitored |
| HealthMonitoringArchivedEntityCleanupForAlarmsResumedEvent | 1930 | No | Retention grace period started successfully |
| HealthMonitoringEventArchivedEntityCleanupForAlarmsPaused | 1931 | No | Retention grace period failed to start |
| HealthMonitoringArchivedEntityCleanupForIncidentsResumedEvent | 1932 | No | Retention grace period monitoring resumed |
| HealthMonitoringEventArchivedEntityCleanupForIncidentsPaused | 1933 | No | Retention grace period monitoring paused |
| HealthMonitoringArchivedEntityCleanupForAuditsResumedEvent | 1934 | No | Retention grace period monitoring resumed |
| HealthMonitoringEventVideoStorageMightRunOutIsInactive | 1935 | No | Video storage might run out while inactive |
| HealthMonitoringEventVideoStorageMightRunOutIsActive | 1936 | No | Video storage might run out while active |
| HealthMonitoringEventArchivedEntityCleanupForAuditsPaused | 1937 | No | Retention grace period monitoring paused |
| HealthMonitoringEventCloudStorageDeactivatedDueToLicenseChangeRecovered | 1938 | No | Cloud storage deactivated because of a license change, recovery |
| HealthMonitoringEventCloudStorageDeactivatedDueToLicenseChange | 1939 | No | Cloud storage deactivated because of a license change |
| AreaAntipassbackDisabledMixedMode | 2048 | No | Antipassback is disabled because the unit is in mixed mode |
| AreaAntipassbackDisabledUnitOffline | 2049 | No | Antipassback is disabled because the unit is offline |
| AreaPeopleCountDisabledUnitOffline | 2050 | No | People counting is disabled because the unit is offline |
| AreaAntipassbackDisabledPerimeterOnElevator | 2051 | No | Antipassback is disabled because an elevator is on the area perimeter |
| AreaSasOverrideOn | 2052 | No | Interlock override on |
| AreaSasOverrideOff | 2053 | No | Interlock override off |
| AreaSasLockdownOn | 2054 | No | Interlock lockdown on |
| AreaSasLockdownOff | 2055 | No | Interlock lockdown off |
| AreaSasMultipleUnitWarning | 2056 | No | Multiple units are configured for the interlock |
| AreaSasUnsupportedWarning | 2057 | No | Interlock is not supported by the unit |
| AreaSasMaintenanceModeWarning | 2058 | No | A door in the interlock is in maintenance mode |
| AreaSasFreeAccessWarning | 2059 | Yes | A door in the interlock has an unlock schedule |
| AreaSasAntipassbackWarning | 2060 | No | Hard antipassback mode is unavailable for the interlock |
| AreaSasFloorWarning | 2061 | No | The interlock does not support perimeter floors |
| AreaAntipassbackDisabledInvalidSettings | 2062 | No | Antipassback is disabled because the settings are invalid |
| AreaSasOnePerimeterDoorWarning | 2063 | No | The interlock requires more than one perimeter door |
| AreaSasDoorWithNoSensorWarning | 2064 | No | Each perimeter door in the interlock requires a configured sensor |
| AreaLast | 2303 | No | Last area event |
| ElevatorWarningUnitOffline | 2304 | No | Elevator warning: unit offline |
| ElevatorSecuredOnSchedule | 2305 | No | Elevator scheduled for secured access |
| ElevatorFreeAccessOnSchedule | 2306 | No | Elevator scheduled for free access |
| AlarmInvestigating | 2384 | No | Alarm investigated |
| AlarmForciblyAcked | 2385 | No | Alarm forcibly acknowledged |
| ThreatLevelActivated | 2416 | No | Threat level activated on an area |
| ThreatLevelDeactivated | 2417 | No | Threat level deactivated on an area |
| CardholderNoEntryDetected | 2432 | No | No cardholder entry detected |
| DoorNoEntryDetected | 2448 | No | No door entry detected |
| CardholderNoEntryDetectedAccessGrantedNoEntry | 2449 | No | Cardholder access granted, but no entry detected |
| CardholderEntryDetected | 2464 | No | Cardholder entry detected |
| CardholderEntryAssumed | 2465 | No | Cardholder entry assumed |
| VisitorAstray | 2466 | Yes | Visitor is astray |
| MissingTailEscort | 2467 | Yes | Tail escort missing |
| DoorEntryDetected | 2480 | Yes | Door entry detected |
| DoorEntryDetectedAccessGrantedNoEntry | 2481 | No | Door entry detected after access was granted, but no entry occurred |
| DoorEntryGrantedDespiteAPBViolation | 2482 | No | Door entry granted despite an antipassback violation |
| DoorEntryAssumed | 2496 | No | Door entry assumed |
| OfflineSynchronizationStarted | 2512 | No | Offline unit synchronization started |
| OfflineSynchronizationFailure | 2513 | No | Offline unit synchronization failed |
| OfflineSynchronizationSuccess | 2514 | No | Offline unit synchronization succeeded |
| UnitFirmwareUpgradeStarted | 2515 | No | Unit firmware upgrade started |
| UnitFirmwareUpgradeSuccess | 2516 | No | Unit firmware upgrade succeeded |
| UnitFirmwareUpgradeFailure | 2517 | No | Unit firmware upgrade failed |
| UnitFirmwareUpgradeScheduled | 2518 | No | Unit firmware upgrade scheduled |
| UnitFirmwareUpgradeCancelled | 2519 | No | Unit firmware upgrade canceled |
| InterfaceFirmwareUpgradeStarted | 2520 | No | Interface module firmware upgrade started |
| InterfaceFirmwareUpgradeSuccess | 2521 | No | Interface module firmware upgrade succeeded |
| InterfaceFirmwareUpgradeFailure | 2522 | No | Interface module firmware upgrade failed |
| InterfaceFirmwareUpgradeScheduled | 2523 | No | Interface module firmware upgrade scheduled |
| InterfaceFirmwareUpgradeCancelled | 2524 | No | Interface module firmware upgrade canceled |
| InterfaceFirmwareUpgradeTransferred | 2525 | No | Interface module firmware upgrade transferred |
| DeniedByAutomationEngine | 2527 | Yes | Access denied by Synergis Softwire Automation Engine |
| SinglePersonCheckFailed | 2530 | No | Single person check failed |
| SinglePersonCheckFailedNoPresenceDetected | 2531 | Yes | Single person check failed because no presence was detected |
| SinglePersonCheckFailedTooManyPeople | 2532 | Yes | Single person check failed because too many people were detected |
| AccessInvalidPin | 2544 | Yes | Access denied because of an invalid PIN |
| AccessValidCardInvalidPin | 2545 | Yes | Access denied because a valid card has an invalid PIN |
| AccessDeniedByAccessRule | 2546 | Yes | Access denied by an access rule |
| AccessInsufficientPrivileges | 2547 | Yes | Access denied because of insufficient privileges |
| AccessAntipassbackViolation | 2548 | Yes | Access denied because of an antipassback violation |
| AccessOutOfSchedule | 2549 | Yes | Access denied outside the schedule |
| AccessNoAccessRuleAssigned | 2550 | Yes | Access denied because no access rule is assigned |
| AccessAbsentSupervisor | 2551 | Yes | Access denied because no supervisor is defined while the first-in rule is enabled |
| AccessEscortRequired | 2552 | Yes | Access denied because an escort is required |
| AccessSecondCardholderRequired | 2553 | Yes | Access denied because a second cardholder is required |
| AccessEscortNotSupported | 2554 | Yes | Access denied because the unit does not support the escort |
| CompanionVisitorDenied | 2555 | No | Access denied because the companion visitor is denied access |
| Interlock | 2556 | No | Access denied because of an interlock |
| AccessCardAndPINTimeout | 2557 | Yes | Access denied because the card and PIN request timed out |
| AccessValidCardInactivePIN | 2558 | Yes | Access denied because a valid card has an inactive PIN |
| AccessDeniedByMaxOccupancy | 2559 | Yes | Access denied because the maximum occupancy was reached |
| IntrusionUnitInputTrouble | 2560 | No | Intrusion unit input has a trouble condition |
| IntrusionUnitInputBypassActivated | 2561 | No | Intrusion unit input bypass activated |
| IntrusionUnitInputBypassDeactivated | 2562 | No | Intrusion unit input bypass deactivated |
| IntrusionUnitTamper | 2563 | No | Intrusion unit detects tampering |
| InputStateActive | 2816 | No | Input state changed to active |
| InputStateNormal | 2817 | No | Input state changed to normal |
| InputStateTrouble | 2818 | No | Input state changed to trouble |
| InputAlarmActive | 2819 | No | Input arming state changed to active |
| InputAlarmRestored | 2820 | No | Input arming state changed to armed |
| InputBypassed | 2821 | No | Input arming state changed to bypassed |
| InputBypassRestored | 2822 | No | Input arming state restored from bypass |
| InputShunted | 2823 | No | Input shunted |
| InputUnshunted | 2824 | No | Input unshunted |
| ArchiverDiskFull | 3072 | No | Archiver disk is full |
| ArchiverFileProtectionSuccess | 3073 | Yes | File protection applied successfully to multiple cameras |
| ArchiverFileProtectionFailure | 3074 | Yes | File protection failed to apply to multiple cameras |
| ArchiverCanWrite | 3075 | No | Archiver ready to write |
| ArchiverDatabaseLost | 3076 | No | Archiver database connection lost |
| ArchiverDatabaseRecovered | 3077 | No | Archiver database connection recovered |
| ArchiverDiskChanged | 3078 | No | Archiver disk changed |
| ArchiverDiskLoad | 3079 | No | Archiver database disk busy |
| ArchiverInvalidCustomEncryption | 3080 | No | Archiver custom encryption is invalid |
| ArchiverNoWrite | 3081 | No | Archiver cannot write |
| ArchiverNoWriteOnSpecifiedDisk | 3082 | No | Archiver cannot write to the specified disk |
| ArchiverArchivingStopped | 3083 | No | Archiver stopped archiving |
| ArchiverBackupStarted | 3084 | No | Archiver backup started |
| ArchiverBackupSucceeded | 3085 | No | Archiver backup succeeded |
| ArchiverBackupFailed | 3087 | No | Archiver backup failed |
| ArchiverProtectionThresholdExceeded | 3088 | No | Archiver protection exceeded the threshold |
| ArchiverVrmConnectionAttempt | 3089 | No | Attempt to connect the video recording manager to the Archiver |
| ArchiverVrmConnectionFailure | 3090 | No | VRM connection to the Archiver failed |
| ArchiverPathTooLong | 3091 | No | Archiver path is too long |
| ArchiverDatabaseFlooding | 3092 | Yes | Archiver is flooding the database |
| ArchiverLostConnectionWithCloudStorage | 3093 | No | Archiver lost its connection to cloud storage |
| ArchiverReconnectedToCloudStorage | 3094 | No | Archiver reconnected to cloud storage |
| ArchiverFilesWillBeDeletedDiskFull | 3095 | No | Files will be deleted because the Archiver disk will be full before retention starts |
| ParkingSessionStartedByVehicleEntered | 3328 | No | Vehicle enters the parking zone and starts a parking session |
| ParkingSessionStartedByUnknownVehicleExited | 3329 | No | Unknown vehicle exits and starts a parking session |
| ParkingSessionConvenienceTimeStarted | 3330 | No | Parking session convenience period starts |
| ParkingSessionValidatingPaidTimeByConvenienceTimeExpired | 3331 | No | Paid-time validation starts after the convenience period expires |
| ParkingSessionValidatingPaidTimeByPaidTimeExpired | 3332 | No | Paid-time validation starts after paid time expires |
| ParkingsessionPaidTimeStartedByPaidTimeValid | 3333 | No | Paid time starts after the original paid time is valid |
| ParkingSessionPaidTimeStartedByValidationError | 3334 | No | Paid time starts after a paid-time validation error |
| ParkingSessionGracePeriodStartedByConvenienceTimeExpired | 3335 | No | Grace period starts because the convenience period expires |
| ParkingSessionGracePeriodStartedByPaidTimeInvalid | 3336 | No | Grace period starts because paid time is invalid |
| ParkingSessionViolationDetectedByConvenienceTimeExpired | 3337 | No | Violation detected because the convenience period expires |
| ParkingSessionViolationDetectedByGracePeriodExpired | 3338 | No | Violation detected because the grace period expires |
| ParkingSessionViolationDetectedByPaidTimeInvalid | 3340 | No | Violation detected because paid time is invalid |
| ParkingSessionViolationEnforced | 3341 | No | Violation enforced in the parking zone |
| ParkingSessionCompletedByInventoryReset | 3342 | No | Parking session completes because of an inventory reset |
| ParkingSessionCompletedByMaxSessionTimeExceeded | 3343 | No | Parking session reaches its maximum duration |
| ParkingSessionCompletedByVehicledExited | 3344 | No | Vehicle associated with a parking session leaves the parking zone |
| ParkingSessionCompletedByVehicleReentered | 3345 | No | Vehicle re-enters while no corresponding exit is detected |
| ParkingSessionCompletedByUnknownVehicleExited | 3346 | No | Unknown vehicle exits the parking zone without a corresponding entrance read, completing the parking session |
| ParkingZoneInventoryReset | 3347 | No | Parking zone inventory resets |
| ParkingZoneCapacityThresholdReached | 3348 | No | Parking zone reaches its configured capacity threshold |
| ParkingSessionStarted | 3349 | No | Parking session starts |
| ParkingSessionGracePeriodStarted | 3350 | No | Parking session grace period starts |
| ParkingSessionValidatingPaidTime | 3351 | No | Parking session validates paid time |
| ParkingSessionPaidTimeStarted | 3352 | No | Paid time starts for a parking session |
| ParkingSessionViolationDetected | 3353 | No | Violation detected during a parking session |
| ParkingSessionCompleted | 3354 | No | Parking session completes |
| DoorWarningInterfaceBatteryFail | 3355 | No | Door interface reports a battery failure |
| DoorWarninInterfaceAcFail | 3356 | No | Door interface reports an AC failure |
| DoorWarningInterfaceTamperRestored | 3357 | No | Door interface tampering warning restored |
| DoorWarningInterfaceBatteryFailRestored | 3358 | No | Door interface battery failure warning restored |
| DoorWarningInterfaceAcFailRestored | 3359 | No | Door interface AC failure warning restored |
| ParkingSessionNoZoneRuleAssigned | 3360 | No | Parking zone cannot be assigned to the license plate during the parking session |
| ParkingSessioReadEdited | 3361 | No | Parking session state changes because a read is edited |
| ParkingSessionRuleDeleted | 3362 | No | Parking session state changes because its parking rule is deleted |
| ParkingSessionSharedPermitMatch | 3363 | No | Vehicle with a shared permit ID enters a parking zone while another vehicle with the same permit ID is parked |
| ParkingSessionCompletedByRuleDeleted | 3364 | No | Parking session completes because its parking rule is deleted |
| ParkingSessionCompletedManually | 3365 | No | Parking session completed manually |
| AudioAnalyticsCustom | 3584 | Yes | Audio analytics custom event |
| DoorScheduledUnlockIgnored | 3617 | Yes | Scheduled door unlock ignored |
| DoorWarningInterfaceTamper | 3618 | No | Tampering warning from a door interface |
| CardholderCredentialRequested | 3619 | No | Cardholder requests a credential |
| CardholderCredentialRequestComplete | 3620 | No | Cardholder credential request completed |
| CardholderCredentialRequestCancelled | 3621 | No | Cardholder credential request canceled |
| CardholderAccessPointAccessGrantConfirmationRequested | 3622 | Yes | Cardholder identity validation requested |
| CardholderIdentityValidationSucceeded | 3623 | No | Cardholder identity validation succeeded |
| CardholderIdentityValidationSucceededBiometric | 3624 | Yes | Cardholder identity validation succeeded through biometric matching |
| CardholderIdentityValidationSucceededManual | 3625 | Yes | Cardholder identity validation succeeded through operator confirmation |
| CardholderIdentityValidationFailed | 3626 | No | Cardholder identity validation failed |
| CardholderIdentityValidationFailedBiometricMismatch | 3627 | Yes | Cardholder identity validation failed because of a biometric mismatch |
| CardholderIdentityValidationFailedBiometricMissing | 3628 | Yes | Cardholder identity validation failed because the biometric profile is missing |
| CardholderIdentityValidationFailedManual | 3629 | Yes | Cardholder identity validation failed after operator confirmation |
| CardholderIdentityValidationFailedTimeout | 3630 | Yes | Cardholder identity validation failed because the request timed out |
| CardholderSinglePersonCheckFailed | 3631 | No | Cardholder single person check failed |
| CardholderSinglePersonCheckFailedNoPresenceDetected | 3632 | Yes | Cardholder single person check failed because no presence was detected |
| CardholderSinglePersonCheckFailedTooManyPeople | 3633 | Yes | Cardholder single person check failed because too many people were detected |
| CredentialHasExpired | 3664 | Yes | Credential expired |
| CredentialIsExpiring | 3665 | Yes | Credential expiring |
| ExternalSystemAlarmTriggered | 3712 | Yes | External system triggers an alarm |
| ExternalSystemSynchronizationStarted | 3713 | Yes | Synchronization with an external system started |
| ExternalSystemSynchronizationCompleted | 3714 | Yes | Synchronization with an external system completed |
| ExternalSystemSynchronizationError | 3715 | Yes | Synchronization with an external system encountered an error |
| ExternalSystemSynchronizationpartiallyCompleted | 3716 | Yes | Synchronization with an external system partially completed |
| AutoActionExecute | 3717 | No | Auto action event |
| EntityWarning | 3718 | No | Entity has a warning |
| UserModifiedincident | 3719 | No | User modifies an incident |
| UserLoginFailed | 3720 | Yes | User failed to log on |
| unitInvalidConfig | 3721 | No | Unit has an invalid configuration |
| UnitTemperatureAlarm | 3722 | No | Unit triggers a temperature alarm |
| ServerLost | 3723 | No | Server connection lost |
| CameraRtpPacketLostRecovery | 3724 | Yes | Lost camera RTP packet recovered |
| InvalidatePatrollerMlpiReadsResultEvent | 3725 | No | Patroller MLPI read result evaluated |
| CardholderCredentialExpired | 3744 | Yes | Access refused because a cardholder's credential expired |
| CardholderCredentialInactive | 3745 | Yes | Access refused because a cardholder's credential is inactive |
| CardholderCredentiallost | 3746 | Yes | Access refused because a cardholder's credential is lost |
| CardholderCredentialStolen | 3747 | Yes | Access refused because a cardholder's credential is stolen |
| CommunicationsCallRinging | 10242 | No | Call ringing |
| CommunicationsCallDeclined | 10243 | No | Call declined |
| CommunicationsCallAnswered | 10244 | No | Call answered |
| CommunicationsCallRejected | 10245 | No | Call rejected |
| CommunicationsCallTimeout | 10246 | No | Call timed out |
| CommunicationsCallEnded | 10247 | No | Call ended |
| CommunicationsCallStarted | 10248 | No | Call started |
| CommunicationsContactRegistered | 10305 | No | Contact registered |
| CommunicationsContactUnregistered | 10306 | No | Contact unregistered |
| CommunicationsTrunkRegistered | 10369 | No | Trunk registered |
| CommunicationsTrunkUnregistered | 10370 | No | Trunk unregistered |
| FusionRecordUpdatedEvent | 10497 | Yes | Fusion record updated |
| RecordFusionAutomationRuleHitEvent | 10498 | Yes | Record Fusion automation rule triggered |
| AutomationTriggered | 10561 | No | Automation triggered |
| AutomationResponseStarted | 10562 | No | Automation response started |
| AutomationResponseAborted | 10563 | No | Automation response aborted |
| AutomationResponseCompleted | 10564 | No | Automation response completed |
| CameraAbnormalMotion | 10752 | Yes | Abnormal camera motion detected |
| CameraNominalMotion | 10753 | No | Nominal camera motion detected |
| SecretKeyEvent | 12288 | No | Events generated by the secret manager |
| SSOAuthEvent | 12289 | No | Single sign-on (SSO) authentication troubleshooting event |
| UnitReplacementEvent | 12290 | No | Unit replacement succeeded |
| EventFilterConfigurationRecursiveUpdateEvent | 12304 | No | Recursive update of an event filter application |
| Battery | 12350 | No | Battery in the lock |
| BatteryLow | 12351 | No | Lock battery low |
| BatteryReplaced | 12352 | No | Lock battery replacement succeeded |
| LockUnsecured | 12353 | No | The lock failed to relock and is jammed |
| LocksetMessage | 12354 | No | Lockset system message |
| DeviceRestarted | 12355 | No | The lock electronics restarted, and the lock remains operational |
| ConfigurationUpdated | 12356 | No | Lock firmware configuration updated |
| InternalError | 12357 | No | Lock detected an internal error |
| Undefined | 12358 | No | Information unavailable |
| ProprietaryOfLockManufacturer | 12359 | No | Codes specific to a lock manufacturer |
| Blocklist | 12360 | No | Lockset blocklist |
| BlocklistFull | 12361 | No | Lockset blocklist full |
| BlocklistedCredentialDetected | 12362 | No | Lock detected a blocklisted credential |
| BlocklistedCredential | 12363 | No | The lockset has reached its entry limit |
| ExpiredValidity | 12364 | No | Access denied because validity expired |
| OutsideSpecifiedSchedule | 12365 | No | Access denied outside the specified schedule |
| DefaultUnlockTime | 12366 | No | Access granted with the default unlock time |
| ExtendedUnlockTime | 12367 | No | Access granted with the extended unlock time |
| ToggleFunctionLocking | 12368 | No | Access granted with toggle function locking |
| ToggleFunctionUnlocking | 12369 | No | Access granted with toggle function unlocking |
| FailedToUnlock | 12370 | No | The lock failed to unlock the door |
| OfflineDoorUnsupported | 12371 | No | Unsupported lockset event |
| RequestFileTransferConnection | 12372 | No | Request for the federating system to create a file transfer connection |

## RoleType enumeration

This enumeration lists values for the `Type` property of a Role entity. You cannot use `None`, `UnitAssistant`, `WebAppServer`, or `ReverseTunnelClient` when creating a role. Set `Type` in the same request as `NewEntity(Role)`. A role requires a type at creation, and you cannot change the type afterward.

| RoleType | Value | Description |
|----------|------:|-------------|
| None | 0 | Not specified |
| ActiveDirectory | 1 | Active Directory integration |
| Omnicast | 2 | Federation with an Omnicast system, version 4.x |
| SecurityCenter | 3 | Security Center federation |
| MediaRouter | 4 | Media Router |
| Archiver | 5 | Archiver |
| WebSdk | 6 | Web SDK role |
| Plugin | 7 | Plugin |
| LicensePlateManagement | 8 | License Plate Management role for the AutoVu solution |
| IntrusionDetection | 9 | Intrusion Detection |
| AccessManager | 10 | Access Manager |
| ZoneManagement | 12 | Zone Manager |
| TaskAutomation | 13 | Task Automation role for scheduled tasks |
| Audit | 14 | Audit Trail |
| HealthMonitoring | 15 | Health Monitor |
| AuxiliaryArchiver | 16 | Auxiliary Archiver |
| DirectoryFailover | 17 | Directory Failover |
| SharingManager | 18 | Sharing Manager |
| MediaProxy | 19 | Media Proxy role for cloud streaming |
| PortalCoordinator | 20 | Stratocast Coordinator role |
| RtspMediaRouter | 22 | RTSP Media Router |
| IncidentManager | 23 | Incident Manager role for Mission Control |
| PrivacyProtector | 24 | Privacy Protector |
| UnitAssistant | 25 | Unit Assistant |
| RecordFusionService | 26 | Record Fusion Service |
| RecordFusionCachingService | 27 | Record Fusion Caching Service |
| MobileCredentialManager | 28 | Mobile Credential Manager |
| CloudArchiveRole | 29 | Cloud Archive |
| BwcManager | 30 | Body-Worn Camera Manager role |
| WebAppServer | 31 | Web App Server |
| ReverseTunnelClient | 32 | Reverse Tunnel Client |
| MapManagement | 33 | Map Manager |
| MobileServer | 34 | Mobile Server |
| ReverseTunnelServer | 35 | Reverse Tunnel Server |
| AutomationManager | 36 | Automation Manager |

## AccessPointType enumeration

Access point input types used to filter which inputs are affected by an access point group operation. Use these names with `ShuntAccessPointGroupInputs`.

| Value | Description |
|-------|-------------|
| None | No access point type filter |
| CardReader | Card reader input |
| Rex | Request to exit (REX) input |
| DoorSensor | Door position sensor input |
| AreaDirection | Area direction input |
| PullStation | Manual pull station input |
| DoorLock | Door lock input |
| Zone | Zone input |
| Floor | Floor input |
| Buzzer | Buzzer input |
| FloorInput | Floor input device |
| FloorOutput | Floor output device |
| EntrySensor | Entry sensor input |
| PlateReader | License plate reader input |
| IntrusionAreaArming | Intrusion area arming input |
| IntrusionAreaDirection | Intrusion area direction input |
| LockSensor | Lock sensor input |
| OperatorConfirmation | Operator confirmation input |

## AccessRuleType enumeration

| Value | Description |
|-------|-------------|
| Permanent | Permanent access rule, which is the default |
| Temporary | Temporary access rule |

## AlarmColor enumeration

Display colors for alarms in Security Center. Use these names with `AlarmColor`.

| Name | Numeric value | Description |
|------|--------------:|-------------|
| Black | 0 | Black |
| Gray | 1 | Gray |
| White | 2 | White |
| DarkBlue | 3 | Dark blue |
| Blue | 4 | Blue |
| Cyan | 5 | Cyan |
| DarkGreen | 6 | Dark green |
| Green | 7 | Green |
| Red | 8 | Red |
| DarkRed | 9 | Dark red |
| Orange | 10 | Orange |
| Yellow | 11 | Yellow |
| Indigo | 12 | Indigo |

## AlarmState enumeration

> [!NOTE]
> `AknowledgeRequired` is the exact legacy Web SDK value. Use this spelling in Web SDK queries.

| Value | Description |
|-------|-------------|
| None | Alarm state not defined |
| Active | Alarm is active |
| Acked | Alarm has been acknowledged |
| SourceConditionInvestigating | Alarm with source condition is being investigated |
| AknowledgeRequired | Alarm is waiting to be acknowledged after source condition cleared |

## ArmingState enumeration

Identifies the arming state of an intrusion area.

| ArmingState | Value | Description |
|---|---:|---|
| Unknown | 0 | Unknown state |
| Disarmed | 2 | Disarmed |
| ReadyToArm | 3 | Ready to arm |
| MasterArmed | 4 | Master armed |
| PerimeterArmed | 5 | Perimeter armed |
| Arming | 6 | Arming in progress |

## AvailabilityCalculationStatus enumeration

This enumeration identifies an availability calculation status. The `HealthStatistics` report returns it in the `CalculationStatus` column.

| Name | Numeric value |
|------|---------------|
| CalculationAvailable | 0 |
| NotAvailableServerNotRunning | 1 |
| NotAvailableFilteredEvents | 2 |

## Bauds enumeration

Identifies the serial communication baud rate. Preserve the leading underscore in enum names.

| Bauds | Value | Description |
|---|---:|---|
| Invalid | 0 | Invalid or unavailable baud rate |
| _1200 | 1200 | 1,200 baud |
| _2400 | 2400 | 2,400 baud |
| _4800 | 4800 | 4,800 baud |
| _9600 | 9600 | 9,600 baud |
| _14400 | 14400 | 14,400 baud |
| _19200 | 19200 | 19,200 baud |
| _28800 | 28800 | 28,800 baud |
| _38400 | 38400 | 38,400 baud |
| _57600 | 57600 | 57,600 baud |
| _115200 | 115200 | 115,200 baud |

## CardholderState enumeration

| Value | Description |
|-------|-------------|
| Active | Cardholder is active |
| Inactive | Cardholder is inactive |
| Expired | Cardholder is expired |
| Lost | Cardholder is lost. This value is obsolete. |
| Stolen | Cardholder is stolen. This value is obsolete. |

## CredentialState enumeration

| Value | Description |
|-------|-------------|
| Active | Credential is active |
| Expired | Credential is expired |
| Inactive | Credential is inactive |
| Lost | Credential is lost |
| Stolen | Credential has been stolen |
| Requested | Credential has been requested |

## CredentialType enumeration

| Value | Description |
|-------|-------------|
| None | Not specified |
| Keypad | Input by keypad |
| UndecodedWiegand | Undecoded Wiegand card |
| LicensePlate | License plate recognition |
| CardRequest | Card request |

## DeviceReaderEncryptionStatus enumeration

Reader encryption status. The `HardwareInventoryReport` returns it in the `ReaderEncryptionStatus` column for readers only.

| Name | Numeric value |
|------|---------------|
| Unavailable | 0 |
| No | 1 |
| Yes | 2 |
| Unknown | 3 |

## DeviceType enumeration

| Value | Description |
|-------|-------------|
| None | Not specified |
| Reader | Card reader |
| Input | Input device |
| Output | Output device |
| Lpr | License plate reader |
| VideoEncoder | Video encoder |
| Serial | Serial device |
| AlarmPanelInput | Alarm panel input |
| AlarmPanelOutput | Alarm panel output |
| AudioDecoder | Audio decoder |
| AudioEncoder | Audio encoder |
| VideoUnitInput | Video unit input |
| VideoUnitOutput | Video unit output |
| AnalogMonitor | Analog monitor |

## DoorType enumeration

| Value | Description |
|-------|-------------|
| None | Standard door |
| Mobile | Mobile door |
| Offline | Offline door |

## EventSourceType enumeration

This enumeration identifies the entity or component that raises a health event. The `HealthEvents` and `HealthStatistics` reports return it in the `EventSourceTypeId` and `EventSourceType` columns.

| Name | Numeric value |
|------|---------------|
| Unknown | 0 |
| VideoUnit | 1 |
| AccessControlUnit | 2 |
| IntrusionDetectionUnit | 3 |
| LPRUnit | 4 |
| GenetecServer | 5 |
| Archiver | 6 |
| AccessManager | 7 |
| LPRManager | 8 |
| Directory | 9 |
| MediaRouter | 10 |
| ActiveDirectory | 11 |
| SecurityCenterFederation | 12 |
| OmnicastFederation | 13 |
| ReportManager | 14 |
| IntrusionManager | 15 |
| ZoneManager | 17 |
| SecurityDesk | 18 |
| Patroller | 19 |
| HealthMonitor | 20 |
| AuxiliaryArchiver | 21 |
| DirectoryFailover | 22 |
| Camera | 23 |
| MapManager | 24 |
| PluginRole | 25 |
| GenericRole | 26 |
| IncidentManager | 27 |
| WebApplication | 28 |
| MediaGateway | 29 |
| GlobalCardHolderSynchronisation | 30 |
| CloudArchiveRole | 31 |
| AutomationManager | 32 |

## HealthEventType enumeration

This enumeration identifies a health event type. The `HealthEvents` report returns it in the `HealthEventId` column.

| Name | Numeric value |
|------|---------------|
| ActiveAlarms | 0 |
| ActiveAlarmsRecovered | 1 |
| AllArchivingRestarted | 2 |
| AllArchivingStopped | 3 |
| ApplicationConnected | 4 |
| ApplicationDisconnectedByUser | 5 |
| ApplicationDisconnectedUnexpectedly | 6 |
| ApplicationStarted | 7 |
| ApplicationStoppedByUser | 8 |
| ApplicationStoppedUnexpectedly | 9 |
| ConnectionFailed | 10 |
| ConnectionRestored | 11 |
| DatabaseAutomaticBackupFailed | 12 |
| DatabaseAutomaticBackupRecovered | 13 |
| DatabaseFailoverMasterLost | 14 |
| DatabaseFailoverMasterRecovered | 15 |
| DatabaseLost | 16 |
| DatabaseRecovered | 17 |
| DatabaseRestoreFailure | 18 |
| DatabaseRestoreSuccess | 19 |
| DirectoryStarted | 20 |
| DirectoryStoppedByUser | 21 |
| DirectoryStoppedUnexpectedly | 22 |
| HighCPUUsage | 23 |
| HighCPUUsageRecovered | 24 |
| HighMemoryUsage | 25 |
| HighMemoryUsageRecovered | 26 |
| LiveHealthMonitoringRecovered | 27 |
| LiveHealthMonitoringStopped | 28 |
| LowArchiveSpace | 29 |
| LowArchiveSpaceRecovered | 30 |
| LowDatabaseSpace | 31 |
| LowDatabaseSpaceRecovered | 32 |
| OffloadFailed | 33 |
| OffloadRecovered | 34 |
| PatrollerOffline | 35 |
| PatrollerOnline | 36 |
| POSDatabaseLost | 37 |
| POSDatabaseRecovered | 38 |
| RoleStarted | 39 |
| RoleStoppedByUser | 40 |
| RoleStoppedUnexpectedly | 41 |
| RTPPacketLoss | 42 |
| RTPPacketLossRecovered | 43 |
| ServiceStarted | 44 |
| ServiceStoppedByUser | 45 |
| ServiceStoppedUnexpectedly | 46 |
| SynchronizationFailed | 47 |
| SynchronizationRecovered | 48 |
| UnauthorizedDisk | 49 |
| UnauthorizedDiskRecovered | 50 |
| UnitConnectionFailed | 51 |
| UnitConnectionStopped | 52 |
| UnitConnectionRestored | 53 |
| VideoSignalLoss | 54 |
| VideoSignalRecovered | 55 |
| ArchiveBackupFailure | 56 |
| ArchiveBackupSuccess | 57 |
| ArchiveDuplicationFailure | 58 |
| ArchiveDuplicationSuccess | 59 |
| ArchiveDuplicationPartialFailure | 60 |
| UnitTricklingFailure | 61 |
| UnitTricklingPartialFailure | 62 |
| UnitTricklingSuccess | 63 |
| ArchiveConsolidationSuccess | 64 |
| ArchiveConsolidationFailure | 65 |
| ArchiveConsolidationPartialFailure | 66 |
| CameraRecordingProblem | 67 |
| CameraRecordingProblemRecovered | 68 |
| CameraConnectionEstablished | 69 |
| CameraConnectionStoppedByUser | 70 |
| CameraConnectionStoppedUnexpectedly | 71 |
| UnitTimeDriftRecovered | 72 |
| UnitTimeDrift | 73 |
| TransmissionRecovered | 74 |
| TransmissionLost | 75 |
| EdgeStorageRecovered | 76 |
| EdgeStorageFailure | 77 |
| EdgeStorageRecordingRecovered | 78 |
| EdgeStorageRecordingFailure | 79 |
| ArchiveDuplicationRetry | 80 |
| ArchiveDuplicationCancel | 81 |
| CertificateValid | 82 |
| CertificateWarning | 83 |
| CertificateError | 84 |
| ValidDriverPack | 85 |
| InvalidDriverPack | 86 |
| AgentStarted | 87 |
| AgentStopped | 88 |
| AgentStoppedUnexpectedly | 89 |
| ArchivingNotMonitored | 90 |
| ApplicationConnectionNotMonitored | 91 |
| ApplicationNotMonitored | 92 |
| ConnectionNotMonitored | 93 |
| UnitConnectionNotMonitored | 94 |
| DatabaseAutomaticBackupNotMonitored | 95 |
| DatabaseNotMonitored | 96 |
| HighCPUUsageNotMonitored | 97 |
| HighMemoryUsageNotMonitored | 98 |
| LowDatabaseSpaceNotMonitored | 99 |
| OffloadNotMonitored | 100 |
| PatrollerNotMonitored | 101 |
| POSDatabaseNotMonitored | 102 |
| RoleNotMonitored | 103 |
| RTPPacketNotMonitored | 104 |
| ServiceNotMonitored | 105 |
| SynchronizationNotMonitored | 106 |
| VideoSignalNotMonitored | 107 |
| UnauthorizedDiskNotMonitored | 108 |
| ActiveAlarmsNotMonitored | 109 |
| DirectoryNotMonitored | 110 |
| LowArchiveSpaceNotMonitored | 111 |
| LiveHealthMonitoringNotMonitored | 112 |
| DatabaseFailoverMasterNotMonitored | 113 |
| DatabaseRestoreNotMonitored | 114 |
| UnitTricklingNotMonitored | 115 |
| ArchiveBackupNotMonitored | 116 |
| AgentNotMonitored | 117 |
| ArchiveConsolidationNotMonitored | 118 |
| CameraRecordingNotMonitored | 119 |
| CameraConnectionNotMonitored | 120 |
| UnitTimeDriftNotMonitored | 121 |
| TransmissionNotMonitored | 122 |
| EdgeStorageNotMonitored | 123 |
| EdgeStorageRecordingNotMonitored | 124 |
| ArchiverTricklingNotMonitored | 125 |
| CertificateNotMonitored | 126 |
| DriverPackNotMonitored | 127 |
| ScTokenValid | 128 |
| ScTokenError | 129 |
| ScTokenNotMonitored | 130 |
| EntityOnline | 131 |
| EntityOffline | 132 |
| EntityNotMonitored | 133 |
| OptimizedDirectoryStartupSucceeded | 134 |
| OptimizedDirectoryStartupFailed | 135 |
| OptimizedDirectoryStartupNotMonitored | 136 |
| ArchivedEntityCleanupForAlarmsResumed | 137 |
| ArchivedEntityCleanupForAlarmsPaused | 138 |
| ArchivedEntityCleanupForIncidentsResumed | 139 |
| ArchivedEntityCleanupForIncidentsPaused | 140 |
| ArchivedEntityCleanupForAuditsResumed | 141 |
| VideoStorageMightRunOutIsInactive | 142 |
| VideoStorageMightRunOutIsActive | 143 |
| ArchivedEntityCleanupForAuditsPaused | 144 |
| AutomationUnderHeavyLoadRecovered | 145 |
| AutomationUnderHeavyLoad | 146 |
| ReportManagerTaskQueueHeavyLoadCleared | 148 |
| ReportManagerTaskQueueHeavyLoad | 149 |
| DatabaseTransactionsDelayRecovered | 150 |
| DatabaseTransactionsDelayed | 151 |
| ConcurentClientConnectionsBellowLimit | 152 |
| ConcurentClientConnectionsAboveLimit | 153 |
| ConnectedClientsBellowLimit | 154 |
| ConnectedClientsNearLimit | 155 |
| ConnectedClientsAboveLimit | 156 |
| ActiveIncidentTypesBellowLimit | 157 |
| ActiveIncidentTypesNearLimit | 158 |
| ActiveIncidentTypesAboveLimit | 159 |
| ActiveIncidentsBellowLimit | 160 |
| ActiveIncidentsNearLimit | 161 |
| ActiveIncidentsAboveLimit | 162 |
| RabbitMqConnectionSucceed | 163 |
| RabbitMqConnectionFailed | 164 |
| RabbitMqClusterFunctional | 165 |
| RabbitMqClusterNotFunctional | 166 |
| WebApiRuning | 167 |
| WebApiNotRuning | 168 |
| AllInternalModulesStarted | 169 |
| InternalModuleStoped | 170 |
| RabbitMqClusterPartiallyFunctional | 171 |
| ServerTimeSynchronized | 172 |
| ServerTimeDrift | 173 |
| MailTokenValid | 176 |
| MailTokenError | 177 |
| MailTokenNotMonitored | 178 |

## HitReason enumeration

Reason recorded for a license plate hit. The `LprHit` and `LprHitById` reports return it in the `ReasonType` column.

| Name | Numeric value |
|------|---------------|
| None | 0 |

## HitType enumeration

License plate hit type. The `LprHit` and `LprHitById` reports return it in the `HitType` column.

| Name | Numeric value |
|------|---------------|
| Hotlist | 0 |
| Overtime | 1 |
| Permit | 2 |
| SharedPermit | 3 |

## HitUserAction enumeration

Operator action on a license plate hit. The `LprHit` and `LprHitById` reports return it in the `UserActionType` column.

| Name | Numeric value |
|------|---------------|
| Accepted | 0 |
| Rejected | 1 |
| NotEnforced | 2 |
| Enforced | 3 |

## InputState enumeration

| Value | Description |
|-------|-------------|
| Unknown | Unknown state |
| Normal | Normal state |
| Active | Active state |
| TroubleShort | Short trouble |
| TroubleOpen | Open trouble |
| Unavailable | Input unavailable |
| TroubleOff | Trouble off |

## OfflinePeriodType enumeration

Offline period classification. The access control activity reports and intrusion management reports return it in the `OccurrencePeriod` column.

| Name | Numeric value |
|------|---------------|
| None | 0 |
| GracePeriod | 1 |
| OfflineAlarmPeriod | 2 |
| Offline | 3 |

## OutputState enumeration

| Value | Description |
|-------|-------------|
| Unknown | Unknown state |
| Normal | Normal state |
| Active | Active state |

## PtzCommandType enumeration

Pan-tilt-zoom (PTZ) command types supported by video cameras in Security Center. Use these names with `SendPtzCommand` and `PtzCapabilities.IsSupportedCommand`.

| Name | Numeric value | Description |
|------|--------------:|-------------|
| StartPanTilt | 3 | Start continuous pan and tilt movement |
| StopPanTilt | 4 | Stop continuous pan and tilt movement |
| StartZoom | 1 | Start continuous zoom |
| StopZoom | 2 | Stop continuous zoom |
| GoToPreset | 5 | Move camera to configured preset |
| SetPreset | 6 | Save current position as preset |
| ClearPreset | 7 | Delete configured preset |
| StartIris | 8 | Open or close camera iris |
| StopIris | 9 | Stop iris adjustment |
| StartFocus | 10 | Adjust camera focus |
| StopFocus | 11 | Stop focus adjustment |
| SetAuxiliary | 12 | Activate an auxiliary output, such as a wiper or washer |
| ClearAuxiliary | 13 | Deactivate auxiliary output |
| StartPattern | 14 | Record PTZ pattern |
| StopPattern | 15 | Stop recording PTZ pattern |
| RunPattern | 16 | Execute recorded PTZ pattern |
| ClearPattern | 17 | Delete recorded PTZ pattern |
| Flip | 18 | Send the camera's PTZ flip command |
| Home | 20 | Return camera to home position |
| StartPresetTour | 75 | Start configured preset tour |
| StopPresetTour | 76 | Stop active preset tour |
| Lock | 71 | Lock PTZ control for current user |
| OverrideLock | 72 | Override existing PTZ lock |

## KeyFrameIntervalMeasure enumeration

Unit of measure for key frame (I-frame) intervals on video streams. Use these values with `SetKeyFrameInterval` and `SetKeyFrameIntervalMeasure`.

| Name | Numeric value | Description |
|------|---------------|-------------|
| None | 0 | Not specified |
| Seconds | 1 | Interval measured in seconds |
| Images | 2 | Interval measured in frames or images |

## RecordingFrameInterval enumeration

Use these values for the recording frame interval setting.

| RecordingFrameInterval | Value |
|---|---:|
| RecordAllFrames | 0 |
| RecordAllKeyFrames | 1 |
| Record15FramePer1Second | 67 |
| Record10FramePer1Second | 100 |
| Record6FramePer1Second | 167 |
| Record5FramePer1Second | 200 |
| Record2FramePer1Second | 500 |
| Record1FramePer1Second | 1000 |
| Record1FramePer2Seconds | 2000 |
| Record1FramePer5Seconds | 5000 |
| Record1FramePer10Seconds | 10000 |
| Record1FramePer15Seconds | 15000 |
| Record1FramePer20Seconds | 20000 |
| Record1FramePer30Seconds | 30000 |
| Record1FramePer1Minute | 60000 |
| Record1FramePer2Minutes | 120000 |
| Record1FramePer5Minutes | 300000 |

## RecordingMode enumeration

| Value | Description |
|-------|-------------|
| Off | No archiving |
| Continuous | Continuous archiving |
| OnMotionOrManual | Archiving on motion detection or manual trigger |
| Manual | Manual archiving only |

## RecordingState enumeration

| Value | Description |
|-------|-------------|
| OffLocked | Not recording, mode is on-motion |
| Off | Not recording |
| OnLocked | Recording, mode is on-motion |
| On | Recording |
| OnAboutToStop | About to stop recording |
| Problem | Not archiving due to archiver problem |

## Severity enumeration

This enumeration identifies the severity of a health event. The `HealthEvents` report returns it in the `SeverityId` column.

| Name | Numeric value |
|------|---------------|
| Error | 0 |
| Warning | 1 |
| Information | 2 |

## State enumeration

Entity running state. Returned by the `RunningState` property on all entities, and as the `State` column of the `HardwareInventoryReport`.

| Name | Numeric value | Description |
|------|---------------|-------------|
| Running | 0 | Entity is running |
| NotRunning | 1 | Entity is not running |
| Warning | 2 | Entity is in warning state |

## UnitUpgradeErrorDetails enumeration

This enumeration identifies why a unit firmware upgrade failed. The `HardwareInventoryReport` returns it in the `UpgradeFailureReason` column.

| Name | Numeric value |
|------|---------------|
| None | 0 |
| TransferFile | 1 |
| InstallFile | 2 |
| ExtractRPM | 3 |
| WrongFile | 4 |
| Downgrade | 5 |
| UpgradePath | 6 |
| UnknownFailure | 7 |
| UnableStart | 8 |
| UnitMovedOrDeleted | 9 |
| ExtensionNotConnected | 10 |
| VertXAdminPasswordRequired | 11 |
| InvalidPassword | 12 |
| NoDiskSpace | 13 |
| DeprecatedVersion | 14 |

## UserStatus enumeration

| Value | Description |
|-------|-------------|
| Activated | User is activated |
| Deactivated | User is deactivated |

## ZoneState enumeration

| Value | Description |
|-------|-------------|
| Active | Zone is active |
| Normal | Zone is normal |
| Trouble | Zone is troubled |
| Unknown | Zone state is unknown |
