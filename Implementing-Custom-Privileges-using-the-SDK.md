# Implementing Custom Privileges using the SDK

Privileges in Security Center are permissions that control what users can do and see in the system. They define everything from basic access to applications to specific actions like viewing video, operating doors, or modifying system settings. Administrators assign these privileges to users or user groups to enforce security policies and ensure people only access features relevant to their role.

Implementing custom privileges enables you to assign specific permissions to non-admin users, controlling their access to your custom features based on their assigned privileges.

Custom privileges can be used to control access to:

-   **Custom Entities** - View, modify, add, or delete custom entity types
-   **Custom Tasks** - Access to custom tasks
-   **Features** - Any custom functionality within your integration

## Implementing custom privileges

To implement custom privileges, you must:

 1. **Define privileges in an XML file**
 2. **Assign and check privileges**


### 1. Define privileges in an XML file

Create a file named `[YourAssemblyName].Privileges.xml` where `[YourAssemblyName]` matches either your Plugin (server module) or Workspace module (client module) DLL name without the .dll extension.

Security Center automatically discovers privilege files using this pattern:

-   Looks for files named `*.Privileges.xml`
-   Expects a corresponding `.dll` file with the same base name
-   If `MyIntegration.Privileges.xml` exists, Security Center looks for `MyIntegration.dll`
-   If the DLL doesn't exist, the privilege file is ignored

**Example**: If your DLL is `MyIntegration.dll`, create `MyIntegration.Privileges.xml`

#### XML Structure

```xml
<?xml version="1.0" encoding="utf-16"?>
<ModulePrivileges>
  <Resources fallbackLanguage="en">
    <Image name="CustomEntityIcon" type="Base64">iVBORw0KGgoAAAANSUhEUgAA...==</Image>
  </Resources>
  <Privileges>
    <!-- Custom Entity Privileges -->
    <Privilege id="{12345678-1234-1234-1234-123456789ABC}" parentId="{38ACC600-4A32-44ff-8DF5-0797D888930B}" type="Group" description="My Custom Entity" detail="Controls access to custom entity features" priority="1" image="CustomEntityIcon" />
    <Privilege id="{11111111-1111-1111-1111-111111111111}" parentId="{12345678-1234-1234-1234-123456789ABC}" type="Entity" description="View custom entity properties" detail="Allows users to view the configuration and properties of custom entities" priority="1" image="Eye" />
    <Privilege id="{22222222-2222-2222-2222-222222222222}" parentId="{11111111-1111-1111-1111-111111111111}" type="Entity" description="Modify custom entity properties" detail="Allows users to edit and update custom entity configurations" priority="2" image="Edit" />
    <Privilege id="{33333333-3333-3333-3333-333333333333}" parentId="{22222222-2222-2222-2222-222222222222}" type="Entity" description="Add custom entities" detail="Allows users to create new custom entities" priority="3" image="Add" />
    <Privilege id="{44444444-4444-4444-4444-444444444444}" parentId="{22222222-2222-2222-2222-222222222222}" type="Entity" description="Remove custom entities" detail="Allows users to delete existing custom entities" priority="4" image="Remove" />
    
    <!-- Task/Page Privileges -->
    <Privilege id="{87654321-1234-1234-1234-123456789ABC}" parentId="{38ACC600-4A32-44ff-8DF5-0797D888930B}" type="Group" description="Custom Tasks" detail="Access to custom task functionality" priority="2" />
    <Privilege id="{77777777-7777-7777-7777-777777777777}" parentId="{87654321-1234-1234-1234-123456789ABC}" type="Task" description="Access custom report" detail="Allows users to view and generate custom reports" priority="1">
      <Description language="fr" type="Embedded">Accès au rapport personnalisé</Description>
    </Privilege>
    <Privilege id="{88888888-8888-8888-8888-888888888888}" parentId="{87654321-1234-1234-1234-123456789ABC}" type="Task" description="Access configuration page" detail="Allows users to access the custom configuration interface" priority="2" />
  </Privileges>
</ModulePrivileges>
```

