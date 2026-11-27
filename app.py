import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, abort, flash
import db

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", os.urandom(24))


def _get_default_portfolio():
    portfolios = db.list_portfolios()
    return portfolios[0] if portfolios else None


@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/portfolio")
def index():
    portfolio = _get_default_portfolio()
    projects = db.list_projects()
    featured_work = db.list_media()[:6]
    return render_template(
        "index.html",
        portfolio=portfolio,
        projects=projects,
        featured_work=featured_work,
    )


@app.route("/projects")
def list_projects():
    projects = db.list_projects()
    return render_template("projects.html", projects=projects)


@app.route("/projects/new", methods=["GET"])
def new_project_form():
    return render_template("project_form.html")


@app.route("/projects", methods=["POST"])
def create_project():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category_medium = request.form.get("category_medium", "").strip() or "General"
    release_date = request.form.get("release_date", "").strip() or None

    if not title or not description:
        flash("Title and description are required.", "error")
        return redirect(url_for("new_project_form"))

    portfolio = _get_default_portfolio()
    if portfolio is None:
        flash("No portfolio exists in the database yet. Create a user and portfolio first.", "error")
        return redirect(url_for("new_project_form"))

    try:
        db.create_project(
            portfolio_id=portfolio["portfolio_id"],
            title=title,
            description=description,
            category_medium=category_medium,
            release_date=release_date,
        )
    except sqlite3.IntegrityError as exc:
        flash(f"Could not save project because a database rule was violated ({exc}).", "error")
        return redirect(url_for("new_project_form"))

    flash(f"'{title}' has been created.", "success")
    return redirect(url_for("list_projects"))


@app.route("/projects/<int:project_id>")
def project_detail(project_id):
    project = db.get_project(project_id)
    if project is None:
        abort(404)
    work_items = db.list_media_for_project(project_id)
    return render_template("project_detail.html", project=project, work_items=work_items)


@app.route("/work")
def list_work():
    work_items = db.list_media()
    return render_template("work.html", work_items=work_items)


@app.route("/work/new", methods=["GET"])
def new_work_form():
    projects = db.list_projects()
    return render_template("work_form.html", projects=projects)


@app.route("/work", methods=["POST"])
def create_work():
    file_name = (request.form.get("file_name") or request.form.get("title") or "").strip()
    file_type = (request.form.get("file_type") or request.form.get("media_type") or "").strip()
    file_url = (request.form.get("file_url") or request.form.get("media_url") or "").strip()
    project_id_raw = request.form.get("project_id", "").strip()

    if not file_name or not file_type or not file_url or not project_id_raw:
        flash("All fields are required to create a work item.", "error")
        return redirect(url_for("new_work_form"))

    try:
        project_id = int(project_id_raw)
    except ValueError:
        flash("Selected project ID must be a valid integer.", "error")
        return redirect(url_for("new_work_form"))

    try:
        db.create_media(
            project_id=project_id,
            file_name=file_name,
            file_type=file_type,
            file_url=file_url,
        )
    except sqlite3.IntegrityError as exc:
        flash(f"Could not save work item because a database rule was violated ({exc}).", "error")
        return redirect(url_for("new_work_form"))

    flash(f"'{file_name}' has been created.", "success")
    return redirect(url_for("list_work"))


@app.route("/work/<int:work_id>")
def work_detail(work_id):
    work_item = db.get_media(work_id)
    if work_item is None:
        abort(404)
    return render_template("work_detail.html", work_item=work_item)


if __name__ == "__main__":
    app.run(debug=True)