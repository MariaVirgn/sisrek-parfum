from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.wishlist_model import Wishlist
from models.perfume_model import Perfume
from database.db import db

wishlist_bp = Blueprint("wishlist", __name__)

# ADD WISHLIST
@wishlist_bp.route("/wishlist", methods=["POST"])
@jwt_required()
def add_wishlist():
    user_id = get_jwt_identity()
    data = request.get_json()

    perfume_name = data.get("perfume")
    perfume_record = None
    perfume_id = None

    if perfume_name:
        perfume_record = Perfume.query.filter(Perfume.perfume.ilike(perfume_name)).first()
        if perfume_record:
            perfume_id = perfume_record.id

    item = Wishlist(
        user_id=user_id,
        perfume_id=perfume_id,
        perfume=perfume_name,
        brand=data.get("brand"),
        price=data.get("price"),
        range=data.get("range"),
        size=data.get("size"),
        accord=data.get("accord"),
        situation=data.get("situation"),
        occasion=data.get("occasion")
    )

    db.session.add(item)
    db.session.commit()

    return jsonify({"msg": "Added to wishlist", "perfume_id": perfume_id})

# --- TAMBAHKAN KODE DI BAWAH INI ---

# DELETE WISHLIST
@wishlist_bp.route("/wishlist/<int:item_id>", methods=["DELETE"])
@jwt_required()
def delete_wishlist(item_id):
    user_id = get_jwt_identity()
    
    # Mencari item wishlist berdasarkan ID item dan ID user yang sedang login
    # Ini penting agar user tidak bisa menghapus wishlist milik orang lain lewat API
    item = Wishlist.query.filter_by(id=item_id, user_id=user_id).first()

    if not item:
        return jsonify({"msg": "Item tidak ditemukan atau Anda tidak memiliki akses"}), 404

    try:
        db.session.delete(item)
        db.session.commit()
        return jsonify({"msg": "Berhasil dihapus dari wishlist"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "Gagal menghapus", "error": str(e)}), 500