import urllib.request
import json
import urllib.error
import random

base_url = "http://127.0.0.1:8088/accounts/api/auth/signup/"

def get_random_string(length=8):
    return ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=length))

def test_signup(name, email, user_type, role=None, expected_status=201):
    payload = {
        "name": name,
        "email": email,
        "password": "password123",
        "user_type": user_type
    }
    if role:
        payload["role"] = role
    
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(base_url, data=data, headers={'Content-Type': 'application/json'})
    
    print(f"\nTesting {user_type} (Role: {role})...")
    try:
        with urllib.request.urlopen(req) as response:
            status = response.getcode()
            body = response.read().decode('utf-8')
            print(f"Status: {status}")
            print(f"Response: {body}")
            if status == expected_status:
                print("PASS")
            else:
                print(f"FAIL: Expected {expected_status}, got {status}")
    except urllib.error.HTTPError as e:
        print(f"Status: {e.code}")
        print(f"Response: {e.read().decode('utf-8')}")
        if e.code == expected_status:
            print("PASS")
        else:
            print(f"FAIL: Expected {expected_status}, got {e.code}")
    except Exception as e:
        print(f"Request failed: {e}")

print("--- Starting Verification ---")
suffix = get_random_string()
test_signup("Test Staff Role", f"staff_role_{suffix}@test.com", "staff", "maths", 201)
test_signup("Test Staff No Role", f"staff_norole_{suffix}@test.com", "staff", None, 400)
