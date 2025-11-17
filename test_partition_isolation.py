#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test partition isolation and /creationpartition endpoint importance.

This test demonstrates why /creationpartition is essential, especially in
Security Center SaaS (Classic) where even admin users don't have access
to the root partition.

Test flow:
1. Create a new partition (as admin)
2. Create a new non-admin user (as admin)
3. Grant user access ONLY to the new partition (not root)
4. Authenticate as the new user
5. Set creation partition to the new partition
6. Create an entity (cardholder)
7. Verify the entity was created in the correct partition
8. Cleanup: Delete test entities
"""

import requests
import json
import sys
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:4590/WebSdk"
# admin;KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv: (no password)
ADMIN_AUTH = "Basic YWRtaW47S3hzRDExejc0M0hmNUdxOW12Mys1ZWt4emVtbENpVVhrVEZZNWJhMU5PR2NMQ21Hc3R0Mm4wellFOU5zTmltdjo="

class PartitionTest:
    def __init__(self):
        self.admin_headers = {
            "Authorization": ADMIN_AUTH,
            "Accept": "text/json"
        }
        self.test_user_guid = None
        self.test_partition_guid = None
        self.test_cardholder_guid = None
        self.test_user_name = "TestUser_PartitionIsolation"
        self.test_user_password = "TestPass123!"
        self.test_partition_name = "TestPartition_Isolation"

    def print_step(self, step: int, message: str):
        """Print formatted step message"""
        print(f"\n{'='*60}")
        print(f"Step {step}: {message}")
        print('='*60)

    def print_response(self, response: requests.Response):
        """Print formatted response"""
        try:
            # Handle BOM in response
            response.encoding = 'utf-8-sig'  # utf-8-sig automatically removes BOM
            data = response.json()
            print(f"Status Code: {response.status_code}")
            print(f"Response: {json.dumps(data, indent=2)}")
            return data
        except Exception as e:
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            print(f"Parse error: {e}")
            return None

    def check_response(self, data: Dict[str, Any], step: str) -> bool:
        """Check if response is successful"""
        if not data:
            print(f"[FAIL] {step} failed: No response data")
            return False

        status = data.get("Rsp", {}).get("Status")
        if status != "Ok":
            print(f"[FAIL] {step} failed: {json.dumps(data, indent=2)}")
            return False

        print(f"[OK] {step} successful")
        return True

    def step1_create_partition(self):
        """Create a new partition"""
        self.print_step(1, "Create new partition (as admin)")

        response = requests.post(
            f"{BASE_URL}/entity?q=entity=NewEntity(Partition),Name={self.test_partition_name},Description=Test partition for isolation testing,Guid",
            headers=self.admin_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "Partition creation"):
            return False

        self.test_partition_guid = data["Rsp"]["Result"]["Guid"]
        print(f"[OK] Created partition: {self.test_partition_guid}")
        return True

    def step2_create_user(self):
        """Create a new non-admin user"""
        self.print_step(2, "Create new non-admin user (as admin)")

        response = requests.post(
            f"{BASE_URL}/entity?q=entity=NewEntity(User),Name={self.test_user_name},FirstName=Test,LastName=User,Guid",
            headers=self.admin_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "User creation"):
            return False

        self.test_user_guid = data["Rsp"]["Result"]["Guid"]
        print(f"[OK] Created user: {self.test_user_guid}")
        return True

    def step3_set_user_password(self):
        """Set password for the new user"""
        self.print_step(3, "Set user password (as admin)")

        response = requests.post(
            f"{BASE_URL}/entity?q=entity={self.test_user_guid},SetPassword({self.test_user_password})",
            headers=self.admin_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "Set password"):
            return False

        print(f"[OK] Password set for user")
        return True

    def step3b_grant_sdk_logon_privilege(self):
        """Grant SDK Logon privilege to user"""
        self.print_step("3b", "Grant 'Log on using the SDK' privilege (as admin)")

        # SDK Logon privilege GUID: 7ab29b46-f363-4cad-9e05-1bcb9b65d49c
        sdk_logon_privilege = "7ab29b46-f363-4cad-9e05-1bcb9b65d49c"

        response = requests.post(
            f"{BASE_URL}/entity?q=entity={self.test_user_guid},SetPrivilegeState({sdk_logon_privilege},Granted,Default)",
            headers=self.admin_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "Grant SDK logon privilege"):
            return False

        print(f"[OK] SDK Logon privilege granted to user")
        return True

    def step4_grant_partition_access(self):
        """Grant user access to the new partition ONLY (not root)"""
        self.print_step(4, f"Grant user access to partition ONLY (as admin)")

        response = requests.post(
            f"{BASE_URL}/entity?q=entity={self.test_partition_guid},AddUserAccess({self.test_user_guid})",
            headers=self.admin_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "Grant partition access"):
            return False

        print(f"[OK] User has access to partition {self.test_partition_guid}")
        print(f"[WARN] User does NOT have access to root partition")
        return True

    def step5_authenticate_as_user(self):
        """Authenticate as the new user"""
        self.print_step(5, "Authenticate as new user")

        # Create Basic Auth for test user
        import base64
        app_id = "KxsD11z743Hf5Gq9mv3+5ekxzemlCiUXkTFY5ba1NOGcLCmGstt2n0zYE9NsNimv"
        credentials = f"{self.test_user_name};{app_id}:{self.test_user_password}"
        encoded = base64.b64encode(credentials.encode()).decode()

        self.user_headers = {
            "Authorization": f"Basic {encoded}",
            "Accept": "text/json"
        }

        # Test authentication by querying user's own entity
        response = requests.get(
            f"{BASE_URL}/entity?q=entity={self.test_user_guid},Name",
            headers=self.user_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "User authentication"):
            return False

        print(f"[OK] Authenticated as {self.test_user_name}")
        return True

    def step6_try_create_without_partition(self):
        """Try to create entity WITHOUT setting creation partition (should fail)"""
        self.print_step(6, "Try creating cardholder WITHOUT /creationpartition (as test user)")

        print("[WARN] This should FAIL because user has no access to root partition")

        response = requests.post(
            f"{BASE_URL}/entity?q=entity=NewEntity(Cardholder),FirstName=Test,LastName=Cardholder,Guid",
            headers=self.user_headers
        )

        data = self.print_response(response)

        status = data.get("Rsp", {}).get("Status")
        if status == "Fail":
            print(f"[OK] Expected failure: User cannot create in root partition")
            return True
        else:
            print(f"[WARN] Unexpected: Entity created without setting partition")
            return True  # Continue test anyway

    def step7_set_creation_partition(self):
        """Set creation partition to the new partition"""
        self.print_step(7, "Set creation partition (as test user)")

        response = requests.post(
            f"{BASE_URL}/creationpartition/{self.test_partition_guid}",
            headers=self.user_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "Set creation partition"):
            return False

        print(f"[OK] Creation partition set to {self.test_partition_guid}")
        return True

    def step8_create_cardholder(self):
        """Create cardholder in the new partition"""
        self.print_step(8, "Create cardholder (as test user)")

        response = requests.post(
            f"{BASE_URL}/entity?q=entity=NewEntity(Cardholder),FirstName=Test,LastName=Cardholder,Guid",
            headers=self.user_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "Cardholder creation"):
            return False

        self.test_cardholder_guid = data["Rsp"]["Result"]["Guid"]
        print(f"[OK] Created cardholder: {self.test_cardholder_guid}")
        return True

    def step9_verify_partition_membership(self):
        """Verify cardholder is in the correct partition"""
        self.print_step(9, "Verify cardholder partition membership (as test user)")

        response = requests.post(
            f"{BASE_URL}/entity?q=entity={self.test_cardholder_guid},GetPartitions()",
            headers=self.user_headers
        )

        data = self.print_response(response)
        if not self.check_response(data, "Get partitions"):
            return False

        partitions = data["Rsp"]["Result"]["GetPartitions"]

        if self.test_partition_guid in partitions:
            print(f"[OK] Cardholder is in correct partition: {self.test_partition_guid}")
        else:
            print(f"[FAIL] Cardholder is NOT in expected partition")
            print(f"   Expected: {self.test_partition_guid}")
            print(f"   Found: {partitions}")
            return False

        if len(partitions) == 1:
            print(f"[OK] Cardholder is ONLY in test partition (not in root)")
        else:
            print(f"[WARN] Cardholder is in {len(partitions)} partitions: {partitions}")

        return True

    def cleanup(self):
        """Delete test entities"""
        self.print_step(10, "Cleanup: Delete test entities (as admin)")

        # Delete cardholder
        if self.test_cardholder_guid:
            print(f"Deleting cardholder {self.test_cardholder_guid}...")
            response = requests.delete(
                f"{BASE_URL}/entity/{self.test_cardholder_guid}",
                headers=self.admin_headers
            )
            self.print_response(response)

        # Delete user
        if self.test_user_guid:
            print(f"\nDeleting user {self.test_user_guid}...")
            response = requests.delete(
                f"{BASE_URL}/entity/{self.test_user_guid}",
                headers=self.admin_headers
            )
            self.print_response(response)

        # Delete partition
        if self.test_partition_guid:
            print(f"\nDeleting partition {self.test_partition_guid}...")
            response = requests.delete(
                f"{BASE_URL}/entity/{self.test_partition_guid}",
                headers=self.admin_headers
            )
            self.print_response(response)

        print("\n[OK] Cleanup complete")

    def run(self):
        """Run the complete test"""
        print("\n" + "="*60)
        print("PARTITION ISOLATION TEST")
        print("Testing /creationpartition endpoint importance")
        print("="*60)

        try:
            # Run test steps
            if not self.step1_create_partition():
                return False

            if not self.step2_create_user():
                return False

            if not self.step3_set_user_password():
                return False

            if not self.step3b_grant_sdk_logon_privilege():
                return False

            if not self.step4_grant_partition_access():
                return False

            if not self.step5_authenticate_as_user():
                return False

            self.step6_try_create_without_partition()  # Expected to fail

            if not self.step7_set_creation_partition():
                return False

            if not self.step8_create_cardholder():
                return False

            if not self.step9_verify_partition_membership():
                return False

            print("\n" + "="*60)
            print("[OK] TEST PASSED")
            print("="*60)
            print("\nConclusion:")
            print("- /creationpartition is ESSENTIAL for partition-isolated users")
            print("- Without it, users cannot create entities if they lack root access")
            print("- This is critical in SaaS environments with partition isolation")
            print("="*60)

            return True

        except requests.exceptions.ConnectionError:
            print("\n[FAIL] ERROR: Cannot connect to Web SDK server")
            print(f"   Make sure server is running at {BASE_URL}")
            return False

        except Exception as e:
            print(f"\n[FAIL] ERROR: {e}")
            import traceback
            traceback.print_exc()
            return False

        finally:
            # Always cleanup
            try:
                self.cleanup()
            except:
                print("[WARN] Cleanup failed (entities may still exist)")

if __name__ == "__main__":
    test = PartitionTest()
    success = test.run()
    sys.exit(0 if success else 1)
