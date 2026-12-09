# PhishGuard AI

An AI-powered email security dashboard that uses the project's **existing trained
PyTorch model** to classify emails as **Safe Email** or **Phishing Email** and show
the model's confidence. Built with Python, Streamlit, Plotly and custom CSS.

> The application performs inference only. It does **not** train a new model.

## Run the application

From the project root (where `dataset/`, `src/` and `models/` live):

```bash
source .venv/bin/activate
streamlit run src/app.py
```

Then open the local URL shown in the terminal (usually `http://localhost:8501`).

If dependencies are missing:

```bash
pip install -r requirements.txt
```

## What is included

| Page | Purpose |
|---|---|
| **Dashboard** | Security header, live session statistics, classification chart, quick actions and detection pipeline. |
| **Email Analyzer** | Paste an email, validate it, run real inference, view confidence and both class scores, save to history. |
| **Analysis History** | Timestamp, short preview, prediction and confidence for past analyses, summary charts and clear-history control. |
| **About the Project** | Mission, feature overview, tech stack, real dataset counts and responsible-use guidance. |
| **Model Information** | Actual checkpoint configuration, architecture explanation and clearly labelled evaluation metrics. |

## Project structure

```
PhishGuard-AI/
├── dataset/
│   └── Phishing_Email.csv
├── notebook/
│   └── explore_data.py
├── src/
│   ├── app.py                  # Streamlit UI and navigation (new)
│   ├── predict.py              # Refactored reusable inference layer
│   ├── history.py              # Local preview-only history storage (new)
│   ├── theme.py                # Custom CSS and HTML components (new)
│   ├── train_model.py          # Untouched
│   └── train_deep_learning.py  # Untouched
├── models/
│   └── phishguard_model.pth    # Existing trained checkpoint (untouched)
├── .streamlit/config.toml      # Dark Streamlit theme (new)
├── requirements.txt            # New
└── README.md                   # New
```

## How inference works

1. The email text is lowercased and tokenized with the same regular expression used during training.
2. Tokens are mapped to integer indices using the vocabulary stored inside the checkpoint. Unknown words use `<UNK>`.
3. Sequences are truncated/padded to the saved maximum length (1024). The model masks padding during mean pooling.
4. The embedding layer (128 dimensions) feeds a fully connected layer (64 hidden units), ReLU, dropout and a 2-class output layer.
5. Softmax converts the output scores into percentages. The higher class is the prediction; its score is shown as confidence.
6. The checkpoint is loaded lazily once per session and reused (`st.cache_resource` in the UI, `lru_cache` in `predict.py`).

The CLI workflow is still available:

```bash
python src/predict.py
```

## Model details (read from the checkpoint)

- Vocabulary size: 30,000
- Embedding dimension: 128
- Hidden dimension: 64
- Maximum sequence length: 1,024
- Classes: `Safe Email` (0), `Phishing Email` (1)
- Device: CPU

### Evaluation results on the current test dataset

| Metric | Value |
|---|---|
| Accuracy | 97.29% |
| Precision | 95.22% |
| Recall | 98.02% |
| F1-Score | 96.60% |

These figures come from dataset evaluation, not from live traffic, and are **not a
guarantee of real-world performance**. Confidence displayed for an individual email
is a softmax score, not a certified probability of safety.

## Privacy

Analysis history is stored locally in `data/analysis_history.json` and contains only
a short preview (up to 140 characters), the prediction, confidence, token count and
timestamp. Full email bodies are never written to disk. Clearing history deletes the
file. A maximum of 200 entries is kept.

## Limitations

- Text-only analysis: no attachment scanning, URL crawling, header or SPF/DKIM/DMARC checks.
- Performance may drop on languages or phishing styles not represented in the training data.
- The dashboard is a research prototype, not a substitute for an enterprise email gateway.
- Streamlit session state resets when the browser session ends; the small JSON history file preserves metadata locally.
