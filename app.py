import os
import re
import sqlite3

from flask import Flask, abort, flash, redirect, render_template, request, url_for

import db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", os.urandom(24))


def _get_default_portfolio():
    portfolios = db.list_portfolios()
    return portfolios[0] if portfolios else None


def _slugify(text, fallback):
    cleaned = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return f"sec_{cleaned}" if cleaned else fallback


def _build_layout_blocks(portfolio, sections):
    """Return ordered list of layout blocks ('hero' + each custom project section)."""
    sec_map = {
        s["slug"]: {"type": "section", "slug": s["slug"], "title": s["title"]}
        for s in sections
    }
    valid_keys = ["hero"] + [s["slug"] for s in sections]

    raw_order = (portfolio["section_order"] or "") if portfolio else ""
    ordered_keys = []
    for key in [k.strip() for k in raw_order.split(",") if k.strip()]:
        if (
            key == "projects"
            and "sec_default" in sec_map
            and "sec_default" not in ordered_keys
        ):
            ordered_keys.append("sec_default")
        elif key in valid_keys and key not in ordered_keys:
            ordered_keys.append(key)

    for key in valid_keys:
        if key not in ordered_keys:
            ordered_keys.append(key)

    blocks = []
    for key in ordered_keys:
        if key == "hero":
            blocks.append(
                {"type": "hero", "slug": "hero", "title": "Portfolio Header & Bio"}
            )
        elif key in sec_map:
            blocks.append(sec_map[key])
    return blocks


@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/portfolio")
def index():
    portfolio = _get_default_portfolio()
    projects = db.list_projects()
    sections = (
        db.list_portfolio_sections(portfolio["portfolio_id"]) if portfolio else []
    )
    layout_blocks = _build_layout_blocks(portfolio, sections)

    first_slug = sections[0]["slug"] if sections else "sec_default"
    valid_slugs = {s["slug"] for s in sections}
    projects_by_section = {s["slug"]: [] for s in sections}

    for proj in projects:
        target = (
            proj["section_slug"] if proj["section_slug"] in valid_slugs else first_slug
        )
        projects_by_section.setdefault(target, []).append(proj)

    return render_template(
        "index.html",
        portfolio=portfolio,
        projects=projects,
        sections=sections,
        layout_blocks=layout_blocks,
        projects_by_section=projects_by_section,
    )


@app.route("/portfolio/customize", methods=["POST"])
def customize_portfolio():
    portfolio = _get_default_portfolio()
    if portfolio is None:
        flash("No portfolio exists in the database yet.", "error")
        return redirect(url_for("index"))

    pid = portfolio["portfolio_id"]
    title = request.form.get("title", "").strip() or portfolio["title"]
    bio = request.form.get("bio", "").strip() or portfolio["bio"]
    status_badge = request.form.get("status_badge", "").strip() or "Active Portfolio"

    raw_slugs = request.form.getlist("section_slugs[]")
    raw_titles = request.form.getlist("section_titles[]")

    sections_data = []
    seen_slugs = set()
    for idx, raw_title in enumerate(raw_titles):
        sec_title = raw_title.strip()
        if not sec_title:
            continue
        candidate_slug = raw_slugs[idx].strip() if idx < len(raw_slugs) else ""
        if not candidate_slug or not candidate_slug.startswith("sec_"):
            candidate_slug = _slugify(sec_title, f"sec_{idx + 1}")
        base_slug = candidate_slug
        counter = 2
        while candidate_slug in seen_slugs:
            candidate_slug = f"{base_slug}_{counter}"
            counter += 1
        seen_slugs.add(candidate_slug)
        sections_data.append({"slug": candidate_slug, "title": sec_title})

    if not sections_data:
        sections_data = [{"slug": "sec_default", "title": "Projects"}]

    db.save_portfolio_sections(pid, sections_data)

    raw_order = [
        k.strip() for k in request.form.get("section_order", "").split(",") if k.strip()
    ]
    valid_keys = ["hero"] + [s["slug"] for s in sections_data]
    final_order = [k for k in raw_order if k in valid_keys]
    for k in valid_keys:
        if k not in final_order:
            final_order.append(k)

    show_stats = 1 if request.form.get("show_stats") == "on" else 0
    show_projects = 1 if request.form.get("show_projects") == "on" else 0

    db.update_portfolio_layout(
        portfolio_id=pid,
        title=title,
        bio=bio,
        status_badge=status_badge,
        projects_section_title=sections_data[0]["title"],
        section_order=",".join(final_order),
        show_stats=show_stats,
        show_projects=show_projects,
    )

    flash("Portfolio layout and project sections updated.", "success")
    return redirect(url_for("index"))


@app.route("/projects")
def list_projects():
    projects = db.list_projects()
    return render_template("projects.html", projects=projects)


@app.route("/projects/new", methods=["GET"])
def new_project_form():
    portfolio = _get_default_portfolio()
    sections = (
        db.list_portfolio_sections(portfolio["portfolio_id"]) if portfolio else []
    )
    selected_section = request.args.get("section", "")
    return render_template(
        "project_form.html",
        sections=sections,
        selected_section=selected_section,
    )


@app.route("/projects", methods=["POST"])
def create_project():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category_medium = request.form.get("category_medium", "").strip() or "General"
    release_date = request.form.get("release_date", "").strip() or None
    media_type = request.form.get("media_type", "").strip() or None
    media_url = request.form.get("media_url", "").strip() or None
    section_slug = request.form.get("section_slug", "").strip() or "sec_default"

    if not title or not description:
        flash("Title and description are required.", "error")
        return redirect(url_for("new_project_form"))

    if media_url and not media_type:
        lower = media_url.lower()
        if any(ext in lower for ext in (".jpg", ".jpeg", ".png", ".webp", ".gif")):
            media_type = "image"
        elif any(v in lower for v in ("youtube.com", "youtu.be")):
            media_type = "video"
        else:
            media_type = "audio"

    portfolio = _get_default_portfolio()
    if portfolio is None:
        flash(
            "No portfolio exists in the database yet. Create a user and portfolio first.",
            "error",
        )
        return redirect(url_for("new_project_form"))

    try:
        db.create_project(
            portfolio_id=portfolio["portfolio_id"],
            title=title,
            description=description,
            category_medium=category_medium,
            release_date=release_date,
            media_type=media_type,
            media_url=media_url,
            section_slug=section_slug,
        )
    except sqlite3.IntegrityError as exc:
        flash(
            f"Could not save project because a database rule was violated ({exc}).",
            "error",
        )
        return redirect(url_for("new_project_form"))

    flash(f"'{title}' has been created.", "success")
    return redirect(url_for("index"))


@app.route("/projects/<int:project_id>")
def project_detail(project_id):
    project = db.get_project(project_id)
    if project is None:
        abort(404)
    work_items = db.list_media_for_project(project_id)
    return render_template(
        "project_detail.html", project=project, work_items=work_items
    )


@app.route("/work")
def list_work():
    return redirect(url_for("list_projects"))


@app.route("/work/new", methods=["GET"])
def new_work_form():
    return redirect(url_for("new_project_form"))


@app.route("/work", methods=["POST"])
def create_work():
    return redirect(url_for("new_project_form"))


@app.route("/work/<int:work_id>")
def work_detail(work_id):
    work_item = db.get_media(work_id)
    if work_item and work_item["project_id"]:
        return redirect(url_for("project_detail", project_id=work_item["project_id"]))
    return redirect(url_for("list_projects"))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
