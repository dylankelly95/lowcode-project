import os
import sqlite3


def ensure_portfolio_layout_columns(conn):
    """Safely add multi-section layout and project media columns to existing SQLite databases."""
    tables = {
        row["name"]
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
    }
    if "portfolios" in tables:
        existing_cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(portfolios)").fetchall()
        }
        migrations = [
            ("status_badge", "TEXT NOT NULL DEFAULT 'Active Portfolio'"),
            ("work_section_title", "TEXT NOT NULL DEFAULT 'Featured Work Items'"),
            ("projects_section_title", "TEXT NOT NULL DEFAULT 'Projects'"),
            ("section_order", "TEXT NOT NULL DEFAULT 'hero,sec_default'"),
            ("show_stats", "INTEGER NOT NULL DEFAULT 1"),
            ("show_work", "INTEGER NOT NULL DEFAULT 1"),
            ("show_projects", "INTEGER NOT NULL DEFAULT 1"),
        ]
        for col_name, col_def in migrations:
            if col_name not in existing_cols:
                conn.execute(f"ALTER TABLE portfolios ADD COLUMN {col_name} {col_def}")

    if "projects" in tables:
        proj_cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(projects)").fetchall()
        }
        if "media_type" not in proj_cols:
            conn.execute("ALTER TABLE projects ADD COLUMN media_type TEXT")
        if "media_url" not in proj_cols:
            conn.execute("ALTER TABLE projects ADD COLUMN media_url TEXT")
        if "section_slug" not in proj_cols:
            conn.execute(
                "ALTER TABLE projects ADD COLUMN section_slug TEXT NOT NULL DEFAULT 'sec_default'"
            )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS portfolio_sections (
            section_id INTEGER PRIMARY KEY AUTOINCREMENT,
            portfolio_id INTEGER NOT NULL REFERENCES portfolios(portfolio_id) ON DELETE CASCADE,
            slug TEXT NOT NULL,
            title TEXT NOT NULL,
            sort_order INTEGER NOT NULL DEFAULT 0,
            UNIQUE(portfolio_id, slug)
        )
        """
    )

    if "portfolios" in tables:
        portfolios = conn.execute(
            "SELECT portfolio_id, projects_section_title FROM portfolios"
        ).fetchall()
        for p in portfolios:
            pid = p["portfolio_id"]
            count = conn.execute(
                "SELECT COUNT(*) AS c FROM portfolio_sections WHERE portfolio_id = ?",
                (pid,),
            ).fetchone()["c"]
            if count == 0:
                default_title = (
                    p["projects_section_title"] or ""
                ).strip() or "Projects"
                conn.execute(
                    "INSERT INTO portfolio_sections (portfolio_id, slug, title, sort_order) VALUES (?, 'sec_default', ?, 1)",
                    (pid, default_title),
                )

    conn.commit()


def get_connection():
    """Open a SQLite connection with row access by column name and foreign keys enabled."""
    db_path = os.environ.get("DATABASE_PATH", "app.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    ensure_portfolio_layout_columns(conn)
    return conn


# --- USERS ---


def create_user(email, full_name, username):
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO users (email, full_name, username) VALUES (?, ?, ?)",
            (email, full_name, username),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_user(user_id):
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
    finally:
        conn.close()


def list_users():
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM users ORDER BY user_id ASC").fetchall()
    finally:
        conn.close()


def update_user(user_id, email, full_name, username):
    conn = get_connection()
    try:
        cur = conn.execute(
            "UPDATE users SET email = ?, full_name = ?, username = ? WHERE user_id = ?",
            (email, full_name, username, user_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_user(user_id):
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# --- ROLES ---


def create_role(role_name):
    conn = get_connection()
    try:
        cur = conn.execute("INSERT INTO roles (role_name) VALUES (?)", (role_name,))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_role(role_id):
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM roles WHERE role_id = ?", (role_id,)
        ).fetchone()
    finally:
        conn.close()


def list_roles():
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM roles ORDER BY role_id ASC").fetchall()
    finally:
        conn.close()


def update_role(role_id, role_name):
    conn = get_connection()
    try:
        cur = conn.execute(
            "UPDATE roles SET role_name = ? WHERE role_id = ?",
            (role_name, role_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_role(role_id):
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM roles WHERE role_id = ?", (role_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# --- USER ROLES ---


def assign_user_role(user_id, role_id):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO user_roles (user_id, role_id) VALUES (?, ?)",
            (user_id, role_id),
        )
        conn.commit()
        return True
    finally:
        conn.close()


def get_user_role(user_id, role_id):
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM user_roles WHERE user_id = ? AND role_id = ?",
            (user_id, role_id),
        ).fetchone()
    finally:
        conn.close()


def list_user_roles(user_id=None):
    conn = get_connection()
    try:
        if user_id is not None:
            return conn.execute(
                """
                SELECT ur.user_id, ur.role_id, r.role_name
                FROM user_roles ur
                JOIN roles r ON ur.role_id = r.role_id
                WHERE ur.user_id = ?
                ORDER BY r.role_name ASC
                """,
                (user_id,),
            ).fetchall()
        return conn.execute(
            """
            SELECT ur.user_id, ur.role_id, u.username, r.role_name
            FROM user_roles ur
            JOIN users u ON ur.user_id = u.user_id
            JOIN roles r ON ur.role_id = r.role_id
            ORDER BY ur.user_id ASC, ur.role_id ASC
            """
        ).fetchall()
    finally:
        conn.close()


def update_user_role(user_id, old_role_id, new_role_id):
    conn = get_connection()
    try:
        cur = conn.execute(
            "UPDATE user_roles SET role_id = ? WHERE user_id = ? AND role_id = ?",
            (new_role_id, user_id, old_role_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def remove_user_role(user_id, role_id):
    conn = get_connection()
    try:
        cur = conn.execute(
            "DELETE FROM user_roles WHERE user_id = ? AND role_id = ?",
            (user_id, role_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# --- PORTFOLIOS & CUSTOM SECTIONS ---


def create_portfolio(user_id, title, bio, theme=None):
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO portfolios (user_id, title, bio, theme) VALUES (?, ?, ?, ?)",
            (user_id, title, bio, theme),
        )
        pid = cur.lastrowid
        conn.execute(
            "INSERT INTO portfolio_sections (portfolio_id, slug, title, sort_order) VALUES (?, 'sec_default', 'Projects', 1)",
            (pid,),
        )
        conn.commit()
        return pid
    finally:
        conn.close()


def get_portfolio(portfolio_id):
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM portfolios WHERE portfolio_id = ?", (portfolio_id,)
        ).fetchone()
    finally:
        conn.close()


def get_first_portfolio():
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM portfolios ORDER BY portfolio_id ASC LIMIT 1"
        ).fetchone()
    finally:
        conn.close()


def list_portfolios():
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM portfolios ORDER BY portfolio_id ASC"
        ).fetchall()
    finally:
        conn.close()


def list_portfolio_sections(portfolio_id):
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT * FROM portfolio_sections
            WHERE portfolio_id = ?
            ORDER BY sort_order ASC, section_id ASC
            """,
            (portfolio_id,),
        ).fetchall()
    finally:
        conn.close()


