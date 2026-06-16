# recognition.py

import numpy as np
from models import get_all_embeddings


def cosine(a, b):
    return float(np.dot(a, b))


def recognize(emb, threshold=0.38):

    data = get_all_embeddings()

    best_score = 0
    best = None

    for person_type, person_id, db_emb in data:

        db_emb = np.array(db_emb, dtype=np.float32)
        score = cosine(emb, db_emb)

        if score > best_score:
            best_score = score
            best = (person_type, person_id)

    if best_score > threshold:
        return best[0], best[1], best_score

    return None, None, best_score

