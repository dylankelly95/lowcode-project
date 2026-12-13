from pathlib import Path

import pytest

import db
from app import app

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schema"


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Provide a Flask test client backed by a fresh temporary SQLite database."""
    test_db = tmp_path / "test_app.db"
    monkeypatch.setenv("DATABASE_PATH", str(test_db))

    conn = db.get_connection()
    try:
        for sql_file in sorted(SCHEMA_DIR.glob("*.sql")):
            conn.executescript(sql_file.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()

    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _seed_portfolio():
    """Insert a default user and portfolio for route tests."""
    user_id = db.create_user("dylan@example.com", "Dylan Kelly", "dkelly")
    return db.create_portfolio(user_id, "Dylan Portfolio", "Creative developer", "dark")


def test_landing_and_portfolio_pages_load(client):
    _seed_portfolio()
    assert client.get("/").status_code == 200
    assert client.get("/portfolio").status_code == 200


def test_create_project_rejects_missing_title_or_description(client):
    _seed_portfolio()

    response = client.post(
        "/projects",
        data={"title": "", "description": "Valid description"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Title and description are required." in response.data
    assert db.list_projects() == []


def test_create_project_rejects_when_no_portfolio_exists(client):
    response = client.post(
        "/projects",
        data={"title": "My App", "description": "Built with Flask"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"No portfolio exists in the database yet." in response.data
    assert db.list_projects() == []


def test_create_project_saves_and_detects_video_media(client):
    _seed_portfolio()

    response = client.post(
        "/projects",
        data={
            "title": "Demo Reel",
            "description": "Walkthrough video",
            "category_medium": "Video",
            "media_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    projects = db.list_projects()
    assert len(projects) == 1
    assert projects[0]["title"] == "Demo Reel"
    assert projects[0]["media_type"] == "video"


def test_missing_project_returns_404(client):
    response = client.get("/projects/99999")
    assert response.status_code == 404


def test_customize_portfolio_updates_title_and_sections(client):
    pid = _seed_portfolio()

    response = client.post(
        "/portfolio/customize",
        data={
            "title": "Updated Portfolio",
            "bio": "New bio text",
            "status_badge": "Open for Work",
            "section_titles[]": ["Web Apps", "Design"],
            "section_slugs[]": ["", ""],
            "section_order": "hero,sec_web_apps,sec_design",
            "show_stats": "on",
            "show_projects": "on",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    updated = db.get_portfolio(pid)
    assert updated["title"] == "Updated Portfolio"
    sections = db.list_portfolio_sections(pid)
    assert [s["slug"] for s in sections] == ["sec_web_apps", "sec_design"]
