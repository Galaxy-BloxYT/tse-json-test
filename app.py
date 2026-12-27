from flask import Flask, jsonify
import os

from simulation import Simulation

app = Flask(__name__)
app.json.ensure_ascii = False

# Use one worker to keep this in-memory simulation consistent.
simulation = Simulation()


@app.after_request
def protect_response(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Simulation"] = "fictional-test-data"
    return response


@app.get("/")
def home():
    return jsonify({"simulation": True, "message": "Fictional election test API", "endpoint": "/results"})


@app.get("/results")
def results():
    return jsonify(simulation.snapshot())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