All privileges are defined using `<Privilege>` elements with the following attributes:

-   `id`: Unique GUID for the privilege
-   `description`: Short description text shown in privilege lists
-   `detail`: Optional detailed description shown as a tooltip (more explanatory than description)
-   `type`: Privilege type (see Privilege Types below)
-   `parentId`: Parent privilege GUID (creates hierarchy)
-   `priority`: Number used to sort items under the same parent (privileges with the same priority are sorted alphabetically)
-   `image`: Icon name referencing custom images or built-in icons
-   `hierarchical`: Optional boolean for entity privileges that apply to hierarchical entities
-   `hidden`: Optional boolean to hide privileges from the UI

#### Priority Behavior

Privileges are sorted using this logic:

1.  **Priority first**: Lower numbers appear first (priority 1 before priority 2)
2.  **Alphabetical second**: When privileges are equal, privileges are sorted alphabetically by description
3.  **Special handling**: Fallback privileges always appear last, regardless of priority

#### Privilege Types

-   **Group**: A container for organizing related privileges. Groups cannot be used for actual permission checking, they only help organize privileges in the Config Tool interface.
    
-   **Task**: A permission for general functionality like viewing reports or accessing configuration pages. These permissions apply system-wide.
    
-   **Entity**: A permission for specific entity operations like viewing, modifying, adding, or deleting particular types of entities (cameras, doors, custom entities, etc.).
    

#### Custom Images

Security Center supports two types of images for privileges:

**Built-in Icons** (recommended for common operations):

```xml
<Privilege id="{22222222-2222-2222-2222-222222222222}" ... image="Edit" />
<Privilege id="{33333333-3333-3333-3333-333333333333}" ... image="Add" />
<Privilege id="{44444444-4444-4444-4444-444444444444}" ... image="Remove" />
```

**Custom Base64 Images**:

```xml
<Resources fallbackLanguage="en">
  <Image name="CustomEntityIcon" type="Base64">iVBORw0KGgoAAAANSUhIfzAAAAdgAAAHY...==</Image>
  <Image name="TaskIcon" type="Base64">iVBORw0KGgoAAAAXBIWXEAmpwYUk0AAlA...==</Image>
</Resources>
```

Reference these images using the `image` attribute:

```xml
<Privilege id="{12345678-1234-1234-1234-123456789ABC}" ... image="CustomEntityIcon" />
```

#### Image Handling Details

-   **Built-in icons**: Reference directly by name (Edit, Add, Remove, etc.). No Resources section needed
-   **Custom images**: Define in Resources section with `type="Base64"`, then reference by name
-   **Fallback behavior**: If an image can't be found, Security Center uses a default privilege icon
-   **Image types supported**: The system can handle both approaches in the same XML file

#### Multi-Language Support

Add translated descriptions for international deployments:

```xml
<Privilege id="{12345678-1234-1234-1234-123456789ABC}" parentId="{38ACC600-4A32-44ff-8DF5-0797D888930B}" type="Task" description="English Description">
  <Description language="fr" type="Embedded">Description française</Description>
  <Description language="es" type="Embedded">Descripción en español</Description>
</Privilege>
```

### 2. Assign and check privileges

To check if a user has a specific privilege, you use the `SecurityManager.IsPrivilegeGranted()` method. How you access SecurityManager depends on where you're writing your code:

**In PageDescriptor subclasses:**

```csharp
public override bool HasPrivilege()
{
    // m_sdk is a protected field inherited from PageDescriptor
    return m_sdk.SecurityManager.IsPrivilegeGranted(myPrivilege);
}
```

**In other Workspace SDK classes:**

```csharp
 Workspace.Sdk.SecurityManager.IsPrivilegeGranted(myPrivilege);
```

To check privileges, you need to create `SdkPrivilege` objects using the same GUIDs from your XML file:

