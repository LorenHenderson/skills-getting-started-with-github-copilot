"""Test suite for FastAPI activities endpoint using Arrange-Act-Assert (AAA) pattern."""
import pytest


# ============================================================================
# GET /activities Tests
# ============================================================================

class TestGetActivities:
    """Tests for GET /activities endpoint."""

    def test_get_all_activities_returns_200(self, client):
        """Arrange-Act-Assert: GET /activities returns 200 status."""
        # Arrange: TestClient is ready
        
        # Act: Make GET request
        response = client.get("/activities")
        
        # Assert: Verify status code
        assert response.status_code == 200

    def test_get_all_activities_returns_dict(self, client):
        """Arrange-Act-Assert: Response contains activities as dictionary."""
        # Arrange: TestClient is ready
        
        # Act: Get activities
        response = client.get("/activities")
        activities = response.json()
        
        # Assert: Response is dict with activity names as keys
        assert isinstance(activities, dict)
        assert len(activities) > 0
        assert "Chess Club" in activities

    def test_activity_structure_is_correct(self, client, valid_activity):
        """Arrange-Act-Assert: Each activity has required fields."""
        # Arrange: Known activity name
        
        # Act: Fetch activities
        response = client.get("/activities")
        activities = response.json()
        activity = activities[valid_activity]
        
        # Assert: Activity has all required fields
        assert "description" in activity
        assert "schedule" in activity
        assert "max_participants" in activity
        assert "participants" in activity

    def test_participants_is_list(self, client, valid_activity):
        """Arrange-Act-Assert: Participants field is always a list."""
        # Arrange: Known activity
        
        # Act: Fetch activities
        response = client.get("/activities")
        activities = response.json()
        participants = activities[valid_activity]["participants"]
        
        # Assert: Participants is list
        assert isinstance(participants, list)

    def test_participants_contain_email_strings(self, client, valid_activity):
        """Arrange-Act-Assert: Participants list contains email strings."""
        # Arrange: Activity with known participants
        
        # Act: Fetch activities
        response = client.get("/activities")
        activities = response.json()
        participants = activities[valid_activity]["participants"]
        
        # Assert: All participants are strings (email format)
        assert all(isinstance(p, str) for p in participants)
        if participants:
            assert "@" in participants[0]  # Basic email format check


# ============================================================================
# POST /activities/{activity_name}/signup Tests
# ============================================================================

