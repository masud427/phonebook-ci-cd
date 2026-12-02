# Version 2 - testing automatic CI/CD deployment

from flask import Flask, jsonify, request

app = Flask(__name__)

# Temporary contact database
contacts = [
    {"id": 1, "name": "Alice", "number": "4711"},
    {"id": 2, "name": "Bob", "number": "0815"}
]


# Home page
@app.route("/")
def home():
    return jsonify({
        "message": "Phonebook API is running"
    })


# Get all contacts
@app.route("/contacts", methods=["GET"])
def get_contacts():
    return jsonify(contacts)


# Add a new contact
@app.route("/contacts", methods=["POST"])
def add_contact():

    data = request.get_json()

    if not data or not data.get("name") or not data.get("number"):
        return jsonify({
            "error": "Name and number are required"
        }), 400

    new_contact = {
        "id": len(contacts) + 1,
        "name": data["name"],
        "number": data["number"]
    }

    contacts.append(new_contact)

    return jsonify(new_contact), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
