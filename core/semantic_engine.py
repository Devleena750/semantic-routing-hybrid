from sentence_transformers import SentenceTransformer
import numpy as np


class SemanticEngine:

    def __init__(self):

        print("Loading semantic model...")

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        print("Semantic model loaded successfully!")

    def encode(self, text):

        return self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    def encode_batch(self, texts):

        return self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    def similarity(self, text1, text2):

        embedding1 = self.encode(text1)
        embedding2 = self.encode(text2)

        return float(
            np.dot(
                embedding1,
                embedding2
            )
        )

    def similarity_with_embeddings(
            self,
            query_embedding,
            reference_embeddings
    ):

        return np.dot(
            reference_embeddings,
            query_embedding
        )