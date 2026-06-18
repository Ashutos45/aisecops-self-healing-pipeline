def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_metrics(client):
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "request_count" in response.text

def test_predict_mock(client, monkeypatch):
    from app.services.inference import inference_service
    monkeypatch.setattr(inference_service, "use_mock", True)
    
    response = client.post("/predict", json={"text": "Hello"})
    assert response.status_code == 200
    assert "prediction" in response.json()
    assert "confidence" in response.json()

def test_dashboard(client, monkeypatch):
    from app.services.inference import inference_service
    monkeypatch.setattr(inference_service, "use_mock", True)
    
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert "requests" in response.json()
