from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Analytics data
data = {
    "total": 0,
    "known": 0,
    "unknown": 0,
    "last": "None"
}

# Get analytics
@app.route("/stats")
def stats():
    return jsonify(data)

# Update analytics
@app.route("/update/<name>")
def update(name):
    data["total"] += 1
    data["last"] = name

    if name == "Unknown":
        data["unknown"] += 1
    else:
        data["known"] += 1

    return "OK"

# Run server
app.run(host="0.0.0.0", port=5000)