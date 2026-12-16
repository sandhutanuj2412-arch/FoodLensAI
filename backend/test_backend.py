"""
FoodLens AI — Backend Verification Suite
Tests GET /health and POST /predict using Starlette/FastAPI TestClient.
"""

import json
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from starlette.testclient import TestClient
from backend.main import app


def test_api():
    print("=" * 70)
    print(" FoodLens AI Backend API Test Suite")
    print("=" * 70)

    with TestClient(app) as client:
        # 1. Health check test
        print("\n[TEST 1] GET /health")
        resp = client.get("/health")
        print(f"Status Code: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
        assert resp.json()["model_loaded"] is True, "Model not reported as loaded"
        print("-> PASS: /health endpoint is operational and model is loaded.")

        # 2. Valid image prediction: chole_bhature
        print("\n[TEST 2] POST /predict (Valid image: chole_bhature)")
        chole_path = Path("data/processed/test/chole_bhature/0234a12ef7cc47bf9b777b91f7e06d3723aad1a7412745abb06bdeec95a20d92.jpg")
        with open(chole_path, "rb") as f:
            resp = client.post("/predict", files={"file": ("chole_bhature_sample.jpg", f, "image/jpeg")})
        print(f"Status Code: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
        data = resp.json()
        assert data["success"] is True
        assert data["predicted_food"] == "chole_bhature"
        assert len(data["top_predictions"]) == 3
        print(f"-> PASS: Correctly predicted '{data['predicted_food']}' with {data['confidence_percentage']}% confidence.")

        # 3. Valid image prediction: burger
        print("\n[TEST 3] POST /predict (Valid image: burger)")
        burger_path = Path("data/processed/test/burger/170f97ceb3b08b19e2bc6c562e0b14eb5e9b511dd4842a958084808b13209985.jpg")
        with open(burger_path, "rb") as f:
            resp = client.post("/predict", files={"file": ("burger_sample.jpg", f, "image/jpeg")})
        print(f"Status Code: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["predicted_food"] == "burger"
        print(f"-> PASS: Correctly predicted '{data['predicted_food']}' with {data['confidence_percentage']}% confidence.")

        # 4. Error Handling: Non-image corrupt payload
        print("\n[TEST 4] POST /predict (Corrupted/non-image payload)")
        resp = client.post("/predict", files={"file": ("corrupted.jpg", b"invalid non-image bytes", "image/jpeg")})
        print(f"Status Code: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 400
        print("-> PASS: Correctly rejected corrupted image with HTTP 400.")

        # 5. Error Handling: Empty payload (0 bytes)
        print("\n[TEST 5] POST /predict (Empty file 0 bytes)")
        resp = client.post("/predict", files={"file": ("empty.jpg", b"", "image/jpeg")})
        print(f"Status Code: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 400
        print("-> PASS: Correctly rejected empty file with HTTP 400.")

        # 6. Error Handling: Disallowed extension (.txt)
        print("\n[TEST 6] POST /predict (Disallowed extension)")
        resp = client.post("/predict", files={"file": ("sample.txt", b"text payload", "text/plain")})
        print(f"Status Code: {resp.status_code}")
        print(f"Response: {json.dumps(resp.json(), indent=2)}")
        assert resp.status_code == 400
        print("-> PASS: Correctly rejected disallowed extension with HTTP 400.")

    print("\n" + "=" * 70)
    print(" ALL BACKEND TESTS PASSED SUCCESSFULLY (6/6)!")
    print("=" * 70)


if __name__ == "__main__":
    test_api()
