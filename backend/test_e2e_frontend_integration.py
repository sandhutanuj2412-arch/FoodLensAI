"""
FoodLens AI — End-to-End Frontend and Backend Integration Test
Verifies static asset serving, CORS origin security, API contracts, and inference pipelines.
"""

import io
import json
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from starlette.testclient import TestClient
from backend.main import app


def test_e2e_integration():
    print("=" * 70)
    print(" FoodLens AI: E2E Frontend-Backend Integration Test Suite")
    print("=" * 70)

    with TestClient(app) as client:
        # 1. Frontend Static Assets Serving
        print("\n[E2E 1] GET /app/ (Serving frontend HTML)")
        resp = client.get("/app/")
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
        assert "<title>FoodLens AI" in resp.text
        assert 'id="drop-zone"' in resp.text
        assert 'id="classify-btn"' in resp.text
        assert 'id="results-section"' in resp.text
        print("-> PASS: Frontend index.html served successfully with all UI components.")

        print("\n[E2E 2] GET /app/styles.css (Serving Stylesheet)")
        resp = client.get("/app/styles.css")
        assert resp.status_code == 200
        assert ":root" in resp.text
        print("-> PASS: styles.css served successfully.")

        print("\n[E2E 3] GET /app/app.js (Serving Frontend Application Logic)")
        resp = client.get("/app/app.js")
        assert resp.status_code == 200
        assert "classifyCurrentFood" in resp.text
        assert "checkBackendHealth" in resp.text
        print("-> PASS: app.js served successfully.")

        # 2. CORS Preflight & Origin Verification
        print("\n[E2E 4] CORS Preflight for Approved Origin: http://localhost:3000")
        headers = {
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        }
        resp = client.options("/predict", headers=headers)
        assert resp.status_code == 200
        assert resp.headers.get("access-control-allow-origin") == "http://localhost:3000"
        print(f"-> PASS: Correctly allowed dev origin 'http://localhost:3000' (Origin: {resp.headers.get('access-control-allow-origin')}).")

        print("\n[E2E 5] CORS Verification for Unauthorized Origin: http://malicious-site.com")
        headers_unauth = {
            "Origin": "http://malicious-site.com",
            "Access-Control-Request-Method": "POST",
        }
        resp = client.options("/predict", headers=headers_unauth)
        assert resp.headers.get("access-control-allow-origin") is None, "Unauthorized origin was improperly allowed!"
        print("-> PASS: Unrestricted wildcard blocked; unauthorized origin received no Allow-Origin header.")

        # 3. Frontend-to-Backend Health Integration
        print("\n[E2E 6] GET /health from Frontend origin")
        resp = client.get("/health", headers={"Origin": "http://localhost:3000"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "healthy"
        assert data["model_loaded"] is True
        assert data["num_classes"] == 30
        print(f"-> PASS: Backend reported {data['status']} with {data['num_classes']} classes ready.")

        # 4. Valid Image Prediction Simulation
        print("\n[E2E 7] POST /predict with real food image (data/processed/test/chole_bhature)")
        test_img_path = Path("data/processed/test/chole_bhature/0234a12ef7cc47bf9b777b91f7e06d3723aad1a7412745abb06bdeec95a20d92.jpg")
        with open(test_img_path, "rb") as f:
            resp = client.post(
                "/predict",
                files={"file": ("chole_bhature.jpg", f, "image/jpeg")},
                headers={"Origin": "http://localhost:3000"},
            )
        assert resp.status_code == 200
        pred_data = resp.json()
        assert pred_data["success"] is True
        assert pred_data["predicted_food"] == "chole_bhature"
        assert pred_data["confidence_percentage"] > 90.0
        assert len(pred_data["top_predictions"]) == 3
        print(f"-> PASS: Prediction output received:")
        print(f"   Dish: {pred_data['predicted_food']}")
        print(f"   Confidence: {pred_data['confidence_percentage']}%")
        print(f"   Top 3 candidates: {[c['class_name'] + ' (' + str(c['confidence_percentage']) + '%)' for c in pred_data['top_predictions']]}")

        # 5. Invalid File Error Response Check
        print("\n[E2E 8] POST /predict with invalid non-image payload")
        resp = client.post(
            "/predict",
            files={"file": ("bad_file.jpg", b"Random non-image bytes", "image/jpeg")},
            headers={"Origin": "http://localhost:3000"},
        )
        assert resp.status_code == 400
        assert "Corrupted or invalid image format" in resp.json()["detail"]
        print(f"-> PASS: Handled invalid image properly: {resp.json()['detail']}")

        # 6. Empty File (0 bytes) Error Response Check
        print("\n[E2E 9] POST /predict with empty file (0 bytes)")
        resp = client.post(
            "/predict",
            files={"file": ("empty.jpg", b"", "image/jpeg")},
            headers={"Origin": "http://localhost:3000"},
        )
        assert resp.status_code == 400
        assert "Uploaded file is empty" in resp.json()["detail"]
        print(f"-> PASS: Handled empty file properly: {resp.json()['detail']}")

    print("\n" + "=" * 70)
    print(" ALL 9 E2E INTEGRATION TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)


if __name__ == "__main__":
    test_e2e_integration()

