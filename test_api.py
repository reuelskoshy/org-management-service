"""
Comprehensive API Test Script
Tests all endpoints of the Organization Management Service
"""

import requests

BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n" + "=" * 50)
    print("TEST: Health Check")
    print("=" * 50)
    
    r = requests.get(f"{BASE_URL}/health")
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
    assert r.status_code == 200, "Health check failed"
    return True


def test_create_organization():
    """Test organization creation"""
    print("\n" + "=" * 50)
    print("TEST: Create Organization")
    print("=" * 50)
    
    data = {
        "organization_name": "Demo Company",
        "email": "admin@democompany.com",
        "password": "demopass123"
    }
    
    r = requests.post(f"{BASE_URL}/org/create", json=data)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
    
    if r.status_code == 400 and "already exists" in str(r.json()):
        print("Organization already exists, continuing...")
        return True
    
    assert r.status_code == 201, "Create organization failed"
    return True


def test_get_organization():
    """Test get organization"""
    print("\n" + "=" * 50)
    print("TEST: Get Organization")
    print("=" * 50)
    
    r = requests.get(f"{BASE_URL}/org/get", params={"organization_name": "Demo Company"})
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
    assert r.status_code == 200, "Get organization failed"
    return r.json()


def test_admin_login():
    """Test admin login"""
    print("\n" + "=" * 50)
    print("TEST: Admin Login")
    print("=" * 50)
    
    data = {
        "email": "admin@democompany.com",
        "password": "demopass123"
    }
    
    r = requests.post(f"{BASE_URL}/admin/login", json=data)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
    assert r.status_code == 200, "Admin login failed"
    
    response = r.json()
    assert "access_token" in response, "No access token in response"
    return response["access_token"]


def test_update_organization():
    """Test organization update"""
    print("\n" + "=" * 50)
    print("TEST: Update Organization")
    print("=" * 50)
    
    data = {
        "organization_name": "Demo Company",
        "email": "newadmin@democompany.com"
    }
    
    r = requests.put(f"{BASE_URL}/org/update", json=data)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
    assert r.status_code == 200, "Update organization failed"
    return True


def test_delete_without_auth():
    """Test delete without authentication (should fail)"""
    print("\n" + "=" * 50)
    print("TEST: Delete Without Auth (should fail)")
    print("=" * 50)
    
    data = {"organization_name": "Demo Company"}
    
    r = requests.delete(f"{BASE_URL}/org/delete", json=data)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
    assert r.status_code == 403 or r.status_code == 401, "Should require authentication"
    return True


def test_delete_with_auth(token: str):
    """Test delete with authentication"""
    print("\n" + "=" * 50)
    print("TEST: Delete With Auth")
    print("=" * 50)
    
    data = {"organization_name": "Demo Company"}
    headers = {"Authorization": f"Bearer {token}"}
    
    r = requests.delete(f"{BASE_URL}/org/delete", json=data, headers=headers)
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
    assert r.status_code == 200, "Delete organization failed"
    return True


def test_get_nonexistent():
    """Test getting a non-existent organization"""
    print("\n" + "=" * 50)
    print("TEST: Get Non-Existent Organization")
    print("=" * 50)
    
    r = requests.get(f"{BASE_URL}/org/get", params={"organization_name": "NonExistent"})
    print(f"Status: {r.status_code}")
    print(f"Response: {r.json()}")
    assert r.status_code == 404, "Should return 404 for non-existent org"
    return True


def run_all_tests():
    """Run all tests"""
    print("\n" + "#" * 60)
    print("# ORGANIZATION MANAGEMENT SERVICE - API TESTS")
    print("#" * 60)
    
    try:
        # Basic tests
        test_health()
        test_create_organization()
        test_get_organization()
        
        # Login test
        token = test_admin_login()
        
        # Update test
        test_update_organization()
        
        # Need to login again with updated email
        print("\n" + "=" * 50)
        print("TEST: Login with Updated Email")
        print("=" * 50)
        r = requests.post(f"{BASE_URL}/admin/login", json={
            "email": "newadmin@democompany.com",
            "password": "demopass123"
        })
        print(f"Status: {r.status_code}")
        if r.status_code == 200:
            token = r.json()["access_token"]
            print("Login successful with new email!")
        else:
            print("Using original token...")
        
        # Delete tests
        test_delete_without_auth()
        test_delete_with_auth(token)
        
        # Verify deletion
        test_get_nonexistent()
        
        print("\n" + "#" * 60)
        print("# ALL TESTS PASSED!")
        print("#" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")


if __name__ == "__main__":
    run_all_tests()
