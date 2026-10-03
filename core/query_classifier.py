from core.semantic_engine import SemanticEngine
from core.data_loader import DataLoader


class QueryClassifier:

    def __init__(self):

        self.engine = SemanticEngine()

        loader = DataLoader()

        self.data = loader.load_data()

        self.reference_queries = (
            self.data["query"]
            .astype(str)
            .tolist()
        )

        print("Precomputing reference embeddings...")

        self.reference_embeddings = (
            self.engine.encode_batch(
                self.reference_queries
            )
        )

        print("Reference embeddings ready!")

        self.cache = {}
        self.cache_limit = 200

    def determine_confidence(
            self,
            best_score,
            second_score
    ):

        score_gap = best_score - second_score

        if (
                best_score >= 0.75
                and score_gap >= 0.08
        ):
            return "high"

        if (
                best_score >= 0.60
                and score_gap >= 0.04
        ):
            return "medium"

        if best_score >= 0.50:
            return "low"

        return "very_low"

    def classify(self, user_query):

        cache_key = user_query.strip().lower()

        if cache_key in self.cache:

            return self.cache[cache_key]

        query_embedding = self.engine.encode(
            user_query
        )

        similarities = (
            self.engine.similarity_with_embeddings(
                query_embedding,
                self.reference_embeddings
            )
        )

        ranked_indices = (
            similarities.argsort()[::-1]
        )

        best_index = int(
            ranked_indices[0]
        )

        best_score = float(
            similarities[best_index]
        )

        if len(ranked_indices) > 1:

            second_index = int(
                ranked_indices[1]
            )

            second_score = float(
                similarities[second_index]
            )

        else:

            second_score = 0.0

        score_gap = (
                best_score -
                second_score
        )

        confidence = self.determine_confidence(
            best_score,
            second_score
        )

        best_row = self.data.iloc[
            best_index
        ]

        top_matches = []

        for index in ranked_indices[:3]:

            row = self.data.iloc[
                int(index)
            ]

            top_matches.append({

                "query": str(
                    row["query"]
                ),

                "similarity": float(
                    similarities[index]
                ),

                "intent": str(
                    row["intent"]
                ),

                "complexity": str(
                    row["complexity"]
                ),

                "preferred_service": str(
                    row["preferred_service"]
                )

            })

        result = {

            "matched_query": str(
                best_row["query"]
            ),

            "similarity": best_score,

            "second_similarity": second_score,

            "score_gap": score_gap,

            "confidence": confidence,

            "intent": str(
                best_row["intent"]
            ),

            "complexity": str(
                best_row["complexity"]
            ),

            "preferred_service": str(
                best_row["preferred_service"]
            ),

            "estimated_cost": float(
                best_row["cost"]
            ),

            "top_matches": top_matches

        }

        if len(self.cache) >= self.cache_limit:

            oldest_key = next(
                iter(self.cache)
            )

            del self.cache[
                oldest_key
            ]

        self.cache[
            cache_key
        ] = result

        return result