class TestPostSignup:
    """Tests for POST /activities/{activity_name}/signup endpoint."""

    def test_successful_signup_returns_200(self, client, valid_activity, valid_email):
        """Arrange-Act-Assert: Successful signup returns 200 status."""
        # Arrange: Valid activity and new email
        
        # Act: Post signup request
        response = client.post(
            f"/activities/{valid_activity}/signup?email={valid_email}"
        )
        
        # Assert: Status is 200
        assert response.status_code == 200

    def test_successful_signup_returns_message(self, client, valid_activity, valid_email):
        """Arrange-Act-Assert: Successful signup returns confirmation message."""
        # Arrange: Valid activity and new email
        
        # Act: Post signup
        response = client.post(
            f"/activities/{valid_activity}/signup?email={valid_email}"
        )
        data = response.json()
        
        # Assert: Response contains success message with email and activity
        assert "message" in data
        assert valid_email in data["message"]
        assert valid_activity in data["message"]

    def test_participant_added_to_activity(self, client, valid_activity, valid_email):
        """Arrange-Act-Assert: Participant is added to activities list after signup."""
        # Arrange: Valid activity and new email
        
        # Act: Sign up and then fetch activities
        client.post(f"/activities/{valid_activity}/signup?email={valid_email}")
        response = client.get("/activities")
        activities = response.json()
        
        # Assert: Email appears in participants list
        assert valid_email in activities[valid_activity]["participants"]

    def test_duplicate_signup_returns_400(self, client, valid_activity, valid_email):
        """Arrange-Act-Assert: Signing up twice with same email returns 400 error."""
        # Arrange: Valid activity and email
        
        # Act: Sign up twice
        first_response = client.post(
            f"/activities/{valid_activity}/signup?email={valid_email}"
        )
        second_response = client.post(
            f"/activities/{valid_activity}/signup?email={valid_email}"
        )
        
        # Assert: First succeeds (200), second fails (400)
        assert first_response.status_code == 200
        assert second_response.status_code == 400
        assert "already signed up" in second_response.json()["detail"]

    def test_invalid_activity_returns_404(self, client, invalid_activity, valid_email):
        """Arrange-Act-Assert: Signup for non-existent activity returns 404."""
        # Arrange: Invalid activity name and valid email
        
        # Act: Try to sign up for non-existent activity
        response = client.post(
            f"/activities/{invalid_activity}/signup?email={valid_email}"
        )
        
        # Assert: Status is 404 with appropriate error
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_multiple_participants_can_signup(
        self, client, valid_activity, valid_email, another_email, third_email
    ):
        """Arrange-Act-Assert: Multiple different emails can sign up for same activity."""
        # Arrange: Valid activity and three different emails
        
        # Act: Sign up all three
        r1 = client.post(f"/activities/{valid_activity}/signup?email={valid_email}")
        r2 = client.post(f"/activities/{valid_activity}/signup?email={another_email}")
        r3 = client.post(f"/activities/{valid_activity}/signup?email={third_email}")
        
        # Assert: All succeed and appear in participants
        assert r1.status_code == 200
        assert r2.status_code == 200
        assert r3.status_code == 200
        
        response = client.get("/activities")
        participants = response.json()[valid_activity]["participants"]
        assert valid_email in participants
        assert another_email in participants
        assert third_email in participants

    def test_signup_state_persists_in_get(self, client, valid_activity, valid_email):
        """Arrange-Act-Assert: Signup is immediately reflected in GET request."""
        # Arrange: Valid activity, new email, fresh state
        
        # Act: Sign up then immediately get activities
        signup_response = client.post(
            f"/activities/{valid_activity}/signup?email={valid_email}"
        )
        get_response = client.get("/activities")
        
        # Assert: Signup succeeded and participant in GET response
        assert signup_response.status_code == 200
        assert valid_email in get_response.json()[valid_activity]["participants"]


# ============================================================================
# DELETE /activities/{activity_name}/unregister Tests
# ============================================================================

