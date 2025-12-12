# Web SDK Documentation Validation Prompt

## Purpose

This prompt validates Web SDK documentation against the actual source code to ensure 100% technical accuracy. Use this prompt when reviewing or updating any `web-sdk-*.md` file in the DAP.wiki.

## Source Code Locations

```
Web SDK Source:     C:\Copilot\Source\SDK\Web\Server\
Platform SDK:       C:\Copilot\Source\SDK\
  - Entities:       C:\Copilot\Source\SDK\Entities\
  - Workflows:      C:\Copilot\Source\SDK\Workflows\
  - Queries:        C:\Copilot\Source\SDK\Queries\
  - Reports:        C:\Copilot\Source\SDK\Reports\
```

---

## Validation Instructions

You are validating the document: `[DOCUMENT_PATH]`

Perform the following validation steps systematically. For each claim in the document, provide evidence from source code.

---

## Phase 1: Endpoint Validation

### 1.1 HTTP Method Verification

For each endpoint mentioned (e.g., `/entity`, `/action`, `/alarm`, `/report`, `/incident`):

**Search pattern:**
```
Grep for: \[Http(Get|Post|Put|Delete).*"endpoint-name"
File: C:\Copilot\Source\SDK\Web\Server\RestServiceController.*.cs
Also check: C:\Copilot\Source\SDK\Web\Server\IRestService.cs
```

**Verify:**
- [ ] HTTP method matches documentation (GET vs POST vs PUT vs DELETE)
- [ ] URL template matches documentation
- [ ] Query parameter names match (`q=` vs other parameters)

**Report format:**
```
ENDPOINT: /action
DOCUMENTED: POST
ACTUAL: [HttpPost("action")] at RestServiceController.Action.cs:20
STATUS: ✅ ACCURATE / ❌ INACCURATE
```

### 1.2 Endpoint Behavior

For reflection-based endpoints (`q=` parameter), verify:
- [ ] Which SDK class/manager is invoked
- [ ] How the query string is parsed
- [ ] Transaction behavior (atomic or independent operations)

---

## Phase 2: Class and Interface Validation

### 2.1 Existence Check

For each class or interface name mentioned in the document:

**Search pattern:**
```
Grep for: (class|interface)\s+ClassName
Path: C:\Copilot\Source\SDK\
```

**Verify:**
- [ ] Class/interface exists in the codebase
- [ ] Namespace is correct (e.g., `Genetec.Sdk.Workflows` vs `Genetec.Sdk`)
- [ ] Visibility is public (not internal)

**Report format:**
```
CLASS: IAlarmManager
DOCUMENTED NAMESPACE: Genetec.Sdk
ACTUAL: Genetec.Sdk.Workflows.IAlarmManager (internal interface)
STATUS: ❌ INACCURATE - interface is internal, not public
FIX: Remove reference or change to public class AlarmManager
```

### 2.2 Visibility Check

**Search for internal/private modifiers:**
```
Grep for: internal\s+(class|interface)\s+ClassName
```

**Rule:** Documentation must NOT reference internal classes, interfaces, or methods. These are implementation details.

---

## Phase 3: Method Signature Validation

### 3.1 Method Existence

For each method name mentioned:

**Search pattern:**
```
Grep for: (public|void|bool|int|Guid).*MethodName\s*\(
Path: Relevant class file
```

**Verify:**
- [ ] Method exists
- [ ] Method is public
- [ ] Method name spelling is exact

### 3.2 Parameter Validation

For each documented method signature:

**Verify:**
- [ ] Parameter count matches
- [ ] Parameter names match
- [ ] Parameter types match
- [ ] Default values are documented correctly
- [ ] Return type matches

**Report format:**
```
METHOD: TriggerAlarm
DOCUMENTED: TriggerAlarm(alarmGuid, sourceEntityGuid)
ACTUAL: public void TriggerAlarm(Guid alarm, Guid sourceEntity, string comment = null)
         at IAlarmManager.cs:45
STATUS: ⚠️ PARTIAL - missing optional comment parameter
```

### 3.3 Overload Verification

If documentation shows one signature but multiple overloads exist:
- [ ] Document the most commonly used overload
- [ ] Note if other overloads exist that might be relevant

---

## Phase 4: Report and Query Validation

### 4.1 Report Type Verification

For each report type mentioned (e.g., `CardholderActivity`, `DoorActivity`):

**Search pattern:**
```
Grep for: ReportType\.ReportTypeName
Path: C:\Copilot\Source\SDK\Reports\ and C:\Copilot\Source\SDK\Queries\
```

**Verify:**
- [ ] Report type exists in ReportType enum
- [ ] Query class exists (e.g., `CardholderActivityQuery`)

### 4.2 Query Property Verification

For each filter/property mentioned for a report:

**Search in query class:**
```
Read: *Query.cs file for the report type
```

**Verify:**
- [ ] Property exists on the query class
- [ ] Property name is spelled correctly
- [ ] Property type matches documentation
- [ ] Property is settable (has public setter)

**Report format:**
```
REPORT: CardholderActivity
PROPERTY: Cardholders
DOCUMENTED TYPE: Collection of GUIDs
ACTUAL: public GuidList Cardholders { get; } at CardholderActivityQuery.cs:78
STATUS: ✅ ACCURATE
```

---

## Phase 5: Behavioral Claims Validation

### 5.1 Transaction Behavior

For claims about atomicity/transactions:

**Search pattern:**
```
Grep for: Transaction|BeginTransaction|CommitTransaction|Rollback
Path: RestServiceController.*.cs
```

