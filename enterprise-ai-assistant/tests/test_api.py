"""Tests for API endpoints."""


class TestHealthEndpoints:
    def test_health_check(self, client):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "1.0.0"

    def test_readiness_check(self, client):
        response = client.get("/api/v1/health/ready")
        assert response.status_code == 200
        data = response.json()
        assert "database" in data
        assert "llm" in data


class TestSecurity:
    def test_missing_api_key(self, client):
        response = client.post("/api/v1/query", json={"question": "test?"})
        assert response.status_code == 401

    def test_invalid_api_key(self, client, bad_auth_headers):
        response = client.post(
            "/api/v1/query",
            json={"question": "test?"},
            headers=bad_auth_headers,
        )
        assert response.status_code == 403

    def test_valid_api_key(self, client, auth_headers):
        response = client.post(
            "/api/v1/query",
            json={"question": "What is the PTO policy?"},
            headers=auth_headers,
        )
        # Should get 200 (the query itself may or may not return results)
        assert response.status_code == 200


class TestDocumentEndpoints:
    def test_upload_document(self, client, auth_headers):
        response = client.post(
            "/api/v1/documents",
            json={
                "title": "Test Document",
                "content": "This is a test document with enough content to be indexed properly for testing.",
                "source": "test",
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Document"
        assert data["chunk_count"] >= 1

    def test_list_documents(self, client, auth_headers):
        response = client.get("/api/v1/documents", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "documents" in data
        assert "total" in data

    def test_upload_validation_error(self, client, auth_headers):
        response = client.post(
            "/api/v1/documents",
            json={"title": "", "content": "short"},
            headers=auth_headers,
        )
        assert response.status_code == 422


class TestQueryEndpoint:
    def test_query_with_context(self, client, auth_headers):
        # First upload a document
        client.post(
            "/api/v1/documents",
            json={
                "title": "Query Test Doc",
                "content": "The vacation policy allows 20 days of paid time off per year for all full-time employees.",
                "source": "test",
            },
            headers=auth_headers,
        )
        # Then query
        response = client.post(
            "/api/v1/query",
            json={"question": "How many vacation days do employees get?"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "sources" in data
        assert "latency_ms" in data

    def test_query_validation(self, client, auth_headers):
        response = client.post(
            "/api/v1/query",
            json={"question": "ab"},  # Too short (min 3)
            headers=auth_headers,
        )
        assert response.status_code == 422


class TestWorkflowEndpoints:
    def test_create_ticket(self, client, auth_headers):
        response = client.post(
            "/api/v1/workflows/ticket",
            json={
                "title": "Test Ticket for CI",
                "description": "This is a test ticket created during automated testing.",
                "priority": "low",
            },
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Ticket for CI"
        assert data["status"] == "open"
        assert data["priority"] == "low"

    def test_list_tickets(self, client, auth_headers):
        response = client.get("/api/v1/workflows/tickets", headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_create_ticket_validation(self, client, auth_headers):
        response = client.post(
            "/api/v1/workflows/ticket",
            json={"title": "ab", "description": "short", "priority": "invalid"},
            headers=auth_headers,
        )
        assert response.status_code == 422
