# The /customCardFormats endpoint

Custom card formats define how credential cards are read and decoded by card readers in Security Center. This guide covers retrieving, creating, updating, and deleting custom card format definitions.

> [!IMPORTANT]
> All `/customCardFormats` routes require the **General settings** privilege in the Access control task.

## What are custom card formats?

Custom card formats specify the structure and encoding of access control credentials (physical cards, fobs, or tags). They define:

- **Card bit length** - Total number of bits in the card data
- **Format fields** - Individual data fields within the card (facility code, card number, and other entities)
- **Parity checks** - Error detection mechanisms
- **Card type** - Technology type (Wiegand, and other entities)

Common use cases include:
- Supporting proprietary card formats from different manufacturers
- Defining site-specific card encoding schemes
- Configuring how facility codes and card numbers are extracted from raw card data

## Retrieving custom card formats

Use these endpoints when you need to inspect existing format definitions before reusing or updating them.

### Retrieve all formats

```http
GET /customCardFormats/all
```

The response is an array of format objects:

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

### Retrieve a format by identifier

A single format can be retrieved by its internal ID, its FormatID GUID, or its name. All three return the same format object as a single entry from `/all`.

By internal ID:

```http
GET /customCardFormats/getById/{id}
```

By FormatID GUID:

```http
GET /customCardFormats/getByFormatId/{formatId}
```

By name:

```http
GET /customCardFormats/getByName/{name}
```

> [!NOTE]
> URL-encode names with spaces (for example, `Demo%20Format%20With%20Fields_Imported`).

## Custom card format properties

Core properties:
- `Id` (int) - Internal identifier
- `FormatID` (GUID) - Unique format identifier
- `Name` (string) - Format name
- `Length` (int) - Total bit length of the card format
- `Type` (string) - Card technology type (for example, "Wiegand")
- `Description` (string) - Format description
- `FormatString` (string) - Optional format string representation

Properties returned for all format fields:

- `Name` (string): Field name
- `Order` (int): Display order
- `Fixed` (boolean): Whether the field has a fixed value
- `Representation` (string): Data representation
- `MaxValue` (string): Maximum field value
- `MaxValueIfItFits` (64-bit integer): Maximum numeric value when it fits in a signed 64-bit integer. For larger values, use `MaxValue`.
- `AcceptsRange` (boolean): Whether the field accepts value ranges
- `MinRange`, `MaxRange`: Range values
- `FixedValue`, `FieldFixedValue`: Fixed value

Properties returned for Wiegand fields:

- `FieldMask` (int array): Bit positions for the field
- `Mask` (string): Human-readable mask, such as `5-10`

Properties returned for sized ABA fields:

- `FieldLength` (int): Number of digits in the field

Properties returned for delimited ABA fields and ABA delimiters:

- `FieldDelimiter` (string): Field delimiter
- `MaxLength` (int): Maximum number of digits. An ABA delimiter returns `0`.

Parity checks:
- `Mask` (string) - Bit range for parity calculation
- `ParityPosition` (int) - Bit position of parity bit
- `Priority` (int) - Priority order for multiple parity checks
- `ParityType` (string) - "Even" or "Odd"

## Creating custom card formats

Create a new custom card format from a full `CardFormat` XML document:

```http
POST /customCardFormats/add
Content-Type: text/plain
```

The request body is the XML string containing the card format definition.

The XML must use a `CardFormat` document root. To build a valid request body, retrieve an existing custom card format, use its definition as a template, and serialize the resulting definition as `CardFormat` XML on the client.

When constructing Wiegand XML from a retrieved format, use these mappings:

| JSON property | XML |
|---|---|
| `Length` | `<FormatLength>` |
| `Type` | `<FormatType>` |
| `FormatString` | `<CodeFormatString>` |
| Field `Representation` | `<ValueRepresentation>` |
| Field `FieldFixedValue` | `<Value>` |
| Field `Order`, `Fixed` | Attributes on `<WiegandField>` |
| Parity `Priority`, `ParityType` | `Priority` and `Type` attributes on `<ParityCheck>` |
| Parity `ParityPosition` | `<ParityBit>` |

