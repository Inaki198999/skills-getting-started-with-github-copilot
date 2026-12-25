"""Tests for the FastAPI activities application.

Each test follows the AAA (Arrange-Act-Assert) pattern:
- ARRANGE: Set up test data and preconditions
- ACT: Execute the action being tested
- ASSERT: Verify the results
"""

import pytest
from fastapi.testclient import TestClient


class TestGetActivities:
    """Tests for GET /activities endpoint."""

    def test_get_activities_returns_all_activities(self, client, reset_activities):
        """ARRANGE: Setup test client
        ACT: Make GET request to /activities
        ASSERT: Verify 200 status and all activities present."""
        # ACT
        response = client.get("/activities")

        # ASSERT
        assert response.status_code == 200
        data = response.json()
        assert len(data) > 0
        assert "Chess Club" in data
        assert "Programming Class" in data

    def test_get_activities_response_structure(self, client, reset_activities):
        """ARRANGE: Setup test client
        ACT: Make GET request
        ASSERT: Verify response structure has required fields."""
        # ACT
        response = client.get("/activities")
        data = response.json()

        # ASSERT
        for activity_name, activity_details in data.items():
            assert "description" in activity_details
            assert "schedule" in activity_details
            assert "max_participants" in activity_details
            assert "participants" in activity_details
            assert isinstance(activity_details["participants"], list)

    def test_get_activities_participants_accuracy(self, client, reset_activities):
        """ARRANGE: Setup test client
        ACT: Make GET request
        ASSERT: Verify participants are correctly returned."""
        # ACT
        response = client.get("/activities")
        data = response.json()

        # ASSERT
        chess_club = data["Chess Club"]
        assert "michael@mergington.edu" in chess_club["participants"]
        assert "daniel@mergington.edu" in chess_club["participants"]


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint."""

    def test_successful_signup(self, client, reset_activities):
        """ARRANGE: Setup clean test data
        ACT: POST signup with new email
        ASSERT: Verify 200 status and email added to participants."""
        # ARRANGE
        test_email = "new_student@mergington.edu"
        activity_name = "Soccer Team"

        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": test_email}
        )

        # ASSERT
        assert response.status_code == 200
        result = response.json()
        assert "message" in result
        assert test_email in result["message"]

    def test_signup_adds_participant_to_list(self, client, reset_activities):
        """ARRANGE: Setup test data
        ACT: Signup a student
        ASSERT: Verify student appears in participants list."""
        # ARRANGE
        test_email = "alice@mergington.edu"
        activity_name = "Chess Club"

        # ACT
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": test_email}
        )

        # ASSERT - Verify by fetching activities
        response = client.get("/activities")
        activities_data = response.json()
        assert test_email in activities_data["Chess Club"]["participants"]

    def test_duplicate_signup_rejected(self, client, reset_activities):
        """ARRANGE: Setup activity with existing participant
        ACT: Try to signup the same email twice
        ASSERT: First succeeds (200), second fails (400)."""
        # ARRANGE
        test_email = "duplicate@mergington.edu"
        activity_name = "Programming Class"

        # ACT - First signup should succeed
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": test_email}
        )

        # ASSERT - First signup succeeds
        assert response1.status_code == 200

        # ACT - Second signup with same email should fail
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": test_email}
        )

        # ASSERT - Second signup fails
        assert response2.status_code == 400
        assert "already signed up" in response2.json()["detail"]

    def test_signup_to_nonexistent_activity_returns_404(self, client, reset_activities):
        """ARRANGE: Setup test data
        ACT: Try to signup to activity that doesn't exist
        ASSERT: Verify 404 error."""
        # ARRANGE
        test_email = "student@mergington.edu"
        fake_activity = "Fake Activity"

        # ACT
        response = client.post(
            f"/activities/{fake_activity}/signup",
            params={"email": test_email}
        )

        # ASSERT
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_signup_to_activity_without_participants_first_participant(self, client, reset_activities):
        """ARRANGE: Setup activity with empty participants list
        ACT: Signup first student
        ASSERT: Verify student is added successfully."""
        # ARRANGE
        test_email = "first@mergington.edu"
        activity_name = "Basketball Club"  # Empty participants initially

        # ACT
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": test_email}
        )

        # ASSERT
        assert response.status_code == 200
        response_data = client.get("/activities").json()
        assert test_email in response_data["Basketball Club"]["participants"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint."""

    def test_successful_unregister(self, client, reset_activities):
        """ARRANGE: Setup activity with participants
        ACT: DELETE request for existing participant
        ASSERT: Verify 200 status and email removed."""
        # ARRANGE
        activity_name = "Chess Club"
        email_to_remove = "michael@mergington.edu"

        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email_to_remove}
        )

        # ASSERT
        assert response.status_code == 200
        result = response.json()
        assert "message" in result
        assert email_to_remove in result["message"]

    def test_unregister_removes_participant_from_list(self, client, reset_activities):
        """ARRANGE: Setup activity with participants
        ACT: Unregister a participant
        ASSERT: Verify participant no longer in list."""
        # ARRANGE
        activity_name = "Chess Club"
        email_to_remove = "daniel@mergington.edu"

        # ACT
        client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email_to_remove}
        )

        # ASSERT - Verify by fetching activities
        response = client.get("/activities")
        activities_data = response.json()
        assert email_to_remove not in activities_data["Chess Club"]["participants"]

    def test_unregister_does_not_affect_other_participants(self, client, reset_activities):
        """ARRANGE: Setup activity with multiple participants
        ACT: Unregister one participant
        ASSERT: Verify other participants remain."""
        # ARRANGE
        activity_name = "Chess Club"
        email_to_remove = "michael@mergington.edu"
        email_to_keep = "daniel@mergington.edu"

        # ACT
        client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email_to_remove}
        )

        # ASSERT
        response = client.get("/activities")
        activities_data = response.json()
        chess_participants = activities_data["Chess Club"]["participants"]
        assert email_to_remove not in chess_participants
        assert email_to_keep in chess_participants

    def test_unregister_nonexistent_participant_returns_400(self, client, reset_activities):
        """ARRANGE: Setup activity without target email
        ACT: Try to unregister someone not registered
        ASSERT: Verify 400 error."""
        # ARRANGE
        activity_name = "Chess Club"
        nonexistent_email = "nobody@mergington.edu"

        # ACT
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": nonexistent_email}
        )

        # ASSERT
        assert response.status_code == 400
        assert "not registered" in response.json()["detail"]

    def test_unregister_from_nonexistent_activity_returns_404(self, client, reset_activities):
        """ARRANGE: Setup test data
        ACT: Try to unregister from activity that doesn't exist
        ASSERT: Verify 404 error."""
        # ARRANGE
        fake_activity = "Fake Activity"
        email = "student@mergington.edu"

        # ACT
        response = client.delete(
            f"/activities/{fake_activity}/unregister",
            params={"email": email}
        )

        # ASSERT
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]
