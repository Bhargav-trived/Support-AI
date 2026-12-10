# Support-AI
An assistant that triages support incidents and suggests resolutions from a knowledge base.

## How it works
Ticket -> TF-IDF retrieval -> category and priority -> grounded reply (optional LLM) -> escalate if no good match.

## Run
    pip install -r requirements.txt
    python evaluate.py
    streamlit run app.py

For LLM-written replies, set the `ANTHROPIC_API_KEY` environment variable. Without it, the app shows the matched resolution.

## Data
`data/tickets.csv` holds made-up sample incidents. Do not commit real company or client tickets.

## Next steps
1. Grow the knowledge base and test set.
2. Replace TF-IDF with embeddings and a vector database.
3. Add user feedback and a ServiceNow connector.
