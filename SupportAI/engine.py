"""SupportAI core: retrieve similar incidents, predict triage, draft a reply."""
import os
from collections import defaultdict
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA = Path(__file__).parent / "data" / "tickets.csv"
MIN_SCORE = 0.15  # below this, do not guess


class SupportAI:
    def __init__(self, path=DATA):
        self.kb = pd.read_csv(path)
        self.vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vec.fit_transform(self.kb["issue"] + " " + self.kb["category"])

    def search(self, query, k=3):
        scores = cosine_similarity(self.vec.transform([query]), self.matrix)[0]
        top = scores.argsort()[::-1][:k]
        return [{**self.kb.iloc[i].to_dict(), "score": float(scores[i])} for i in top if scores[i] > 0]

    def triage(self, query):
        hits = self.search(query)
        if not hits or hits[0]["score"] < MIN_SCORE:
            return {"category": "Unknown", "priority": "Needs review", "confident": False, "hits": hits}
        votes = defaultdict(float)
        for h in hits:
            votes[h["category"]] += h["score"]
        return {"category": max(votes, key=votes.get), "priority": hits[0]["priority"],
                "confident": True, "hits": hits}

    def answer(self, query):
        result = self.triage(query)
        if not result["confident"]:
            result["reply"] = "No close match in the knowledge base. Escalate for manual review."
            return result
        best = result["hits"][0]
        result["reply"] = f"Suggested steps (from {best['id']}): {best['resolution']}"
        if os.getenv("ANTHROPIC_API_KEY"):
            try:
                result["reply"] = self._llm(query, result["hits"])
            except Exception as e:
                result["reply"] += f"\n\n(LLM unavailable: {type(e).__name__})"
        return result

    def _llm(self, query, hits):
        from anthropic import Anthropic
        context = "\n".join(f"{h['id']}: {h['issue']} -> {h['resolution']}" for h in hits)
        msg = Anthropic().messages.create(
            model=os.getenv("SUPPORTAI_MODEL", "claude-haiku-5-5"),
            max_tokens=500,
            system="You are an L1 support assistant. Use only the knowledge base entries given. "
                   "Cite their IDs. If they do not cover the issue, say so and advise escalation.",
            messages=[{"role": "user", "content": f"Knowledge base:\n{context}\n\nTicket: {query}"}],
        )
        return "".join(b.text for b in msg.content if b.type == "text")
