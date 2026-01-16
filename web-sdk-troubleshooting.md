# How to Resolve Common Web SDK Errors

## How to Fix Connection Refused Errors

If you cannot connect to the Web SDK server, verify these points in order:

1. **Verify the Web-based SDK role is running**

   * Open Config Tool → System → Roles
   * Confirm the Web-based SDK role is active and the server is reachable

2. **Confirm the server address and port**

   * The default port is **4590**
   * Check both the server address and port configuration

3. **Check firewall and network settings**

   * Ensure ports **4590** and **4591** are open
   * Confirm no firewall or network rule is blocking access

4. **Test DNS resolution**

   * If using a domain name, confirm it resolves correctly
   * If needed, connect directly using the server's IP address

---

## How to Fix HTTP 401 Unauthorized Errors

A 401 error means the Authorization header is missing or malformed.

**Problem**: Missing or malformed Authorization header

* Authorization header is not included in the request
* Authorization header does not start with "Basic "
* Base64 encoding is invalid

**Solution**:

1. Include the Authorization header in every request
2. Ensure the header starts with "Basic " followed by the encoded credentials
3. Check the Authorization header format:

   ```
   Authorization: Basic [Base64(username;applicationID:password)]
   ```

**Authentication format details:**

The Web SDK uses HTTP Basic Authentication with the Application ID included.

**Example**:

* Username: `apiuser`
* Application ID: `KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv`
* Password: `mypassword`
* Combined: `apiuser;KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv:mypassword`
* Base64 encode the combined string and use it in the Authorization header

---

## How to Fix HTTP 403 Forbidden Errors

A 403 error means authentication failed or access was denied. Common causes include invalid credentials, missing privileges, or a certificate mismatch.

### Verify credentials

**Problem**: Username or password is incorrect.

**Solution**:

1. Verify the username and password are correct
2. Ensure the account is a **Security Center local user** (Active Directory users cannot authenticate)
3. Confirm the Application ID matches your SDK certificate

**Requirements**:

* Security Center local user account
* "Log on using the SDK" privilege
* Valid SDK certificate with matching Application ID
* Certificate type must match the system environment

---

### Check user privileges

**Problem**: The account does not have the **Log on using the SDK** privilege.

**Solution**:

1. Open Config Tool and edit the user account
2. Grant **Log on using the SDK** privilege
3. Save the changes
4. Restart the Web-based SDK role

**How to restart the Web-based SDK role:**

* In Config Tool → System → Roles
* Right-click the Web-based SDK role
* Select **Maintenance → Deactivate**
* Wait a few seconds
* Right-click again and select **Maintenance → Activate**

Privilege changes will not take effect until the role has been restarted.

---

### Confirm the certificate type matches the system

**Problem**: The SDK certificate does not match the system environment.

* Development certificates work only with development systems
* Production certificates are required for demo and production systems

**Solution**: Verify that your certificate type matches your environment.

| System Type | Required Certificate         | Common Mistake                |
| ----------- | ---------------------------- | ----------------------------- |
| Development | Development certificate only | Using production certificate  |
| Demo        | Production certificate only  | Using development certificate |
| Production  | Production certificate only  | Using development certificate |

**Development Application ID**:

```
KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv
```

This Application ID works only with development systems. If used on demo or production, you will always get a 403 error.

To obtain a production certificate, request one through the Development Acceleration Program DAP.
[https://www.genetec.com/partners/sdk-dap](https://www.genetec.com/partners/sdk-dap)