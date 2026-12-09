# ==========================================
# PhishGuard AI - Prediction System
# ==========================================
"""
Reusable inference layer for PhishGuard AI.

This module is intentionally free of any terminal input at import time so it can
be imported safely by the Streamlit application. The original command line
behaviour is preserved behind the ``if __name__ == "__main__"`` guard at the
bottom of this file.

The saved checkpoint is the single source of truth: vocabulary, label mapping,
sequence length and network dimensions are all read from it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn

# Project root is the parent of the src/ directory, regardless of the CWD.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "phishguard_model.pth"

# The deployed app runs on CPU for predictable behaviour on any machine.
DEVICE = torch.device("cpu")


# ==========================================
# Step 1: Define Neural Network
# ==========================================

class PhishGuardModel(nn.Module):
    """Embedding + masked mean pooling + fully connected classifier."""

    def __init__(self, vocab_size, embedding_dim, hidden_dim, num_classes):

        super(PhishGuardModel, self).__init__()

        self.embedding = nn.Embedding(
            vocab_size,
            embedding_dim,
            padding_idx=0
        )

        self.fc1 = nn.Linear(embedding_dim, hidden_dim)

        self.relu = nn.ReLU()

        self.dropout = nn.Dropout(0.3)

        self.fc2 = nn.Linear(hidden_dim, num_classes)


    def forward(self, x):

        mask = (x != 0).unsqueeze(-1)

        embedded = self.embedding(x)

        embedded = embedded * mask

        summed = embedded.sum(dim=1)

        lengths = mask.sum(dim=1).clamp(min=1)

        pooled = summed / lengths

        output = self.fc1(pooled)

        output = self.relu(output)

        output = self.dropout(output)

        output = self.fc2(output)

        return output


# ==========================================
# Step 2: Load Saved Model (lazy + cached)
# ==========================================

@dataclass(frozen=True)
class ModelBundle:
    """Everything inference needs, loaded once from the checkpoint."""

    model: PhishGuardModel
    vocab: dict[str, int]
    label_mapping: dict[str, int]
    max_length: int
    config: dict[str, Any]
    device: torch.device
    checkpoint_path: Path


@lru_cache(maxsize=4)
def _load_cached(checkpoint_path: str) -> ModelBundle:
    """Read and initialise a checkpoint. Cached so repeated calls are cheap."""

    path = Path(checkpoint_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Trained model not found at {path}. "
            "Expected file: models/phishguard_model.pth in the project root."
        )

    checkpoint = torch.load(path, map_location=DEVICE, weights_only=True)

    required_keys = (
        "model_state_dict",
        "vocab",
        "label_mapping",
        "max_length",
        "vocab_size",
        "embedding_dim",
        "hidden_dim",
        "num_classes",
    )
    missing = [key for key in required_keys if key not in checkpoint]
    if missing:
        raise ValueError(
            "The model checkpoint is incomplete. Missing key(s): "
            + ", ".join(missing)
        )

    model = PhishGuardModel(
        checkpoint["vocab_size"],
        checkpoint["embedding_dim"],
        checkpoint["hidden_dim"],
        checkpoint["num_classes"],
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(DEVICE)
    model.eval()  # disables dropout during inference

    config = {
        "vocab_size": int(checkpoint["vocab_size"]),
        "embedding_dim": int(checkpoint["embedding_dim"]),
        "hidden_dim": int(checkpoint["hidden_dim"]),
        "num_classes": int(checkpoint["num_classes"]),
        "max_length": int(checkpoint["max_length"]),
    }

    return ModelBundle(
        model=model,
        vocab=dict(checkpoint["vocab"]),
        label_mapping=dict(checkpoint["label_mapping"]),
        max_length=config["max_length"],
        config=config,
        device=DEVICE,
        checkpoint_path=path,
    )


def load_bundle(model_path: str | Path | None = None) -> ModelBundle:
    """Public loader. Returns the cached bundle for the requested checkpoint."""

    path = Path(model_path) if model_path is not None else DEFAULT_MODEL_PATH
    return _load_cached(str(path.resolve()))


def get_model_info(bundle: ModelBundle | None = None) -> dict[str, Any]:
    """Return real architecture metadata taken from the loaded checkpoint."""

    bundle = bundle or load_bundle()
    params = sum(parameter.numel() for parameter in bundle.model.parameters())

    return {
        **bundle.config,
        "parameters": params,
        "label_mapping": dict(bundle.label_mapping),
        "checkpoint_path": str(bundle.checkpoint_path),
        "checkpoint_size_mb": round(
            bundle.checkpoint_path.stat().st_size / (1024 * 1024), 2
        ),
        "device": str(bundle.device),
    }


# ==========================================
# Step 3: Tokenization
# ==========================================

def tokenize(text):

    return re.findall(r"\b\w+\b", text.lower())


# ==========================================
# Step 4: Encode Email
# ==========================================

def encode_email(text, vocab, max_length):
    """Convert text to a fixed-length sequence of vocabulary indices."""

    tokens = tokenize(text)
    pad_id = vocab.get("<PAD>", 0)
    unk_id = vocab.get("<UNK>", 1)

    encoded = [vocab.get(token, unk_id) for token in tokens]

    truncated = len(encoded) > max_length
    encoded = encoded[:max_length]

    encoded += [pad_id] * (max_length - len(encoded))

    return encoded, len(tokens), truncated


# ==========================================
# Step 5: Predict Email
# ==========================================

def predict_email(email_text: str, bundle: ModelBundle | None = None) -> dict[str, Any]:
    """
    Run real inference with the saved PyTorch model.

    Returns a dictionary containing the predicted label, softmax confidence,
    per-class probabilities and simple token statistics. Never fabricates a
    result: if the checkpoint is missing it raises ``FileNotFoundError``.
    """

    if not isinstance(email_text, str) or not email_text.strip():
        raise ValueError("Email content must not be empty.")

    bundle = bundle or load_bundle()

    encoded, token_count, truncated = encode_email(
        email_text, bundle.vocab, bundle.max_length
    )

    email_tensor = torch.tensor([encoded], dtype=torch.long, device=bundle.device)

    with torch.no_grad():
        outputs = bundle.model(email_tensor)
        probabilities = torch.softmax(outputs, dim=1)[0]
        prediction = int(torch.argmax(probabilities).item())
        confidence = float(probabilities[prediction].item() * 100)

    # Map the numeric output back to its human-readable label.
    index_to_label = {index: label for label, index in bundle.label_mapping.items()}
    label = index_to_label.get(prediction, "Unknown")
    class_probabilities = {
        label_name: float(probabilities[index].item() * 100)
        for label_name, index in bundle.label_mapping.items()
    }

    return {
        "label": label,
        "label_id": prediction,
        "is_phishing": prediction == bundle.label_mapping.get("Phishing Email", 1),
        "confidence": confidence,
        "probabilities": class_probabilities,
        "token_count": token_count,
        "truncated": truncated,
        "sequence_length": bundle.max_length,
    }


# ==========================================
# Step 6: Command Line Interface (optional)
# ==========================================

def _cli() -> None:
    """Preserve the original terminal workflow when the file is run directly."""

    print("\nEnter an Email to Analyze:")
    email = input("> ")

    try:
        result = predict_email(email)
    except (ValueError, FileNotFoundError) as exc:
        print(f"\nError: {exc}")
        return
    except Exception as exc:  # pragma: no cover - defensive CLI fallback
        print(f"\nUnexpected error: {exc}")
        return

    print("\n========== PhishGuard AI ==========")
    print(f"Prediction: {result['label']}")
    print(f"Confidence: {result['confidence']:.2f}%")
    print("===================================")


if __name__ == "__main__":
    _cli()
