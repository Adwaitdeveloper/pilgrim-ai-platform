from .catalog import products
import math
import re


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def cosine_dense(query, document):
    q = set(tokens(query)); d = set(tokens(document)); overlap = len(q & d)
    return overlap / (math.sqrt(len(q) * len(d)) or 1)


def bm25_score(query, document, corpus_size, average_length):
    terms = tokens(query); doc_terms = tokens(document); k1, b = 1.5, 0.75
    doc_len = len(doc_terms); score = 0.0
    for term in set(terms):
        frequency = doc_terms.count(term)
        if not frequency:
            continue
        containing = sum(term in tokens(p["name"] + " " + p["description"] + " " + " ".join(p["ingredients"])) for p in products())
        idf = math.log(1 + (corpus_size - containing + 0.5) / (containing + 0.5))
        score += idf * (frequency * (k1 + 1)) / (frequency + k1 * (1 - b + b * doc_len / average_length))
    return score


def hybrid_search(query, limit=5):
    catalog = products()
    average_length = sum(len(tokens(p["name"] + " " + p["description"] + " " + " ".join(p["ingredients"]))) for p in catalog) / max(1, len(catalog))
    ranked = []
    for product in catalog:
        document = " ".join([product["name"], product["description"], *product["ingredients"], *product["concerns"]])
        ranked.append({"product": product, "dense": cosine_dense(query, document),
                       "sparse": bm25_score(query, document, len(catalog), average_length)})

    dense_order = sorted(ranked, key=lambda x: x["dense"], reverse=True)
    sparse_order = sorted(ranked, key=lambda x: x["sparse"], reverse=True)
    c = 60
    results = []
    for item in ranked:
        dense_rank = dense_order.index(item) + 1
        sparse_rank = sparse_order.index(item) + 1
        rrf = 1 / (c + dense_rank) + 1 / (c + sparse_rank)
        p = item["product"]
        results.append({"id": p["id"], "title": p["name"], "text": p["description"],
                        "source": "synthetic_catalog.json", "dense_score": round(item["dense"], 4),
                        "bm25_score": round(item["sparse"], 4), "dense_rank": dense_rank,
                        "sparse_rank": sparse_rank, "fused_score": round(rrf, 5),
                        "molecules": p["ingredients"]})
    results.sort(key=lambda x: x["fused_score"], reverse=True)
    return {"query": query, "results": results[:limit], "method": "COSINE_PROXY_PLUS_BM25_RRF",
            "note": "Cosine uses deterministic local term vectors until a managed embedding provider is configured.",
            "graph_relations": "SKU_TO_MOLECULE_BIPARTITE",
            "provenance": "SYNTHETIC_CATALOG"}
