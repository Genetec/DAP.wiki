# Web SDK constants

This reference lists the well-known GUIDs and identifiers used throughout the Web SDK, with their values and descriptions.

## Well-known entity GUIDs

Security Center uses specific GUIDs to identify system entities, partitions, groups, rules, and schedules:

### System entities

| Entity | GUID | Description |
|--------|------|-------------|
| `SystemConfiguration` | `00000000-0000-0000-0000-000000000007` | System configuration entity for system-wide settings, custom events, event-to-actions, and retention periods |
| `Administrator` | `00000000-0000-0000-0000-000000000003` | Built-in Administrator user account |
| `Administrators` | `00000000-0000-0000-0000-000000000002` | Built-in Administrators user group |

### Partitions

| Entity | GUID | Description |
|--------|------|-------------|
| `Root Partition (Default)` | `00000000-0000-0000-0000-00000000000B` | Default root partition. New entities are placed here unless a different creation partition is set for the session. |
| `System Partition` | `00000000-0000-0000-0000-0000000000BB` | System partition containing core system entities |

### Cardholder groups

| Entity | GUID | Description |
|--------|------|-------------|
| `All Cardholders` | `00000000-0000-0000-0000-000000000008` | Built-in group containing all cardholders |
| `Visitors` | `00000000-0000-0000-0000-00000000000D` | Built-in group used for visitors |

### Access rules

| Entity | GUID | Description |
|--------|------|-------------|
| `All Open Rule` | `00000000-0000-0000-0000-00000000000A` | Built-in access rule that grants access to everyone |
| `Lockdown Rule` | `00000000-0000-0000-0000-000000000009` | Built-in access rule that denies access to everyone |

### Schedules

| Entity | GUID | Description |
|--------|------|-------------|
| `Always Schedule` | `00000000-0000-0000-0000-000000000006` | Built-in schedule that is always active (24/7/365) |

### Output behaviors

| Entity | GUID | Description |
|--------|------|-------------|
| `Normal Output Behavior` | `00000000-0000-0000-0000-00000000000F` | Default output behavior for normal operation |
| `Active Output Behavior` | `00000000-0000-0000-0000-00000000000E` | Output behavior for active/triggered state |

## Built-in card format identifiers

These GUIDs identify standard card formats built into Security Center. They are credential format identifiers that can appear in credential responses, for example `GetCredentialFormatId()`. They are not entity GUIDs, so `/entity?q=entity={guid}` cannot resolve them. When you create a built-in-format credential, use the credential `Format=` constructors documented in [Access control](web-sdk-access-control#creating-and-assigning-credentials) instead of these GUIDs.

| Card format | GUID | Description |
|-------------|------|-------------|
| `Raw` | `00000000-0000-0000-0000-000000000000` | Raw card data (no decoding) |
| `Wiegand 26-bit` | `00000000-0000-0000-0000-000000000200` | Standard 26-bit Wiegand format |
| `Wiegand H10306` | `00000000-0000-0000-0000-000000000300` | HID H10306 34-bit Wiegand format |
| `Wiegand H10302` | `00000000-0000-0000-0000-000000000400` | HID H10302 37-bit Wiegand format |
| `Wiegand H10304` | `00000000-0000-0000-0000-000000000500` | HID H10304 37-bit Wiegand format with facility code |
| `Corporate 1000` | `00000000-0000-0000-0000-000000000600` | HID Corporate 1000 35-bit format |
| `CSN 32-bit` | `00000000-0000-0000-0000-000000000700` | 32-bit Card Serial Number format |
| `Corporate 1000 48-bit` | `00000000-0000-0000-0000-000000000800` | HID Corporate 1000 48-bit format |
| `FASC-N 75-bit` | `00000000-0000-0000-0000-000000000900` | Federal Agency Smart Credential Number 75-bit format |
| `FASC-N 200-bit` | `00000000-0000-0000-0000-000000000A00` | Federal Agency Smart Credential Number 200-bit format |

## Privilege GUIDs

Privilege GUIDs are stable system-wide identifiers. Use these values with `SetPrivilegeState` and `HasPrivilege` on user and user group entities. For usage examples, see [Users and user groups](web-sdk-users).

### Application access

| Privilege | GUID |
|-----------|------|
| Run Config Tool | `1b03c89e-0b02-4d68-b281-ef5a4f76146c` |
| Run Security Desk | `5c9348a7-faa7-4aa1-b8a9-d0761a7be118` |
| Log on using the SDK | `7ab29b46-f363-4cad-9e05-1bcb9b65d49c` |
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

### Incidents

| Privilege | GUID |
|-----------|------|
| Report incidents | `416b7e52-9bf5-470e-8cad-c633e4e7b0ad` |
| Modify reported incidents | `7ef737f9-44e3-47bc-a54a-8fa0121cefca` |
| Modify incident categories | `8077aa4b-2085-48b6-9aec-b3b88288ef7a` |

### Macros

| Privilege | GUID |
|-----------|------|
| Execute macros | `ca2a41e8-1d56-4172-95a8-261fb897c988` |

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
