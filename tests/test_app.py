def test_root_redirects_to_the_web_page(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_web_page_is_served(client):
    response = client.get("/static/index.html")

    assert response.status_code == 200
    assert "Mergington High School" in response.text


def test_get_activities_returns_activity_details(client, activity_data):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activity_data


def test_signup_adds_participant_and_updates_activities(client, activity_data):
    email = "new.student@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert activity_data["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
        email,
    ]
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "student@example.com",
        "other@example.com",
        email,
    ]


def test_signup_duplicate_returns_error_without_changes(client, activity_data):
    before = list(activity_data["Chess Club"]["participants"])

    response = client.post(
        "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activity_data["Chess Club"]["participants"] == before


def test_signup_unknown_activity_returns_not_found(client, activity_data):
    before = list(activity_data["Chess Club"]["participants"])

    response = client.post(
        "/activities/Unknown/signup", params={"email": "new.student@example.com"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activity_data["Chess Club"]["participants"] == before


def test_signup_without_email_returns_validation_error(client, activity_data):
    before = list(activity_data["Chess Club"]["participants"])

    response = client.post("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert activity_data["Chess Club"]["participants"] == before
