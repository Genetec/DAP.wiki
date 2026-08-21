# Web SDK enumerations

The Web SDK uses these enumerations throughout its requests and responses. Each entry lists the numeric value and description of the enumeration.

> [!NOTE]
> Use these names exactly as shown when constructing requests and parsing responses. Some contain unconventional spellings that must be preserved.

## ActivityType enumeration

System activity and audit trail types in Security Center. Use these names in activity trail reports and queries (`Activities@...`).

| ActivityType | Value | Description |
|--------------|------:|-------------|
| None | 0 | Not specified |
| EntityConnection | 1 | Entity connected |
| EntityDisconnection | 2 | Entity disconnected |
| Playback | 3 | Video playback started |
| PrintSnapshot | 4 | Snapshot printed |
| SaveSnapshot | 5 | Snapshot saved |
| PtzCommands | 6 | PTZ command sent |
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
| HotlistFiltering | 18 | Hotlist filtering modified |
| HotlistEditor | 19 | Hotlist edited |
| ApplicationUpdate | 20 | Application updated |
| PlateFiltering | 21 | Plate filtering modified |
| PlateEditor | 22 | Plate list edited |
| CardholderCredentialRequested | 23 | Credential requested for cardholder |
| CardholderCredentialRequestCancelled | 24 | Cardholder credential request cancelled |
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
| DoorMaintenanceModeCancelled | 63 | Door maintenance mode cancelled |
| LockingOverrideOfDoorUnlockSchedule | 64 | Locking override of door schedule |
| UnlockingOverrideOfDoorUnlockingSchedule | 65 | Unlocking override of door schedule |
| UnlockScheduleOverrideCancelled | 66 | Unlock schedule override cancelled |
| PrintReadEvidenceReport | 67 | Read evidence report printed |
| ReconnectVideoUnit | 68 | Video unit reconnected |
| EditRead | 69 | License plate read edited |
| LprUnitTriggerRead | 70 | LPR unit read triggered |
| UserLogonFailed | 71 | User logon failed |
| VideoRequestNotSuccessful | 72 | Video request failed |
| ProtectLprEvent | 73 | LPR event protected |
| UnprotectLprEvent | 74 | LPR event unprotected |
| ArchiveConsolidationStarted | 75 | Archive consolidation started |
| ArchiveConsolidationStopped | 76 | Archive consolidation stopped |
| PrivacyProtectionRemoved | 77 | Privacy protection removed |
| ImageExported | 78 | Image exported |
| PivmCardExtractionStarted | 79 | PIVM card extraction started |
| PivmCardAuthenticationFailed | 80 | PIVM card authentication failed |
| PivmCardExtractionCompleted | 81 | PIVM card extraction completed |
| PivmCardExtractionCancelled | 82 | PIVM card extraction cancelled |
| MobileCredentialBatchEnrollmentStarted | 83 | Mobile credential batch enrollment started |
| MobileCredentialInvitationResent | 84 | Mobile credential invitation resent |
| MobileCredentialInvitationCanceled | 85 | Mobile credential invitation cancelled |
| PivmCardBiometricsValidationFailed | 86 | PIVM biometrics validation failed |
| PivmCardBiometricsValidationSucceeded | 87 | PIVM biometrics validation succeeded |
| AlprAnalysisReportGenerated | 88 | ALPR analysis report generated |
| ElevatorSystemExportStarted | 89 | Elevator system export started |
| TemporaryCardAssigned | 90 | Temporary card assigned |
| TemporaryCardReturned | 91 | Temporary card returned |
| LockingOverrideOfFloorAccessSchedule | 92 | Locking override of floor access schedule |
| UnlockingOverrideOfFloorAccessSchedule | 93 | Unlocking override of floor access schedule |
| OverrideOfFloorAccessScheduleCancelled | 94 | Floor access schedule override cancelled |
| EvacuationStartedActionSent | 95 | Evacuation started action sent |
| EvacuationStoppedActionSent | 96 | Evacuation stopped action sent |
| MobileCredentialStatusRefreshed | 97 | Mobile credential status refreshed |
| MobileCredentialRevoked | 98 | Mobile credential revoked |

## CameraFeatureCapabilities enumeration

Camera feature capabilities supported by video units in Security Center. Use these names with `SetFeatureSupported`.

| Capability | Value | Description |
|------------|------:|-------------|
| Trickling | 0 | Video trickling from edge |
| Backup | 1 | Archive backup |
| Restore | 2 | Archive restore |
| EdgeTrickling | 3 | Edge trickling |
| Thumbnails | 4 | Video thumbnails generation |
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
| RecordOnAuxArc | 37 | Recording on auxiliary archiver |
| RecordOnEdge | 38 | Recording on edge storage |
| ForensicSearch | 39 | Forensic video search |
| Overlay | 40 | Metadata and text overlay |
| Encrypted | 41 | Encrypted video stream |
| PtzConnectionShareable | 42 | Shareable PTZ connection |
| DeniedRetrieveCloudArchives | 43 | Denied retrieving cloud archives |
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

Complete list of all entity types available in Security Center. Use these values in queries, filters, and entity creation operations.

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
| Role | 13 | Yes | No | Role entity (units, servers, plugins) |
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
| ReportTemplate | 26 | No | No | Legacy report template entity (obsolete) |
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
| File | 40 | No | No | File entity (audio, picture, etc.) |
| Monitor | 41 | No | No | Monitor entity (Security Desk) |
| ThreatLevel | 43 | Yes | Yes | Threat level entity |
| Stream | 44 | No | No | Stream entity |
| Network | 45 | No | No | Network entity |
| Agent | 46 | No | No | Agent entity |
| Route | 47 | No | No | Route entity |
| Badge | 48 | No | No | Badge template entity |
| Sequence | 49 | No | No | Camera sequence entity |
| TilePlugin | 50 | Yes | Yes | Tile plugin entity |
| LprMlpiRule | 51 | No | No | LPR parking facility rule entity |
| ScheduledTask | 52 | Yes | Yes | Scheduled task entity |
| AnalogMonitor | 53 | Yes | No | Analog monitor entity |
| AnalogMonitorGroup | 54 | Yes | Yes | Analog monitor group entity |
| Map | 55 | No | No | Map entity |
| ParkingZone | 56 | Yes | Yes | Parking zone entity (AutoVu) |
| ParkingRule | 57 | Yes | Yes | Parking rule entity (AutoVu) |
| CustomEntity | 58 | Yes | Yes | Custom entity defined by plugin |
| TileLayout | 59 | Yes | Yes | Tile layout entity |
| DoorTemplate | 60 | Yes | Yes | Door template entity |
| InterfaceModuleDeviceDefinition | 61 | No | No | Interface module device definition entity |
| InterfaceModule | 62 | No | Yes | Access control interface module entity |
| TransferGroup | 63 | Yes | Yes | Transfer group entity |
| EventFilterConfiguration | 64 | No | No | Event filter configuration entity |

## EventType enumeration

