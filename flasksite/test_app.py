from flasksite import app


def test_homepage():
    app.app.config["TESTING"] = True
    client = app.app.test_client()

    response = client.get("/")

    assert response.status_code == 200


def test_login_page():
    app.app.config["TESTING"] = True
    client = app.app.test_client()

    response = client.get("/login")

    assert response.status_code == 200


def test_wrong_password():
    app.app.config["TESTING"] = True
    client = app.app.test_client()

    response = client.post("/login", data={
        "username": "admin",
        "password": "wrong"
    })

    assert b"Wrong username or password" in response.data


def test_correct_login():
    app.app.config["TESTING"] = True
    client = app.app.test_client()

    response = client.post("/login", data={
        "username": "admin",
        "password": "1234"
    })

    assert response.status_code == 302
    assert response.location.endswith("/session")
