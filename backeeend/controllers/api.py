from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.user_model import User
from models.wishlist_model import Wishlist
from models.perfume_model import Perfume
from services.recommendation_service import RecommendationService
from sqlalchemy import Integer, cast, func
# Hapus sys.path.append jika folder sudah benar dalam struktur package
from flask import send_from_directory


# Inisialisasi Blueprint
api_bp = Blueprint('/api', __name__)

# Inisialisasi service
service = RecommendationService()


@api_bp.route("/recommend", methods=["POST"])
@jwt_required()
def recommend():
    data = request.get_json()
    result = service.recommend(data)
    return jsonify(result)

@api_bp.route("/profile", methods=["GET"])
@jwt_required()
def profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "User not found"}), 404
    return jsonify(user.to_dict())

@api_bp.route("/dropdowns", methods=["GET"])
def dropdowns():
    return jsonify(service.get_unique_values())

@api_bp.route("/wishlist", methods=["GET"])
@jwt_required()
def get_wishlist():
    user_id = get_jwt_identity()

    items = Wishlist.query.filter_by(user_id=user_id).all()

    return jsonify([i.to_dict() for i in items])

@api_bp.route("/perfume", methods=["GET"])
@jwt_required()
def get_AllPerfumes():
    user_id = get_jwt_identity()
    page = int(request.args.get("page", 1))
    accord = request.args.get("Accord", type=str)
    gender = request.args.get("gender", type=str)
    situation = request.args.get("situation", type=str)
    occasion = request.args.get("Occasion", type=str)
    price = request.args.get("price", type=int)
    price_range = request.args.get("price_range", type=str)

    query = Perfume.query
    
    # Pembersihan harga: Rp249.000,00 → 249000
    # Step 1: Hapus prefix Rp/rp
    price_without_prefix = func.replace(
        func.replace(Perfume.price, "Rp", ""),
        "rp", "")
    
    # Step 2: Ambil bagian sebelum koma (menghapus desimal)
    price_before_comma = func.substr(
        price_without_prefix,
        1,
        func.coalesce(
            func.nullif(func.instr(price_without_prefix, ","), 0) - 1,
            func.length(price_without_prefix)
        )
    )
    
    # Step 3: Hapus titik pemisah ribuan dan cast ke Integer
    price_expr = cast(
        func.replace(price_before_comma, ".", ""),
        Integer
    )

    if accord is not None:
        query = query.filter(Perfume.Accord.ilike(f"%{accord}%"))
    
    if gender is not None:
        query = query.filter(func.lower(Perfume.gender) == gender.lower())
    
    if situation is not None:
        query = query.filter(func.lower(Perfume.situation) == situation.lower())
    
    if occasion is not None:
        query = query.filter(func.lower(Perfume.Occasion) == occasion.lower())
    
    if price_range is not None:
        price_range = price_range.strip().lower()
        if price_range == "":
            return jsonify({"msg": "Invalid price_range value"}), 400

        # Ketika price_range aktif, abaikan parameter legacy price sepenuhnya.
        price = None

        if price_range == "basic":
            query = query.filter(price_expr.between(41500, 155000))
        elif price_range == "classic":
            query = query.filter(price_expr.between(155100, 210000))
        elif price_range == "premium":
            query = query.filter(price_expr.between(210100, 251100))
        elif price_range == "luxury":
            query = query.filter(price_expr.between(251200, 349000))
        elif price_range == "elite":
            query = query.filter(price_expr >= 349100)
        else:
            return jsonify({"msg": "Invalid price_range value"}), 400
    elif price is not None:
        query = query.filter(price_expr <= price)

    query = query.order_by(price_expr.asc())
    pagination = query.paginate(page=page, per_page=10, error_out=False)

    return jsonify({
        "data":[i.to_dict() for i in pagination.items],
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": pagination.page
    })

@api_bp.route("/perfume/<int:id>", methods=["GET"])
@jwt_required()
def get_perfume_by_id(id):
    user_id = get_jwt_identity()

    perfume = Perfume.query.get(id)

    if not perfume:
        return jsonify({"msg": "Perfume not found"}),404

    return jsonify(perfume.to_dict())


@api_bp.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory("uploads", filename)