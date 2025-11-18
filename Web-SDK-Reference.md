# Web SDK Reference

This page provides reference tables for constants, GUIDs, and enumerations used throughout the Web SDK.

## Well-Known Entity GUIDs

Security Center uses specific GUIDs to identify system entities and partitions:

| Entity | GUID | Description |
|--------|------|-------------|
| **SystemConfiguration** | `00000000-0000-0000-0000-000000000007` | System configuration entity for system-wide settings, custom events, event-to-actions, and retention periods |
| **Root Partition** | `00000000-0000-0000-0000-000000000001` | Root partition containing all entities by default |
| **System Partition** | `00000000-0000-0000-0000-000000000002` | System partition for system-level entities |

### Usage Examples

**Accessing system configuration:**
```http
GET /entity?q=entity=00000000-0000-0000-0000-000000000007,GetRetentionPeriods()
```

**Managing custom events:**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add(12345,TemperatureAlert,Camera)
```

**Querying root partition:**
```http
GET /entity/00000000-0000-0000-0000-000000000001
```

---

## EntityType Enumeration

Complete list of all entity types available in Security Center. Use these values in queries, filters, and entity creation operations.

| EntityType | Value | Description |
|------------|-------|-------------|
| None | 0 | Entity type is not defined |
| AccessPoint | 1 | Access point entity |
| AccessRule | 2 | Access rule entity |
| Alarm | 3 | Alarm entity |
| Application | 4 | Application entity |
| Area | 5 | Area entity |
| Camera | 6 | Camera entity |
| Cardholder | 7 | Cardholder entity |
| CardholderGroup | 8 | Cardholder group entity |
| Credential | 9 | Credential entity |
| Device | 10 | Device entity |
| Door | 11 | Door entity |
| Elevator | 12 | Elevator entity |
| Role | 13 | Role entity (units, servers, plugins) |
| OutputBehavior | 14 | Output behavior entity |
| Partition | 15 | Partition entity |
| SystemConfiguration | 16 | System configuration entity |
| Schedule | 18 | Schedule entity |
| Unit | 19 | Access control unit entity |
| User | 20 | User entity |
| UserGroup | 21 | User group entity |
| Visitor | 22 | Visitor entity |
| Zone | 23 | Zone entity |
| Macro | 24 | Macro entity |
| CashRegister | 25 | Cash register entity |
| LprUnit | 27 | License plate recognition unit entity |
| Patroller | 28 | Patroller entity |
| Permit | 29 | Permit entity |
| HotlistRule | 30 | LPR hotlist rule entity |
| OvertimeRule | 31 | LPR overtime rule entity |
| PermitRule | 32 | LPR permit rule entity |
| SharedPermitRule | 33 | LPR shared permit rule entity |
| UserTask | 34 | User task entity |
| IntrusionArea | 35 | Intrusion area entity |
| IntrusionUnit | 36 | Intrusion unit entity |
| Server | 37 | Server entity |
| Asset | 38 | Asset entity |
| VideoUnit | 39 | Video unit entity |
| File | 40 | File entity (audio, picture, etc.) |
| Monitor | 41 | Monitor entity (Security Desk) |
| ThreatLevel | 43 | Threat level entity |
| Stream | 44 | Stream entity |
| Network | 45 | Network entity |
| Agent | 46 | Agent entity |
| Route | 47 | Route entity |
| Badge | 48 | Badge template entity |
| Sequence | 49 | Camera sequence entity |
| TilePlugin | 50 | Tile plugin entity |
| LprMlpiRule | 51 | LPR parking facility rule entity |
| ScheduledTask | 52 | Scheduled task entity |
| AnalogMonitor | 53 | Analog monitor entity |
| AnalogMonitorGroup | 54 | Analog monitor group entity |
| Map | 55 | Map entity |
| ParkingZone | 56 | Parking zone entity (AutoVu) |
| ParkingRule | 57 | Parking rule entity (AutoVu) |
| CustomEntity | 58 | Custom entity defined by plugin |
| TileLayout | 59 | Tile layout entity |
| DoorTemplate | 60 | Door template entity |
| InterfaceModuleDeviceDefinition | 61 | Interface module device definition entity |
| InterfaceModule | 62 | Access control interface module entity |
| TransferGroup | 63 | Transfer group entity |
| EventFilterConfiguration | 64 | Event filter configuration entity |

### Usage Examples

**Query all cameras:**
```http
GET /report/EntityConfiguration?q=EntityTypes@Camera,Page=1,PageSize=100
```

**Query multiple entity types:**
```http
GET /report/EntityConfiguration?q=EntityTypes@Door;AccessPoint,Page=1,PageSize=100
```

**Create a new area:**
```http
POST /entity?q=entity=NewEntity(Area),Name=Building A Lobby,Guid
```

**Filter by entity type:**
```http
GET /report/EntityConfiguration?q=EntityTypes@User;UserGroup,Page=1,PageSize=50
```

---

## EventType Enumeration

Complete list of all system event types. Use these IDs when subscribing to events, filtering event streams, or raising custom events.

| Event Name | ID | Description |
|------------|----|-----------|
| ManualAction | 1 | Event is a manual action |
| AlarmTriggered | 2 | Event is an alarm triggered event |
| AlarmAcknowledged | 3 | Event is an Alarm acknowledgment |
| ApplicationConnected | 4 | Event is an application connected |
| ApplicationDisconnected | 5 | Event is an application disconnected |
| CameraLiveBookmarkAdded | 6 | Event is a live camera bookmark added |
| CameraPlaybackBookmarkAdded | 7 | Event is a playbook camera bookmark added |
| CameraMotionOn | 8 | Event signals a camera motion on |
| CameraMotionOff | 9 | Event signals a camera motion off |
| CardholderAccessGranted | 10 | Event is a cardholder access granted |
| CardholderAccessRefused | 11 | Event is a Cardholder Access Refused |
| CardholderInactive | 13 | Event is a Cardholder Inactive |
| CardholderAntipassback | 14 | Cardholder antipassback event |
| CustomEvent | 15 | Custom Event |
| UnitConnected | 16 | Unit Connected Event |
| UnitDisconnected | 17 | Unit Disconnected Event |
| UnitACFail | 18 | Unit AC Fail event |
| UnitBatFail | 19 | Unit Battery Fail event |
| UserLoggedOn | 20 | User Logged on Event |
| UserLoggedOff | 21 | User logged off event |
| DoorRexOn | 22 | Door Request to Exit On Event |
| DoorRexOff | 23 | Door Request to Exit Off Event |
| DoorOpenedForTooLong | 24 | Door Opened for too Long event |
| DoorPullStationActivated | 25 | Door Pull Station Activated Event |
| DoorPullStationNormal | 26 | Door Pull Station set to Normal Event |
| DoorOpen | 27 | Door Open Event |
| DoorClose | 28 | Door Close Event |
| DoorLock | 30 | Door Locked Event |
| DoorUnlock | 31 | Door Unlock Event |
| DoorOpenWhileLockSecure | 32 | Door Open While Lock was secured event |
| AccessUnknownCredential | 33 | Access Unknown Credential event |
| AccessUnassignedCredential | 34 | Access Unassigned Credential Event |
| AccessGranted | 35 | Access Granted Event |
| AccessRefused | 36 | Access Refused Event |
| AccessExpiredCredential | 37 | Access for an Expired Credential Event |
| AccessStolenCredential | 38 | Access for a stolen Credential event |
| AccessLostCredential | 39 | Access for a lost credential event |
| AccessInactiveCredential | 40 | Access for an Inactive Credential event |
| AccessInactivePerson | 41 | Access for Inactive Person Event |
| DoorTamper | 42 | Door Tamper Event |
| InputTroubleShort | 43 | Input has occurred a short event |
| InputTroubleOpen | 44 | Input had trouble to open event |
| AreaFirstManIn | 45 | First man to enter in an area event |
| AreaLastManOut | 46 | Last man to leave an area event |
| AreaAntipassbackDetected | 47 | An area Antipassback detected event |
| AreaAntipassbackForgiven | 48 | An area antipassback is forgiven event |
| CredentialUnassigned | 49 | Credential Unassigned Event |
| CredentialExpired | 50 | Credential has expired event |
| CredentialStolen | 51 | Credential has been stolen event |
| CredentialLost | 52 | Credential has been lost event |
| CredentialInactive | 53 | Credential is inactive event |
| ZoneGlassBreak | 54 | Glass has been broken in a zone event |
| ZoneWindowOpened | 55 | Window opened in a zone event |
| ZoneWindowClosed | 56 | Window closed in a zone event |
| ZoneDeadBoltLocked | 57 | Dead bolt locked in a zone event |
| ZoneDeadBoltUnlocked | 58 | Dead bolt unlocked event |
| ZoneKnobInplace | 59 | Zone knob in place event |
| ZoneKnobRotated | 60 | Zone knob rotated event |
| ZoneLockSecured | 61 | Zone lock secured event |
| ZoneLockReleased | 62 | Lock released in a zone event |
| MacroStarted | 63 | Macro started event |
| MacroCompleted | 64 | Macro completed event |
| MacroAborted | 65 | Macro was aborted event |
| PeopleCountReset | 66 | People count in an area is reset event |
| AreaCardholderRemoved | 68 | Cardholder removed from area event |
| AreaMaxOccupancyReached | 69 | Maximum occupancy reached |
| AreaMaxOccupancyExceeded | 70 | Maximum occupancy exceeded |
| AreaBelowMaxOccupancy | 71 | Below maximum occupancy |
| AreaDuressPinEntered | 72 | Duress pin entered |
| CardholderDuressPinEntered | 73 | Cardholder duress pin entered event |
| AreaEvacuationStarted | 74 | Area evacuation started event |
| AreaEvacuationEnded | 75 | Area evacuation ended event |
| AreaMusteringStarted | 76 | Area mustering started event |
| AreaMusteringEnded | 77 | Area evacuation ended event |
| AreaCardholderAdded | 80 | Cardholder added to area event |
| AlarmAcknowledgedAlternate | 81 | Event is an Alarm acknowledgment (alternate) |
| AlarmConditionCleared | 82 | Event is an Alarm Condition Cleared |
| AlarmContextChanged | 83 | Event is an Alarm Context Changed |
| LprRead | 256 | License plate recognition read event |
| LprHit | 257 | License plate recognition hit event |
| ProcessMlpiResultsResultEvent | 258 | Process Mlpi Results Result Event |
| LprOffloadSucceeded | 259 | Patroller successfully offloaded data in LPR role's root folder |
| LprOffloadFailed | 260 | Patroller failed to offload data in LPR role's root folder |
| LprNoMatch | 261 | Patroller failed to offload data in LPR role's root folder |
| LprHotlistChanged | 262 | Hotlist has been modified |
| IntrusionAreaDuress | 512 | Intrusion Area Duress Event |
| IntrusionAreaEntryDelay | 513 | Intrusion Area Entry Delay Event |
| IntrusionAreaAlarmActivated | 514 | Intrusion Area Alarm Activated Event |
| IntrusionAreaArming | 515 | Intrusion Area is Arming Event |
| IntrusionAreaArmingPostponed | 516 | Intrusion Area Arming has been postponed event |
| IntrusionAreaMasterArmed | 517 | Intrusion Area Master Armed Event |
| IntrusionAreaPerimeterArmed | 518 | Intrusion Area Perimeter has been armed event |
| IntrusionAreaDisarmed | 519 | Intrusion area has been disarmed event |
| IntrusionAreaInputTrouble | 520 | Intrusion area has input trouble event |
| IntrusionAreaInputBypassActivated | 521 | Intrusion area input bypass activated event |
| IntrusionAreaInputBypassDeactivated | 522 | Intrusion area input bypass deactivated event |
| IntrusionAreaForcedArming | 523 | Intrusion area forced arming event |
| IntrusionAreaCanceledAlarm | 524 | Intrusion Area canceled alarm event |
| IntrusionAreaAlarmSilenced | 530 | Intrusion area silenced alarm request event |
| ZoneArmed | 768 | Zone has been armed event |
| ZoneDisarmed | 769 | Zone has been disarmed event |
| ZoneMaintenanceOn | 770 | Zone Maintenance On event |
| ZoneMaintenanceOff | 771 | Zone Maintenance Off event |
| ZoneWarningUnitOffline | 772 | The master unit controlling the zone is offline event |
| DoorMaintenanceOff | 848 | Door Maintenance Off event |
| DoorMaintenanceOn | 849 | Door Maintenance On Event |
| DoorScheduledLock | 850 | Door is scheduled to be locked event |
| DoorScheduledUnlock | 851 | Door is scheduled to be unlocked event |
| DoorWarningUnitOffline | 852 | Door warning unit is offline event |
| DoorManuallyUnlocked | 853 | A Door is Manually Unlocked |
| DoorDoubleBadgeOn | 854 | Double Swipe Unlock |
| DoorDoubleBadgeOff | 855 | Double Swipe Lock |
| CardholderDoubleBadgeOn | 856 | Cardholder Double Swipe Unlock |
| CardholderDoubleBadgeOff | 857 | Cardholder Double Swipe Lock |
| CredentialDoubleBadgeOn | 864 | Credential Double Swipe Unlock |
| CredentialDoubleBadgeOff | 865 | Credential Double Swipe Lock |
| SupervisorInAccessRuleActivated | 866 | Supervisor in access rule activated |
| SupervisorInUnlockingScheduleActivated | 867 | Supervisor in unlocking schedule activated |
| DoorOnline | 868 | Door's hardware is online |
| InterfaceOnline | 869 | Interface Online Event |
| InterfaceOffline | 870 | Interface Offline Event |
| DoorUnsecured | 871 | Door Unsecured Event |
| DoorSecured | 872 | Door Secured Event |
| EmergencyDoorRex | 873 | Emergency door request to exit event |
| EmergencyDoorUnlockPostponed | 874 | Emergency door unlock postponed event |
| EmergencyDoorUnlocked | 875 | Emergency door unlocked event |
| EmergencyDoorUnlockedOperatorUnlock | 876 | Emergency door unlocked: Remote operator event |
| EmergencyDoorUnlockedReleaseDelayTimeExpired | 877 | Emergency door unlocked: Release delay expired event |
| EmergencyDoorUnlockedExtensionGuardLockingExpired | 878 | Emergency door unlocked: Extension guard locking expired event |
| EmergencyDoorUnlockedMaximumLockingTimeExpired | 879 | Emergency door unlocked: Maximum locking time expired event |
| EmergencyDoorUnlockedHostConnectionTimeout | 880 | Emergency door unlocked: Host connection timeout event |
| EmergencyDoorReset | 881 | Emergency door reset event |
| EmergencyDoorResetRemoteOperator | 882 | Emergency door reset: Remote operator event |
| EmergencyDoorResetPhysicalButton | 883 | Emergency door reset: Hardware input event |
| EmergencyDoorResetAuto | 884 | Emergency door reset: Automatic event |
| AccessControlUnitWarningActivated | 885 | Unit Warning activated |
| AccessControlUnitWarningDeactivated | 886 | Unit Warning deactivated |
| EmergencyDoorTestStarted | 887 | Door test started |
| EmergencyDoorTestSucceeded | 888 | Door test succeeded |
| EmergencyDoorTestFailed | 889 | Door test failed |
| EmergencyDoorTestFailedAborted | 891 | Door test failed |
| EmergencyDoorTestFailedReaderShunted | 892 | Emergency door test failed |
| EmergencyDoorTestFailedDoorNotSecured | 893 | Emergency door test failed |
| EmergencyDoorTestFailedError | 894 | Emergency door test failed |
| EmergencyDoorTestFailedUnlockFailed | 895 | Emergency door test failed |
| EmergencyDoorTestFailedRelockFailed | 896 | Emergency door test failed |
| VideoAnalyticsAudioAlarm | 1024 | Video Analytics Audio Alarm event |
| VideoAnalyticsLicensePlateInSight | 1025 | Video Analytics license plate in sight event |
| VideoAnalyticsLicensePlateOutofSight | 1026 | Video analytics license plate no longer in sight event |
| VideoAnalyticsLicensePlateReading | 1027 | Video analytics licence plate is being read event |
| VideoAnalyticsObjectConditionChange | 1028 | Video analytics object's condition has changed event |
| VideoAnalyticsObjectCrossedLine | 1029 | Video Analytics object has crossed a set line event |
| VideoAnalyticsObjectEntered | 1030 | Video analytics object has entered an area of interest event |
| VideoAnalyticsObjectExited | 1031 | Video analytics object has exited an area of interest event |
| VideoAnalyticsObjectFall | 1032 | Video analytics object has fallen event |
| VideoAnalyticsObjectFollowingRoute | 1033 | Video analytics object following a route event |
| VideoAnalyticsObjectInField | 1034 | Video Analytics object is in field of view event |
| VideoAnalyticsObjectLeft | 1035 | Video analytics object has left the area of interest event |
| VideoAnalyticsObjectLoitering | 1036 | Video analytics object has remained in the area of interest for too long event |
| VideoAnalyticsObjectMerged | 1037 | Video analytics object has merged with another object becoming on identifiable object event |
| VideoAnalyticsObjectRemoved | 1038 | Video analytics object has been removed from an area of interest event |
| VideoAnalyticsObjectRun | 1039 | Video analytics object is running event |
| VideoAnalyticsObjectSlide | 1040 | Video analytics object is sliding event |
| VideoAnalyticsObjectSplit | 1041 | Video analytics object have split into more than one identifiable object event |
| VideoAnalyticsObjectStopped | 1042 | Video analytics object stopped moving event |
| VideoAnalyticsTailgating | 1043 | Video analytics tailgating discovered event |
| VideoAnalyticsTampering | 1044 | Video analytics tampering has been detected event |
| VideoAnalyticsUndefined | 1045 | Video analytics undefined event |
| VideoAnalyticsFaceDetected | 1046 | Video analytics face detected event |
| VideoAnalyticsDirectionAlarm | 1047 | Video Analytics Direction Alarm event |
| VideoAnalyticsAdaptiveMotion | 1048 | Video Analytics Adaptive motion event |
| VideoAnalyticsObjectCountReached | 1049 | Video Analytics Object count reached event |
| VideoAnalyticsCrowdDetected | 1051 | Video Analytics Crowd detected event |
| VideoAnalyticsFaceRecognized | 1052 | Video analytics face recognized event |
| VideoAnalyticsObjectDetected | 1053 | Video analytics object detected event |
| VideoAnalyticsHeatMapChanged | 1054 | Video analytics heat map changed event |
| VideoAnalyticsObjectVelocityChanged | 1055 | Video analytics object velocity changed event |
| VideoAnalyticsObjectDirectionChanged | 1056 | Video analytics object direction changed event |
| VideoAnalyticsObjectCountChanged | 1057 | Video analytics object count changed event |
| VideoAnalyticsPeopleCounting | 1058 | Video analytics people counting event |
| VideoAnalyticsPeopleCountingAlarm | 1059 | Video analytics people counting alarm event |
| VideoAnalyticsTamperingOff | 1060 | Video analytics tampering is off |
| VideoAnalyticsTemperatureDetectionOn | 1061 | Video analytics temperature detection is on |
| VideoAnalyticsTemperatureDetectionOff | 1062 | Video analytics temperature detection is off |
| VideoAnalyticsTemperatureDetectionAlarm | 1063 | Video analytics temperature detection alarm |
| VideoAnalyticsCrowdSize | 1064 | Video analytics crowd size event |
| FloorAccess | 1104 | Floor access granted event |
| AccessPointAccessGrantConfirmationRequested | 1105 | Identity validation requested |
| IdentityValidationSucceeded | 1106 | Identity validation succeeded |
| IdentityValidationSucceededBiometric | 1107 | Identity validation succeeded: Biometric match |
| IdentityValidationSucceededManual | 1108 | Identity validation succeeded: Operator confirmation |
| IdentityValidationFailed | 1109 | Identity validation failed |
| IdentityValidationFailedBiometricMismatch | 1110 | Identity validation failed: Biometric mismatch |
| IdentityValidationFailedBiometricMissing | 1111 | Identity validation failed: Biometric profile missing |
| IdentityValidationFailedManual | 1112 | Identity validation failed: Operator confirmation |
| IdentityValidationFailedTimeout | 1113 | Identity validation failed: Timeout |
| AssetMoved | 1280 | Asset Moved Event |
| AssetLowBattery | 1281 | Asset Low battery |
| AssetOffline | 1282 | Asset Offline Event |
| AssetOnline | 1283 | Asset Online Event |
| ArchivingStartedAutomatically | 1360 | Video archiving started automatically (due to archiving schedule) |
| ArchivingStoppedAutomatically | 1361 | Video archiving stopped automatically (due to archiving schedule) |
| ArchivingStartedManually | 1362 | Video archiving was started manually (due to start recording action in Security Desk) |
| ArchivingStoppedManually | 1363 | Video archiving was stopped manually (due to stop recording action in Security Desk) |
| ArchivingStartedOnMotionEvent | 1364 | Video archiving was started due to a motion threshold being exceeded |
| ArchivingStoppedOnMotionEvent | 1365 | Video archiving was stopped after being started due to a motion threshold being exceeded |
| ArchivingStartedByExternalSource | 1366 | Video archiving was started by an external source |
| ArchivingStoppedByExternalSource | 1367 | Video archiving was stopped by an external source |
| ArchivingStartedByAlarm | 1368 | Video archiving was started due to an alarm being activated |
| ArchivingStoppedByAlarm | 1369 | Video archiving was stopped after being started due to an alarm being activated |
| ArchiveFileDeleted | 1370 | A video archive file was deleted by the Archiver |
| CameraSignalLost | 1371 | The video signal for a camera was lost |
| CameraSignalRecovered | 1372 | The video signal for a camera was recovered |
| ArchivingQueueFull | 1373 | The archiving queue of an Archiver is full indicating a problem with the Archiver |
| CameraNotArchiving | 1374 | The camera is not archiving |
| CameraTransmissionLost | 1375 | Transmission between the camera and the archiver was lost |
| CameraRtpPacketsLost | 1376 | The camera stream lost RTP packets indicating a possible problem with video transmission |
| CameraMultipleSourceDetected | 1377 | Multiple video sources were detected for the specified camera indicating a possible network conflict |
| CameraStartBlock | 1378 | Camera blocking has started |
| CameraStopBlock | 1379 | Camera blocking has ended |
| CameraTransmissionRecovered | 1380 | Transmission between the camera and the archiver has been recovered |
| CameraEdgeRecordingCommandTimeout | 1381 | The unit did not respond to an edge playback command |
| CameraEdgestorageFailure | 1382 | The unit's edge storage medium failed or is corrupt |
| CameraMotion | 1383 | Event that indicates the motion level |
| CameraEdgestorageEnabled | 1384 | The unit's edge storage state |
| UnitDiskActionError | 1393 | An error occurred while performing a disk action |
| UnitDiskFormatted | 1394 | Disk formatted |
| UnitDiskLocked | 1395 | Disk locked |
| UnitDiskMounted | 1396 | Disk mounted |
| UnitDiskUnlocked | 1397 | Disk unlocked |
| UnitDiskUnmounted | 1398 | Disk unmounted |
| CameraArchiveTransferSequenceImported | 1399 | An archive transfer operation imported video sequences on a camera |
| CameraStartLiveStreaming | 1400 | A device started live streaming |
| CameraStopLiveStreaming | 1401 | A device stopped live streaming |
| CameraFilesDeletedBeforeUploadBecauseDiskFull | 1402 | Some files are deleted before upload to the cloud because of disk full |
| CameraFilesDeletedBeforeUploadBecauseRetention | 1403 | Some files are deleted before upload to the cloud because of retention |
| PtzActivated | 1536 | The PTZ of a camera was activated |
| PtzStopped | 1537 | The PTZ of a camera stopped moving |
| PtzZoomByUserStarted | 1538 | The zoom of a PTZ was activated by a user |
| PtzZoomByUserStopped | 1539 | The zoom of a PTZ activated by a user stopped |
| PtzLocked | 1540 | Ptz locked |
| HealthMonitoringEvent | 1792 | Health monitoring event |
| HealthMonitoringEventActiveAlarms | 1793 | Health monitoring event ActiveAlarms |
| HealthMonitoringEventActiveAlarmsRecovered | 1794 | Health monitoring event ActiveAlarmsRecovered |
| HealthMonitoringEventAgentStarted | 1795 | Health monitoring event AgentStarted |
| HealthMonitoringEventAgentStopped | 1796 | Health monitoring event AgentStopped |
| HealthMonitoringEventAgentStoppedUnexpectedly | 1797 | Health monitoring event AgentStoppedUnexpectedly |
| HealthMonitoringEventAllArchivingRestarted | 1798 | Health monitoring event AllArchivingRestarted |
| HealthMonitoringEventAllArchivingStopped | 1799 | Health monitoring event AllArchivingStopped |
| HealthMonitoringEventApplicationConnected | 1800 | Health monitoring event ApplicationConnected |
| HealthMonitoringEventVideoSignalLoss | 1801 | Health monitoring event VideoSignalLoss |
| HealthMonitoringEventApplicationDisconnectedByUser | 1802 | Health monitoring event ApplicationDisconnectedByUser |
| HealthMonitoringEventApplicationDisconnectedUnexpectedly | 1803 | Health monitoring event ApplicationDisconnectedUnexpectedly |

### Usage Examples

**Subscribe to specific event types:**
```http
GET /events/subscribe?q=EventTypes@CardholderAccessGranted;CardholderAccessRefused
```

**Raise a custom event:**
```http
POST /entity?q=entity=00000000-0000-0000-0000-000000000007,CustomEvents.Add(12345,TemperatureAlert,Camera)
```

**Filter events by type:**
```http
GET /events/subscribe?q=EventTypes@DoorOpen;DoorClose;DoorLock;DoorUnlock
```

---

## See Also

- [Events and Alarms Guide](Web-SDK-Events-and-Alarms) - Complete guide to event monitoring and alarm management
- [Entity Operations](Web-SDK-Entity-Operations) - Working with entities using EntityType filters
- [Partitions](Web-SDK-Partitions) - Understanding partition GUIDs and entity membership
- [Getting Started](Web-SDK-Getting-Started) - Basic Web SDK setup and configuration
