"""Smoke tests to verify basic functionality"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, AsyncMock
from uuid import uuid4

from src.main import create_application


class TestBasicFunctionality:
    """Basic smoke tests"""
    
    def test_app_creation(self):
        """Test that app can be created"""
        app = create_application()
        assert app is not None
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        app = create_application()
        client = TestClient(app)
        
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    def test_health_endpoint(self):
        """Test health endpoint"""
        app = create_application()
        client = TestClient(app)
        
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
    



if __name__ == "__main__":
    pytest.main([__file__, "-v"])
