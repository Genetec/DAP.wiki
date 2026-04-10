This page provides reference tables for constants, GUIDs, and enumerations used throughout the Web SDK.

## Well-Known Entity GUIDs

Security Center uses specific GUIDs to identify system entities, partitions, groups, rules, and schedules:

### System Entities

| Entity | GUID | Description |
|--------|------|-------------|
| **SystemConfiguration** | `00000000-0000-0000-0000-000000000007` | System configuration entity for system-wide settings, custom events, event-to-actions, and retention periods |
| **Administrator** | `00000000-0000-0000-0000-000000000003` | Built-in Administrator user account |
| **Administrators** | `00000000-0000-0000-0000-000000000002` | Built-in Administrators user group |

### Partitions

| Entity | GUID | Description |
|--------|------|-------------|
| **Root Partition (Default)** | `00000000-0000-0000-0000-00000000000B` | Default root partition containing all entities by default |
| **System Partition** | `00000000-0000-0000-0000-0000000000BB` | System partition containing core system entities |

### Cardholder Groups

| Entity | GUID | Description |
|--------|------|-------------|
| **All Cardholders** | `00000000-0000-0000-0000-000000000008` | Built-in group containing all cardholders |
| **Visitors** | `00000000-0000-0000-0000-00000000000D` | Built-in group used for visitors |

### Access Rules

| Entity | GUID | Description |
|--------|------|-------------|
| **All Open Rule** | `00000000-0000-0000-0000-00000000000A` | Built-in access rule that grants access to everyone |
| **Lockdown Rule** | `00000000-0000-0000-0000-000000000009` | Built-in access rule that denies access to everyone |

### Schedules

| Entity | GUID | Description |
|--------|------|-------------|
| **Always Schedule** | `00000000-0000-0000-0000-000000000006` | Built-in schedule that is always active (24/7/365) |

### Output Behaviors

| Entity | GUID | Description |
|--------|------|-------------|
| **Normal Output Behavior** | `00000000-0000-0000-0000-00000000000F` | Default output behavior for normal operation |
| **Active Output Behavior** | `00000000-0000-0000-0000-00000000000E` | Output behavior for active/triggered state |

### Built-in Card Formats

These GUIDs identify the standard card formats built into Security Center. Use them when creating or querying credentials with a specific card format.

| Card Format | GUID | Description |
|-------------|------|-------------|
| **Raw** | `00000000-0000-0000-0000-000000000000` | Raw card data (no decoding) |
| **Wiegand 26-bit** | `00000000-0000-0000-0000-000000000200` | Standard 26-bit Wiegand format |
| **Wiegand H10306** | `00000000-0000-0000-0000-000000000300` | HID H10306 34-bit Wiegand format |
| **Wiegand H10302** | `00000000-0000-0000-0000-000000000400` | HID H10302 37-bit Wiegand format |
| **Wiegand H10304** | `00000000-0000-0000-0000-000000000500` | HID H10304 37-bit Wiegand format with facility code |
| **Corporate 1000** | `00000000-0000-0000-0000-000000000600` | HID Corporate 1000 35-bit format |
| **CSN 32-bit** | `00000000-0000-0000-0000-000000000700` | 32-bit Card Serial Number format |
| **Corporate 1000 48-bit** | `00000000-0000-0000-0000-000000000800` | HID Corporate 1000 48-bit format |
| **FASC-N 75-bit** | `00000000-0000-0000-0000-000000000900` | Federal Agency Smart Credential Number 75-bit format |
| **FASC-N 200-bit** | `00000000-0000-0000-0000-000000000A00` | Federal Agency Smart Credential Number 200-bit format |

---

## Privilege GUIDs

Privilege GUIDs are stable system-wide identifiers. Use these values with `SetPrivilegeState` and `HasPrivilege` on user and user group entities. For usage examples, see [Users and user groups](web-sdk-users).

### Application access

| Privilege | GUID |
|-----------|------|
| Run Config Tool | `1b03c89e-0b02-4d68-b281-ef5a4f76146c` |
| Run Security Desk | `5c9348a7-faa7-4aa1-b8a9-d0761a7be118` |
| SDK logon | `7ab29b46-f363-4cad-9e05-1bcb9b65d49c` |
| Web client connection | `a21a5c23-d214-420d-a3d9-b146f2b4e589` |

### Cardholders and credentials

| Privilege | GUID |
|-----------|------|
| View cardholders | `db9d9c99-f571-4202-b768-d5585b6e1614` |
| Modify cardholders | `af0902fb-34ba-427a-b246-52b5643b3d4d` |
| Add cardholders | `2cb1308f-1e15-4a5d-897f-876004020366` |
| Delete cardholders | `b50a0b91-eddd-4c60-8725-744c304210b5` |
| View cardholder groups | `b4ce6ce5-a190-48e4-b5bc-0b37a0716133` |
| Modify cardholder groups | `7e6d62f7-abeb-4a41-b42e-1c7f2942c42e` |
| Add cardholder groups | `760a7174-939f-425a-aeb1-993597d746d7` |
| Delete cardholder groups | `28f168c1-e170-4f65-9e7d-b379aeeb9209` |
| View credentials | `7209fb2d-1943-4ce5-b8ec-24c22c68f60d` |
| Modify credentials | `6cc7d53b-3087-47a7-af91-5db1cbfcd812` |
| Add credentials | `38de2e34-3746-4922-9e10-db87407393da` |
| Delete credentials | `3dc50349-a0aa-41dc-8bee-6eb2645fb5b8` |

### Access control

| Privilege | GUID |
|-----------|------|
| View access rules | `dcf2d1d1-5c2a-4fec-abb2-2b0a16c9b165` |
| Modify access rules | `30b467a6-696a-4753-bfee-078561c1e2ff` |
| Add access rules | `c05f27d3-708e-412d-a2c3-e95374860227` |
| Delete access rules | `b2609562-e0fb-4cd2-9f96-909f42f141d6` |
| View doors | `c546db4d-ef5e-4ad1-a727-7690a19af891` |
| Modify doors | `7d5fbfa3-5b0d-4e1d-b80c-6ef089902793` |
| Unlock door | `6c5daa2a-f973-4f02-91bd-629e01423d00` |
| View areas | `6095e91e-25bb-430d-a9db-16fe6af51bdc` |
| Modify areas | `d4586106-f2fb-4b29-8f03-4efeafc36e5f` |
| View access control units | `061254aa-420f-4b93-834a-a5fe78ccb803` |
| Add access control units | `81658baa-eb21-4eb8-b8ff-0703fb636053` |
| Delete access control units | `d80b69a6-22e3-44bb-84da-483184075330` |

