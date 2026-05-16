from flask import Blueprint, request, jsonify
from models.user_model import User, UserRoleEnum
from models.wishlist_model import Wishlist
from models.perfume_model import Perfume
from services.recommendation_evaluator import RecommendationEvaluator
from middleware.admin_middleware import admin_required
from database.db import db
from werkzeug.utils import secure_filename
import os
import uuid

admin_bp = Blueprint("/api/admin", __name__)

UPLOAD_FOLDER = "uploads"

def sanitize_price_string(raw_price):
    if raw_price is None:
        return None
    if isinstance(raw_price, (int, float)):
        return int(raw_price)

    raw_text = str(raw_price).strip()
    if raw_text == "":
        return None

    raw_text = raw_text.replace("Rp", "").replace("rp", "")
    raw_text = raw_text.split(",", 1)[0].replace(".", "").strip()
    digits = "".join(ch for ch in raw_text if ch.isdigit())
    return int(digits) if digits else None

@admin_bp.route("/perfume", methods=["POST"])
@admin_required
def create_perfume():
    combinedText = request.form.get("top_notes") + request.form.get("mid_notes") + request.form.get("base_notes") + request.form.get("Accord") + request.form.get("Occasion") 

    perfume = Perfume(
        perfume=request.form.get("perfume"),
        brand=request.form.get("brand"),
        price=sanitize_price_string(request.form.get("price")),
        size=request.form.get("size"),
        concentrate=request.form.get("concentrate"),
        top_notes=request.form.get("top_notes"),
        mid_notes=request.form.get("mid_notes"),
        base_notes=request.form.get("base_notes"),
        Accord=request.form.get("Accord"),
        Occasion=request.form.get("Occasion"),
        Mood=request.form.get("Mood"),
        situation=request.form.get("situation"),
        gender=request.form.get("gender"),
        Range=request.form.get("Range"),
        combined_text= combinedText

    )

    file = request.files.get("image")
    
    if file:
        filename = f"{uuid.uuid4()}_{secure_filename(file.filename)}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)

        if not os.path.exists(UPLOAD_FOLDER):
            os.makedirs(UPLOAD_FOLDER)

        file.save(filepath)
        
        perfume.image_file = filename

    db.session.add(perfume)
    db.session.commit()

    return jsonify({
        "message":"Perfume Created",
        "data": perfume.to_dict()
    }),201


@admin_bp.route("/perfume/<int:id>", methods=["PUT"])
@admin_required
def update_perfume(id):
    perfume = Perfume.query.get(id)
    print("data: ", perfume)

    if not perfume:
        return {"error":"product not found"}, 404

    file = request.files.get("image")

    if file:
        filename = f"{uuid.uuid4()}_{secure_filename(file.filename)}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)

        if not os.path.exists(UPLOAD_FOLDER):
            os.makedirs(UPLOAD_FOLDER)

        file.save(filepath)


        if perfume.image_file and os.path.exists(perfume.image_file):
            os.remove(perfume.image_file)
        
        perfume.image_file = filename


    perfume.perfume = request.form.get("perfume", perfume.perfume)
    perfume.brand = request.form.get("brand", perfume.brand)
    price_input = request.form.get("price")
    if price_input is not None:
        sanitized_price = sanitize_price_string(price_input)
        if sanitized_price is not None:
            perfume.price = sanitized_price
    perfume.size = request.form.get("size", perfume.size)
    perfume.concentrate = request.form.get("concentrate", perfume.concentrate)
    perfume.top_notes = request.form.get("top_notes", perfume.top_notes)
    perfume.mid_notes = request.form.get("mid_notes", perfume.mid_notes)
    perfume.base_notes = request.form.get("base_notes", perfume.base_notes)
    perfume.Accord = request.form.get("Accord", perfume.Accord)
    perfume.Occasion = request.form.get("Occasion", perfume.Occasion)
    perfume.Mood = request.form.get("Mood", perfume.Mood)
    perfume.situation = request.form.get("situation", perfume.situation)
    perfume.gender = request.form.get("gender", perfume.gender)
    perfume.Range = request.form.get("Range", perfume.Range)

    db.session.commit()

    return {
        "message":"perfume updated successfully"
    }, 200


@admin_bp.route("/perfume/<int:id>", methods=["DELETE"])
@admin_required
def delete_perfume(id):
    perfume = Perfume.query.get(id)

    if not perfume:
        return jsonify({"message": "Perfume not found"}), 404

    db.session.delete(perfume)
    db.session.commit()

    return jsonify({
        "message": "Perfume deleted"
    })

