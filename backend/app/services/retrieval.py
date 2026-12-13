from .catalog import products, ingredients
import re, math

def tokens(s):
    return set(re.findall(r'[a-z0-9]+', s.lower()))

def hybrid_search(query, limit=5):
    q = tokens(query)
    docs = []
    for p in products():
        text = " ".join([p["name"], p["description"], *p["ingredients"], *p["concerns"]])
        dt = tokens(text)
        overlap = len(q & dt)
        dense_proxy = overlap / max(1, math.sqrt(len(q)*len(dt)))
        sparse = overlap
        docs.append({"id": p["id"], "title": p["name"], "text": p["description"],
            "source": "synthetic_catalog.json", "dense_proxy_score": round(dense_proxy, 4),
            "sparse_overlap": sparse, "fused_score": round(1/(60+1) + (1/(60+1) if sparse else 0), 5)})
    docs.sort(key=lambda x: (x["sparse_overlap"], x["dense_proxy_score"]), reverse=True)
    return {"query": query, "results": docs[:limit], "method": "LEXICAL_OVERLAP_PLUS_DENSE_PROXY_RANKING",
        "warning": "Dense score is a transparent lexical proxy, not an embedding model. pgvector/embeddings are not configured.",
        "provenance": "SYNTHETIC_CATALOG"}