### Video

| Privilege | GUID |
|-----------|------|
| View cameras | `7902233c-5e84-4de1-ae6e-7803ddf42384` |
| Modify cameras | `529a30e2-802c-4a6f-9a89-f1eacccd8bfb` |
| Add cameras | `35914b9d-215c-4d60-bda1-69eb2f8c3ee7` |
| Remove cameras | `f877f653-4a5a-481b-b19c-3a474b570d93` |
| Export video | `5fcb1e19-d873-4b4d-939b-7cb4c301edd6` |

### Alarms

| Privilege | GUID |
|-----------|------|
| View alarms | `0cfe2198-ce16-48af-8f0b-fc029330e8e0` |
| Modify alarms | `b0f6025f-a29a-43c7-bfc8-6c6f77a2b70a` |
| Add alarms | `068c4d28-fa2c-4900-a815-a0d5e7cec431` |
| Delete alarms | `a1bfe350-3a63-41dc-84d5-e4b0e1954852` |
| Acknowledge alarms | `44a227bb-7bda-4719-9969-7703f0056241` |

### Schedules

| Privilege | GUID |
|-----------|------|
| View schedules | `2c144bd7-62c4-4b34-86e4-94065d9ab2c6` |
| Modify schedules | `f58e60a8-96ab-461e-86c3-81fac184d186` |
| Add schedules | `55744566-9300-4290-adde-27f7cdf79b73` |
| Delete schedules | `6958b88f-a415-4584-b372-79effd8360a8` |

### Users and user groups

| Privilege | GUID |
|-----------|------|
| View user properties | `87f5ed6b-b67a-4a19-acab-d20c1962fd02` |
| Delete user | `b47c8146-b2f6-4f68-a20a-d7f22ee382d7` |
| View user group properties | `024d7ab4-f392-4e40-b50f-aa8672188728` |
| Create user group | `610720d7-6d97-4ddf-8014-5779030e375d` |
| Delete user group | `d41261d2-49b5-479b-9c5b-5d1c17cb4a0b` |

### Maps

| Privilege | GUID |
|-----------|------|
| View maps | `f645d890-21a4-4bb8-82ff-1c58e2cd4a94` |

---

## EntityType Enumeration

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

---

## EventType Enumeration

