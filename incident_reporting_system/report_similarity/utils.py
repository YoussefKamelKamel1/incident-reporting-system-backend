import numpy as np
from sentence_transformers import SentenceTransformer

# Load a pre-trained model once for reuse.
model = SentenceTransformer('all-MiniLM-L6-v2')

def generate_embedding(text: str):
    """
    Generate an embedding for the given text using a pre-trained SentenceTransformer model.
    Returns the embedding as a list of floats.
    """
    embedding = model.encode(text)
    return embedding.tolist()

def cosine_similarity(vec1, vec2):
    """
    Compute cosine similarity between two vectors.
    Returns a float value between -1 and 1.
    """
    vec1 = np.array(vec1)
    vec2 = np.array(vec2)
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot_product / (norm1 * norm2)
