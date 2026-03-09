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

### POST /customCardFormats/add

Creates a new custom card format from XML definition.

**Request body:** XML string or file path containing the card format definition.

**Example:**
```http
POST /customCardFormats/add
Content-Type: text/plain

<?xml version="1.0"?>
<CustomCardFormat xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema">
  <Name>My Custom Format</Name>
  <Length>26</Length>
  <Type>Wiegand</Type>
  <Description>Standard 26-bit Wiegand</Description>
  <FormatFields>
    <FormatField>
      <Name>Facility Code</Name>
      <Mask>1-8</Mask>
      <Representation>Decimal</Representation>
      <Order>1</Order>
    </FormatField>
    <FormatField>
      <Name>Card Number</Name>
      <Mask>9-24</Mask>
      <Representation>Decimal</Representation>
      <Order>2</Order>
    </FormatField>
  </FormatFields>
  <ParityChecks>
    <ParityCheck>
      <Mask>1-13</Mask>
      <ParityPosition>0</ParityPosition>
      <Priority>1</Priority>
      <ParityType>Even</ParityType>
    </ParityCheck>
    <ParityCheck>
      <Mask>14-24</Mask>
      <ParityPosition>25</ParityPosition>
      <Priority>2</Priority>
      <ParityType>Odd</ParityType>
    </ParityCheck>
  </ParityChecks>
</CustomCardFormat>
```

**Response (success):**
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

**Alternative:** Provide a file path in the request body. If the path exists, the XML will be read from the file.

## Updating custom card formats

Custom card formats can be updated using ID, FormatID, or Name.

### PUT /customCardFormats/updateById/{id}

Updates a card format by its internal ID.

**Example:**
```http
PUT /customCardFormats/updateById/1104
Content-Type: text/plain

<?xml version="1.0"?>
<CustomCardFormat>
  ...updated XML definition...
</CustomCardFormat>
```

### PUT /customCardFormats/updateByFormatId/{formatId}

Updates a card format by its FormatID (GUID).

**Example:**
```http
PUT /customCardFormats/updateByFormatId/dfeb4481-ddd0-49fd-96e9-c14392466ecc
```

### PUT /customCardFormats/updateByName/{name}

Updates a card format by its name.

**Example:**
```http
PUT /customCardFormats/updateByName/My Custom Format
```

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
> Deleting a card format may affect existing credentials that use it.

## Exporting custom card formats

Export card format definitions to XML files for backup or sharing.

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

### Export use cases

**When export is useful:**
- Running Web SDK locally or with server file access
- Using UNC network paths accessible to both client and server (e.g., `\\SharedServer\Exports\format.xml`)
- Server-side automation scripts with file system access
- Administrative tools running on the Web SDK server

**Alternative approach for client-side export:**
1. Use `GET /customCardFormats/getById/{id}` to retrieve the format as JSON
2. Convert the JSON structure to XML format client-side
3. Save the XML file locally on the client machine

This approach gives you the format definition without requiring server file system access.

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
      "Message": "Card format not found"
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
      "Message": "Format validation failed: ..."
    }
  }
}
```

## Limitations and important notes

1. **XML format required for create/update**
   - Card formats must be provided as XML strings or XML file paths
   - JSON format is not supported for creating or updating formats

2. **Server-side file paths for export**
   - Export operations write files **on the Web SDK server**, not the client machine
   - File paths must be accessible to the Web SDK service account on the server
   - For client-side export, use GET endpoint and convert JSON to XML client-side
   - UNC network paths can be used if accessible to both client and server

3. **Format validation**
   - Card formats are validated when created or updated
   - Invalid bit masks, parity configurations, or field definitions will be rejected

4. **Credential dependencies**
   - Deleting a format may affect existing credentials
   - Consider checking credential usage before deletion

5. **Name uniqueness**
   - Format names must be unique within the system
   - Use URL encoding for names with spaces or special characters

## See also

- [Built-in Card Format GUIDs](web-sdk-reference#built-in-card-formats) - GUIDs for standard card formats (Wiegand 26, Corporate 1000, CSN 32, etc.)
- [Entity Operations](web-sdk-entity-operations) - General entity CRUD operations
- [Custom Fields](web-sdk-custom-fields) - Custom entity properties
