import math

from models.wishlist_model import Wishlist
from models.perfume_model import Perfume
from services.recommendation_service import RecommendationService


class RecommendationEvaluator:
    def __init__(self):
        self.recommendation_service = RecommendationService()

    def get_user_wishlist(self, user_id):
        wishlist_items = Wishlist.query.filter_by(user_id=user_id).all()
        perfume_ids = [item.perfume_id for item in wishlist_items if item.perfume_id is not None]
        print(f"DEBUG get_user_wishlist: user_id={user_id}, items={len(wishlist_items)}, valid_ids={perfume_ids}")
        return perfume_ids

    def get_system_recommendations(self, user_id, top_n=7):
        wishlist_items = Wishlist.query.filter_by(user_id=user_id).all()

        if wishlist_items:
            # Ambil semua perfume_id yang valid dari wishlist
            perfume_ids = [item.perfume_id for item in wishlist_items if item.perfume_id is not None]
            if perfume_ids:
                # Ambil data perfume dari database
                perfumes = Perfume.query.filter(Perfume.id.in_(perfume_ids)).all()
                if perfumes:
                    # Gabungkan atribut dari semua perfumes di wishlist
                    accords = [p.Accord for p in perfumes if p.Accord]
                    occasions = [p.Occasion for p in perfumes if p.Occasion]
                    situations = [p.situation for p in perfumes if p.situation]
                    genders = [p.gender for p in perfumes if p.gender]
                    concentrates = [p.concentrate for p in perfumes if p.concentrate]
                    moods = [p.Mood for p in perfumes if p.Mood]
                    sizes = [p.size for p in perfumes if p.size]

                    # Gabungkan teks untuk TF-IDF
                    accord_text = " ".join(sorted(set(accords)))
                    occasion_text = " ".join(sorted(set(occasions)))
                    situation_text = " ".join(sorted(set(situations)))
                    gender_text = " ".join(sorted(set(genders)))
                    concentrate_text = " ".join(sorted(set(concentrates)))
                    mood_text = " ".join(sorted(set(moods)))
                    size_value = sum(sizes) / len(sizes) if sizes else 0

                    preferences = {
                        "Accord": accord_text,
                        "Mood": mood_text,
                        "Occasion": occasion_text,
                        "situation": situation_text,
                        "gender": gender_text,
                        "concentrate": concentrate_text,
                        "size": size_value,
                    }

                    try:
                        results = self.recommendation_service.recommend(preferences, top_n=top_n)
                        recommended_ids = [int(item["id"]) for item in results if item.get("id") is not None]
                        print(f"DEBUG get_system_recommendations: user_id={user_id}, preferences={preferences}, recommended_ids={recommended_ids}")
                        return recommended_ids[:top_n]
                    except Exception as e:
                        print(f"DEBUG get_system_recommendations error: {e}")
                        pass

        # Fallback ke default jika tidak ada wishlist atau error
        default_perfumes = Perfume.query.limit(top_n).all()
        default_ids = [p.id for p in default_perfumes]
        print(f"DEBUG get_system_recommendations: user_id={user_id}, using default_ids={default_ids}")
        return default_ids

    def calculate_metrics(self, predicted_ids, actual_ids):
        print(f"DEBUG: Predicted IDs: {predicted_ids} (type: {type(predicted_ids)}, len: {len(predicted_ids)})")
        print(f"DEBUG: Actual IDs: {actual_ids} (type: {type(actual_ids)}, len: {len(actual_ids)})")

        relevansi = [1 if pid in actual_ids else 0 for pid in predicted_ids]
        print(f"DEBUG: Relevansi: {relevansi}")

        if not actual_ids:
            print("DEBUG: No actual IDs, returning None")
            return None, None, relevansi

        hits = 0
        sum_precision = 0
        for i, rel in enumerate(relevansi):
            if rel == 1:
                hits += 1
                sum_precision += hits / (i + 1)

        ap = sum_precision / len(actual_ids)

        dcg = sum([rel / math.log2(i + 2) for i, rel in enumerate(relevansi)])
        ideal_relevansi = sorted(relevansi, reverse=True)
        idcg = sum([rel / math.log2(i + 2) for i, rel in enumerate(ideal_relevansi)])
        ndcg = dcg / idcg if idcg > 0 else 0

        print(f"DEBUG: AP: {ap}, NDCG: {ndcg}")

        return round(ap, 3), round(ndcg, 3), relevansi