Complete list of all system event types. Use these IDs when subscribing to events or filtering event streams. To raise a custom event, use the custom event ID with `/events/RaiseCustomEvent` (see [Monitoring events and alarms](web-sdk-events-and-alarms#custom-events)).

| Event Name | ID | Can Raise | Description |
|------------|---:|:---------:|-------------|
| ManualAction | 1 | No | Manual action event |
| AlarmTriggered | 2 | No | Alarm triggered |
| AlarmAcknowledged | 3 | No | Alarm acknowledged |
| ApplicationConnected | 4 | No | Application connected |
| ApplicationDisconnected | 5 | No | Application disconnected |
| CameraLiveBookmarkAdded | 6 | Yes | Camera live bookmark added |
| CameraPlaybackBookmarkAdded | 7 | Yes | Camera playback bookmark added |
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
| DoorRexOn | 22 | Yes | Door REX activated |
| DoorRexOff | 23 | Yes | Door REX deactivated |
| DoorOpenedForTooLong | 24 | No | Door opened for too long |
| DoorPullStationActivated | 25 | No | Door pull station activated |
| DoorPullStationNormal | 26 | No | Door pull station normal |
| DoorOpen | 27 | No | Door opened |
| DoorClose | 28 | No | Door closed |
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
| IntrusionAreaAlarmSilenced | 530 | No | Intrusion area alarm silenced |
| ZoneArmed | 768 | No | Zone armed |
| ZoneDisarmed | 769 | No | Zone disarmed |
| ZoneMaintenanceOn | 770 | No | Zone maintenance on |
| ZoneMaintenanceOff | 771 | No | Zone maintenance off |
| ZoneWarningUnitOffline | 772 | No | Zone warning unit offline |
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
| VideoAnalyticsTemperatureDetectionOn | 1061 | Yes | Video analytics temperature detection on |
| VideoAnalyticsTemperatureDetectionOff | 1062 | Yes | Video analytics temperature detection off |
| VideoAnalyticsTemperatureDetectionAlarm | 1063 | Yes | Video analytics temperature detection alarm |
| VideoAnalyticsCrowdSize | 1064 | Yes | Video analytics crowd size |
| FloorAccess | 1104 | Yes | Floor access |
| AccessPointAccessGrantConfirmationRequested | 1105 | Yes | Access point access grant confirmation requested |
| IdentityValidationSucceeded | 1106 | Yes | Identity validation succeeded |
| IdentityValidationSucceededBiometric | 1107 | Yes | Identity validation succeeded (biometric) |
| IdentityValidationSucceededManual | 1108 | Yes | Identity validation succeeded (manual) |
| IdentityValidationFailed | 1109 | Yes | Identity validation failed |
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


### EventType Supplemental Values (Reflected SDK Members)

The values below are additional `Genetec.Sdk.EventType` members reflected from SDK 5.13 that were not listed in the primary table above. This ensures complete enum coverage.

| Event Name | ID | Can Raise | Description |
|------------|---:|:---------:|-------------|
| None | 0 | Unknown | Additional SDK event type |
| CardholderWalkthrough | 12 | Unknown | Additional SDK event type (obsolete) |
| DoorForcedOpen | 29 | Unknown | Additional SDK event type (obsolete) |
| IntrusionAreaMasterArmRequest | 525 | Unknown | Additional SDK event type (obsolete) |
| IntrusionAreaPerimeterArmRequest | 526 | Unknown | Additional SDK event type (obsolete) |
| IntrusionAreaDisarmRequest | 527 | Unknown | Additional SDK event type (obsolete) |
| IntrusionAreaArmingPostponedRequest | 528 | Unknown | Additional SDK event type (obsolete) |
| IntrusionAreaCanceledAlarmRequest | 529 | Unknown | Additional SDK event type (obsolete) |
| ZoneWarningUnitOnline | 773 | Unknown | Additional SDK event type |
| CameraOldBwcRecordingUploaded | 1404 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnVideoSignalRecovered | 1804 | Unknown | Additional SDK event type |
| HealthMonitoringEventApplicationStarted | 1805 | Unknown | Additional SDK event type |
| HealthMonitoringEventApplicationStoppedByUser | 1806 | Unknown | Additional SDK event type |
| HealthMonitoringEventApplicationStoppedUnexpectedly | 1807 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiveBackupFailure | 1808 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiveBackupSuccess | 1809 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiveConsolidationFailure | 1810 | Unknown | Additional SDK event type |
| HealthMonitoringEvenArchiveConsolidationPartialFailuret | 1811 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiveConsolidationSuccess | 1812 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiverTricklingFailure | 1813 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiverTricklingPartialFailure | 1814 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiverTricklingSuccess | 1815 | Unknown | Additional SDK event type |
| HealthMonitoringEventCameraConnectionEstablished | 1816 | Unknown | Additional SDK event type |
| HealthMonitoringEventCameraConnectionStoppedByUser | 1817 | Unknown | Additional SDK event type |
| HealthMonitoringEventCameraConnectionStoppedUnexpectedly | 1818 | Unknown | Additional SDK event type |
| HealthMonitoringEventCameraRecordingProblem | 1819 | Unknown | Additional SDK event type |
| HealthMonitoringEventCameraRecordingProblemRecovered | 1820 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitTimeDrift | 1821 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitTimeDriftRecovered | 1822 | Unknown | Additional SDK event type |
| HealthMonitoringEventConnectionFailed | 1823 | Unknown | Additional SDK event type |
| HealthMonitoringEventConnectionRestored | 1824 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseAutomaticBackupFailed | 1825 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseAutomaticBackupRecovered | 1826 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseFailoverMasterLost | 1827 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseFailoverMasterRecovered | 1828 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseLost | 1829 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseRecovered | 1830 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseRestoreFailure | 1831 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseRestoreSuccess | 1832 | Unknown | Additional SDK event type |
| HealthMonitoringEventDirectoryStarted | 1833 | Unknown | Additional SDK event type |
| HealthMonitoringEventDirectoryStoppedByUser | 1834 | Unknown | Additional SDK event type |
| HealthMonitoringEventDirectoryStoppedUnexpectedly | 1835 | Unknown | Additional SDK event type |
| HealthMonitoringEventHighCPUUsage | 1836 | Unknown | Additional SDK event type |
| HealthMonitoringEventHighCPUUsageRecovered | 1837 | Unknown | Additional SDK event type |
| HealthMonitoringEventHighMemoryUsage | 1838 | Unknown | Additional SDK event type |
| HealthMonitoringEventHighMemoryUsageRecovered | 1839 | Unknown | Additional SDK event type |
| HealthMonitoringEventLiveHealthMonitoringRecovered | 1840 | Unknown | Additional SDK event type |
| HealthMonitoringEventLiveHealthMonitoringStopped | 1841 | Unknown | Additional SDK event type |
| HealthMonitoringEventLowArchiveSpace | 1842 | Unknown | Additional SDK event type |
| HealthMonitoringEventLowArchiveSpaceRecovered | 1843 | Unknown | Additional SDK event type |
| HealthMonitoringEventLowDatabaseSpace | 1844 | Unknown | Additional SDK event type |
| HealthMonitoringEventLowDatabaseSpaceRecovered | 1845 | Unknown | Additional SDK event type |
| HealthMonitoringEventOffloadFailed | 1846 | Unknown | Additional SDK event type |
| HealthMonitoringEventSynchronizationRecovered | 1847 | Unknown | Additional SDK event type |
| HealthMonitoringEventOffloadRecovered | 1848 | Unknown | Additional SDK event type |
| HealthMonitoringEventPatrollerOffline | 1849 | Unknown | Additional SDK event type |
| HealthMonitoringEventPatrollerOnline | 1850 | Unknown | Additional SDK event type |
| HealthMonitoringEventPOSDatabaseLost | 1851 | Unknown | Additional SDK event type |
| HealthMonitoringEventPOSDatabaseRecovered | 1852 | Unknown | Additional SDK event type |
| HealthMonitoringEventRoleStarted | 1853 | Unknown | Additional SDK event type |
| HealthMonitoringEventRoleStoppedByUser | 1854 | Unknown | Additional SDK event type |
| HealthMonitoringEventRoleStoppedUnexpectedly | 1855 | Unknown | Additional SDK event type |
| HealthMonitoringEventRTPPacketLoss | 1856 | Unknown | Additional SDK event type |
| HealthMonitoringEventRTPPacketLossRecovered | 1857 | Unknown | Additional SDK event type |
| HealthMonitoringEventServiceStarted | 1858 | Unknown | Additional SDK event type |
| HealthMonitoringEventServiceStoppedByUser | 1859 | Unknown | Additional SDK event type |
| HealthMonitoringEventServiceStoppedUnexpectedly | 1860 | Unknown | Additional SDK event type |
| HealthMonitoringEventSynchronizationFailed | 1861 | Unknown | Additional SDK event type |
| HealthMonitoringEventTransmissionLost | 1862 | Unknown | Additional SDK event type |
| HealthMonitoringEventTransmissionRecovered | 1863 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnauthorizedDisk | 1864 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnauthorizedDiskRecovered | 1865 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitConnectionFailed | 1866 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitConnectionRestored | 1867 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitConnectionStopped | 1868 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitTricklingFailure | 1869 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitTricklingPartialFailure | 1870 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitTricklingSuccess | 1871 | Unknown | Additional SDK event type |
| HealthMonitoringEventEdgeStorageRecovered | 1872 | Unknown | Additional SDK event type |
| HealthMonitoringEventEdgeStorageFailure | 1873 | Unknown | Additional SDK event type |
| HealthMonitoringEventEdgeStorageRecordingRecovered | 1874 | Unknown | Additional SDK event type |
| HealthMonitoringEventEdgeStorageRecordingFailure | 1875 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiverTricklingRetry | 1876 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiverTricklingCancel | 1877 | Unknown | Additional SDK event type |
| HealthMonitoringEventCertificateValid | 1878 | Unknown | Additional SDK event type |
| HealthMonitoringEventCertificateWarning | 1879 | Unknown | Additional SDK event type |
| HealthMonitoringEventCertificateError | 1880 | Unknown | Additional SDK event type |
| HealthMonitoringEventValidDriverPack | 1881 | Unknown | Additional SDK event type |
| HealthMonitoringEventInvalidDriverPack | 1882 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchivingNotMonitored | 1883 | Unknown | Additional SDK event type |
| HealthMonitoringEventApplicationConnectionNotMonitored | 1884 | Unknown | Additional SDK event type |
| HealthMonitoringEventApplicationNotMonitored | 1885 | Unknown | Additional SDK event type |
| HealthMonitoringEventConnectionNotMonitored | 1886 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitConnectionNotMonitored | 1887 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseAutomaticBackupNotMonitored | 1888 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseNotMonitored | 1889 | Unknown | Additional SDK event type |
| HealthMonitoringEventHighCPUUsageNotMonitored | 1890 | Unknown | Additional SDK event type |
| HealthMonitoringEventHighMemoryUsageNotMonitored | 1891 | Unknown | Additional SDK event type |
| HealthMonitoringEventLowDatabaseSpaceNotMonitored | 1892 | Unknown | Additional SDK event type |
| HealthMonitoringEventOffloadNotMonitored | 1893 | Unknown | Additional SDK event type |
| HealthMonitoringEventPatrollerNotMonitored | 1894 | Unknown | Additional SDK event type |
| HealthMonitoringEventPOSDatabaseNotMonitored | 1895 | Unknown | Additional SDK event type |
| HealthMonitoringEventRoleNotMonitored | 1896 | Unknown | Additional SDK event type |
| HealthMonitoringEventRTPPacketNotMonitored | 1897 | Unknown | Additional SDK event type |
| HealthMonitoringEventServiceNotMonitored | 1898 | Unknown | Additional SDK event type |
| HealthMonitoringEventSynchronizationNotMonitored | 1899 | Unknown | Additional SDK event type |
| HealthMonitoringEventVideoSignalNotMonitored | 1900 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnauthorizedDiskNotMonitored | 1901 | Unknown | Additional SDK event type |
| HealthMonitoringEventActiveAlarmsNotMonitored | 1902 | Unknown | Additional SDK event type |
| HealthMonitoringEventDirectoryNotMonitored | 1903 | Unknown | Additional SDK event type |
| HealthMonitoringEventLowArchiveSpaceNotMonitored | 1904 | Unknown | Additional SDK event type |
| HealthMonitoringEventLiveHealthMonitoringNotMonitored | 1905 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseFailoverMasterNotMonitored | 1906 | Unknown | Additional SDK event type |
| HealthMonitoringEventDatabaseRestoreNotMonitored | 1907 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitTricklingNotMonitored | 1908 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiveBackupNotMonitored | 1909 | Unknown | Additional SDK event type |
| HealthMonitoringEventAgentNotMonitored | 1910 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiveConsolidationNotMonitored | 1911 | Unknown | Additional SDK event type |
| HealthMonitoringEventCameraRecordingNotMonitored | 1912 | Unknown | Additional SDK event type |
| HealthMonitoringEventCameraConnectionNotMonitored | 1913 | Unknown | Additional SDK event type |
| HealthMonitoringEventUnitTimeDriftNotMonitored | 1914 | Unknown | Additional SDK event type |
| HealthMonitoringEventTransmissionNotMonitored | 1915 | Unknown | Additional SDK event type |
| HealthMonitoringEventEdgeStorageNotMonitored | 1916 | Unknown | Additional SDK event type |
| HealthMonitoringEventEdgeStorageRecordingNotMonitored | 1917 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchiverTricklingNotMonitored | 1918 | Unknown | Additional SDK event type |
| HealthMonitoringEventCertificateNotMonitored | 1919 | Unknown | Additional SDK event type |
| HealthMonitoringEventDriverPackNotMonitored | 1920 | Unknown | Additional SDK event type |
| HealthMonitoringEventScTokenValid | 1921 | Unknown | Additional SDK event type |
| HealthMonitoringEventScTokenError | 1922 | Unknown | Additional SDK event type |
| HealthMonitoringEventScTokenNotMonitored | 1923 | Unknown | Additional SDK event type |
| HealthMonitoringEventEntityOnline | 1924 | Unknown | Additional SDK event type |
| HealthMonitoringEventEntityOffline | 1925 | Unknown | Additional SDK event type |
| HealthMonitoringEventEntityNotMonitored | 1926 | Unknown | Additional SDK event type |
| HealthMonitoringEventOptimizedDirectoryStartupSucceeded | 1927 | Unknown | Additional SDK event type |
| HealthMonitoringEventOptimizedDirectoryStartupFailed | 1928 | Unknown | Additional SDK event type |
| HealthMonitoringEventOptimizedDirectoryStartupNotMonitored | 1929 | Unknown | Additional SDK event type |
| HealthMonitoringArchivedEntityCleanupForAlarmsResumedEvent | 1930 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchivedEntityCleanupForAlarmsPaused | 1931 | Unknown | Additional SDK event type |
| HealthMonitoringArchivedEntityCleanupForIncidentsResumedEvent | 1932 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchivedEntityCleanupForIncidentsPaused | 1933 | Unknown | Additional SDK event type |
| HealthMonitoringArchivedEntityCleanupForAuditsResumedEvent | 1934 | Unknown | Additional SDK event type |
| HealthMonitoringEventVideoStorageMightRunOutIsInactive | 1935 | Unknown | Additional SDK event type |
| HealthMonitoringEventVideoStorageMightRunOutIsActive | 1936 | Unknown | Additional SDK event type |
| HealthMonitoringEventArchivedEntityCleanupForAuditsPaused | 1937 | Unknown | Additional SDK event type |
| HealthMonitoringEventCloudStorageDeactivatedDueToLicenseChangeRecovered | 1938 | Unknown | Additional SDK event type |
| HealthMonitoringEventCloudStorageDeactivatedDueToLicenseChange | 1939 | Unknown | Additional SDK event type |
| AreaAntipassbackDisabledMixedMode | 2048 | Unknown | Additional SDK event type |
| AreaAntipassbackDisabledUnitOffline | 2049 | Unknown | Additional SDK event type |
| AreaPeopleCountDisabledUnitOffline | 2050 | Unknown | Additional SDK event type |
| AreaAntipassbackDisabledPerimeterOnElevator | 2051 | Unknown | Additional SDK event type |
| AreaSasOverrideOn | 2052 | Unknown | Additional SDK event type |
| AreaSasOverrideOff | 2053 | Unknown | Additional SDK event type |
| AreaSasLockdownOn | 2054 | Unknown | Additional SDK event type |
| AreaSasLockdownOff | 2055 | Unknown | Additional SDK event type |
| AreaSasMultipleUnitWarning | 2056 | Unknown | Additional SDK event type |
| AreaSasUnsupportedWarning | 2057 | Unknown | Additional SDK event type |
| AreaSasMaintenanceModeWarning | 2058 | Unknown | Additional SDK event type |
| AreaSasFreeAccessWarning | 2059 | Unknown | Additional SDK event type |
| AreaSasAntipassbackWarning | 2060 | Unknown | Additional SDK event type |
| AreaSasFloorWarning | 2061 | Unknown | Additional SDK event type |
| AreaAntipassbackDisabledInvalidSettings | 2062 | Unknown | Additional SDK event type |
| AreaSasOnePerimeterDoorWarning | 2063 | Unknown | Additional SDK event type |
| AreaSasDoorWithNoSensorWarning | 2064 | Unknown | Additional SDK event type |
| AreaLast | 2303 | Unknown | Additional SDK event type |
| ElevatorWarningUnitOffline | 2304 | Unknown | Additional SDK event type |
| ElevatorSecuredOnSchedule | 2305 | Unknown | Additional SDK event type |
| ElevatorFreeAccessOnSchedule | 2306 | Unknown | Additional SDK event type |
| AlarmInvestigating | 2384 | Unknown | Additional SDK event type |
| AlarmForciblyAcked | 2385 | Unknown | Additional SDK event type |
| ThreatLevelActivated | 2416 | Unknown | Additional SDK event type |
| ThreatLevelDeactivated | 2417 | Unknown | Additional SDK event type |
| CardholderNoEntryDetected | 2432 | Unknown | Additional SDK event type |
| DoorNoEntryDetected | 2448 | Unknown | Additional SDK event type |
| CardholderNoEntryDetectedAccessGrantedNoEntry | 2449 | Unknown | Additional SDK event type |
| CardholderEntryDetected | 2464 | Unknown | Additional SDK event type |
| CardholderEntryAssumed | 2465 | Unknown | Additional SDK event type |
| VisitorAstray | 2466 | Unknown | Additional SDK event type |
| MissingTailEscort | 2467 | Unknown | Additional SDK event type |
| DoorEntryDetected | 2480 | Unknown | Additional SDK event type |
| DoorEntryDetectedAccessGrantedNoEntry | 2481 | Unknown | Additional SDK event type |
| DoorEntryGrantedDespiteAPBViolation | 2482 | Unknown | Additional SDK event type |
| DoorEntryAssumed | 2496 | Unknown | Additional SDK event type |
| OfflineSynchronizationStarted | 2512 | Unknown | Additional SDK event type |
| OfflineSynchronizationFailure | 2513 | Unknown | Additional SDK event type |
| OfflineSynchronizationSuccess | 2514 | Unknown | Additional SDK event type |
| UnitFirmwareUpgradeStarted | 2515 | Unknown | Additional SDK event type |
| UnitFirmwareUpgradeSuccess | 2516 | Unknown | Additional SDK event type |
| UnitFirmwareUpgradeFailure | 2517 | Unknown | Additional SDK event type |
| UnitFirmwareUpgradeScheduled | 2518 | Unknown | Additional SDK event type |
| UnitFirmwareUpgradeCancelled | 2519 | Unknown | Additional SDK event type |
| InterfaceFirmwareUpgradeStarted | 2520 | Unknown | Additional SDK event type |
| InterfaceFirmwareUpgradeSuccess | 2521 | Unknown | Additional SDK event type |
| InterfaceFirmwareUpgradeFailure | 2522 | Unknown | Additional SDK event type |
| InterfaceFirmwareUpgradeScheduled | 2523 | Unknown | Additional SDK event type |
| InterfaceFirmwareUpgradeCancelled | 2524 | Unknown | Additional SDK event type |
| InterfaceFirmwareUpgradeTransferred | 2525 | Unknown | Additional SDK event type |
| DeniedByAutomationEngine | 2527 | Unknown | Additional SDK event type |
| GrantConfirmationTimeout | 2528 | Unknown | Additional SDK event type (obsolete) |
| PassageCountExceeded | 2529 | Unknown | Additional SDK event type (obsolete) |
| SinglePersonCheckFailed | 2530 | Unknown | Additional SDK event type |
| SinglePersonCheckFailedNoPresenceDetected | 2531 | Unknown | Additional SDK event type |
| SinglePersonCheckFailedTooManyPeople | 2532 | Unknown | Additional SDK event type |
| AccessInvalidPin | 2544 | Unknown | Additional SDK event type |
| AccessValidCardInvalidPin | 2545 | Unknown | Additional SDK event type |
| AccessDeniedByAccessRule | 2546 | Unknown | Additional SDK event type |
| AccessInsufficientPrivileges | 2547 | Unknown | Additional SDK event type |
| AccessAntipassbackViolation | 2548 | Unknown | Additional SDK event type |
| AccessOutOfSchedule | 2549 | Unknown | Additional SDK event type |
| AccessNoAccessRuleAssigned | 2550 | Unknown | Additional SDK event type |
| AccessAbsentSupervisor | 2551 | Unknown | Additional SDK event type |
| AccessEscortRequired | 2552 | Unknown | Additional SDK event type |
| AccessSecondCardholderRequired | 2553 | Unknown | Additional SDK event type |
| AccessEscortNotSupported | 2554 | Unknown | Additional SDK event type |
| CompanionVisitorDenied | 2555 | Unknown | Additional SDK event type |
| Interlock | 2556 | Unknown | Additional SDK event type |
| AccessCardAndPINTimeout | 2557 | Unknown | Additional SDK event type |
| AccessValidCardInactivePIN | 2558 | Unknown | Additional SDK event type |
| AccessDeniedByMaxOccupancy | 2559 | Unknown | Additional SDK event type |
| IntrusionUnitInputTrouble | 2560 | Unknown | Additional SDK event type |
| IntrusionUnitInputBypassActivated | 2561 | Unknown | Additional SDK event type |
| IntrusionUnitInputBypassDeactivated | 2562 | Unknown | Additional SDK event type |
| IntrusionUnitTamper | 2563 | Unknown | Additional SDK event type |
| InputStateActive | 2816 | Unknown | Additional SDK event type |
| InputStateNormal | 2817 | Unknown | Additional SDK event type |
| InputStateTrouble | 2818 | Unknown | Additional SDK event type |
| InputAlarmActive | 2819 | Unknown | Additional SDK event type |
| InputAlarmRestored | 2820 | Unknown | Additional SDK event type |
| InputBypassed | 2821 | Unknown | Additional SDK event type |
| InputBypassRestored | 2822 | Unknown | Additional SDK event type |
| InputShunted | 2823 | Unknown | Additional SDK event type |
| InputUnshunted | 2824 | Unknown | Additional SDK event type |
| ArchiverDiskFull | 3072 | Unknown | Additional SDK event type |
| ArchiverFileProtectionSuccess | 3073 | Unknown | Additional SDK event type |
| ArchiverFileProtectionFailure | 3074 | Unknown | Additional SDK event type |
| ArchiverCanWrite | 3075 | Unknown | Additional SDK event type |
| ArchiverDatabaseLost | 3076 | Unknown | Additional SDK event type |
| ArchiverDatabaseRecovered | 3077 | Unknown | Additional SDK event type |
| ArchiverDiskChanged | 3078 | Unknown | Additional SDK event type |
| ArchiverDiskLoad | 3079 | Unknown | Additional SDK event type |
| ArchiverInvalidCustomEncryption | 3080 | Unknown | Additional SDK event type |
| ArchiverNoWrite | 3081 | Unknown | Additional SDK event type |
| ArchiverNoWriteOnSpecifiedDisk | 3082 | Unknown | Additional SDK event type |
| ArchiverArchivingStopped | 3083 | Unknown | Additional SDK event type |
| ArchiverBackupStarted | 3084 | Unknown | Additional SDK event type |
| ArchiverBackupSucceeded | 3085 | Unknown | Additional SDK event type |
| ArchiverBackupFailed | 3087 | Unknown | Additional SDK event type |
| ArchiverProtectionThresholdExceeded | 3088 | Unknown | Additional SDK event type |
| ArchiverVrmConnectionAttempt | 3089 | Unknown | Additional SDK event type |
| ArchiverVrmConnectionFailure | 3090 | Unknown | Additional SDK event type |
| ArchiverPathTooLong | 3091 | Unknown | Additional SDK event type |
| ArchiverDatabaseFlooding | 3092 | Unknown | Additional SDK event type |
| ArchiverLostConnectionWithCloudStorage | 3093 | Unknown | Additional SDK event type |
| ArchiverReconnectedToCloudStorage | 3094 | Unknown | Additional SDK event type |
| ArchiverFilesWillBeDeletedDiskFull | 3095 | Unknown | Additional SDK event type |
| ParkingSessionStartedByVehicleEntered | 3328 | Unknown | Additional SDK event type |
| ParkingSessionStartedByUnknownVehicleExited | 3329 | Unknown | Additional SDK event type |
| ParkingSessionConvenienceTimeStarted | 3330 | Unknown | Additional SDK event type |
| ParkingSessionValidatingPaidTimeByConvenienceTimeExpired | 3331 | Unknown | Additional SDK event type |
| ParkingSessionValidatingPaidTimeByPaidTimeExpired | 3332 | Unknown | Additional SDK event type |
| ParkingsessionPaidTimeStartedByPaidTimeValid | 3333 | Unknown | Additional SDK event type |
| ParkingSessionPaidTimeStartedByValidationError | 3334 | Unknown | Additional SDK event type |
| ParkingSessionGracePeriodStartedByConvenienceTimeExpired | 3335 | Unknown | Additional SDK event type |
| ParkingSessionGracePeriodStartedByPaidTimeInvalid | 3336 | Unknown | Additional SDK event type |
| ParkingSessionViolationDetectedByConvenienceTimeExpired | 3337 | Unknown | Additional SDK event type |
| ParkingSessionViolationDetectedByGracePeriodExpired | 3338 | Unknown | Additional SDK event type |
| ParkingSessionViolationDetectedByPaidTimeInvalid | 3340 | Unknown | Additional SDK event type |
| ParkingSessionViolationEnforced | 3341 | Unknown | Additional SDK event type |
| ParkingSessionCompletedByInventoryReset | 3342 | Unknown | Additional SDK event type |
| ParkingSessionCompletedByMaxSessionTimeExceeded | 3343 | Unknown | Additional SDK event type |
| ParkingSessionCompletedByVehicledExited | 3344 | Unknown | Additional SDK event type |
| ParkingSessionCompletedByVehicleReentered | 3345 | Unknown | Additional SDK event type |
| ParkingSessionCompletedByUnknownVehicleExited | 3346 | Unknown | Additional SDK event type |
| ParkingZoneInventoryReset | 3347 | Unknown | Additional SDK event type |
| ParkingZoneCapacityThresholdReached | 3348 | Unknown | Additional SDK event type |
| ParkingSessionStarted | 3349 | Unknown | Additional SDK event type |
| ParkingSessionGracePeriodStarted | 3350 | Unknown | Additional SDK event type |
| ParkingSessionValidatingPaidTime | 3351 | Unknown | Additional SDK event type |
| ParkingSessionPaidTimeStarted | 3352 | Unknown | Additional SDK event type |
| ParkingSessionViolationDetected | 3353 | Unknown | Additional SDK event type |
| ParkingSessionCompleted | 3354 | Unknown | Additional SDK event type |
| DoorWarningInterfaceBatteryFail | 3355 | Unknown | Additional SDK event type |
| DoorWarninInterfaceAcFail | 3356 | Unknown | Additional SDK event type |
| DoorWarningInterfaceTamperRestored | 3357 | Unknown | Additional SDK event type |
| DoorWarningInterfaceBatteryFailRestored | 3358 | Unknown | Additional SDK event type |
| DoorWarningInterfaceAcFailRestored | 3359 | Unknown | Additional SDK event type |
| ParkingSessionNoZoneRuleAssigned | 3360 | Unknown | Additional SDK event type |
| ParkingSessioReadEdited | 3361 | Unknown | Additional SDK event type |
| ParkingSessionRuleDeleted | 3362 | Unknown | Additional SDK event type |
| ParkingSessionSharedPermitMatch | 3363 | Unknown | Additional SDK event type |
| ParkingSessionCompletedByRuleDeleted | 3364 | Unknown | Additional SDK event type |
| ParkingSessionCompletedManually | 3365 | Unknown | Additional SDK event type |
| AudioAnalyticsCustom | 3584 | Unknown | Additional SDK event type |
| DoorScheduledUnlockIgnored | 3617 | Unknown | Additional SDK event type |
| DoorWarningInterfaceTamper | 3618 | Unknown | Additional SDK event type |
| CardholderCredentialRequested | 3619 | Unknown | Additional SDK event type |
| CardholderCredentialRequestComplete | 3620 | Unknown | Additional SDK event type |
| CardholderCredentialRequestCancelled | 3621 | Unknown | Additional SDK event type |
| CardholderAccessPointAccessGrantConfirmationRequested | 3622 | Unknown | Additional SDK event type |
| CardholderIdentityValidationSucceeded | 3623 | Unknown | Additional SDK event type |
| CardholderIdentityValidationSucceededBiometric | 3624 | Unknown | Additional SDK event type |
| CardholderIdentityValidationSucceededManual | 3625 | Unknown | Additional SDK event type |
| CardholderIdentityValidationFailed | 3626 | Unknown | Additional SDK event type |
| CardholderIdentityValidationFailedBiometricMismatch | 3627 | Unknown | Additional SDK event type |
| CardholderIdentityValidationFailedBiometricMissing | 3628 | Unknown | Additional SDK event type |
| CardholderIdentityValidationFailedManual | 3629 | Unknown | Additional SDK event type |
| CardholderIdentityValidationFailedTimeout | 3630 | Unknown | Additional SDK event type |
| CardholderSinglePersonCheckFailed | 3631 | Unknown | Additional SDK event type |
| CardholderSinglePersonCheckFailedNoPresenceDetected | 3632 | Unknown | Additional SDK event type |
| CardholderSinglePersonCheckFailedTooManyPeople | 3633 | Unknown | Additional SDK event type |
| CredentialHasExpired | 3664 | Unknown | Additional SDK event type |
| CredentialIsExpiring | 3665 | Unknown | Additional SDK event type |
| LprUpdateInstalled | 3666 | Unknown | Additional SDK event type (obsolete) |
| LprUpdateUninstalled | 3667 | Unknown | Additional SDK event type (obsolete) |
| LprUpdatePublished | 3668 | Unknown | Additional SDK event type (obsolete) |
| LprUpdateError | 3669 | Unknown | Additional SDK event type (obsolete) |
| LprUpdateInstalling | 3670 | Unknown | Additional SDK event type (obsolete) |
| LprUpdateUninstalling | 3671 | Unknown | Additional SDK event type (obsolete) |
| LprUpdatePackage | 3672 | Unknown | Additional SDK event type (obsolete) |
| ExternalSystemAlarmTriggered | 3712 | Unknown | Additional SDK event type |
| ExternalSystemSynchronizationStarted | 3713 | Unknown | Additional SDK event type |
| ExternalSystemSynchronizationCompleted | 3714 | Unknown | Additional SDK event type |
| ExternalSystemSynchronizationError | 3715 | Unknown | Additional SDK event type |
| ExternalSystemSynchronizationpartiallyCompleted | 3716 | Unknown | Additional SDK event type |
| AutoActionExecute | 3717 | Unknown | Additional SDK event type |
| EntityWarning | 3718 | Unknown | Additional SDK event type |
| UserModifiedincident | 3719 | Unknown | Additional SDK event type |
| UserLoginFailed | 3720 | Unknown | Additional SDK event type |
| unitInvalidConfig | 3721 | Unknown | Additional SDK event type |
| UnitTemperatureAlarm | 3722 | Unknown | Additional SDK event type |
| ServerLost | 3723 | Unknown | Additional SDK event type |
| CameraRtpPacketLostRecovery | 3724 | Unknown | Additional SDK event type |
| InvalidatePatrollerMlpiReadsResultEvent | 3725 | Unknown | Additional SDK event type |
| CardholderCredentialExpired | 3744 | Unknown | Additional SDK event type |
| CardholderCredentialInactive | 3745 | Unknown | Additional SDK event type |
| CardholderCredentiallost | 3746 | Unknown | Additional SDK event type |
| CardholderCredentialStolen | 3747 | Unknown | Additional SDK event type |
| CommunicationsInviteSent | 10240 | Unknown | Additional SDK event type (obsolete) |
| CommunicationsCallRinging | 10242 | Unknown | Additional SDK event type |
| CommunicationsCallDeclined | 10243 | Unknown | Additional SDK event type |
| CommunicationsCallAnswered | 10244 | Unknown | Additional SDK event type |
| CommunicationsCallRejected | 10245 | Unknown | Additional SDK event type |
| CommunicationsCallTimeout | 10246 | Unknown | Additional SDK event type |
| CommunicationsCallEnded | 10247 | Unknown | Additional SDK event type |
| CommunicationsCallStarted | 10248 | Unknown | Additional SDK event type |
| CommunicationsContactRegistered | 10305 | Unknown | Additional SDK event type |
| CommunicationsContactUnregistered | 10306 | Unknown | Additional SDK event type |
| CommunicationsTrunkRegistered | 10369 | Unknown | Additional SDK event type |
| CommunicationsTrunkUnregistered | 10370 | Unknown | Additional SDK event type |
| FusionRecordUpdatedEvent | 10497 | Unknown | Additional SDK event type |
| RecordFusionAutomationRuleHitEvent | 10498 | Unknown | Additional SDK event type |
| AutomationTriggered | 10561 | Unknown | Additional SDK event type |
| AutomationResponseStarted | 10562 | Unknown | Additional SDK event type |
| AutomationResponseAborted | 10563 | Unknown | Additional SDK event type |
| AutomationResponseCompleted | 10564 | Unknown | Additional SDK event type |
| CameraAbnormalMotion | 10752 | Unknown | Additional SDK event type |
| CameraNominalMotion | 10753 | Unknown | Additional SDK event type |
| SecretKeyEvent | 12288 | Unknown | Additional SDK event type |
| SSOAuthEvent | 12289 | Unknown | Additional SDK event type |
| UnitReplacementEvent | 12290 | Unknown | Additional SDK event type |
| EventFilterConfigurationRecursiveUpdateEvent | 12304 | Unknown | Additional SDK event type |
| Battery | 12350 | Unknown | Additional SDK event type |
| BatteryLow | 12351 | Unknown | Additional SDK event type |
| BatteryReplaced | 12352 | Unknown | Additional SDK event type |
| LockUnsecured | 12353 | Unknown | Additional SDK event type |
| LocksetMessage | 12354 | Unknown | Additional SDK event type |
| DeviceRestarted | 12355 | Unknown | Additional SDK event type |
| ConfigurationUpdated | 12356 | Unknown | Additional SDK event type |
| InternalError | 12357 | Unknown | Additional SDK event type |
| Undefined | 12358 | Unknown | Additional SDK event type |
| ProprietaryOfLockManufacturer | 12359 | Unknown | Additional SDK event type |
| Blocklist | 12360 | Unknown | Additional SDK event type |
| BlocklistFull | 12361 | Unknown | Additional SDK event type |
| BlocklistedCredentialDetected | 12362 | Unknown | Additional SDK event type |
| BlocklistedCredential | 12363 | Unknown | Additional SDK event type |
| ExpiredValidity | 12364 | Unknown | Additional SDK event type |
| OutsideSpecifiedSchedule | 12365 | Unknown | Additional SDK event type |
| DefaultUnlockTime | 12366 | Unknown | Additional SDK event type |
| ExtendedUnlockTime | 12367 | Unknown | Additional SDK event type |
| ToggleFunctionLocking | 12368 | Unknown | Additional SDK event type |
| ToggleFunctionUnlocking | 12369 | Unknown | Additional SDK event type |
| FailedToUnlock | 12370 | Unknown | Additional SDK event type |
| OfflineDoorUnsupported | 12371 | Unknown | Additional SDK event type |
| RequestFileTransferConnection | 12372 | Unknown | Additional SDK event type |

---

## RoleType Enumeration

Values for the `Type` property when creating a Role entity. Set `Type` in the same request as `NewEntity(Role)`.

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

---

## AccessRuleType Enumeration

| Value | Description |
|-------|-------------|
| Permanent | Permanent access rule (default) |
| Temporary | Temporary access rule |

---

## AlarmState Enumeration

| Value | Description |
|-------|-------------|
| None | Alarm state not defined |
| Active | Alarm is active |
| Acked | Alarm has been acknowledged |
| SourceConditionInvestigating | Alarm with source condition is being investigated |
| AknowledgeRequired | Alarm is waiting to be acknowledged after source condition cleared |

---

## CardholderState Enumeration

| Value | Description |
|-------|-------------|
| Active | Cardholder is active |
| Inactive | Cardholder is inactive |
| Expired | Cardholder is expired |
| Lost | Cardholder is lost (obsolete) |
| Stolen | Cardholder is stolen (obsolete) |

---

## CredentialState Enumeration

| Value | Description |
|-------|-------------|
| Active | Credential is active |
| Expired | Credential is expired |
| Inactive | Credential is inactive |
| Lost | Credential is lost |
| Stolen | Credential has been stolen |
| Requested | Credential has been requested |

---

## CredentialType Enumeration

| Value | Description |
|-------|-------------|
| None | Not specified |
| Keypad | Input by keypad |
| UndecodedWiegand | Undecoded Wiegand card |
| LicensePlate | License plate recognition |
| CardRequest | Card request |

---

## DeviceType Enumeration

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

---

## DoorType Enumeration

| Value | Description |
|-------|-------------|
| None | Standard door |
| Mobile | Mobile door |
| Offline | Offline door |

---

## InputState Enumeration

| Value | Description |
|-------|-------------|
| Unknown | State not known |
| Normal | Normal state |
| Active | Active state |
| TroubleShort | Short trouble |
| TroubleOpen | Open trouble |
| Unavailable | Input unavailable |
| TroubleOff | Trouble off |

---

## OutputState Enumeration

| Value | Description |
|-------|-------------|
| Unknown | State not known |
| Normal | Normal state |
| Active | Active state |

---

## RecordingMode Enumeration

| Value | Description |
|-------|-------------|
| Off | No archiving |
| Continuous | Continuous archiving |
| OnMotionOrManual | Archiving on motion detection or manual trigger |
| Manual | Manual archiving only |

---

## RecordingState Enumeration

| Value | Description |
|-------|-------------|
| OffLocked | Not recording, mode is on-motion |
| Off | Not recording |
| OnLocked | Recording, mode is on-motion |
| On | Recording |
| OnAboutToStop | About to stop recording |
| Problem | Not archiving due to archiver problem |

---

## State Enumeration

Entity running state. Returned by the `RunningState` property on all entities.

| Value | Description |
|-------|-------------|
| Running | Entity is running |
| NotRunning | Entity is not running |
| Warning | Entity is in warning state |

---

## UserStatus Enumeration

| Value | Description |
|-------|-------------|
| Activated | User is activated |
| Deactivated | User is deactivated |

---

## ZoneState Enumeration

| Value | Description |
|-------|-------------|
| Active | Zone is active |
| Normal | Zone is normal |
| Trouble | Zone is troubled |
| Unknown | Zone state is unknown |

---

## See also

- [Events and Alarms Guide](web-sdk-events-and-alarms) - Complete guide to event monitoring and alarm management
- [Entity Operations](web-sdk-entity-operations) - Working with entities using EntityType filters
- [Partitions](web-sdk-partitions) - Understanding partition GUIDs and entity membership
- [Getting Started](web-sdk-getting-started) - Basic Web SDK setup and configuration

