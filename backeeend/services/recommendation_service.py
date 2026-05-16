import pandas as pd
import numpy as np

from models.perfume_model import Perfume

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, MinMaxScaler
from sklearn.metrics.pairwise import cosine_similarity
from scipy.sparse import hstack

from services.preprocess import preprocess_data

class RecommendationService:

    def __init__(self):
        self.is_initialize = False

    def init_model(self):
        self.df = self.load_from_db()

        if self.df.empty:
            raise ValueError("No perfume data available for recommendations")

        # TF-IDF
        self.tfidf = TfidfVectorizer(stop_words='english')
        self.tfidf_matrix = self.tfidf.fit_transform(self.df['combined_text'])

        # OneHot
        self.onehot_cols = ['Occasion', 'situation', 'gender',]
        self.onehot = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
        self.onehot_matrix = self.onehot.fit_transform(self.df[self.onehot_cols])

        # Ordinal
        self.ordinal_cols = ['concentrate']
        self.ordinal = OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1)
        self.ordinal_matrix = self.ordinal.fit_transform(self.df[self.ordinal_cols])

        # Numeric
        self.num_cols = ['size']
        self.scaler = MinMaxScaler()
        self.num_matrix = self.scaler.fit_transform(self.df[self.num_cols])

        # Final matrix
        self.final_matrix = hstack([
            self.tfidf_matrix,
            self.onehot_matrix,
            self.ordinal_matrix,
            self.num_matrix
        ])
        self.is_initialize = True

    def load_from_db(self) :
        perfumes = Perfume.query.all()

        data = [perfume.to_dict() for perfume in perfumes]

        return pd.DataFrame(data)

    def recommend(self, preferences, top_n=7):
        if not self.is_initialize : 
            self.init_model()

        text_input = (
            preferences.get('Accord', '') + ' ' +
            preferences.get('Mood', '')
        ).lower().strip()

        text_vec = self.tfidf.transform([text_input])

        onehot_input = pd.DataFrame([{
            'Occasion': preferences.get('Occasion', ''),
            'situation': preferences.get('situation', ''),
            'gender': preferences.get('gender', ''),
        }])
        onehot_vec = self.onehot.transform(onehot_input)

        ordinal_input = pd.DataFrame([{
            'concentrate': preferences.get('concentrate', 'unknown') or 'unknown'
        }])
        ordinal_vec = self.ordinal.transform(ordinal_input)

        num_input = np.array([[preferences.get('size', 0)]])
        num_vec = self.scaler.transform(num_input)

        user_vector = hstack([
            text_vec,
            onehot_vec,
            ordinal_vec,
            num_vec
        ])

        similarity = cosine_similarity(user_vector, self.final_matrix).flatten()
        top_indices = similarity.argsort()[::-1][:top_n]

        results = self.df.iloc[top_indices].copy()
        results['similarity'] = (similarity[top_indices] * 100).round(2)

        return results.to_dict(orient='records')
    
    def get_unique_values(self):
        if not self.is_initialize : 
            self.init_model()
        def split_unique(series):
            values = set()
            for item in series.dropna():
                parts = str(item).split()
                for p in parts:
                    if p.strip():
                        values.add(p.strip().lower())
            return sorted(values)

        return {
            "Accord": [{"label": v.title(), "value": v} for v in split_unique(self.df["Accord"])],
            "situation": [{"label": v.title(), "value": v} for v in self.df["situation"].unique()],
            "Occasion": [{"label": v.title(), "value": v} for v in self.df["Occasion"].unique()],
            "Range": [{"label": v.title(), "value": v} for v in self.df["Range"].unique()],
            "size": [{"label": str(v), "value": v} for v in sorted(self.df["size"].unique())],
            "gender": [{"label": v.title(), "value": v} for v in self.df["gender"].unique()]
        }

def safe_value(val, default='unknown'):
    if val is None or val == '':
        return default
    return val