**Verify:**
- [ ] Which endpoints use transactions
- [ ] Which endpoints do NOT use transactions
- [ ] Rollback behavior is accurately described

### 5.2 Escaping and Parsing

For claims about character escaping or query parsing:

**Key files to examine:**
```
RestSdkReflectorHelper.cs - SplitOverChar, CleanupBackSlashedChars, IsCharNotBackslashed
RestSdkReflector.cs - Query parsing logic
WebSdkRegex.cs - Regex patterns
```

**Verify:**
- [ ] Which characters require escaping
- [ ] How backslash escaping works
- [ ] URL encoding behavior
- [ ] Splitting logic (comma, parentheses, brackets)

### 5.3 Serialization Claims

For claims about JSON vs XML performance:

**Key file:**
```
SerializationManager.cs - MIME type handling
Mime.cs - Content type definitions
```

**Verify:**
- [ ] Default serialization format
- [ ] Accept header values and their mappings
- [ ] Any performance claims have basis in code

### 5.4 Custom Field Resolution

For claims about custom fields vs SDK properties:

**Key section in RestSdkReflector.cs:**
```
Search for: customField.*FirstOrDefault
```

**Verify:**
- [ ] Resolution order (custom fields first or SDK properties first)
- [ ] How conflicts are handled

---

## Phase 6: Entity Model Validation

### 6.1 Entity Property Verification

For each entity property mentioned (e.g., `Cardholder.FirstName`):

**Search pattern:**
```
Read: C:\Copilot\Source\SDK\Entities\[EntityType]\[EntityClass].cs
```

**Verify:**
- [ ] Property exists
- [ ] Property type matches documentation
- [ ] Property is public
- [ ] Property has getter (for reads)
- [ ] Property has setter (for writes, if documented as writable)

### 6.2 Entity Method Verification

For each entity method mentioned:

**Verify:**
- [ ] Method exists on the entity class
- [ ] Method signature matches
- [ ] Method is public

### 6.3 Collection Properties

For documented collection operations (`@`, `-`, `*`):

**Verify:**
- [ ] Collection property exists
- [ ] Collection type supports Add/Remove/Clear operations
- [ ] Collection is not read-only (if write operations documented)

---

## Phase 7: Code Example Validation

### 7.1 HTTP Request Examples

For each HTTP request example:
- [ ] HTTP method is correct
- [ ] URL path is correct
- [ ] Query parameter format is valid
- [ ] Parameter values use correct types

### 7.2 C# SDK Equivalent Examples

For each "SDK equivalent" code block:
- [ ] Class names exist
- [ ] Method names exist
- [ ] Method signatures match
- [ ] Namespace imports would be correct

---

## Phase 8: Documentation Guidelines Compliance

### 8.1 No Internal Implementation Details

**Verify document does NOT expose:**
- [ ] Internal class names
- [ ] Private methods
- [ ] Algorithm implementations
- [ ] Database schemas
- [ ] Internal communication protocols
- [ ] Security mechanisms internals

### 8.2 No Filler Sections

**Verify document does NOT contain standalone sections for:**
- [ ] "Best Practices" (integrate inline instead)
- [ ] "Troubleshooting" (integrate inline instead)
- [ ] "Tips and Tricks"
- [ ] "Common Pitfalls"
- [ ] "FAQ"
- [ ] Repetitive "Summary" sections

---

## Output Format

### Issue Report Template

For each issue found:

```markdown
## Issue #N: [Brief Description]

**Location:** [Document name, line number or section]

**Claim:** [What the document states]

**Evidence:** [Source code file:line showing actual behavior]

**Actual Behavior:** [What the code actually does]

**Severity:** CRITICAL / MAJOR / MINOR
- CRITICAL: Incorrect class/method names, wrong behavior
- MAJOR: Missing parameters, incorrect types
- MINOR: Spelling variations, missing optional details

**Fix:** [Specific correction to make]
```

### Summary Template

```markdown
## Validation Summary

**Document:** [filename]
**Date:** [date]

### Statistics
- Total claims verified: N
- Accurate: N (X%)
- Inaccurate: N (X%)
- Unverifiable: N (X%)

### Critical Issues
1. [Issue]
2. [Issue]

### Major Issues
1. [Issue]

### Minor Issues
1. [Issue]

### Changes Made
1. [Change description] - Line N
2. [Change description] - Line N
```

---

## Quick Reference: Key Source Files

| Validation Area | Primary Source Files |
|-----------------|---------------------|
| Endpoints | `RestServiceController.*.cs`, `IRestService.cs` |
| Query Parsing | `RestSdkReflector.cs`, `RestSdkReflectorHelper.cs` |
| Escaping | `RestSdkReflectorHelper.cs` (lines 84-98, 207-222, 344-361, 534-543) |
| Serialization | `SerializationManager.cs`, `Mime.cs` |
| Transactions | `RestServiceController.Entity.cs` |
| Entity Classes | `Source\SDK\Entities\**\*.cs` |
| Manager Classes | `Source\SDK\Workflows\**\*.cs` |
| Report Queries | `Source\SDK\Queries\**\*Query.cs` |
| Report Types | `Source\SDK\Reports\ReportType.cs` |
| Custom Fields | `Source\SDK\Entities\CustomFields\*.cs` |

---

## Execution Checklist

Before marking validation complete:

- [ ] All class/interface references verified
- [ ] All method signatures verified
- [ ] All HTTP endpoints verified
- [ ] All behavioral claims traced to source code
- [ ] All code examples validated
- [ ] No internal implementation details exposed
- [ ] No filler sections present
- [ ] All issues documented with source evidence
- [ ] All fixes applied to document
- [ ] Re-read document for consistency after fixes
