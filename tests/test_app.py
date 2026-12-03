import sys
import os

sys.path.insert(
    0,
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)
from unittest.mock import MagicMock, patch

import app as app_module


def test_home():
    client = app_module.app.test_client()

    response = client.get("/")

    assert response.status_code == 200


def test_get_contacts():
    client = app_module.app.test_client()

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.fetchall.return_value = [
        {"id": 1, "name": "Alice", "number": "1111"},
        {"id": 2, "name": "Bob", "number": "2222"}
    ]

    with patch.object(
        app_module,
        "get_db_connection",
        return_value=mock_connection
    ):
        response = client.get("/contacts")

    assert response.status_code == 200
    assert len(response.json) == 2
    assert response.json[0]["name"] == "Alice"


def test_add_contact():
    client = app_module.app.test_client()

    mock_connection = MagicMock()
    mock_cursor = MagicMock()

    mock_connection.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = {
        "id": 3,
        "name": "Charlie",
        "number": "3030"
    }

    with patch.object(
        app_module,
        "get_db_connection",
        return_value=mock_connection
    ):
        response = client.post(
            "/contacts",
            json={
                "name": "Charlie",
                "number": "3030"
            }
        )

    assert response.status_code == 201
    assert response.json["name"] == "Charlie"


def test_add_contact_missing_number():
    client = app_module.app.test_client()

    response = client.post(
        "/contacts",
        json={
            "name": "David"
        }
    )

    assert response.status_code == 400

