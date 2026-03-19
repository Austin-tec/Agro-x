#!/usr/bin/env python3
"""
Test script for AgroX Backend API
Tests all main endpoints and functionalities
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def test_header(title):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}{title}{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")

def test_pass(msg):
    print(f"{Colors.GREEN}✓ PASS:{Colors.END} {msg}")

def test_fail(msg):
    print(f"{Colors.RED}✗ FAIL:{Colors.END} {msg}")

def test_info(msg):
    print(f"{Colors.YELLOW}ℹ INFO:{Colors.END} {msg}")

def test_health():
    """Test health check endpoint"""
    test_header("Testing Health Check")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        if response.status_code == 200:
            data = response.json()
            test_pass(f"Server is healthy: {data}")
            return True
        else:
            test_fail(f"Unexpected status code: {response.status_code}")
            return False
    except Exception as e:
        test_fail(f"Cannot connect to server: {str(e)}")
        test_info("Make sure Flask server is running: python app.py")
        return False

def test_waitlist_registration():
    """Test waitlist registration"""
    test_header("Testing Waitlist Registration")
    
    test_data = {
        "email": f"test_{datetime.now().timestamp()}@agrox.test",
        "first_name": "Test",
        "last_name": "User",
        "phone": "+1234567890",
        "user_type": "farmer",
        "location": "Test Location",
        "business_name": "Test Farm",
        "farm_size": "50 acres",
        "newsletter": True
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/waitlist/register",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 201:
            data = response.json()
            test_pass(f"Waitlist registration successful!")
            test_info(f"Email: {test_data['email']}")
            test_info(f"Position: {data.get('position')}")
            test_info(f"Status: {data.get('status')}")
            return test_data['email'], data.get('position')
        elif response.status_code == 409:
            test_info("Email already in waitlist")
            return test_data['email'], None
        else:
            test_fail(f"Status {response.status_code}: {response.text}")
            return None, None
    except Exception as e:
        test_fail(f"Error: {str(e)}")
        return None, None

def test_check_waitlist(email):
    """Test checking waitlist status"""
    test_header("Testing Waitlist Status Check")
    
    if not email:
        test_info("Skipping - no email to check")
        return False
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/waitlist/check/{email}"
        )
        
        if response.status_code == 200:
            data = response.json()
            test_pass("Waitlist status check successful!")
            test_info(f"Position: {data.get('position')}")
            test_info(f"Status: {data.get('status')}")
            test_info(f"Total in waitlist: {data.get('total_in_waitlist')}")
            test_info(f"Ahead of you: {data.get('total_ahead')}")
            return True
        elif response.status_code == 404:
            test_fail("Email not found in waitlist")
            return False
        else:
            test_fail(f"Status {response.status_code}: {response.text}")
            return False
    except Exception as e:
        test_fail(f"Error: {str(e)}")
        return False

def test_waitlist_stats():
    """Test getting waitlist statistics"""
    test_header("Testing Waitlist Statistics")
    
    try:
        response = requests.get(f"{BASE_URL}/api/waitlist/stats")
        
        if response.status_code == 200:
            data = response.json()
            test_pass("Waitlist stats retrieved successfully!")
            test_info(f"Total in waitlist: {data.get('total_waitlist')}")
            test_info(f"Pending: {data.get('pending')}")
            test_info(f"Approved: {data.get('approved')}")
            test_info(f"Registered: {data.get('registered')}")
            if data.get('user_type_breakdown'):
                test_info(f"User types: {data.get('user_type_breakdown')}")
            return True
        else:
            test_fail(f"Status {response.status_code}: {response.text}")
            return False
    except Exception as e:
        test_fail(f"Error: {str(e)}")
        return False

def test_launch_settings():
    """Test getting launch settings"""
    test_header("Testing Launch Settings")
    
    try:
        response = requests.get(f"{BASE_URL}/api/admin/launch-settings")
        
        if response.status_code == 200:
            data = response.json()
            test_pass("Launch settings retrieved successfully!")
            test_info(f"Is launched: {data.get('is_launched')}")
            test_info(f"Allow registration: {data.get('allow_registration')}")
            if data.get('launch_date'):
                test_info(f"Launch date: {data.get('launch_date')}")
            return True
        else:
            test_fail(f"Status {response.status_code}: {response.text}")
            return False
    except Exception as e:
        test_fail(f"Error: {str(e)}")
        return False

def test_user_registration():
    """Test user registration (should fail if not launched)"""
    test_header("Testing User Registration")
    
    test_data = {
        "email": f"register_{datetime.now().timestamp()}@agrox.test",
        "password": "TestPass123!",
        "first_name": "Register",
        "last_name": "Test",
        "user_type": "farmer",
        "phone": "+1234567890"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/register",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 201:
            data = response.json()
            test_pass("User registration successful!")
            test_info(f"User ID: {data.get('user', {}).get('id')}")
            test_info(f"Token received: {len(data.get('token', '')) > 0}")
            return test_data['email'], data.get('token')
        elif response.status_code == 403:
            test_info("Registration blocked (app not launched) - This is expected!")
            test_info(f"Message: {response.json().get('error')}")
            return None, None
        else:
            test_fail(f"Status {response.status_code}: {response.text}")
            return None, None
    except Exception as e:
        test_fail(f"Error: {str(e)}")
        return None, None

def test_user_login(email, password):
    """Test user login"""
    test_header("Testing User Login")
    
    if not email:
        test_info("Skipping - no user to login")
        return None
    
    test_data = {
        "email": email,
        "password": password
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            test_pass("Login successful!")
            test_info(f"User: {data.get('user', {}).get('first_name')} {data.get('user', {}).get('last_name')}")
            test_info(f"Token received: {len(data.get('token', '')) > 0}")
            return data.get('token')
        elif response.status_code == 401:
            test_fail("Invalid credentials")
            return None
        else:
            test_fail(f"Status {response.status_code}: {response.text}")
            return None
    except Exception as e:
        test_fail(f"Error: {str(e)}")
        return None

def test_get_current_user(token):
    """Test getting current user info"""
    test_header("Testing Get Current User")
    
    if not token:
        test_info("Skipping - no token available")
        return False
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            test_pass("Current user retrieved successfully!")
            test_info(f"Email: {data.get('email')}")
            test_info(f"User Type: {data.get('user_type')}")
            return True
        else:
            test_fail(f"Status {response.status_code}: {response.text}")
            return False
    except Exception as e:
        test_fail(f"Error: {str(e)}")
        return False

def test_invalid_email():
    """Test with invalid email"""
    test_header("Testing Invalid Email Validation")
    
    test_data = {
        "email": "not-an-email",
        "first_name": "Test",
        "user_type": "farmer"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/waitlist/register",
            json=test_data
        )
        
        if response.status_code == 400:
            test_pass("Invalid email correctly rejected!")
            test_info(f"Error message: {response.json().get('error')}")
            return True
        else:
            test_fail(f"Should have rejected invalid email")
            return False
    except Exception as e:
        test_fail(f"Error: {str(e)}")
        return False

def main():
    """Run all tests"""
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}AgroX Backend API Test Suite{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"Testing: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if server is running
    if not test_health():
        print(f"\n{Colors.RED}Cannot connect to server. Exiting.{Colors.END}")
        return
    
    # Run tests
    email, position = test_waitlist_registration()
    test_check_waitlist(email)
    test_waitlist_stats()
    test_launch_settings()
    test_invalid_email()
    
    # User registration tests
    reg_email, token = test_user_registration()
    if token:
        test_get_current_user(token)
    else:
        test_user_login(email, "TestPass123!")
    
    # Summary
    test_header("Test Summary")
    print(f"{Colors.GREEN}All available tests completed!{Colors.END}")
    print(f"\nNext steps:")
    print(f"1. Check Flask console for any errors")
    print(f"2. Verify email configuration in .env")
    print(f"3. Test email sending by registering to waitlist")
    print(f"4. Access admin panel: file:///[path]/Template/admin-launch-panel.html")
    print(f"5. Click 'Launch' to enable full registration")

if __name__ == "__main__":
    main()
