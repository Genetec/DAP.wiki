# Enrolling a video unit

The end-to-end workflow to add a new video unit (an IP camera, encoder, or video server) to a running archiver. After successful enrollment, the unit appears as a `VideoUnit` entity, its `Camera` entities are visible in the system, and the `EnrollmentStatusChanged` event is raised on `Engine.VideoUnitManager` with `EnrollmentResult.Added`.

## Prerequisites

- The Media SDK license option must be enabled on the system.
- The target `ArchiverRole` must be running.
- The logged-on user must hold the Add video units privilege.
- You must know the unit's manufacturer name, product type, address (IP or hostname), port, and login credentials.

## Procedure

1. Subscribe to the enrollment status event on `IVideoUnitManager` *before* sending the request. Only units enrolled by this session raise the event; subscribing afterward can miss the result.

   ```csharp
   engine.VideoUnitManager.EnrollmentStatusChanged += (sender, e) =>
   {
       Console.WriteLine($"Address: {e.Address}, result: {e.EnrollmentResult}");
       if (e.EnrollmentResult == EnrollmentResult.Added)
           Console.WriteLine($"Enrolled unit guid: {e.Unit}");
   };
   ```

2. Discover the product information for the target manufacturer. `FindProductsByManufacturer` returns a `VideoUnitProductInfo` for each product type the manufacturer reports; pick the one matching the physical hardware. Get valid manufacturer names from `engine.VideoUnitManager.Manufacturers`, and choose one from that collection before calling `FindProductsByManufacturer`. A name that is not in the collection produces no matching products, so `productInfo` ends up `null`.

   ```csharp
   VideoUnitProductInfo productInfo = engine.VideoUnitManager
       .FindProductsByManufacturer("Axis")
       .FirstOrDefault(p => p.ProductType == "M3045-V");
   ```

3. Build an `AddVideoUnitInfo` with the unit's address and credentials, then send the enrollment request to the archiver. Pass `useDefaultCredentials: false` when supplying an explicit username and password. The example uses `NetworkCredential.SecurePassword` to convert a plaintext password to a `SecureString`. `AddUnitResponse` reports whether the *request* itself was accepted; the actual enrollment outcome arrives later through the event.

   ```csharp
   var endpoint = new IPEndPoint(IPAddress.Parse("192.168.1.50"), 80);

   var unitInfo = new AddVideoUnitInfo(productInfo, endpoint, useDefaultCredentials: false)
   {
       UserName = "admin",
       Password = new NetworkCredential("", "admin-password").SecurePassword,
   };

   AddUnitResponse response = await engine.VideoUnitManager
       .AddVideoUnit(unitInfo, archiverRoleGuid);

   if (response.Error != Error.None)
       Console.WriteLine($"Request rejected: {response.Error}, missing: {response.MissingInformation}");
   ```

4. Wait until `EnrollmentStatusChanged` is raised with `EnrollmentResult.Added`. The event is also raised for progress, such as `EnrollmentResult.Connecting`, so wait for a terminal result rather than the first notification: `Added` is success, and values such as `BadLogin`, `LicenseError`, `Timeout`, `AlreadyAdded`, and `AlreadyExistingElsewhere` are terminal failures. Only after `Added` is the new `VideoUnit` reachable through `engine.GetEntity<VideoUnit>`.

## Variants

To attach the unit's cameras to a specific area on enrollment, use the `AddVideoUnit(AddVideoUnitInfo, Guid archiverRole, Guid area)` overload.

To remove a unit, call `engine.VideoUnitManager.DeleteVideoUnit(Guid unitGuid, bool deleteVideoArchives)`. Setting `deleteVideoArchives` to `false` converts the unit's cameras into ghost cameras and preserves the recorded archives; setting it to `true` deletes them along with the unit. The archiver hosting the unit must be running for the deletion to take effect. You can observe completion through the `UnitDeleted` event.

## See also

- [About cameras](platform-sdk-cameras): Camera and video unit configuration after enrollment.
- [About video](platform-sdk-video): The video hub.
- [Archiver and auxiliary archiver roles](platform-sdk-archiver-role): Archiver-side recording defaults the new unit's cameras inherit.
