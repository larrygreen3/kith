import requests
import time
import os

BASE_URL = "http://localhost:8000"
USER_EMAIL = f"test_{int(time.time())}@example.com"
PASSWORD = "password123"

def run_test():
    session = requests.Session()

    # 1. Register/Login
    print("Testing Auth...")
    # Try to login first (might fail if user doesn't exist)
    login_data = {"username": USER_EMAIL, "password": PASSWORD}
    res = session.post(f"{BASE_URL}/token", data=login_data)
    
    if res.status_code != 200:
        # Register
        print("Registering user...")
        res = session.post(f"{BASE_URL}/users/", json={"email": USER_EMAIL, "password": PASSWORD})
        assert res.status_code == 200, f"Register failed: {res.text}"
        # Login again
        res = session.post(f"{BASE_URL}/token", data=login_data)
        assert res.status_code == 200, f"Login failed: {res.text}"

    token = res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    session.headers.update(headers)
    print("Auth OK")

    # 2. Create Contact with new fields
    print("Testing Create Contact...")
    contact_data = {
        "first_name": "Test",
        "last_name": "Person",
        "email": "test@person.com",
        "company": "TestCorp",
        "job_title": "Tester",
        "cadence": 14
    }
    res = session.post(f"{BASE_URL}/contacts/", json=contact_data)
    assert res.status_code == 200, f"Create contact failed: {res.text}"
    contact = res.json()
    contact_id = contact["id"]
    assert contact["company"] == "TestCorp"
    print("Create Contact OK")

    # 3. Search Contact
    print("Testing Search...")
    res = session.get(f"{BASE_URL}/contacts/?q=TestCorp")
    assert res.status_code == 200
    results = res.json()
    assert len(results) > 0
    assert results[0]["id"] == contact_id
    print("Search OK")

    # 4. Update Contact
    print("Testing Update Contact...")
    update_data = contact_data.copy()
    update_data.update({
        "job_title": "Senior Tester",
        # "cadence": 14 
    })
    # Note: id is not in contact_data usually in this script context unless we use response
    # contact_data was the dict we sent to Create.
    
    res = session.put(f"{BASE_URL}/contacts/{contact_id}", json=update_data)
    assert res.status_code == 200, f"Update failed: {res.text}"
    updated = res.json()
    assert updated["job_title"] == "Senior Tester"
    print("Update Contact OK")

    # 5. Interactions
    print("Testing Interactions...")
    # Add
    int_data = {"type": "call", "content": "Intro call", "date": "2023-01-01T12:00:00Z"}
    res = session.post(f"{BASE_URL}/interactions/?contact_id={contact_id}", json=int_data)
    assert res.status_code == 200, f"Add interaction failed: {res.text}"
    interaction_id = res.json()["id"]
    
    # Edit
    edit_int_data = {"type": "call", "content": "Updated call", "date": "2023-01-01T12:00:00Z"}
    res = session.put(f"{BASE_URL}/interactions/{interaction_id}", json=edit_int_data)
    assert res.status_code == 200, f"Edit interaction failed: {res.text}"
    assert res.json()["content"] == "Updated call"

    # Delete
    res = session.delete(f"{BASE_URL}/interactions/{interaction_id}")
    assert res.status_code == 200, f"Delete interaction failed: {res.text}"
    print("Interactions OK")

    # 6. Attachments
    print("Testing Attachments...")
    # Create dummy file
    with open("test_upload.txt", "w") as f:
        f.write("Hello World")
    
    with open("test_upload.txt", "rb") as f:
        files = {"file": ("test_upload.txt", f, "text/plain")}
        res = session.post(f"{BASE_URL}/attachments/{contact_id}", files=files)
        assert res.status_code == 200, f"Upload failed: {res.text}"
        attachment_id = res.json()["id"]

    # Verify logic
    res = session.get(f"{BASE_URL}/contacts/{contact_id}")
    c_data = res.json()
    assert len(c_data["attachments"]) > 0
    
    # Delete Attachment
    res = session.delete(f"{BASE_URL}/attachments/{attachment_id}")
    assert res.status_code == 200, f"Delete attachment failed: {res.text}"
    print("Attachments OK")

    # Cleanup
    print("Cleanup...")
    session.delete(f"{BASE_URL}/contacts/{contact_id}")
    os.remove("test_upload.txt")
    print("Cleanup OK")

    print("\nALL TESTS PASSED!")

if __name__ == "__main__":
    try:
        run_test()
    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        exit(1)
