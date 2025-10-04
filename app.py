import pickle
import numpy as np
import os
from flask import Flask, request, jsonify
from flask_cors import CORS

# Flask app init
app = Flask(__name__)

# CORS configuration for production
if os.environ.get('RENDER'):
    # Production CORS settings for Render
    CORS(app, origins=[
        "https://planetsearch-earth.web.app",
        "https://planetsearch-earth.firebaseapp.com"
    ])
else:
    # Development CORS settings
    CORS(app)

# Load trained model
model = pickle.load(open("model.pkl", "rb"))

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Exoplanet Detection API running 🚀",
        "status": "healthy",
        "environment": "production" if os.environ.get('RENDER') else "development"
    })

@app.route("/api/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        if not data or "features" not in data:
            return jsonify({"error": "Invalid request format. Expected JSON with 'features' array."}), 400
        
        features = np.array(data["features"]).reshape(1, -1)
        prediction = model.predict(features)[0]
        return jsonify({
            "result": int(prediction),
            "message": "Planet Detected 🌍" if prediction == 1 else "No Planet ❌"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        "status": "healthy",
        "message": "Backend is running properly",
        "timestamp": np.datetime64('now').astype(str)
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = not os.environ.get('RENDER')
    app.run(host="0.0.0.0", port=port, debug=debug)
