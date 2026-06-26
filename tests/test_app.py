"""Test suite for Mergington High School Activities API using AAA pattern."""
import pytest


class TestRootEndpoint:
    """Tests for the root endpoint."""
    
    def test_root_redirect(self, client):
        """Test that root endpoint redirects to /static/index.html"""
        # Arrange
        expected_location = "/static/index.html"
        
        # Act
        response = client.get("/", follow_redirects=False)
        
        # Assert
        assert response.status_code == 307
        assert response.headers["location"] == expected_location


class TestGetActivities:
    """Tests for GET /activities endpoint."""
    
    def test_get_all_activities(self, client):
        """Test retrieving all activities."""
        # Arrange
        expected_activities = ["Chess Club", "Programming Class", "Gym Class"]
        
        # Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert
        assert response.status_code == 200
        assert isinstance(data, dict)
        for activity in expected_activities:
            assert activity in data
    
    def test_activity_structure(self, client):
        """Test that activity data has correct structure."""
        # Arrange
        required_fields = ["description", "schedule", "max_participants", "participants"]
        
        # Act
        response = client.get("/activities")
        activity = response.json()["Chess Club"]
        
        # Assert
        for field in required_fields:
            assert field in activity
        assert isinstance(activity["participants"], list)
    
    def test_participants_count_matches(self, client):
        """Test that initial participant counts are correct."""
        # Arrange
        expected_counts = {
            "Chess Club": 2,
            "Programming Class": 2,
            "Gym Class": 2
        }
        
        # Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert
        for activity, count in expected_counts.items():
            assert len(data[activity]["participants"]) == count


class TestSignupEndpoint:
    """Tests for POST /activities/{activity_name}/signup endpoint."""
    
    def test_successful_signup(self, client):
        """Test successfully signing up for an activity."""
        # Arrange
        activity_name = "Chess Club"
        email = "newstudent@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        data = response.json()
        
        # Assert
        assert response.status_code == 200
        assert "message" in data
        assert email in data["message"]
        assert activity_name in data["message"]
    
    def test_signup_adds_participant(self, client):
        """Test that signup actually adds participant to activity."""
        # Arrange
        activity_name = "Chess Club"
        email = "newstudent@mergington.edu"
        initial_count = 2
        
        # Act
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        response = client.get("/activities")
        updated_data = response.json()
        
        # Assert
        assert email in updated_data[activity_name]["participants"]
        assert len(updated_data[activity_name]["participants"]) == initial_count + 1
    
    def test_signup_nonexistent_activity(self, client):
        """Test signing up for non-existent activity returns 404."""
        # Arrange
        nonexistent_activity = "Nonexistent Club"
        email = "student@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{nonexistent_activity}/signup",
            params={"email": email}
        )
        data = response.json()
        
        # Assert
        assert response.status_code == 404
        assert data["detail"] == "Activity not found"
    
    def test_duplicate_signup_rejected(self, client):
        """Test that duplicate signup returns 400 error."""
        # Arrange
        activity_name = "Chess Club"
        email = "test@mergington.edu"
        
        # Act - First signup
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Act - Second signup with same email
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        data = response2.json()
        
        # Assert
        assert response1.status_code == 200
        assert response2.status_code == 400
        assert "already signed up" in data["detail"]
    
    def test_signup_existing_participant(self, client):
        """Test that existing participant cannot signup again."""
        # Arrange
        activity_name = "Chess Club"
        existing_email = "michael@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        # Assert
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]
    
    def test_multiple_different_signups(self, client):
        """Test multiple students can signup for same activity."""
        # Arrange
        activity_name = "Chess Club"
        new_students = ["student1@mergington.edu", "student2@mergington.edu"]
        
        # Act
        for email in new_students:
            client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
        response = client.get("/activities")
        participants = response.json()[activity_name]["participants"]
        
        # Assert
        for email in new_students:
            assert email in participants
        assert len(participants) == 4


