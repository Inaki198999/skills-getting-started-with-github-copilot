"""Pytest configuration and fixtures for the application tests."""

import pytest
from copy import deepcopy
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def reset_activities():
    """Reset activities to default state before each test.
    
    This fixture ensures test isolation by resetting the in-memory database
    to its original state before each test runs.
    """
    original_activities = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original_activities)