def save_portfolio_sections(portfolio_id, sections_data):
    """Replace custom project sections for a portfolio and reassign orphaned projects to the first section."""
    conn = get_connection()
    try:
        if not sections_data:
            sections_data = [{"slug": "sec_default", "title": "Projects"}]

        conn.execute(
            "DELETE FROM portfolio_sections WHERE portfolio_id = ?", (portfolio_id,)
        )
        valid_slugs = []
        for idx, item in enumerate(sections_data):
            slug = item["slug"]
            title = item["title"]
            valid_slugs.append(slug)
            conn.execute(
                """
                INSERT INTO portfolio_sections (portfolio_id, slug, title, sort_order)
                VALUES (?, ?, ?, ?)
                """,
                (portfolio_id, slug, title, idx),
            )

        first_slug = valid_slugs[0]
        placeholders = ",".join("?" for _ in valid_slugs)
        conn.execute(
            f"""
            UPDATE projects
            SET section_slug = ?
            WHERE portfolio_id = ?
              AND (section_slug IS NULL OR section_slug = '' OR section_slug NOT IN ({placeholders}))
            """,
            [first_slug, portfolio_id, *valid_slugs],
        )
        conn.commit()
    finally:
        conn.close()


def update_portfolio(portfolio_id, title, bio, theme=None):
    conn = get_connection()
    try:
        cur = conn.execute(
            "UPDATE portfolios SET title = ?, bio = ?, theme = ? WHERE portfolio_id = ?",
            (title, bio, theme, portfolio_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def update_portfolio_layout(
    portfolio_id,
    title,
    bio,
    status_badge,
    projects_section_title,
    section_order,
    show_stats=1,
    show_projects=1,
):
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            UPDATE portfolios
            SET title = ?,
                bio = ?,
                status_badge = ?,
                projects_section_title = ?,
                section_order = ?,
                show_stats = ?,
                show_projects = ?
            WHERE portfolio_id = ?
            """,
            (
                title,
                bio,
                status_badge,
                projects_section_title,
                section_order,
                1 if show_stats else 0,
                1 if show_projects else 0,
                portfolio_id,
            ),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_portfolio(portfolio_id):
    conn = get_connection()
    try:
        cur = conn.execute(
            "DELETE FROM portfolios WHERE portfolio_id = ?", (portfolio_id,)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# --- PROJECTS ---


def create_project(
    portfolio_id,
    title,
    description,
    category_medium,
    release_date=None,
    media_type=None,
    media_url=None,
    section_slug="sec_default",
):
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO projects (portfolio_id, title, description, category_medium, release_date, media_type, media_url, section_slug)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                portfolio_id,
                title,
                description,
                category_medium,
                release_date,
                media_type,
                media_url,
                section_slug or "sec_default",
            ),
        )
        project_id = cur.lastrowid
        if media_type and media_url:
            conn.execute(
                """
                INSERT INTO media (project_id, file_name, file_type, file_url)
                VALUES (?, ?, ?, ?)
                """,
                (project_id, title, media_type, media_url),
            )
        conn.commit()
        return project_id
    finally:
        conn.close()


def get_project(project_id):
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT
                p.*,
                p.project_id AS id,
                COALESCE(NULLIF(p.media_type, ''), (
                    SELECT m.file_type FROM media m
                    WHERE m.project_id = p.project_id
                    ORDER BY m.media_id DESC LIMIT 1
                )) AS file_type,
                COALESCE(NULLIF(p.media_url, ''), (
                    SELECT m.file_url FROM media m
                    WHERE m.project_id = p.project_id
                    ORDER BY m.media_id DESC LIMIT 1
                )) AS file_url,
                p.title AS file_name
            FROM projects p
            WHERE p.project_id = ?
            """,
            (project_id,),
        ).fetchone()
    finally:
        conn.close()


def list_projects():
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT
                p.*,
                p.project_id AS id,
                COALESCE(NULLIF(p.media_type, ''), (
                    SELECT m.file_type FROM media m
                    WHERE m.project_id = p.project_id
                    ORDER BY m.media_id DESC LIMIT 1
                )) AS file_type,
                COALESCE(NULLIF(p.media_url, ''), (
                    SELECT m.file_url FROM media m
                    WHERE m.project_id = p.project_id
                    ORDER BY m.media_id DESC LIMIT 1
                )) AS file_url,
                p.title AS file_name
            FROM projects p
            ORDER BY p.project_id DESC
            """
        ).fetchall()
    finally:
        conn.close()


def update_project(
    project_id, portfolio_id, title, description, category_medium, release_date=None
):
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            UPDATE projects
            SET portfolio_id = ?, title = ?, description = ?, category_medium = ?, release_date = ?
            WHERE project_id = ?
            """,
            (
                portfolio_id,
                title,
                description,
                category_medium,
                release_date,
                project_id,
            ),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_project(project_id):
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM projects WHERE project_id = ?", (project_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


# --- MEDIA ---


def create_media(project_id, file_name, file_type, file_url):
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            INSERT INTO media (project_id, file_name, file_type, file_url)
            VALUES (?, ?, ?, ?)
            """,
            (project_id, file_name, file_type, file_url),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_media(media_id):
    conn = get_connection()
    try:
        return conn.execute(
            """
            SELECT m.*, m.media_id AS id, p.title AS project_title
            FROM media m
            LEFT JOIN projects p ON m.project_id = p.project_id
            WHERE m.media_id = ?
            """,
            (media_id,),
        ).fetchone()
    finally:
        conn.close()


def list_media(project_id=None):
    conn = get_connection()
    try:
        if project_id is not None:
            return conn.execute(
                """
                SELECT m.*, m.media_id AS id, p.title AS project_title
                FROM media m
                LEFT JOIN projects p ON m.project_id = p.project_id
                WHERE m.project_id = ?
                ORDER BY m.media_id DESC
                """,
                (project_id,),
            ).fetchall()
        return conn.execute(
            """
            SELECT m.*, m.media_id AS id, p.title AS project_title
            FROM media m
            LEFT JOIN projects p ON m.project_id = p.project_id
            ORDER BY m.media_id DESC
            """
        ).fetchall()
    finally:
        conn.close()


def list_media_for_project(project_id):
    return list_media(project_id=project_id)


def update_media(media_id, project_id, file_name, file_type, file_url):
    conn = get_connection()
    try:
        cur = conn.execute(
            """
            UPDATE media
            SET project_id = ?, file_name = ?, file_type = ?, file_url = ?
            WHERE media_id = ?
            """,
            (project_id, file_name, file_type, file_url, media_id),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def delete_media(media_id):
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM media WHERE media_id = ?", (media_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()