class TestUnregisterEndpoint:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint."""
    
    def test_successful_unregister(self, client):
        """Test successfully unregistering from an activity."""
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        data = response.json()
        
        # Assert
        assert response.status_code == 200
        assert "message" in data
        assert email in data["message"]
    
    def test_unregister_removes_participant(self, client):
        """Test that unregister actually removes participant."""
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        initial_count = 2
        
        # Act
        client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        response = client.get("/activities")
        updated_data = response.json()
        
        # Assert
        assert email not in updated_data[activity_name]["participants"]
        assert len(updated_data[activity_name]["participants"]) == initial_count - 1
    
    def test_unregister_nonexistent_activity(self, client):
        """Test unregistering from non-existent activity returns 404."""
        # Arrange
        nonexistent_activity = "Nonexistent Club"
        email = "student@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{nonexistent_activity}/unregister",
            params={"email": email}
        )
        data = response.json()
        
        # Assert
        assert response.status_code == 404
        assert data["detail"] == "Activity not found"
    
    def test_unregister_not_registered_student(self, client):
        """Test unregistering student who isn't registered returns 400."""
        # Arrange
        activity_name = "Chess Club"
        unregistered_email = "notregistered@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": unregistered_email}
        )
        data = response.json()
        
        # Assert
        assert response.status_code == 400
        assert "not registered" in data["detail"]
    
    def test_signup_then_unregister(self, client):
        """Test signup followed by unregister."""
        # Arrange
        activity_name = "Chess Club"
        email = "tempstudent@mergington.edu"
        
        # Act - Signup
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        response_after_signup = client.get("/activities")
        
        # Act - Unregister
        client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        response_after_unregister = client.get("/activities")
        
        # Assert - Verify signup
        assert email in response_after_signup.json()[activity_name]["participants"]
        
        # Assert - Verify removal
        assert email not in response_after_unregister.json()[activity_name]["participants"]


class TestIntegration:
    """Integration tests for multiple operations."""
    
    def test_signup_unregister_signup_again(self, client):
        """Test that a student can signup, unregister, and signup again."""
        # Arrange
        activity_name = "Chess Club"
        email = "flexible@mergington.edu"
        
        # Act & Assert - First signup
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        assert response1.status_code == 200
        
        # Act & Assert - Unregister
        response2 = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        assert response2.status_code == 200
        
        # Act & Assert - Signup again
        response3 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        assert response3.status_code == 200
    
    def test_multiple_activities_signup(self, client):
        """Test a student can signup for multiple activities."""
        # Arrange
        email = "multiactivity@mergington.edu"
        activities_to_join = ["Chess Club", "Programming Class", "Gym Class"]
        
        # Act - Sign up for multiple activities
        for activity in activities_to_join:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Act - Get all activities
        response = client.get("/activities")
        data = response.json()
        
        # Assert - Verify signup in all activities
        for activity in activities_to_join:
            assert email in data[activity]["participants"]
    
    def test_complete_lifecycle(self, client):
        """Test complete lifecycle: view → signup → view → unregister → view."""
        # Arrange
        activity_name = "Chess Club"
        email = "lifecycle@mergington.edu"
        
        # Act & Assert - View initial state
        response1 = client.get("/activities")
        initial_count = len(response1.json()[activity_name]["participants"])
        assert email not in response1.json()[activity_name]["participants"]
        
        # Act & Assert - Sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        assert signup_response.status_code == 200
        
        # Act & Assert - View after signup
        response2 = client.get("/activities")
        assert email in response2.json()[activity_name]["participants"]
        assert len(response2.json()[activity_name]["participants"]) == initial_count + 1
        
        # Act & Assert - Unregister
        unregister_response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        assert unregister_response.status_code == 200
        
        # Act & Assert - View after unregister
        response3 = client.get("/activities")
        assert email not in response3.json()[activity_name]["participants"]
        assert len(response3.json()[activity_name]["participants"]) == initial_count
