
import sys
import os

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from app import app


def test_home():
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200


def test_get_contacts():
    client = app.test_client()

    response = client.get("/contacts")

    assert response.status_code == 200


def test_add_contact():
    client = app.test_client()

    response = client.post(
        "/contacts",
        json={
            "name": "Charlie",
            "number": "3030"
        }
    )

    assert response.status_code == 201

def test_add_contact_missing_number():
    client = app.test_client()

    response = client.post(
        "/contacts",
        json={
            "name": "David"
        }
    )

    assert response.status_code == 400    
