import requests
import sys
from datetime import datetime
import json

class MongoContactViewerTester:
    def __init__(self, base_url="https://mongo-explorer-2.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.contact_ids = []

    def run_test(self, name, method, endpoint, expected_status, data=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)

            print(f"Response Status: {response.status_code}")
            
            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return success, response_data
                except:
                    return success, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"Error details: {error_detail}")
                except:
                    print(f"Response text: {response.text}")
                return False, {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timeout")
            return False, {}
        except requests.exceptions.ConnectionError:
            print(f"❌ Failed - Connection error")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "api/",
            200
        )
        if success:
            print(f"Root response: {response}")
        return success

    def test_get_all_contacts(self):
        """Test getting all contacts from MongoDB"""
        success, response = self.run_test(
            "Get All Contacts",
            "GET",
            "api/contacts",
            200
        )
        if success:
            contacts = response
            print(f"Found {len(contacts)} contacts")
            
            # Store contact IDs for individual testing
            self.contact_ids = [contact.get('id') for contact in contacts if contact.get('id')]
            print(f"Contact IDs: {self.contact_ids}")
            
            # Validate contact structure
            if contacts:
                first_contact = contacts[0]
                required_fields = ['id', 'name', 'email', 'company', 'project', 'message', 'budget', 'status', 'created_at', 'updated_at']
                missing_fields = [field for field in required_fields if field not in first_contact]
                
                if missing_fields:
                    print(f"⚠️  Missing fields in contact: {missing_fields}")
                else:
                    print("✅ All required fields present in contacts")
                    
                # Print sample contact for verification
                print(f"Sample contact: {json.dumps(first_contact, indent=2, default=str)}")
            
            return len(contacts) == 6  # Expected 6 contacts as mentioned
        return False

    def test_get_individual_contacts(self):
        """Test getting individual contacts by ID"""
        if not self.contact_ids:
            print("❌ No contact IDs available for individual testing")
            return False
        
        success_count = 0
        for contact_id in self.contact_ids[:3]:  # Test first 3 contacts
            success, response = self.run_test(
                f"Get Contact {contact_id}",
                "GET",
                f"api/contacts/{contact_id}",
                200
            )
            if success:
                success_count += 1
                print(f"Retrieved contact: {response.get('name', 'Unknown')}")
        
        return success_count == len(self.contact_ids[:3])

    def test_invalid_contact_id(self):
        """Test error handling for invalid contact ID"""
        success, response = self.run_test(
            "Invalid Contact ID",
            "GET",
            "api/contacts/invalid-id-12345",
            404
        )
        if success:
            print("✅ Proper 404 error handling for invalid contact ID")
        return success

    def test_mongodb_connection(self):
        """Test if MongoDB connection is working by checking if we get data"""
        success, response = self.run_test(
            "MongoDB Connection Test",
            "GET",
            "api/contacts",
            200
        )
        if success and isinstance(response, list) and len(response) > 0:
            print("✅ MongoDB connection working - data retrieved successfully")
            return True
        else:
            print("❌ MongoDB connection issue - no data retrieved")
            return False

def main():
    print("🚀 Starting MongoDB Contact Viewer API Tests")
    print("=" * 60)
    
    tester = MongoContactViewerTester()
    
    # Test sequence
    tests = [
        ("Root Endpoint", tester.test_root_endpoint),
        ("MongoDB Connection", tester.test_mongodb_connection),
        ("Get All Contacts", tester.test_get_all_contacts),
        ("Get Individual Contacts", tester.test_get_individual_contacts),
        ("Invalid Contact ID Error Handling", tester.test_invalid_contact_id),
    ]
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            if not result:
                print(f"⚠️  {test_name} had issues")
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
    
    # Print final results
    print(f"\n{'='*60}")
    print(f"📊 FINAL RESULTS")
    print(f"Tests passed: {tester.tests_passed}/{tester.tests_run}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%" if tester.tests_run > 0 else "No tests run")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All backend tests passed!")
        return 0
    else:
        print("⚠️  Some backend tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())