from flask import Blueprint, jsonify, request, abort
from ..database import db
from ..models import Item, Category

items_bp = Blueprint("items", __name__, url_prefix="/items")


@items_bp.get("/")
def list_items():
    items = Item.query.all()
    return jsonify([item.to_dict() for item in items])


@items_bp.get("/<int:item_id>")
def get_item(item_id):
    item = db.get_or_404(Item, item_id)
    return jsonify(item.to_dict())


@items_bp.post("/")
def create_item():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    slug = data.get("slug", "").strip()
    category_id = data.get("category_id")

    if not name:
        abort(400, description="'name' is required")
    if not slug:
        abort(400, description="'slug' is required")
    if not category_id:
        abort(400, description="'category_id' is required")
    if not db.session.get(Category, category_id):
        abort(404, description=f"Category {category_id} not found")
    if Item.query.filter_by(slug=slug).first():
        abort(409, description=f"slug '{slug}' already exists")

    item = Item(
        name=name,
        slug=slug,
        description=data.get("description"),
        website=data.get("website"),
        category_id=category_id,
    )
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201


@items_bp.put("/<int:item_id>")
def update_item(item_id):
    item = db.get_or_404(Item, item_id)
    data = request.get_json(silent=True) or {}

    if "name" in data:
        name = data["name"].strip()
        if not name:
            abort(400, description="'name' cannot be empty")
        item.name = name
    if "slug" in data:
        slug = data["slug"].strip()
        if not slug:
            abort(400, description="'slug' cannot be empty")
        existing = Item.query.filter_by(slug=slug).first()
        if existing and existing.id != item_id:
            abort(409, description=f"slug '{slug}' already exists")
        item.slug = slug
    if "description" in data:
        item.description = data["description"]
    if "website" in data:
        item.website = data["website"]
    if "category_id" in data:
        if not db.session.get(Category, data["category_id"]):
            abort(404, description=f"Category {data['category_id']} not found")
        item.category_id = data["category_id"]

    db.session.commit()
    return jsonify(item.to_dict())


@items_bp.delete("/<int:item_id>")
def delete_item(item_id):
    item = db.get_or_404(Item, item_id)
    db.session.delete(item)
    db.session.commit()
    return "", 204