System event types in Security Center. Use these IDs when subscribing to events or filtering event streams. To raise a custom event, use the custom event ID with `/events/RaiseCustomEvent` (see [Monitoring events and alarms](web-sdk-events-and-alarms#custom-events)).

The `Can Raise` column indicates whether the event type can be raised through the Web SDK `/events/RaiseEvent` endpoint. Use a source entity whose `SupportedEvents` includes the event type. For details, see [Raise a system event](web-sdk-events-and-alarms#raise-a-system-event).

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
| CardholderWalkthrough | 12 | No | Cardholder Walkthrough |
| CardholderInactive | 13 | No | Cardholder inactive |
| CardholderAntipassback | 14 | No | Cardholder antipassback violation |
| CustomEvent | 15 | Yes | Custom event |
| UnitConnected | 16 | No | Unit connected |
| UnitDisconnected | 17 | No | Unit disconnected |
| UnitACFail | 18 | No | Unit AC power failure |
| UnitBatFail | 19 | No | Unit battery failure |
| UserLoggedOn | 20 | No | User logged on |
| UserLoggedOff | 21 | No | User logged off |
| DoorRexOn | 22 | Yes | Door REX activated |
| DoorRexOff | 23 | Yes | Door REX deactivated |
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
| InputTroubleShort | 43 | No | Input trouble (short circuit) |
| InputTroubleOpen | 44 | No | Input trouble (open circuit) |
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
| AlarmAcknowledgedAlternate | 81 | No | Alarm acknowledged (alternate) |
| AlarmConditionCleared | 82 | No | Alarm condition cleared |
| AlarmContextChanged | 83 | No | Alarm context changed |
| LprRead | 256 | No | License plate read |
| LprHit | 257 | No | License plate hit |
| ProcessMlpiResultsResultEvent | 258 | No | MLPI results processed |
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
| IntrusionAreaMasterArmRequest | 525 | No | Intrusion area master arm request event |
| IntrusionAreaPerimeterArmRequest | 526 | No | Intrusion area perimeter arm request event |
| IntrusionAreaDisarmRequest | 527 | No | Intrusion area disarm request event |
| IntrusionAreaArmingPostponedRequest | 528 | No | Intrusion area arming postponed request event |
| IntrusionAreaCanceledAlarmRequest | 529 | No | Intrusion area canceled alarm request event |
| IntrusionAreaAlarmSilenced | 530 | No | Intrusion area alarm silenced |
| ZoneArmed | 768 | No | Zone armed |
| ZoneDisarmed | 769 | No | Zone disarmed |
| ZoneMaintenanceOn | 770 | No | Zone maintenance on |
| ZoneMaintenanceOff | 771 | No | Zone maintenance off |
| ZoneWarningUnitOffline | 772 | No | Zone warning unit offline |
| ZoneWarningUnitOnline | 773 | No | The master unit controlling the zone is offline event |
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
| EmergencyDoorUnlockedReleaseDelayTimeExpired | 877 | No | Emergency door unlocked (release delay expired) |
| EmergencyDoorUnlockedExtensionGuardLockingExpired | 878 | No | Emergency door unlocked (extension guard locking expired) |
| EmergencyDoorUnlockedMaximumLockingTimeExpired | 879 | No | Emergency door unlocked (max locking time expired) |
| EmergencyDoorUnlockedHostConnectionTimeout | 880 | No | Emergency door unlocked (host connection timeout) |
| EmergencyDoorReset | 881 | No | Emergency door reset |
| EmergencyDoorResetRemoteOperator | 882 | No | Emergency door reset by remote operator |
| EmergencyDoorResetPhysicalButton | 883 | No | Emergency door reset by physical button |
| EmergencyDoorResetAuto | 884 | No | Emergency door auto reset |
| AccessControlUnitWarningActivated | 885 | No | Access control unit warning activated |
| AccessControlUnitWarningDeactivated | 886 | No | Access control unit warning deactivated |
| EmergencyDoorTestStarted | 887 | No | Emergency door test started |
| EmergencyDoorTestSucceeded | 888 | No | Emergency door test succeeded |
| EmergencyDoorTestFailed | 889 | No | Emergency door test failed |
| EmergencyDoorTestFailedAborted | 891 | No | Emergency door test failed (aborted) |
| EmergencyDoorTestFailedReaderShunted | 892 | No | Emergency door test failed (reader shunted) |
| EmergencyDoorTestFailedDoorNotSecured | 893 | No | Emergency door test failed (door not secured) |
| EmergencyDoorTestFailedError | 894 | No | Emergency door test failed (error) |
| EmergencyDoorTestFailedUnlockFailed | 895 | No | Emergency door test failed (unlock failed) |
| EmergencyDoorTestFailedRelockFailed | 896 | No | Emergency door test failed (relock failed) |
| VideoAnalyticsAudioAlarm | 1024 | Yes | Video analytics audio alarm |
| VideoAnalyticsLicensePlateInSight | 1025 | Yes | Video analytics license plate in sight |
| VideoAnalyticsLicensePlateOutofSight | 1026 | Yes | Video analytics license plate out of sight |
| VideoAnalyticsLicensePlateReading | 1027 | Yes | Video analytics license plate reading |
| VideoAnalyticsObjectConditionChange | 1028 | Yes | Video analytics object condition changed |
| VideoAnalyticsObjectCrossedLine | 1029 | Yes | Video analytics object crossed line |
| VideoAnalyticsObjectEntered | 1030 | Yes | Video analytics object entered |
| VideoAnalyticsObjectExited | 1031 | Yes | Video analytics object exited |
| VideoAnalyticsObjectFall | 1032 | Yes | Video analytics object fall |
| VideoAnalyticsObjectFollowingRoute | 1033 | Yes | Video analytics object following route |
| VideoAnalyticsObjectInField | 1034 | Yes | Video analytics object in field |
| VideoAnalyticsObjectLeft | 1035 | Yes | Video analytics object left |
| VideoAnalyticsObjectLoitering | 1036 | Yes | Video analytics object loitering |
| VideoAnalyticsObjectMerged | 1037 | Yes | Video analytics object merged |
| VideoAnalyticsObjectRemoved | 1038 | Yes | Video analytics object removed |
| VideoAnalyticsObjectRun | 1039 | Yes | Video analytics object run |
| VideoAnalyticsObjectSlide | 1040 | Yes | Video analytics object slide |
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
| IdentityValidationSucceededBiometric | 1107 | Yes | Identity validation succeeded (biometric) |
| IdentityValidationSucceededManual | 1108 | Yes | Identity validation succeeded (manual) |
| IdentityValidationFailed | 1109 | No | Identity validation failed |
| IdentityValidationFailedBiometricMismatch | 1110 | Yes | Identity validation failed (biometric mismatch) |
| IdentityValidationFailedBiometricMissing | 1111 | Yes | Identity validation failed (biometric missing) |
| IdentityValidationFailedManual | 1112 | Yes | Identity validation failed (manual) |
| IdentityValidationFailedTimeout | 1113 | Yes | Identity validation failed (timeout) |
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
| CameraFilesDeletedBeforeUploadBecauseDiskFull | 1402 | No | Camera files deleted before upload (disk full) |
| CameraFilesDeletedBeforeUploadBecauseRetention | 1403 | No | Camera files deleted before upload (retention) |
| CameraOldBwcRecordingUploaded | 1404 | No | SCU uploaded old recordings to BwcManager |
| PtzActivated | 1536 | No | PTZ activated |
| PtzStopped | 1537 | No | PTZ stopped |
| PtzZoomByUserStarted | 1538 | No | PTZ zoom by user started |
| PtzZoomByUserStopped | 1539 | No | PTZ zoom by user stopped |
| PtzLocked | 1540 | No | PTZ locked |
| HealthMonitoringEvent | 1792 | No | Health monitoring event |
| HealthMonitoringEventActiveAlarms | 1793 | No | Health monitoring active alarms |
| HealthMonitoringEventActiveAlarmsRecovered | 1794 | No | Health monitoring active alarms recovered |
| HealthMonitoringEventAgentStarted | 1795 | No | Health monitoring agent started |
| HealthMonitoringEventAgentStopped | 1796 | No | Health monitoring agent stopped |
| HealthMonitoringEventAgentStoppedUnexpectedly | 1797 | No | Health monitoring agent stopped unexpectedly |
| HealthMonitoringEventAllArchivingRestarted | 1798 | No | Health monitoring all archiving restarted |
| HealthMonitoringEventAllArchivingStopped | 1799 | No | Health monitoring all archiving stopped |
| HealthMonitoringEventApplicationConnected | 1800 | No | Health monitoring application connected |
| HealthMonitoringEventVideoSignalLoss | 1801 | No | Health monitoring video signal loss |
| HealthMonitoringEventApplicationDisconnectedByUser | 1802 | No | Health monitoring application disconnected by user |
| HealthMonitoringEventApplicationDisconnectedUnexpectedly | 1803 | No | Health monitoring application disconnected unexpectedly |
| HealthMonitoringEventUnVideoSignalRecovered | 1804 | No | Health monitoring event VideoSignalRecovered |
| HealthMonitoringEventApplicationStarted | 1805 | No | Health monitoring event ApplicationStarted |
| HealthMonitoringEventApplicationStoppedByUser | 1806 | No | Health monitoring event ApplicationStoppedByUser |
| HealthMonitoringEventApplicationStoppedUnexpectedly | 1807 | No | Health monitoring event ApplicationStoppedUnexpectedly |
| HealthMonitoringEventArchiveBackupFailure | 1808 | No | Health monitoring event ArchiveBackupFailure |
| HealthMonitoringEventArchiveBackupSuccess | 1809 | No | Health monitoring event ArchiveBackupSuccess |
| HealthMonitoringEventArchiveConsolidationFailure | 1810 | No | Health monitoring event ArchiveConsolidationFailure |
| HealthMonitoringEvenArchiveConsolidationPartialFailuret | 1811 | No | Health monitoring event ArchiveConsolidationPartialFailure |
| HealthMonitoringEventArchiveConsolidationSuccess | 1812 | No | Health monitoring event ArchiveConsolidationSuccess |
| HealthMonitoringEventArchiverTricklingFailure | 1813 | No | Health monitoring event ArchiverTricklingFailure |
| HealthMonitoringEventArchiverTricklingPartialFailure | 1814 | No | Health monitoring event ArchiverTricklingPartialFailure |
| HealthMonitoringEventArchiverTricklingSuccess | 1815 | No | Health monitoring event ArchiverTricklingSuccess |
| HealthMonitoringEventCameraConnectionEstablished | 1816 | No | Health monitoring event CameraConnectionEstablished |
| HealthMonitoringEventCameraConnectionStoppedByUser | 1817 | No | Health monitoring event CameraConnectionStoppedByUser |
| HealthMonitoringEventCameraConnectionStoppedUnexpectedly | 1818 | No | Health monitoring event CameraConnectionStoppedUnexpectedly |
| HealthMonitoringEventCameraRecordingProblem | 1819 | No | Health monitoring event CameraRecordingProblem |
| HealthMonitoringEventCameraRecordingProblemRecovered | 1820 | No | Health monitoring event CameraRecordingProblemRecovered |
| HealthMonitoringEventUnitTimeDrift | 1821 | No | Health monitoring event UnitTimeDrift |
| HealthMonitoringEventUnitTimeDriftRecovered | 1822 | No | Health monitoring event UnitTimeDriftRecovered |
| HealthMonitoringEventConnectionFailed | 1823 | No | Health monitoring event ConnectionFailed |
| HealthMonitoringEventConnectionRestored | 1824 | No | Health monitoring event ConnectionRestored |
| HealthMonitoringEventDatabaseAutomaticBackupFailed | 1825 | No | Health monitoring event DatabaseAutomaticBackupFailed |
| HealthMonitoringEventDatabaseAutomaticBackupRecovered | 1826 | No | Health monitoring event DatabaseAutomaticBackupRecovered |
| HealthMonitoringEventDatabaseFailoverMasterLost | 1827 | No | Health monitoring event DatabaseFailoverMasterLost |
| HealthMonitoringEventDatabaseFailoverMasterRecovered | 1828 | No | Health monitoring event DatabaseFailoverMasterRecovered |
| HealthMonitoringEventDatabaseLost | 1829 | No | Health monitoring event DatabaseLost |
| HealthMonitoringEventDatabaseRecovered | 1830 | No | Health monitoring event DatabaseRecovered |
| HealthMonitoringEventDatabaseRestoreFailure | 1831 | No | Health monitoring event DatabaseRestoreFailure |
| HealthMonitoringEventDatabaseRestoreSuccess | 1832 | No | Health monitoring event DatabaseRestoreSuccess |
| HealthMonitoringEventDirectoryStarted | 1833 | No | Health monitoring event DirectoryStarted |
| HealthMonitoringEventDirectoryStoppedByUser | 1834 | No | Health monitoring event DirectoryStoppedByUser |
| HealthMonitoringEventDirectoryStoppedUnexpectedly | 1835 | No | Health monitoring event DirectoryStoppedUnexpectedly |
| HealthMonitoringEventHighCPUUsage | 1836 | No | Health monitoring event HighCPUUsage |
| HealthMonitoringEventHighCPUUsageRecovered | 1837 | No | Health monitoring event HighCPUUsageRecovered |
| HealthMonitoringEventHighMemoryUsage | 1838 | No | Health monitoring event HighMemoryUsage |
| HealthMonitoringEventHighMemoryUsageRecovered | 1839 | No | Health monitoring event HighMemoryUsageRecovered |
| HealthMonitoringEventLiveHealthMonitoringRecovered | 1840 | No | Health monitoring event LiveHealthMonitoringRecovered |
| HealthMonitoringEventLiveHealthMonitoringStopped | 1841 | No | Health monitoring event LiveHealthMonitoringStopped |
| HealthMonitoringEventLowArchiveSpace | 1842 | No | Health monitoring event LowArchiveSpace |
| HealthMonitoringEventLowArchiveSpaceRecovered | 1843 | No | Health monitoring event LowArchiveSpaceRecovered |
| HealthMonitoringEventLowDatabaseSpace | 1844 | No | Health monitoring event LowDatabaseSpace |
| HealthMonitoringEventLowDatabaseSpaceRecovered | 1845 | No | Health monitoring event LowDatabaseSpaceRecovered |
| HealthMonitoringEventOffloadFailed | 1846 | No | Health monitoring event OffloadFailed |
| HealthMonitoringEventSynchronizationRecovered | 1847 | No | Health monitoring event SynchronizationRecovered |
| HealthMonitoringEventOffloadRecovered | 1848 | No | Health monitoring event OffloadRecovered |
| HealthMonitoringEventPatrollerOffline | 1849 | No | Health monitoring event PatrollerOffline |
| HealthMonitoringEventPatrollerOnline | 1850 | No | Health monitoring event PatrollerOnline |
| HealthMonitoringEventPOSDatabaseLost | 1851 | No | Health monitoring event POSDatabaseLost |
| HealthMonitoringEventPOSDatabaseRecovered | 1852 | No | Health monitoring event POSDatabaseRecovered |
| HealthMonitoringEventRoleStarted | 1853 | No | Health monitoring event RoleStarted |
| HealthMonitoringEventRoleStoppedByUser | 1854 | No | Health monitoring event RoleStoppedByUser |
| HealthMonitoringEventRoleStoppedUnexpectedly | 1855 | No | Health monitoring event RoleStoppedUnexpectedly |
| HealthMonitoringEventRTPPacketLoss | 1856 | No | Health monitoring event RTPPacketLoss |
| HealthMonitoringEventRTPPacketLossRecovered | 1857 | No | Health monitoring event RTPPacketLossRecovered |
| HealthMonitoringEventServiceStarted | 1858 | No | Health monitoring event ServiceStarted |
| HealthMonitoringEventServiceStoppedByUser | 1859 | No | Health monitoring event ServiceStoppedByUser |
| HealthMonitoringEventServiceStoppedUnexpectedly | 1860 | No | Health monitoring event ServiceStoppedUnexpectedly |
| HealthMonitoringEventSynchronizationFailed | 1861 | No | Health monitoring event SynchronizationFailed |
| HealthMonitoringEventTransmissionLost | 1862 | No | Health monitoring event TransmissionLost |
| HealthMonitoringEventTransmissionRecovered | 1863 | No | Health monitoring event TransmissionRecovered |
| HealthMonitoringEventUnauthorizedDisk | 1864 | No | Health monitoring event UnauthorizedDisk |
| HealthMonitoringEventUnauthorizedDiskRecovered | 1865 | No | Health monitoring event UnauthorizedDiskRecovered |
| HealthMonitoringEventUnitConnectionFailed | 1866 | No | Health monitoring event UnitConnectionFailed |
| HealthMonitoringEventUnitConnectionRestored | 1867 | No | Health monitoring event UnitConnectionRestored |
| HealthMonitoringEventUnitConnectionStopped | 1868 | No | Health monitoring event UnitConnectionStopped |
| HealthMonitoringEventUnitTricklingFailure | 1869 | No | Health monitoring event UnitTricklingFailure |
| HealthMonitoringEventUnitTricklingPartialFailure | 1870 | No | Health monitoring event UnitTricklingPartialFailure |
| HealthMonitoringEventUnitTricklingSuccess | 1871 | No | Health monitoring event UnitTricklingSuccess |
| HealthMonitoringEventEdgeStorageRecovered | 1872 | No | Health monitoring event EdgeStorageRecovered |
| HealthMonitoringEventEdgeStorageFailure | 1873 | No | Health monitoring event EdgeStorageFailure |
| HealthMonitoringEventEdgeStorageRecordingRecovered | 1874 | No | Health monitoring event EdgeStorageRecordingRecovered |
| HealthMonitoringEventEdgeStorageRecordingFailure | 1875 | No | Health monitoring event EdgeStorageRecordingFailure |
| HealthMonitoringEventArchiverTricklingRetry | 1876 | No | Health monitoring event ArchiverTricklingRetry |
| HealthMonitoringEventArchiverTricklingCancel | 1877 | No | Health monitoring event ArchiverTricklingCancel |
| HealthMonitoringEventCertificateValid | 1878 | No | Health monitoring event CertificateValid |
| HealthMonitoringEventCertificateWarning | 1879 | No | Health monitoring event CertificateWarning |
| HealthMonitoringEventCertificateError | 1880 | No | Health monitoring event CertificateError |
| HealthMonitoringEventValidDriverPack | 1881 | No | Health monitoring event ValidDriverPack |
| HealthMonitoringEventInvalidDriverPack | 1882 | No | Health monitoring event InvalidDriverPack |
| HealthMonitoringEventArchivingNotMonitored | 1883 | No | Health monitoring Event ArchivingNotMonitored |
| HealthMonitoringEventApplicationConnectionNotMonitored | 1884 | No | Health monitoring Event ApplicationConnectionNotMonitored |
| HealthMonitoringEventApplicationNotMonitored | 1885 | No | Health monitoring Event ApplicationNotMonitored |
| HealthMonitoringEventConnectionNotMonitored | 1886 | No | Health monitoring Event ConnectionNotMonitored |
| HealthMonitoringEventUnitConnectionNotMonitored | 1887 | No | Health monitoring event UnitConnectionNotMonitored |
| HealthMonitoringEventDatabaseAutomaticBackupNotMonitored | 1888 | No | Health monitoring Event DatabaseAutomaticBackupNotMonitored |
| HealthMonitoringEventDatabaseNotMonitored | 1889 | No | Health monitoring event DatabaseNotMonitored |
| HealthMonitoringEventHighCPUUsageNotMonitored | 1890 | No | Health monitoring Event HighCPUUsageNotMonitored |
| HealthMonitoringEventHighMemoryUsageNotMonitored | 1891 | No | Health monitoring Event HighMemoryUsageNotMonitored |
| HealthMonitoringEventLowDatabaseSpaceNotMonitored | 1892 | No | Health monitoring Event LowDatabaseSpaceNotMonitored |
| HealthMonitoringEventOffloadNotMonitored | 1893 | No | Health monitoring Event OffloadNotMonitored |
| HealthMonitoringEventPatrollerNotMonitored | 1894 | No | Health monitoring Event PatrollerNotMonitored |
| HealthMonitoringEventPOSDatabaseNotMonitored | 1895 | No | Health monitoring Event POSDatabaseNotMonitored |
| HealthMonitoringEventRoleNotMonitored | 1896 | No | Health monitoring Event RoleNotMonitored |
| HealthMonitoringEventRTPPacketNotMonitored | 1897 | No | Health monitoring Event RTPPacketNotMonitored |
| HealthMonitoringEventServiceNotMonitored | 1898 | No | Health monitoring Event ServiceNotMonitored |
| HealthMonitoringEventSynchronizationNotMonitored | 1899 | No | Health monitoring Event SynchronizationNotMonitored |
| HealthMonitoringEventVideoSignalNotMonitored | 1900 | No | Health monitoring Event VideoSignalNotMonitored |
| HealthMonitoringEventUnauthorizedDiskNotMonitored | 1901 | No | Health monitoring Event UnauthorizedDiskNotMonitored |
| HealthMonitoringEventActiveAlarmsNotMonitored | 1902 | No | Health monitoring Event ActiveAlarmsNotMonitored |
| HealthMonitoringEventDirectoryNotMonitored | 1903 | No | Health monitoring Event DirectoryNotMonitored |
| HealthMonitoringEventLowArchiveSpaceNotMonitored | 1904 | No | Health monitoring Event LowArchiveSpaceNotMonitored |
| HealthMonitoringEventLiveHealthMonitoringNotMonitored | 1905 | No | Health monitoring Event LiveHealthMonitoringNotMonitored |
| HealthMonitoringEventDatabaseFailoverMasterNotMonitored | 1906 | No | Health monitoring Event DatabaseFailoverNotMonitored |
| HealthMonitoringEventDatabaseRestoreNotMonitored | 1907 | No | Health monitoring Event DatabaseRestoreNotMonitored |
| HealthMonitoringEventUnitTricklingNotMonitored | 1908 | No | Health monitoring Event UnitTricklingNotMonitored |
| HealthMonitoringEventArchiveBackupNotMonitored | 1909 | No | Health monitoring Event ArchiveBackupNotMonitored |
| HealthMonitoringEventAgentNotMonitored | 1910 | No | Health monitoring Event AgentNotMonitored |
| HealthMonitoringEventArchiveConsolidationNotMonitored | 1911 | No | Health monitoring Event ArchiveConsolidationNotMonitored |
| HealthMonitoringEventCameraRecordingNotMonitored | 1912 | No | Health monitoring Event CameraRecordingNotMonitored |
| HealthMonitoringEventCameraConnectionNotMonitored | 1913 | No | Health monitoring Event CameraConnectionNotMonitored |
| HealthMonitoringEventUnitTimeDriftNotMonitored | 1914 | No | Health monitoring Event UnitTimeDriftNotMonitored |
| HealthMonitoringEventTransmissionNotMonitored | 1915 | No | Health monitoring Event TransmissionNotMonitored |
| HealthMonitoringEventEdgeStorageNotMonitored | 1916 | No | Health monitoring Event EdgeStorageNotMonitored |
| HealthMonitoringEventEdgeStorageRecordingNotMonitored | 1917 | No | Health monitoring Event EdgeStorageRecordingNotMonitored |
| HealthMonitoringEventArchiverTricklingNotMonitored | 1918 | No | Health monitoring Event ArchiverTricklingNotMonitored |
| HealthMonitoringEventCertificateNotMonitored | 1919 | No | Health monitoring Event CertificateNotMonitored |
| HealthMonitoringEventDriverPackNotMonitored | 1920 | No | Health monitoring Event DriverPacksNotMonitored |
| HealthMonitoringEventScTokenValid | 1921 | No | Health monitoring event SC Token Valid |
| HealthMonitoringEventScTokenError | 1922 | No | Health monitoring event SC Token Error |
| HealthMonitoringEventScTokenNotMonitored | 1923 | No | Health monitoring event SC Token Not Monitored |
| HealthMonitoringEventEntityOnline | 1924 | No | Health monitoring event Entity online |
| HealthMonitoringEventEntityOffline | 1925 | No | Health monitoring event Entity offline |
| HealthMonitoringEventEntityNotMonitored | 1926 | No | Health monitoring event Entity Not Monitored |
| HealthMonitoringEventOptimizedDirectoryStartupSucceeded | 1927 | No | Health monitoring event Optimized Directory Startup Succeeded |
| HealthMonitoringEventOptimizedDirectoryStartupFailed | 1928 | No | Health monitoring event Optimized Directory Startup Failed |
| HealthMonitoringEventOptimizedDirectoryStartupNotMonitored | 1929 | No | Health monitoring event Optimized Directory Startup Not Monitored |
| HealthMonitoringArchivedEntityCleanupForAlarmsResumedEvent | 1930 | No | Retention grace period started successfully health event type |
| HealthMonitoringEventArchivedEntityCleanupForAlarmsPaused | 1931 | No | Retention grace period failed to start health event type |
| HealthMonitoringArchivedEntityCleanupForIncidentsResumedEvent | 1932 | No | Retention grace period not monitored health event type |
| HealthMonitoringEventArchivedEntityCleanupForIncidentsPaused | 1933 | No | Retention grace period not monitored health event type |
| HealthMonitoringArchivedEntityCleanupForAuditsResumedEvent | 1934 | No | Retention grace period not monitored health event type |
| HealthMonitoringEventVideoStorageMightRunOutIsInactive | 1935 | No | Warning that files might get deleted because of storage is cleared |
| HealthMonitoringEventVideoStorageMightRunOutIsActive | 1936 | No | Warning that files might get deleted because of storage is active |
| HealthMonitoringEventArchivedEntityCleanupForAuditsPaused | 1937 | No | Retention grace period not monitored health event type |
| HealthMonitoringEventCloudStorageDeactivatedDueToLicenseChangeRecovered | 1938 | No | Warning that files might get deleted because of storage is cleared |
| HealthMonitoringEventCloudStorageDeactivatedDueToLicenseChange | 1939 | No | Warning that files might get deleted because of storage is active |
| AreaAntipassbackDisabledMixedMode | 2048 | No | Antipassback disabled: Not supported when unit is in mixed mode |
| AreaAntipassbackDisabledUnitOffline | 2049 | No | Antipassback disabled: Unit is offline |
| AreaPeopleCountDisabledUnitOffline | 2050 | No | People counting disabled: Unit is offline |
| AreaAntipassbackDisabledPerimeterOnElevator | 2051 | No | Antipassback disabled: Elevator on area perimeter |
| AreaSasOverrideOn | 2052 | No | Interlock override on |
| AreaSasOverrideOff | 2053 | No | Interlock override off |
| AreaSasLockdownOn | 2054 | No | Interlock lockdown on |
| AreaSasLockdownOff | 2055 | No | Interlock lockdown off |
| AreaSasMultipleUnitWarning | 2056 | No | Multiple units are configured for the interlock |
| AreaSasUnsupportedWarning | 2057 | No | Interlock is not supported by the unit |
| AreaSasMaintenanceModeWarning | 2058 | No | A door of an interlock is in maintenance mode |
| AreaSasFreeAccessWarning | 2059 | Yes | A door of an interlock has an unlock schedule configured |
| AreaSasAntipassbackWarning | 2060 | No | An interlock cannot be in hard antipassback mode |
| AreaSasFloorWarning | 2061 | No | An interlock cannot have perimeter floors |
| AreaAntipassbackDisabledInvalidSettings | 2062 | No | Antipassback disabled: Invalid settings |
| AreaSasOnePerimeterDoorWarning | 2063 | No | An interlock cannot have only one perimeter door |
| AreaSasDoorWithNoSensorWarning | 2064 | No | An interlock cannot have a perimeter door with no sensor configured |
| AreaLast | 2303 | No | Area Last |
| ElevatorWarningUnitOffline | 2304 | No | Elevator warning : unit is offline |
| ElevatorSecuredOnSchedule | 2305 | No | Elevatur scheduled for secured access |
| ElevatorFreeAccessOnSchedule | 2306 | No | Elevator scheduled for free access |
| AlarmInvestigating | 2384 | No | Event when an Alarm is being investigated |
| AlarmForciblyAcked | 2385 | No | Event when an Alarm is acknowledged forcibly |
| ThreatLevelActivated | 2416 | No | Event when a threat level is activated on an area |
| ThreatLevelDeactivated | 2417 | No | Event when a threat level is deactivated on an area |
| CardholderNoEntryDetected | 2432 | No | Cardholder no entry detected event |
| DoorNoEntryDetected | 2448 | No | Door no entry detected event |
| CardholderNoEntryDetectedAccessGrantedNoEntry | 2449 | No | Event Cardholder with no entry detected has access granted No entry |
| CardholderEntryDetected | 2464 | No | Cardholder entry detected event |
| CardholderEntryAssumed | 2465 | No | Cardholder entry assumed event |
| VisitorAstray | 2466 | Yes | VisitorAstray event |
| MissingTailEscort | 2467 | Yes | Missing tail escort event |
| DoorEntryDetected | 2480 | Yes | Door entry detected event |
| DoorEntryDetectedAccessGrantedNoEntry | 2481 | No | Door entry detected with access granted no entry event |
| DoorEntryGrantedDespiteAPBViolation | 2482 | No | Door entry granted despite APB violation |
| DoorEntryAssumed | 2496 | No | Door entry assumed event |
| OfflineSynchronizationStarted | 2512 | No | Offline unit synchronization started event |
| OfflineSynchronizationFailure | 2513 | No | Offline unit synchronization failed event |
| OfflineSynchronizationSuccess | 2514 | No | Offline unit synchronization succeeded event |
| UnitFirmwareUpgradeStarted | 2515 | No | Unit firmware upgrade started event |
| UnitFirmwareUpgradeSuccess | 2516 | No | Unit firmware upgrade success event |
| UnitFirmwareUpgradeFailure | 2517 | No | Unit firmware upgrade failure event |
| UnitFirmwareUpgradeScheduled | 2518 | No | Unit firmware upgrade scheduled event |
| UnitFirmwareUpgradeCancelled | 2519 | No | Unit firmware upgrade cancelled event |
| InterfaceFirmwareUpgradeStarted | 2520 | No | Interface module firmware upgrade started event |
| InterfaceFirmwareUpgradeSuccess | 2521 | No | Interface module firmware upgrade success event |
| InterfaceFirmwareUpgradeFailure | 2522 | No | Interface module firmware upgrade failure event |
| InterfaceFirmwareUpgradeScheduled | 2523 | No | Interface module firmware upgrade scheduled event |
| InterfaceFirmwareUpgradeCancelled | 2524 | No | Interface module firmware upgrade cancelled event |
| InterfaceFirmwareUpgradeTransferred | 2525 | No | Interface module firmware upgrade transferred event |
| DeniedByAutomationEngine | 2527 | Yes | Access denied by Synergis Softwire Automation Engine |
| GrantConfirmationTimeout | 2528 | No | Access denied with valid card but timeout events |
| PassageCountExceeded | 2529 | No | Access denied because of passage count exceeded |
| SinglePersonCheckFailed | 2530 | No | Single person check failed |
| SinglePersonCheckFailedNoPresenceDetected | 2531 | Yes | Single person check failed because no presence was detected |
| SinglePersonCheckFailedTooManyPeople | 2532 | Yes | Single person check failed because too many people were detected |
| AccessInvalidPin | 2544 | Yes | Access denied Invalid PIN Event |
| AccessValidCardInvalidPin | 2545 | Yes | Access denied with valid card but invalid PIN Event |
| AccessDeniedByAccessRule | 2546 | Yes | Access denied by access rule event |
| AccessInsufficientPrivileges | 2547 | Yes | Access denied insufficient privileges event |
| AccessAntipassbackViolation | 2548 | Yes | Acess denied antipassback violation event |
| AccessOutOfSchedule | 2549 | Yes | Access denied with out of schedule event |
| AccessNoAccessRuleAssigned | 2550 | Yes | Access denied with no access rule assigned event |
| AccessAbsentSupervisor | 2551 | Yes | Access denied because no supervisor was defined and the first in rule is enabled |
| AccessEscortRequired | 2552 | Yes | Access denied with escort required event |
| AccessSecondCardholderRequired | 2553 | Yes | Access denied with second cardholder required event |
| AccessEscortNotSupported | 2554 | Yes | Access denied because the escort is not supported by the unit |
| CompanionVisitorDenied | 2555 | No | Access denied because a companion visitor was denied access |
| Interlock | 2556 | No | Access denied because interlock event |
| AccessCardAndPINTimeout | 2557 | Yes | Access denied because access card and pin timed out |
| AccessValidCardInactivePIN | 2558 | Yes | Access denied with valid card but inactive pin event |
| AccessDeniedByMaxOccupancy | 2559 | Yes | Access denied because max occupancy reached |
| IntrusionUnitInputTrouble | 2560 | No | The intrusion detection unit input trouble |
| IntrusionUnitInputBypassActivated | 2561 | No | The intrusion detection unit input bypass activated |
| IntrusionUnitInputBypassDeactivated | 2562 | No | The intrusion detection unit input bypass deactivated |
| IntrusionUnitTamper | 2563 | No | The intrusion detection unit tamper |
| InputStateActive | 2816 | No | Event when an Input state changed to active |
| InputStateNormal | 2817 | No | Event when an Input state changed to normal |
| InputStateTrouble | 2818 | No | Event when an Input state changed to trouble |
| InputAlarmActive | 2819 | No | Event when an Input arming state changed to active |
| InputAlarmRestored | 2820 | No | Event when an Input arming state changed to armed |
| InputBypassed | 2821 | No | Event when an Input arming state changed to bypass |
| InputBypassRestored | 2822 | No | Event when an Input arming state restored from bypass |
| InputShunted | 2823 | No | Event when an Input is shunted |
| InputUnshunted | 2824 | No | Event when an Input is unshunted |
| ArchiverDiskFull | 3072 | No | Event that indicates the Archiver Disk is full |
| ArchiverFileProtectionSuccess | 3073 | Yes | Event that indicates the file protection for multiple cameras has been applied successfully |
| ArchiverFileProtectionFailure | 3074 | Yes | Event that indicates the file protection for multiple cameras has failed to be applied |
| ArchiverCanWrite | 3075 | No | Event that indicates that the archiver is ready to write |
| ArchiverDatabaseLost | 3076 | No | Event that indicates that the archiver database connection was lost |
| ArchiverDatabaseRecovered | 3077 | No | Event that indicates that the archiver database connection was recovered |
| ArchiverDiskChanged | 3078 | No | Event that indicates that the archiver disk has changed |
| ArchiverDiskLoad | 3079 | No | Event that indicates that the archiver database disk is busy |
| ArchiverInvalidCustomEncryption | 3080 | No | Event that indicates that the archiver custom encryption is invalid |
| ArchiverNoWrite | 3081 | No | Event that indicates that the archiver cannnot write |
| ArchiverNoWriteOnSpecifiedDisk | 3082 | No | Event that indicates that the archiver is now writing on a specified Disk |
| ArchiverArchivingStopped | 3083 | No | Event that indicates that the archiver has stopped archiving |
| ArchiverBackupStarted | 3084 | No | Event that indicates that the archiver backup has started |
| ArchiverBackupSucceeded | 3085 | No | Event that indicates that the archiver Backup has succeeded |
| ArchiverBackupFailed | 3087 | No | Event that indicates that the archiver Backup has failed |
| ArchiverProtectionThresholdExceeded | 3088 | No | Event that indicates that the archiver protection has exceeded the threshold |
| ArchiverVrmConnectionAttempt | 3089 | No | Event that indicates a vrm connection attempt to the archiver vrm |
| ArchiverVrmConnectionFailure | 3090 | No | Event that indicates a vrm connection to the archiver vrm has failed |
| ArchiverPathTooLong | 3091 | No | Event that indicates a archiver path is too long |
| ArchiverDatabaseFlooding | 3092 | Yes | Event that indicates the Archiver floods the database |
| ArchiverLostConnectionWithCloudStorage | 3093 | No | A device stopped live streaming |
| ArchiverReconnectedToCloudStorage | 3094 | No | A device stopped live streaming |
| ArchiverFilesWillBeDeletedDiskFull | 3095 | No | Event that indicates that files will be deleted because Archiver disk will be full before retention starts |
| ParkingSessionStartedByVehicleEntered | 3328 | No | Event when session created due to a new vehicle entering the parking zone |
| ParkingSessionStartedByUnknownVehicleExited | 3329 | No | Event when session created due to an unknown vehicle exiting |
| ParkingSessionConvenienceTimeStarted | 3330 | No | Event when session convenience time begins |
| ParkingSessionValidatingPaidTimeByConvenienceTimeExpired | 3331 | No | Event when paid time validation begins after convenience time expired |
| ParkingSessionValidatingPaidTimeByPaidTimeExpired | 3332 | No | Event when paid time validation begins after paid time expired |
| ParkingsessionPaidTimeStartedByPaidTimeValid | 3333 | No | Event when paid time begins after paid time originally valid |
| ParkingSessionPaidTimeStartedByValidationError | 3334 | No | Event when paid time begins after paid time invalid |
| ParkingSessionGracePeriodStartedByConvenienceTimeExpired | 3335 | No | Event when grace period begins due to convenience time expiring |
| ParkingSessionGracePeriodStartedByPaidTimeInvalid | 3336 | No | Event when grace period started due to paid time becoming invalid |
| ParkingSessionViolationDetectedByConvenienceTimeExpired | 3337 | No | Event when violation detected because of convenience time expiring |
| ParkingSessionViolationDetectedByGracePeriodExpired | 3338 | No | Event for violation detected from when grace period expired |
| ParkingSessionViolationDetectedByPaidTimeInvalid | 3340 | No | Event for violation detected due to paid time expiring |
| ParkingSessionViolationEnforced | 3341 | No | Event for when a violation is enforced in the parking zone |
| ParkingSessionCompletedByInventoryReset | 3342 | No | Event for when the parking session completes due to an inventory reset |
| ParkingSessionCompletedByMaxSessionTimeExceeded | 3343 | No | Event for when the parking session completes due to the maximum session time for the session being reached |
| ParkingSessionCompletedByVehicledExited | 3344 | No | Event for when the parking session completes due to the vehicle being associated with the session leaving the parking zone |
| ParkingSessionCompletedByVehicleReentered | 3345 | No | Event for when the parking session completes due to the vehicle being detected as re-entering when not corresponding exit was detected |
| ParkingSessionCompletedByUnknownVehicleExited | 3346 | No | Event for when the parking session completes due to an unknown vehicle exiting the parking zone (a vehicle that has no corresponding entrance read) |
| ParkingZoneInventoryReset | 3347 | No | Event for when an inventory reset occurs on the parking zone |
| ParkingZoneCapacityThresholdReached | 3348 | No | Event for when the configured capacity threshold of a parking zone is reached |
| ParkingSessionStarted | 3349 | No | Event for when a parking session has started |
| ParkingSessionGracePeriodStarted | 3350 | No | Event for when a parking grace session perdiod has started |
| ParkingSessionValidatingPaidTime | 3351 | No | Event for when the parking session is validating the paid time |
| ParkingSessionPaidTimeStarted | 3352 | No | Event for when parking session paid time has started |
| ParkingSessionViolationDetected | 3353 | No | Event for when a violation is detected in the parking session |
| ParkingSessionCompleted | 3354 | No | Event for when a parking session is completed |
| DoorWarningInterfaceBatteryFail | 3355 | No | Event for when a door warning occur when a battery fail |
| DoorWarninInterfaceAcFail | 3356 | No | Event for when a door warning occur when the AC fail |
| DoorWarningInterfaceTamperRestored | 3357 | No | Event for when a warning for door tampering is restored |
| DoorWarningInterfaceBatteryFailRestored | 3358 | No | Event for when a warning for a battery fail is restored |
| DoorWarningInterfaceAcFailRestored | 3359 | No | Event for when a warning for a AC fail is restored |
| ParkingSessionNoZoneRuleAssigned | 3360 | No | Event for when it is impossible to assigned a parking zone for the plate number for a parking session |
| ParkingSessioReadEdited | 3361 | No | Event for when a parking session state transition due to an edited read |
| ParkingSessionRuleDeleted | 3362 | No | Event for when a parking session state transitions due to the deletion of the parking rule |
| ParkingSessionSharedPermitMatch | 3363 | No | Event for when a a vehicle sharing a permit id enters a parking zone and at the same time the other vehicle with the same permit id is also parked |
| ParkingSessionCompletedByRuleDeleted | 3364 | No | Event for when the parking session completes due to rule deleted |
| ParkingSessionCompletedManually | 3365 | No | Event raised when the parking session is completed Manually |
| AudioAnalyticsCustom | 3584 | Yes | Audio Analytics Custom event |
| DoorScheduledUnlockIgnored | 3617 | Yes | Event for ignoring a door scheduled unlock |
| DoorWarningInterfaceTamper | 3618 | No | Event for a tempering warning of a door interface |
| CardholderCredentialRequested | 3619 | No | Event for a when a cardholder request a credential |
| CardholderCredentialRequestComplete | 3620 | No | Event for a when a cardholder request for credential complete |
| CardholderCredentialRequestCancelled | 3621 | No | Event for a when a cardholder request for credential is cancelled |
| CardholderAccessPointAccessGrantConfirmationRequested | 3622 | Yes | Cardholder identity validation requested |
| CardholderIdentityValidationSucceeded | 3623 | No | Cardholder identity validation succeeded |
| CardholderIdentityValidationSucceededBiometric | 3624 | Yes | Cardholder identity validation succeeded: Biometric match |
| CardholderIdentityValidationSucceededManual | 3625 | Yes | Cardholder identity validation succeeded: Operator confirmation |
| CardholderIdentityValidationFailed | 3626 | No | Cardholder identity validation failed |
| CardholderIdentityValidationFailedBiometricMismatch | 3627 | Yes | Cardholder identity validation failed: Biometric mismatch |
| CardholderIdentityValidationFailedBiometricMissing | 3628 | Yes | Cardholder identity validation failed: Biometric profile missing |
| CardholderIdentityValidationFailedManual | 3629 | Yes | Cardholder identity validation failed: Operator confirmation |
| CardholderIdentityValidationFailedTimeout | 3630 | Yes | Cardholder identity validation failed: Timeout |
| CardholderSinglePersonCheckFailed | 3631 | No | Cardholder single person check failed |
| CardholderSinglePersonCheckFailedNoPresenceDetected | 3632 | Yes | Cardholder single person check failed because no presence was detected |
| CardholderSinglePersonCheckFailedTooManyPeople | 3633 | Yes | Cardholder single person check failed because too many people were detected |
| CredentialHasExpired | 3664 | Yes | Event for a when a credential has expired |
| CredentialIsExpiring | 3665 | Yes | Event for a when a credential is expiring |
| LprUpdateInstalled | 3666 | No | Event for a when a Lpr update is installed |
| LprUpdateUninstalled | 3667 | No | Event for a when a Lpr update is uninstalled |
| LprUpdatePublished | 3668 | No | Event for a when a Lpr update is published |
| LprUpdateError | 3669 | No | Event for a when a Lpr update has an error |
| LprUpdateInstalling | 3670 | No | Event for a when a Lpr update is installing |
| LprUpdateUninstalling | 3671 | No | Event for a when a Lpr update is uninstalling |
| LprUpdatePackage | 3672 | No | Event for a when a Lpr Update a package |
| ExternalSystemAlarmTriggered | 3712 | Yes | Event for an alarm triggered from an external system |
| ExternalSystemSynchronizationStarted | 3713 | Yes | Event for a system synchronisation that has started from an external system |
| ExternalSystemSynchronizationCompleted | 3714 | Yes | Event for a system synchronisation that has completed from an external system |
| ExternalSystemSynchronizationError | 3715 | Yes | Event for a system synchronisation has an error from an external system |
| ExternalSystemSynchronizationpartiallyCompleted | 3716 | Yes | Event for a system synchronisation that has partially completed from an external system |
| AutoActionExecute | 3717 | No | Event an auto action |
| EntityWarning | 3718 | No | Event entity warning |
| UserModifiedincident | 3719 | No | Event for when a user modified an incident |
| UserLoginFailed | 3720 | Yes | Event when a user failed to login |
| unitInvalidConfig | 3721 | No | Event when a unit has an invalid config |
| UnitTemperatureAlarm | 3722 | No | Event when a unit trigger a temperature alarm |
| ServerLost | 3723 | No | Event when the server is lost |
| CameraRtpPacketLostRecovery | 3724 | Yes | Event when a camera rtp lost packet was recovered |
| InvalidatePatrollerMlpiReadsResultEvent | 3725 | No | Event when a patroller MLPI read result was evaluated |
| CardholderCredentialExpired | 3744 | Yes | Event is a Cardholder Access Refused. The cardholder credential is expired |
| CardholderCredentialInactive | 3745 | Yes | Event is a Cardholder Access Refused. The cardholder credential is inactive |
| CardholderCredentiallost | 3746 | Yes | Event is a Cardholder Access Refused. The cardholder credential is lost |
| CardholderCredentialStolen | 3747 | Yes | Event is a Cardholder Access Refused. The cardholder credential is stolen |
| CommunicationsInviteSent | 10240 | No | Event is a contact is getting called |
| CommunicationsCallRinging | 10242 | No | Event for a call ringing |
| CommunicationsCallDeclined | 10243 | No | Event for a call declined |
| CommunicationsCallAnswered | 10244 | No | Event for a call answered |
| CommunicationsCallRejected | 10245 | No | Event for a call rejected |
| CommunicationsCallTimeout | 10246 | No | Event for a call timed out |
| CommunicationsCallEnded | 10247 | No | Event for a call ended |
| CommunicationsCallStarted | 10248 | No | Event for a call started |
| CommunicationsContactRegistered | 10305 | No | Event for a contact registering |
| CommunicationsContactUnregistered | 10306 | No | Event for a contact unregistering |
| CommunicationsTrunkRegistered | 10369 | No | Event for a trunk registering |
| CommunicationsTrunkUnregistered | 10370 | No | Event for a trunk unregistering |
| FusionRecordUpdatedEvent | 10497 | Yes | Event called when an event is triggered by a fusion record |
| RecordFusionAutomationRuleHitEvent | 10498 | Yes | Event called when a automation rule triggers |
| AutomationTriggered | 10561 | No | Automation triggered |
| AutomationResponseStarted | 10562 | No | Automation response started |
| AutomationResponseAborted | 10563 | No | Automation response aborted |
| AutomationResponseCompleted | 10564 | No | Automation response completed |
| CameraAbnormalMotion | 10752 | Yes | Event signals an abnormal motion event |
| CameraNominalMotion | 10753 | No | Event signals nominal motion event, as opposed to abnormal motion event |
| SecretKeyEvent | 12288 | No | Events coming from the secret manager |
| SSOAuthEvent | 12289 | No | SSOAuthEvent to troubleshootSSO authentication |
| UnitReplacementEvent | 12290 | No | Event sent after a successful unit replacement |
| EventFilterConfigurationRecursiveUpdateEvent | 12304 | No | Recursive Event Filter application update |
| Battery | 12350 | No | Battery in lock |
| BatteryLow | 12351 | No | Battery in lock is low |
| BatteryReplaced | 12352 | No | Battery in lock was replaced successfully |
| LockUnsecured | 12353 | No | Lock has failed to re-lock and is in a jammed mode |
| LocksetMessage | 12354 | No | Lockset system message |
| DeviceRestarted | 12355 | No | The lock electronics has restarted but is still operational |
| ConfigurationUpdated | 12356 | No | Some configuration of the lock firmware has been performed. I |
| InternalError | 12357 | No | Lock has detected an internal error |
| Undefined | 12358 | No | Info missing |
| ProprietaryOfLockManufacturer | 12359 | No | Can be used for lock manufacturer spe-cific codes |
| Blocklist | 12360 | No | Blocklist in the lockset |
| BlocklistFull | 12361 | No | Blocklist of credentials in the lockset |
| BlocklistedCredentialDetected | 12362 | No | Lock has detected a blacklisted credential |
| BlocklistedCredential | 12363 | No | Not possible to add more entries to the lock |
| ExpiredValidity | 12364 | No | Denied access due to expired validity |
| OutsideSpecifiedSchedule | 12365 | No | The current time did not match the specified DTSchedule |
| DefaultUnlockTime | 12366 | No | Granted access with default unlock time |
| ExtendedUnlockTime | 12367 | No | Granted access with extended unlock time |
| ToggleFunctionLocking | 12368 | No | Granted access with toggle function locking |
| ToggleFunctionUnlocking | 12369 | No | Granted access with toggle function unlocking |
| FailedToUnlock | 12370 | No | Lock has failed to unlock door at some point |
| OfflineDoorUnsupported | 12371 | No | Unsupported event from the lockset |
| RequestFileTransferConnection | 12372 | No | Request for the federating system to create a file transfer connection |

## RoleType enumeration

Values for the `Type` property when creating a Role entity. Set `Type` in the same request as `NewEntity(Role)`: a role cannot be created without a type, and the type cannot be changed after the role is created.

| RoleType | Value | Description |
|----------|------:|-------------|
| None | 0 | Not specified |
| ActiveDirectory | 1 | Active Directory integration |
| Omnicast | 2 | Omnicast federation (4.x) |
| SecurityCenter | 3 | Security Center federation |
| MediaRouter | 4 | Media Router |
| Archiver | 5 | Archiver |
| WebSdk | 6 | Web SDK |
| Plugin | 7 | Plugin |
| LicensePlateManagement | 8 | License Plate Management (AutoVu) |
| IntrusionDetection | 9 | Intrusion Detection |
| AccessManager | 10 | Access Manager |
| ZoneManagement | 12 | Zone Manager |
| TaskAutomation | 13 | Task Automation (Scheduled Tasks) |
| Audit | 14 | Audit Trail |
| HealthMonitoring | 15 | Health Monitor |
| AuxiliaryArchiver | 16 | Auxiliary Archiver |
| DirectoryFailover | 17 | Directory Failover |
| SharingManager | 18 | Sharing Manager |
| MediaProxy | 19 | Media Proxy (cloud streaming) |
| PortalCoordinator | 20 | Stratocast Coordinator |
| RtspMediaRouter | 22 | RTSP Media Router |
| IncidentManager | 23 | Incident Manager (Mission Control) |
| PrivacyProtector | 24 | Privacy Protector |
| UnitAssistant | 25 | Unit Assistant |
| RecordFusionService | 26 | Record Fusion Service |
| RecordFusionCachingService | 27 | Record Fusion Caching Service |
| MobileCredentialManager | 28 | Mobile Credential Manager |
| CloudArchiveRole | 29 | Cloud Archive |
| BwcManager | 30 | Body-Worn Camera Manager |
| WebAppServer | 31 | Web App Server |
| ReverseTunnelClient | 32 | Reverse Tunnel Client |
| MapManagement | 33 | Map Manager |
| MobileServer | 34 | Mobile Server |
| ReverseTunnelServer | 35 | Reverse Tunnel Server |
| AutomationManager | 36 | Automation Manager |

## AccessRuleType enumeration

| Value | Description |
|-------|-------------|
| Permanent | Permanent access rule (default) |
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

## AvailabilityCalculationStatus enumeration

Availability calculation status. Returned as the `CalculationStatus` column of the `HealthStatistics` report.

| Name | Numeric value |
|------|---------------|
| CalculationAvailable | 0 |
| NotAvailableServerNotRunning | 1 |
| NotAvailableFilteredEvents | 2 |

## CardholderState enumeration

| Value | Description |
|-------|-------------|
| Active | Cardholder is active |
| Inactive | Cardholder is inactive |
| Expired | Cardholder is expired |
| Lost | Cardholder is lost (obsolete) |
| Stolen | Cardholder is stolen (obsolete) |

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

Reader encryption status. Returned as the `ReaderEncryptionStatus` column of the `HardwareInventoryReport`, for readers only.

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

Type of entity or component that raised a health event. Returned as the `EventSourceTypeId` and `EventSourceType` columns of the `HealthEvents` and `HealthStatistics` reports.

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

Health event type. Returned as the `HealthEventId` column of the `HealthEvents` report.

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

Reason recorded with a license plate hit. Returned as the `ReasonType` column of the `LprHit` and `LprHitById` reports.

| Name | Numeric value |
|------|---------------|
| None | 0 |

## HitType enumeration

License plate hit type. Returned as the `HitType` column of the `LprHit` and `LprHitById` reports.

| Name | Numeric value |
|------|---------------|
| Hotlist | 0 |
| Overtime | 1 |
| Permit | 2 |
| SharedPermit | 3 |

## HitUserAction enumeration

Action an operator took on a license plate hit. Returned as the `UserActionType` column of the `LprHit` and `LprHitById` reports.

| Name | Numeric value |
|------|---------------|
| Accepted | 0 |
| Rejected | 1 |
| NotEnforced | 2 |
| Enforced | 3 |

## InputState enumeration

| Value | Description |
|-------|-------------|
| Unknown | State not known |
| Normal | Normal state |
| Active | Active state |
| TroubleShort | Short trouble |
| TroubleOpen | Open trouble |
| Unavailable | Input unavailable |
| TroubleOff | Trouble off |

## OfflinePeriodType enumeration

Offline period classification. Returned as the `OccurrencePeriod` column of access control activity reports and intrusion management reports.

| Name | Numeric value |
|------|---------------|
| None | 0 |
| GracePeriod | 1 |
| OfflineAlarmPeriod | 2 |
| Offline | 3 |

## OutputState enumeration

| Value | Description |
|-------|-------------|
| Unknown | State not known |
| Normal | Normal state |
| Active | Active state |

## PtzCommandType enumeration

Pan-tilt-zoom command types supported by video cameras in Security Center. Use these names with `SendPtzCommand` and `PtzCapabilities.IsSupportedCommand`.

| Name | Numeric value | Description |
|------|--------------:|-------------|
| StartPanTilt | 3 | Start continuous pan/tilt movement |
| StopPanTilt | 4 | Stop continuous pan/tilt movement |
| StartZoom | 1 | Start continuous zoom |
| StopZoom | 2 | Stop continuous zoom |
| GoToPreset | 5 | Move camera to configured preset |
| SetPreset | 6 | Save current position as preset |
| ClearPreset | 7 | Delete configured preset |
| StartIris | 8 | Open or close camera iris |
| StopIris | 9 | Stop iris adjustment |
| StartFocus | 10 | Adjust camera focus |
| StopFocus | 11 | Stop focus adjustment |
| SetAuxiliary | 12 | Activate auxiliary output (e.g. wiper, wash) |
| ClearAuxiliary | 13 | Deactivate auxiliary output |
| StartPattern | 14 | Record PTZ pattern |
| StopPattern | 15 | Stop recording PTZ pattern |
| RunPattern | 16 | Execute recorded PTZ pattern |
| ClearPattern | 17 | Delete recorded PTZ pattern |
| Home | 20 | Return camera to home position |
| StartPresetTour | 75 | Start configured preset tour |
| StopPresetTour | 76 | Stop active preset tour |
| Lock | 71 | Lock PTZ control for current user |
| OverrideLock | 72 | Override existing PTZ lock |

## KeyFrameIntervalMeasure enumeration

Unit of measurement used for key frame (I-frame) intervals on video streams. Use these values with `SetKeyFrameInterval` and `SetKeyFrameIntervalMeasure`.

| Name | Numeric value | Description |
|------|---------------|-------------|
| None | 0 | Not specified |
| Seconds | 1 | Interval measured in seconds |
| Images | 2 | Interval measured in frames or images |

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

Severity of a health event. Returned as the `SeverityId` column of the `HealthEvents` report.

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

Reason a unit firmware upgrade failed. Returned as the `UpgradeFailureReason` column of the `HardwareInventoryReport`.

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
