def test_unregister_removes_only_the_requested_participant(client, activity_data):
    email = "student@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert activity_data["Chess Club"]["participants"] == ["other@example.com"]
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "other@example.com"
    ]


def test_unregister_unknown_activity_returns_not_found(client, activity_data):
    before = list(activity_data["Chess Club"]["participants"])

    response = client.delete(
        "/activities/Unknown/signup", params={"email": "student@example.com"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activity_data["Chess Club"]["participants"] == before


def test_unregister_unknown_participant_returns_not_found(client, activity_data):
    before = list(activity_data["Chess Club"]["participants"])

    response = client.delete(
        "/activities/Chess%20Club/signup", params={"email": "missing@example.com"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
    assert activity_data["Chess Club"]["participants"] == before


def test_unregister_without_email_returns_validation_error(client, activity_data):
    before = list(activity_data["Chess Club"]["participants"])

    response = client.delete("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert activity_data["Chess Club"]["participants"] == before
