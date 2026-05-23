from flask import Blueprint, jsonify, request, abort
from ..database import db
from ..models import Category

categories_bp = Blueprint("categories", __name__, url_prefix="/categories")


@categories_bp.get("/")
def list_categories():
    categories = Category.query.all()
    return jsonify([c.to_dict() for c in categories])


@categories_bp.get("/<int:category_id>")
def get_category(category_id):
    category = db.get_or_404(Category, category_id)
    return jsonify(category.to_dict())


@categories_bp.post("/")
def create_category():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    slug = data.get("slug", "").strip()

    if not name:
        abort(400, description="'name' is required")
    if not slug:
        abort(400, description="'slug' is required")
    if Category.query.filter_by(slug=slug).first():
        abort(409, description=f"slug '{slug}' already exists")

    category = Category(name=name, slug=slug)
    db.session.add(category)
    db.session.commit()
    return jsonify(category.to_dict()), 201


@categories_bp.put("/<int:category_id>")
def update_category(category_id):
    category = db.get_or_404(Category, category_id)
    data = request.get_json(silent=True) or {}

    if "name" in data:
        name = data["name"].strip()
        if not name:
            abort(400, description="'name' cannot be empty")
        category.name = name
    if "slug" in data:
        slug = data["slug"].strip()
        if not slug:
            abort(400, description="'slug' cannot be empty")
        existing = Category.query.filter_by(slug=slug).first()
        if existing and existing.id != category_id:
            abort(409, description=f"slug '{slug}' already exists")
        category.slug = slug

    db.session.commit()
    return jsonify(category.to_dict())


@categories_bp.delete("/<int:category_id>")
def delete_category(category_id):
    category = db.get_or_404(Category, category_id)
    db.session.delete(category)
    db.session.commit()
    return "", 204