```csharp
public static class MyCustomEntityPrivileges
{
    // These GUIDs must match exactly what's in your XML file
    public static SdkPrivilege View { get; } = new(new Guid("11111111-1111-1111-1111-111111111111"));
    public static SdkPrivilege Modify { get; } = new(new Guid("22222222-2222-2222-2222-222222222222"));
    public static SdkPrivilege Add { get; } = new(new Guid("33333333-3333-3333-3333-333333333333"));
    public static SdkPrivilege Delete { get; } = new(new Guid("44444444-4444-4444-4444-444444444444"));
}
```

#### Custom Entities

Assign the view, modify, add, and delete privileges through `CustomEntityTypeDescriptor`:

```csharp
  private void CreateDeviceCustomEntity()
  {
      var config = (SystemConfiguration)Workspace.Sdk.GetEntity(SystemConfiguration.SystemConfigurationGuid);

      var capabilities = CustomEntityTypeCapabilities.CanBeFederated |
                         CustomEntityTypeCapabilities.IsVisible |
                         CustomEntityTypeCapabilities.MaintenanceMode |
                         CustomEntityTypeCapabilities.CreateDelete |
                         CustomEntityTypeCapabilities.MapSupport;

      var descriptor = new CustomEntityTypeDescriptor(AedUnitCustomEntityType.Id, Resources.CustomEntityTypeName,
          capabilities, new Version(1, 0))
      {
          ViewPrivilege = AedUnitCustomPrivilege.View,
          ModifyPrivilege = AedUnitCustomPrivilege.Modify,
          AddPrivilege = AedUnitCustomPrivilege.Add,
          DeletePrivilege = AedUnitCustomPrivilege.Delete,
      };

      config.AddOrUpdateCustomEntityType(descriptor);
  }
```

**💡 Tip: How to get the GUID of built-in system privileges **

To find parent privilege GUIDs for your custom privileges:

1.  Open Config Tool
2.  Navigate to **System** > **Users and User Groups** > **Privileges**
3.  Press **Ctrl+Shift+G** to show GUIDs


## Deploy the XML File

#### For Workspace Modules (client module)

-   **Alongside your workspace module DLL** (on client machines)
-   **In the Security Center installation directory** (on server machine and failover servers): `C:\Program Files (x86)\Genetec Security Center X.Y\`

#### For Plugins (server module)

-   **Alongside your plugin DLL** (where the plugin runs)

## Testing and Verification

### 1. Verify Privilege Loading

1.  Open Config Tool
2.  Navigate to **System** > **Users and User Groups**
3.  Select a user or user group
4.  Click **Privileges** tab
5.  Verify your custom privileges appear under the appropriate group

### 2. Test Privilege Functionality

1.  Create a test user without admin privileges
2.  Assign specific custom privileges to the user
3.  Log in as the test user
4.  Verify the user can only perform actions for which they have privileges.

### 3. Check Feature Visibility

1.  Users should only see the properties of custom entities if they have the View privilege
2.  Tasks and pages should only appear if users have the corresponding task privileges
3.  Users without specific privileges should not see related UI elements

## Troubleshooting

### Privileges Not Appearing in Config Tool

**Possible Causes:**

-   XML file not in the correct location
-   Incorrect file naming
-   XML syntax errors
-   Genetec Server not restarted
-   GUID conflicts

**Solutions:**

1.  Verify the XML file is deployed to the correct locations
2.  Check file naming matches assembly name exactly
3.  Validate XML syntax.
4.  Restart the Genetec Server service
5.  Ensure unique GUIDs for all privileges

### Privileges Appear But Don't Work

**Possible Causes:**

-   GUID mismatch between XML and code
-   Feature associations not implemented correctly
-   Privilege hierarchy issues

**Solutions:**

1.  Verify all GUIDs match exactly between XML and code
2.  Confirm all features properly check the privilege using appropriate methods
3.  Check privilege parent relationships in XML