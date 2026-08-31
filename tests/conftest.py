"""Pytest configuration and shared fixtures for activities API tests."""
import sys
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
import copy

# Add src directory to path so we can import app
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app import app, activities as original_activities


@pytest.fixture
def reset_activities():
    """Reset activities to original state before and after each test."""
    # Store original state
    original_state = copy.deepcopy(original_activities)
    
    # Yield control to test
    yield
    
    # Reset after test
    original_activities.clear()
    original_activities.update(original_state)


@pytest.fixture
def client(reset_activities):
    """Provide a FastAPI TestClient with clean state for each test.
    
    This fixture:
    - Creates a fresh TestClient instance
    - Ensures activities data is reset before and after each test
    - Enables AAA pattern testing without state leakage
    """
    return TestClient(app)


@pytest.fixture
def valid_activity():
    """Return a valid activity name that exists in the app."""
    return "Chess Club"


@pytest.fixture
def valid_email():
    """Return a valid email for testing signup."""
    return "test.student@mergington.edu"


@pytest.fixture
def another_email():
    """Return another valid email for multi-participant testing."""
    return "another.student@mergington.edu"


@pytest.fixture
def third_email():
    """Return a third valid email for multi-participant testing."""
    return "third.student@mergington.edu"


@pytest.fixture
def invalid_activity():
    """Return an activity name that doesn't exist."""
    return "NonExistentActivity"


@pytest.fixture
def sample_activities_data():
    """Return a snapshot of expected activity structure for assertions."""
    return {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
    }