@admin_bp.route("/perfumes", methods=["GET"])
@admin_required
def get_perfumes():
    perfumes = Perfume.query.all()
    return jsonify([{"id": p.id, "perfume": p.perfume} for p in perfumes])

@admin_bp.route("/users", methods=["GET"])
@admin_required
def get_all_users():
    page = int(request.args.get("page", 1))

    pagination = User.query.paginate(page=page, per_page=10, error_out=False)

    return jsonify({
        "data":[i.to_dict() for i in pagination.items],
        "total": pagination.total,
        "pages":pagination.pages,
        "currrent_page":pagination.page
    })

@admin_bp.route("/evaluation", methods=["GET"])
@admin_required
def get_evaluation():
    try:
        evaluator = RecommendationEvaluator()
        users = User.query.filter_by(role=UserRoleEnum.CUSTOMER).all()

        report = []
        all_ap = []
        all_ndcg = []

        for user in users:
            try:
                wishlist_items = Wishlist.query.filter_by(user_id=user.id).all()
                valid_ids = [item.perfume_id for item in wishlist_items if item.perfume_id is not None]
                missing_count = len(wishlist_items) - len(valid_ids)
                wishlist_details = []
                for item in wishlist_items:
                    if item.perfume_id:
                        perfume_obj = Perfume.query.get(item.perfume_id)
                        if perfume_obj is not None:
                            wishlist_details.append({
                                "name": perfume_obj.perfume or "Data tidak ditemukan",
                                "brand": perfume_obj.brand or "Data tidak ditemukan",
                                "price": float(perfume_obj.price) if perfume_obj.price else 0.0,
                                "range": perfume_obj.Range or "Data tidak ditemukan",
                                "size": float(perfume_obj.size) if perfume_obj.size else 0.0,
                                "accord": perfume_obj.Accord or "Data tidak ditemukan",
                                "situation": perfume_obj.situation or "Data tidak ditemukan",
                                "occasion": perfume_obj.Occasion or "Data tidak ditemukan"
                            })
                        else:
                            wishlist_details.append({
                                "name": item.perfume or "Data tidak ditemukan",
                                "brand": item.brand or "Data tidak ditemukan",
                                "price": float(item.price) if item.price else 0.0,
                                "range": item.range or "Data tidak ditemukan",
                                "size": float(item.size) if item.size else 0.0,
                                "accord": item.accord or "Data tidak ditemukan",
                                "situation": item.situation or "Data tidak ditemukan",
                                "occasion": item.occasion or "Data tidak ditemukan"
                            })
                recommendations = evaluator.get_system_recommendations(user.id)
                actual_wishlist = evaluator.get_user_wishlist(user.id)
                wishlist_count = len(wishlist_items)

                ap, ndcg, rel_list = evaluator.calculate_metrics(recommendations, actual_wishlist)

                if ap is not None:
                    all_ap.append(ap)
                if ndcg is not None:
                    all_ndcg.append(ndcg)

                report.append({
                    "user_name": user.name,
                    "wishlist_count": wishlist_count,
                    "valid_ids": valid_ids,
                    "wishlist_details": wishlist_details,
                    "missing_ids": missing_count,
                    "evaluation_available": ap is not None,
                    "ap": ap,
                    "ndcg": ndcg,
                    "relevansi": rel_list
                })
            except Exception as e:
                report.append({
                    "user_name": user.name,
                    "error": str(e),
                    "wishlist_count": 0,
                    "valid_ids": [],
                    "missing_ids": 0,
                    "evaluation_available": False,
                    "ap": None,
                    "ndcg": None,
                    "relevansi": []
                })

        # Sort report by AP descending
        report.sort(key=lambda x: x.get('ap') or 0, reverse=True)

        return jsonify({
            "summary": {
                "map": round(sum(all_ap) / len(all_ap), 3) if all_ap else 0,
                "mean_ndcg": round(sum(all_ndcg) / len(all_ndcg), 3) if all_ndcg else 0
            },
            "details": report
        }), 200
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500

@admin_bp.route("/users/<int:id>", methods=["DELETE"])
@admin_required
def delete_user(id):
    user = User.query.get(id)

    if not user:
        return jsonify({"message":"User doesn't exist"}), 404
    
    db.session.delete(user)
    db.session.commit()

    return jsonify({
        "message":"User deleted"
    })