Send the request body as UTF-8 or plain ASCII text. A UTF-16 encoded body can fail with `There is an error in XML document (1, 1)`.

Set `<ValueRepresentation>` to `Decimal`, `Hexadecimal`, `PackedBCD`, or `UTF8`.

Minimal XML body:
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

To add even parity at bit 0 over bits 2-25, replace `<ParityChecks />` with:

```xml
<ParityChecks>
  <ParityCheck Priority="1" Type="Even">
    <Mask>2-25</Mask>
    <ParityBit>0</ParityBit>
  </ParityCheck>
</ParityChecks>
```

Bit positions start at 0. The mask identifies the bits used to calculate parity; `ParityBit` identifies the parity bit.

For an ABA format with an eight-digit card number, send this body to `POST /customCardFormats/add` with `Content-Type: text/plain`:

```xml
<CardFormat Version="1.0.0">
  <Name>MyABAFormat</Name>
  <FormatLength>32</FormatLength>
  <FormatType>ABA</FormatType>
  <FormatFields>
    <SizedABAField Order="1" Fixed="false">
      <Name>CardNumber</Name>
      <ValueRepresentation>Decimal</ValueRepresentation>
      <FieldLength>8</FieldLength>
    </SizedABAField>
  </FormatFields>
</CardFormat>
```

`FormatLength` specifies bits; `FieldLength` specifies digits.

> [!NOTE]
> Format names must be unique within the system.

After the call returns `Ok`, read the format back with `getByName/{name}` to obtain the assigned `Id` and `FormatID`. The create response itself does not return them.

Response (success):
```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

## Updating custom card formats

A custom card format can be updated by its internal ID, FormatID GUID, or name. Send a full `CardFormat` XML document as the request body in all three forms.

By internal ID:

```http
PUT /customCardFormats/updateById/{id}
Content-Type: text/plain
```

By FormatID GUID:

```http
PUT /customCardFormats/updateByFormatId/{formatId}
Content-Type: text/plain
```

By name:

```http
PUT /customCardFormats/updateByName/{name}
Content-Type: text/plain
```

> [!IMPORTANT]
> Include the existing `FormatID` from the GET response as `<FormatID>` in the update XML. The identifier in the request URL does not replace this element. Omitting it while keeping the existing format name causes a duplicate-name error.

A successful update returns:

```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

## Deleting custom card formats

A custom card format can be deleted by its internal ID, FormatID GUID, or name.

By internal ID:

```http
DELETE /customCardFormats/deleteById/{id}
```

By FormatID GUID:

```http
DELETE /customCardFormats/deleteByFormatId/{formatId}
```

By name:

```http
DELETE /customCardFormats/deleteByName/{name}
```

A successful deletion returns:

```json
{
  "Rsp": {
    "Status": "Ok"
  }
}
```

> [!IMPORTANT]
> Deleting a card format converts existing credentials that use it to undecoded Wiegand. The raw bit data is preserved, but the field names and decoded values are lost. In the credential's `Format` object, `Type` becomes `UndecodedWiegand` and `FormatId` changes to the raw-format GUID `00000000-0000-0000-0000-000000000000`. The credential remains active. If you call `GetCredentialFormatId()` afterward, it can still return the deleted custom format GUID.

## Identifier types

Custom card formats support three types of identifiers:

1. **ID (int)** - Internal sequential identifier assigned by the system
2. **FormatID (GUID)** - Unique GUID identifier for the format
3. **Name (string)** - Human-readable format name

Security Center generates a new `FormatID` when the creation XML does not include a `<FormatID>` element. To use the same identifier on another system, retrieve the assigned `FormatID`, then include it in the XML when you create the format on the other system. Use `Name` to find a format by its display name.

## Error responses

Format not found:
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

Invalid ID:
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

XML validation error:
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

- [Built-in card format identifiers](web-sdk-constants#built-in-card-format-identifiers): Well-known GUIDs, card format identifiers, and enumerations.
- [The /entity endpoint](web-sdk-entity-operations): The `/entity` endpoint and shared `q=` query syntax.
- [Working with custom fields](web-sdk-custom-fields): Custom entity properties.