class TestDeleteUnregister:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint."""

    def test_successful_unregister_returns_200(self, client, valid_activity, valid_email):
        """Arrange-Act-Assert: Successful unregister returns 200 status."""
        # Arrange: Sign up first
        client.post(f"/activities/{valid_activity}/signup?email={valid_email}")
        
        # Act: Unregister
        response = client.delete(
            f"/activities/{valid_activity}/unregister?email={valid_email}"
        )
        
        # Assert: Status is 200
        assert response.status_code == 200

    def test_successful_unregister_returns_message(
        self, client, valid_activity, valid_email
    ):
        """Arrange-Act-Assert: Successful unregister returns confirmation message."""
        # Arrange: Sign up first
        client.post(f"/activities/{valid_activity}/signup?email={valid_email}")
        
        # Act: Unregister
        response = client.delete(
            f"/activities/{valid_activity}/unregister?email={valid_email}"
        )
        data = response.json()
        
        # Assert: Message contains email and activity name
        assert "message" in data
        assert valid_email in data["message"]
        assert valid_activity in data["message"]

    def test_participant_removed_from_activity(self, client, valid_activity, valid_email):
        """Arrange-Act-Assert: Participant is removed from activities after unregister."""
        # Arrange: Sign up first
        client.post(f"/activities/{valid_activity}/signup?email={valid_email}")
        
        # Act: Unregister then fetch activities
        client.delete(f"/activities/{valid_activity}/unregister?email={valid_email}")
        response = client.get("/activities")
        
        # Assert: Email no longer in participants
        assert valid_email not in response.json()[valid_activity]["participants"]

    def test_unregister_nonexistent_participant_returns_404(
        self, client, valid_activity, valid_email
    ):
        """Arrange-Act-Assert: Unregistering non-registered participant returns 404."""
        # Arrange: Activity exists but email never registered
        
        # Act: Try to unregister unknown email
        response = client.delete(
            f"/activities/{valid_activity}/unregister?email={valid_email}"
        )
        
        # Assert: Status 404 with appropriate error
        assert response.status_code == 404
        assert "not registered" in response.json()["detail"].lower()

    def test_unregister_from_invalid_activity_returns_404(
        self, client, invalid_activity, valid_email
    ):
        """Arrange-Act-Assert: Unregister from non-existent activity returns 404."""
        # Arrange: Invalid activity name
        
        # Act: Try to unregister from invalid activity
        response = client.delete(
            f"/activities/{invalid_activity}/unregister?email={valid_email}"
        )
        
        # Assert: Status 404 with appropriate error
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


# ============================================================================
# Integration Tests
# ============================================================================

class TestIntegration:
    """Integration tests combining multiple endpoints."""

    def test_signup_unregister_signup_flow(
        self, client, valid_activity, valid_email
    ):
        """Arrange-Act-Assert: Signup -> Unregister -> Signup again workflow."""
        # Arrange: Valid activity and email, fresh state
        
        # Act: Sign up
        signup1 = client.post(
            f"/activities/{valid_activity}/signup?email={valid_email}"
        )
        
        # Act: Unregister
        unregister = client.delete(
            f"/activities/{valid_activity}/unregister?email={valid_email}"
        )
        
        # Act: Sign up again
        signup2 = client.post(
            f"/activities/{valid_activity}/signup?email={valid_email}"
        )
        
        # Assert: All operations succeed
        assert signup1.status_code == 200
        assert unregister.status_code == 200
        assert signup2.status_code == 200
        
        # Assert: Final state has participant
        response = client.get("/activities")
        assert valid_email in response.json()[valid_activity]["participants"]

    def test_multiple_sequential_operations(
        self, client, valid_activity, valid_email, another_email
    ):
        """Arrange-Act-Assert: Multiple signups/unregisters in sequence."""
        # Arrange: Valid activity and two emails
        
        # Act: Sign up both
        client.post(f"/activities/{valid_activity}/signup?email={valid_email}")
        client.post(f"/activities/{valid_activity}/signup?email={another_email}")
        
        # Act: Unregister first
        client.delete(f"/activities/{valid_activity}/unregister?email={valid_email}")
        
        # Act: Verify state
        response = client.get("/activities")
        participants = response.json()[valid_activity]["participants"]
        
        # Assert: Only second email remains
        assert valid_email not in participants
        assert another_email in participants
        
        # Act: Sign up another
        third_email = "third.person@mergington.edu"
        client.post(f"/activities/{valid_activity}/signup?email={third_email}")
        
        # Assert: Third email and second email present, first still absent
        response = client.get("/activities")
        participants = response.json()[valid_activity]["participants"]
        assert valid_email not in participants
        assert another_email in participants
        assert third_email in participants

    def test_state_isolation_between_activities(
        self, client, valid_email, another_email
    ):
        """Arrange-Act-Assert: Operations on one activity don't affect others."""
        # Arrange: Two different activities and two emails
        activity1 = "Chess Club"
        activity2 = "Programming Class"
        
        # Act: Sign up first email to activity1
        client.post(f"/activities/{activity1}/signup?email={valid_email}")
        
        # Act: Sign up second email to activity2
        client.post(f"/activities/{activity2}/signup?email={another_email}")
        
        # Assert: Activity1 has first email, Activity2 has second email
        response = client.get("/activities")
        activities = response.json()
        
        assert valid_email in activities[activity1]["participants"]
        assert another_email not in activities[activity1]["participants"]
        assert another_email in activities[activity2]["participants"]
        assert valid_email not in activities[activity2]["participants"]
        
        # Act: Unregister from activity1
        client.delete(f"/activities/{activity1}/unregister?email={valid_email}")
        
        # Assert: Activity1 no longer has first email, Activity2 unchanged
        response = client.get("/activities")
        activities = response.json()
        
        assert valid_email not in activities[activity1]["participants"]
        assert another_email in activities[activity2]["participants"]

    def test_error_states_dont_corrupt_data(
        self, client, valid_activity, valid_email
    ):
        """Arrange-Act-Assert: Failed operations don't mutate state."""
        # Arrange: Sign up an email
        client.post(f"/activities/{valid_activity}/signup?email={valid_email}")
        
        # Act: Try invalid operations
        client.post(f"/activities/{valid_activity}/signup?email={valid_email}")  # Duplicate
        client.delete(f"/activities/Invalid/unregister?email={valid_email}")  # Invalid activity
        
        # Assert: Original participant still there, no corruption
        response = client.get("/activities")
        participants = response.json()[valid_activity]["participants"]
        assert valid_email in participants
