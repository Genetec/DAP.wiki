# The /customCardFormats endpoint

Custom card formats define how credential cards are read and decoded by card readers in Security Center. This guide covers retrieving, creating, updating, deleting, and exporting custom card format definitions.

## What are custom card formats?

Custom card formats specify the structure and encoding of access control credentials (physical cards, fobs, or tags). They define:

- **Card bit length** - Total number of bits in the card data
- **Format fields** - Individual data fields within the card (facility code, card number, etc.)
- **Parity checks** - Error detection mechanisms
- **Card type** - Technology type (Wiegand, etc.)

Common use cases include:
- Supporting proprietary card formats from different manufacturers
- Defining site-specific card encoding schemes
- Configuring how facility codes and card numbers are extracted from raw card data

## Retrieving custom card formats

Use these endpoints when you need to inspect existing format definitions before reusing, exporting, or updating them.

### GET /customCardFormats/all

Retrieves all custom card formats configured in the system.

**Example:**
```http
GET /customCardFormats/all
```

**Response:**
```json
{
  "Rsp": {
    "Status": "Ok",
    "Result": [
      {
        "Id": 1104,
        "FormatID": "dfeb4481-ddd0-49fd-96e9-c14392466ecc",
        "Name": "Demo Format With Fields_Imported",
        "Length": 40,
        "Type": "Wiegand",
        "FormatString": "",
        "Description": "Demonstrates field and parity operations",
        "FormatFields": [
          {
            "FieldMask": [5, 6, 7, 8, 9, 10],
            "Mask": "5-10",
            "MaxValue": "63",
            "MaxValueIfItFits": 63,
            "Order": 1,
            "Fixed": false,
            "Name": "Field",
            "Representation": "Decimal",
            "FixedValue": {"Representation": "Decimal"},
            "FieldFixedValue": "0",
            "MinRangeValue": {"Representation": "Decimal"},
            "MinRange": "0",
            "MaxRangeValue": {"Representation": "Decimal"},
            "MaxRange": "0",
            "AcceptsRange": false
          }
        ],
        "ParityChecks": [
          {
            "Mask": "4-19",
            "ParityPosition": 0,
            "Priority": 1,
            "ParityType": "Even"
          }
        ]
      }
    ]
  }
}
```

### GET /customCardFormats/getById/{id}

Retrieves a custom card format by its internal ID.

**Example:**
```http
GET /customCardFormats/getById/1104
```

**Response:** Same structure as individual format in `/all` response.

### GET /customCardFormats/getByFormatId/{formatId}

Retrieves a custom card format by its FormatID (GUID).

**Example:**
```http
GET /customCardFormats/getByFormatId/dfeb4481-ddd0-49fd-96e9-c14392466ecc
```

**Response:** Same structure as individual format.

### GET /customCardFormats/getByName/{name}

Retrieves a custom card format by its name.

**Example:**
```http
GET /customCardFormats/getByName/Demo Format With Fields_Imported
```

**Response:** Same structure as individual format.

> [!NOTE]
> URL-encode names with spaces (e.g., `Demo%20Format%20With%20Fields_Imported`).

## Custom card format properties

**Core properties:**
- `Id` (int) - Internal identifier
- `FormatID` (GUID) - Unique format identifier
- `Name` (string) - Format name
- `Length` (int) - Total bit length of the card format
- `Type` (string) - Card technology type (e.g., "Wiegand")
- `Description` (string) - Format description
- `FormatString` (string) - Optional format string representation

**Format fields:**
- `FieldMask` (int array) - Bit positions for this field
- `Mask` (string) - Human-readable mask (e.g., "5-10")
- `Name` (string) - Field name
- `Order` (int) - Display order
- `Fixed` (boolean) - Whether field has a fixed value
- `Representation` (string) - Data representation (Decimal, Hexadecimal, etc.)
- `MaxValue` (string) - Maximum value for this field
- `MaxValueIfItFits` (int) - Maximum numeric value
- `AcceptsRange` (boolean) - Whether field accepts value ranges
- `MinRange`, `MaxRange` - Range values if applicable
- `FixedValue`, `FieldFixedValue` - Fixed value if applicable

**Parity checks:**
- `Mask` (string) - Bit range for parity calculation
- `ParityPosition` (int) - Bit position of parity bit
- `Priority` (int) - Priority order for multiple parity checks
- `ParityType` (string) - "Even" or "Odd"

## Creating custom card formats

Create operations accept a full `CardFormat` XML document that defines the new credential format.

### POST /customCardFormats/add

Creates a new custom card format from XML definition.

**Request body:** XML string containing the card format definition.

The XML must use a `CardFormat` document root. The most reliable way to build a valid request body is to export an existing custom card format, edit its values, and reuse that `CardFormat` XML.

Send the request body as UTF-8 or plain ASCII text. A UTF-16 encoded body can fail with `There is an error in XML document (1, 1)`.

**Example:**
```http
POST /customCardFormats/add
Content-Type: text/plain
```

**Minimal XML body:**
```xml
<?xml version="1.0" encoding="utf-8"?>
<CardFormat xmlns:xsd="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" Version="1.0.0">
  <Name>MyCustomFormat</Name>
  <FormatLength>26</FormatLength>
  <FormatType>Wiegand</FormatType>
  <CodeFormatString />
  <Description>Custom 26-bit format</Description>
  <FormatFields>
    <WiegandField Order="1" Fixed="false">
      <Name>FacilityCode</Name>
      <ValueRepresentation>Decimal</ValueRepresentation>
      <Value />
      <MinRange />
      <MaxRange />
      <AcceptsRange>false</AcceptsRange>
      <Mask>2-9</Mask>
    </WiegandField>
    <WiegandField Order="2" Fixed="false">
      <Name>CardNumber</Name>
      <ValueRepresentation>Decimal</ValueRepresentation>
      <Value />
      <MinRange />
      <MaxRange />
      <AcceptsRange>false</AcceptsRange>
      <Mask>10-25</Mask>
    </WiegandField>
  </FormatFields>
  <ParityChecks />
</CardFormat>
```

Do not send a `CustomCardFormat` root. Use `CardFormat` as shown above.

> [!NOTE]
> Format names must be unique within the system.

After the call returns `Ok`, read the format back with `getByName/{name}` to obtain the assigned `Id` and `FormatID`. The create response itself does not return them.

**Response (success):**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

## Updating custom card formats

Custom card formats can be updated using ID, FormatID, or Name.

### PUT /customCardFormats/updateById/{id}

Updates a card format by its internal ID.

**Example:**
```http
PUT /customCardFormats/updateById/1104
Content-Type: text/plain
```

Send a full exported `CardFormat` XML document in the request body.

> [!IMPORTANT]
> The reliable update path is: export an existing format, edit the exported XML, then send that full document back to an `updateBy...` route. A shorter create-style XML body can be rejected with `The format name '{name}' already exists` even when the route target is the existing format.

### PUT /customCardFormats/updateByFormatId/{formatId}

Updates a card format by its FormatID (GUID).

**Example:**
```http
PUT /customCardFormats/updateByFormatId/dfeb4481-ddd0-49fd-96e9-c14392466ecc
```

The request body uses the same `CardFormat` XML structure as `updateById`.

### PUT /customCardFormats/updateByName/{name}

Updates a card format by its name.

**Example:**
```http
PUT /customCardFormats/updateByName/My Custom Format
```

The request body uses the same `CardFormat` XML structure as `updateById`.

**Response (success):**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

## Deleting custom card formats

Custom card formats can be deleted using ID, FormatID, or Name.

### DELETE /customCardFormats/deleteById/{id}

Deletes a card format by its internal ID.

**Example:**
```http
DELETE /customCardFormats/deleteById/1104
```

### DELETE /customCardFormats/deleteByFormatId/{formatId}

Deletes a card format by its FormatID (GUID).

**Example:**
```http
DELETE /customCardFormats/deleteByFormatId/dfeb4481-ddd0-49fd-96e9-c14392466ecc
```

### DELETE /customCardFormats/deleteByName/{name}

Deletes a card format by its name.

**Example:**
```http
DELETE /customCardFormats/deleteByName/My Custom Format
```

**Response (success):**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

> [!IMPORTANT]
> Deleting a card format converts existing credentials that use it to undecoded Wiegand. The raw bit data is preserved, but the field names and decoded values are lost. In the credential's `Format` object, `Type` becomes `UndecodedWiegand` and `FormatId` changes to the raw-format GUID `00000000-0000-0000-0000-000000000000`. The credential remains active. If you call `GetCredentialFormatId()` afterward, it can still return the deleted custom format GUID.

## Exporting custom card formats

Export card format definitions to XML files for backup or sharing.

Exported XML is also the safest starting point for update requests.

> [!IMPORTANT]
> Export operations write files **on the Web SDK server**, not the client machine. The file path in the request body must be accessible to the Web SDK service account on the server.

### POST /customCardFormats/exportById/{id}

Exports a card format to an XML file by its internal ID.

**Request body:** Server-side file path where XML should be saved.

**Example:**
```http
POST /customCardFormats/exportById/1104
Content-Type: text/plain

C:\ServerExports\MyCardFormat.xml
```

**Result:** Creates `C:\ServerExports\MyCardFormat.xml` **on the Web SDK server**.

### POST /customCardFormats/exportByFormatId/{formatId}

Exports a card format by its FormatID (GUID).

**Example:**
```http
POST /customCardFormats/exportByFormatId/dfeb4481-ddd0-49fd-96e9-c14392466ecc
Content-Type: text/plain

C:\ServerExports\MyCardFormat.xml
```

### POST /customCardFormats/exportByName/{name}

Exports a card format by its name.

**Example:**
```http
POST /customCardFormats/exportByName/My Custom Format
Content-Type: text/plain

C:\ServerExports\MyCardFormat.xml
```

**Response (success):**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

## Identifier types

Custom card formats support three types of identifiers:

1. **ID (int)** - Internal sequential identifier assigned by the system
2. **FormatID (GUID)** - Unique GUID identifier for the format
3. **Name (string)** - Human-readable format name

**Recommendation:** Use FormatID for programmatic access as it remains stable across systems. Use Name for user-friendly lookups.

## Error responses

**Format not found:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "Custom card format with Id: 9999 does not exist"
    }
  }
}
```

**Invalid ID:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidValue",
      "Message": "Invalid ID value: xyz passed"
    }
  }
}
```

**XML validation error:**
```json
{
  "Rsp": {
    "Status": "Fail",
    "Result": {
      "SdkErrorCode": "InvalidOperation",
      "Message": "There is an error in XML document (1, 2)."
    }
  }
}
```

## See also

- [Built-in Card Format GUIDs](web-sdk-reference#built-in-card-formats) - GUIDs for standard card formats (Wiegand 26, Corporate 1000, CSN 32, etc.)
- [Entity Operations](web-sdk-entity-operations) - General entity CRUD operations
- [Custom Fields](web-sdk-custom-fields) - Custom entity properties
