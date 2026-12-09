# ==========================================
# PhishGuard AI
# Deep Learning with PyTorch
# ==========================================

# Step 1: Import Libraries

import pandas as pd
import torch
from sklearn.model_selection import train_test_split
import re
from collections import Counter
import torch.nn as nn
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# ==========================================
# Step 2: Load Dataset
# ==========================================

data = pd.read_csv("dataset/Phishing_Email.csv")

print("Dataset Loaded Successfully!")

print("\nDataset Shape:")
print(data.shape)

print("\nFirst 5 Emails:")
print(data.head())

print("\nEmail Types:")
print(data["Email Type"].value_counts())

# ==========================================
# Step 3: Data Cleaning
# ==========================================

# Remove rows with missing email text
data = data.dropna(subset=["Email Text"])

print("\nMissing Values After Cleaning:")
print(data.isnull().sum())

print("\nDataset Shape After Removing Missing Values:")
print(data.shape)
# Remove unnecessary column
data = data.drop(columns=["Unnamed: 0"])

print("\nColumns After Removing Unnecessary Column:")
print(data.columns)
# Convert email text to lowercase
data["Email Text"] = data["Email Text"].str.lower()

# Remove extra spaces
data["Email Text"] = data["Email Text"].str.strip()
# Remove empty emails after cleaning
data = data[data["Email Text"] != ""]

print("\nEmpty Emails Removed!")
print("Dataset Shape:", data.shape)

print("\nData Cleaning Completed Successfully!")
print(data.head())

# ==========================================
# Step 4: Split Dataset
# ==========================================

X = data["Email Text"]
y = data["Email Type"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nDataset Splitting Completed!")

print("Training Samples:", len(X_train))
print("Testing Samples:", len(X_test))

# ==========================================
# Step 5: Tokenization
# ==========================================

def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


sample_email = X_train.iloc[0]

tokens = tokenize(sample_email)

print("\nOriginal Email:")
print(sample_email[:300])

print("\nTokenized Email:")
print(tokens[:30])

# ==========================================
# Step 6: Build Vocabulary
# ==========================================

# Count words in training emails only
word_counter = Counter()

for email in X_train:
    word_counter.update(tokenize(email))


# Special Tokens
vocab = {
    "<PAD>": 0,
    "<UNK>": 1
}


# Set vocabulary size
MAX_VOCAB_SIZE = 30000
MIN_FREQ = 2


# Build Vocabulary
for word, count in word_counter.most_common():

    if count < MIN_FREQ:
        continue

    if len(vocab) >= MAX_VOCAB_SIZE:
        break

    vocab[word] = len(vocab)


print("\nVocabulary Created Successfully!")

print("Vocabulary Size:", len(vocab))

print("\nFirst 20 Words:")
print(list(vocab.items())[:20])

# ==========================================
# Step 7: Convert Emails to Numbers
# ==========================================

def encode_email(text):

    tokens = tokenize(text)

    encoded = []

    for word in tokens:

        if word in vocab:
            encoded.append(vocab[word])

        else:
            encoded.append(vocab["<UNK>"])

    return encoded


# Test Encoding
sample_email = X_train.iloc[0]

encoded_email = encode_email(sample_email)

print("\nOriginal Tokens:")
print(tokenize(sample_email)[:20])

print("\nEncoded Email:")
print(encoded_email[:20])

print("\nTotal Tokens:", len(encoded_email))

# ==========================================
# Step 8: Analyze Email Lengths
# ==========================================

email_lengths = X_train.apply(
    lambda email: len(tokenize(email))
)

print("\nEmail Length Statistics:")
print(email_lengths.describe())

print("\nEmail Length Percentiles:")
print(email_lengths.quantile([0.50, 0.75, 0.90, 0.95, 0.99]))

# ==========================================
# Step 9: Padding and Truncation
# ==========================================

MAX_LENGTH = 1024

def encode_and_pad(text):

    # Convert email words into numbers
    encoded = encode_email(text)

    # Truncate long emails
    encoded = encoded[:MAX_LENGTH]

    # Calculate missing positions
    padding_length = MAX_LENGTH - len(encoded)

    # Add padding to short emails
    encoded = encoded + [vocab["<PAD>"]] * padding_length

    return encoded


# Test Padding and Truncation
sample_email = X_train.iloc[0]

processed_email = encode_and_pad(sample_email)

print("\nPadding and Truncation Completed!")

print("Original Email Length:", len(tokenize(sample_email)))

print("Processed Email Length:", len(processed_email))

print("\nFirst 30 Numbers:")
print(processed_email[:30])

print("\nLast 10 Numbers:")
print(processed_email[-10:])

# ==========================================
# Step 10: Label Encoding
# ==========================================

label_mapping = {
    "Safe Email": 0,
    "Phishing Email": 1
}

y_train_encoded = y_train.map(label_mapping)
y_test_encoded = y_test.map(label_mapping)

print("\nLabel Encoding Completed!")

print("\nLabel Mapping:")
print(label_mapping)

print("\nFirst 10 Training Labels:")
print(y_train_encoded.head(10))

print("\nTraining Labels Distribution:")
print(y_train_encoded.value_counts())

# ==========================================
# Step 11: Convert Data to PyTorch Tensors
# ==========================================

# Convert Training Emails
X_train_encoded = [
    encode_and_pad(email)
    for email in X_train
]

# Convert Testing Emails
X_test_encoded = [
    encode_and_pad(email)
    for email in X_test
]

# Convert to PyTorch Tensors
X_train_tensor = torch.tensor(
    X_train_encoded,
    dtype=torch.long
)

X_test_tensor = torch.tensor(
    X_test_encoded,
    dtype=torch.long
)

y_train_tensor = torch.tensor(
    y_train_encoded.values,
    dtype=torch.long
)

y_test_tensor = torch.tensor(
    y_test_encoded.values,
    dtype=torch.long
)

print("\nPyTorch Tensor Conversion Completed!")

print("\nTraining Emails Shape:")
print(X_train_tensor.shape)

print("\nTesting Emails Shape:")
print(X_test_tensor.shape)

print("\nTraining Labels Shape:")
print(y_train_tensor.shape)

print("\nTesting Labels Shape:")
print(y_test_tensor.shape)

print("\nTensor Data Types:")
print(X_train_tensor.dtype)
print(y_train_tensor.dtype)

# ==========================================
# Step 12: Dataset and DataLoader
# ==========================================

from torch.utils.data import Dataset, DataLoader


# Create Custom Dataset
class EmailDataset(Dataset):

    def __init__(self, emails, labels):
        self.emails = emails
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, index):
        email = self.emails[index]
        label = self.labels[index]

        return email, label


# Create Dataset Objects
train_dataset = EmailDataset(
    X_train_tensor,
    y_train_tensor
)

test_dataset = EmailDataset(
    X_test_tensor,
    y_test_tensor
)


# Create DataLoaders
BATCH_SIZE = 32

train_loader = DataLoader(
    train_dataset,
    batch_size=BATCH_SIZE,
    shuffle=True
)

test_loader = DataLoader(
    test_dataset,
    batch_size=BATCH_SIZE,
    shuffle=False
)


# Test DataLoader
emails_batch, labels_batch = next(iter(train_loader))

print("\nDataset and DataLoader Created Successfully!")

print("\nTraining Dataset Size:", len(train_dataset))
print("Testing Dataset Size:", len(test_dataset))

print("\nBatch Emails Shape:", emails_batch.shape)
print("Batch Labels Shape:", labels_batch.shape)

# ==========================================
# Step 13: Build Neural Network
# ==========================================

class PhishGuardModel(nn.Module):

    def __init__(self, vocab_size, embedding_dim, hidden_dim, num_classes):

        super(PhishGuardModel, self).__init__()

        # Embedding Layer
        self.embedding = nn.Embedding(
            vocab_size,
            embedding_dim,
            padding_idx=0
        )

        # Hidden Layer
        self.fc1 = nn.Linear(
            embedding_dim,
            hidden_dim
        )

        # Activation Function
        self.relu = nn.ReLU()

        # Dropout
        self.dropout = nn.Dropout(0.3)

        # Output Layer
        self.fc2 = nn.Linear(
            hidden_dim,
            num_classes
        )

    def forward(self, x):

        # Create Padding Mask
        mask = (x != 0).unsqueeze(-1)

        # Convert Tokens to Embeddings
        embedded = self.embedding(x)

        # Ignore Padding Tokens
        embedded = embedded * mask

        # Mean Pooling
        summed = embedded.sum(dim=1)

        lengths = mask.sum(dim=1).clamp(min=1)

        pooled = summed / lengths

        # Hidden Layer
        output = self.fc1(pooled)

        output = self.relu(output)

        output = self.dropout(output)

        # Final Predictions
        output = self.fc2(output)

        return output


# Model Parameters
VOCAB_SIZE = len(vocab)
EMBEDDING_DIM = 128
HIDDEN_DIM = 64
NUM_CLASSES = 2


# Create Model
model = PhishGuardModel(
    vocab_size=VOCAB_SIZE,
    embedding_dim=EMBEDDING_DIM,
    hidden_dim=HIDDEN_DIM,
    num_classes=NUM_CLASSES
)


print("\nPhishGuard Neural Network Created Successfully!")

print(model)

# ==========================================
# Step 14: Training Setup
# ==========================================

# Select Device
device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

# Move Model to Device
model = model.to(device)

# Loss Function
criterion = nn.CrossEntropyLoss()

# Optimizer
optimizer = torch.optim.Adam(
    model.parameters(),
    lr=0.001
)

# Training Parameters
EPOCHS = 5

print("\nTraining Setup Completed!")

print("Device:", device)
print("Loss Function:", criterion)
print("Optimizer:", optimizer)
print("Epochs:", EPOCHS)

# ==========================================
# Step 15: Training Loop
# ==========================================

print("\nStarting PhishGuard AI Training...")

for epoch in range(EPOCHS):

    # Set Model to Training Mode
    model.train()

    total_loss = 0

    for emails, labels in train_loader:

        # Move Data to Device
        emails = emails.to(device)
        labels = labels.to(device)

        # Clear Old Gradients
        optimizer.zero_grad()

        # Forward Pass
        outputs = model(emails)

        # Calculate Loss
        loss = criterion(outputs, labels)

        # Backpropagation
        loss.backward()

        # Update Model Weights
        optimizer.step()

        total_loss += loss.item()

    # Calculate Average Loss
    average_loss = total_loss / len(train_loader)

    print(
        f"Epoch [{epoch + 1}/{EPOCHS}], "
        f"Loss: {average_loss:.4f}"
    )

print("\nPhishGuard AI Training Completed!")

# ==========================================
# Step 16: Model Evaluation
# ==========================================

print("\nStarting Model Evaluation...")

# Set Model to Evaluation Mode
model.eval()

# Store Predictions and Actual Labels
all_predictions = []
all_labels = []

# Disable Gradient Calculation
with torch.no_grad():

    for emails, labels in test_loader:

        # Move Data to Device
        emails = emails.to(device)
        labels = labels.to(device)

        # Get Model Predictions
        outputs = model(emails)

        # Get Predicted Classes
        predictions = torch.argmax(outputs, dim=1)

        # Store Results
        all_predictions.extend(predictions.cpu().tolist())
        all_labels.extend(labels.cpu().tolist())


# Calculate Evaluation Metrics
accuracy = accuracy_score(all_labels, all_predictions)

precision = precision_score(
    all_labels, all_predictions, zero_division=0
)

recall = recall_score(
    all_labels, all_predictions, zero_division=0
)

f1 = f1_score(
    all_labels, all_predictions, zero_division=0
)


# Print Results
print("\nModel Evaluation Results:")

print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1-Score:  {f1:.4f}")


# Detailed Classification Report
print("\nClassification Report:")

print(classification_report(
    all_labels,
    all_predictions,
    target_names=["Safe Email", "Phishing Email"],
    zero_division=0
))


# Confusion Matrix
print("\nConfusion Matrix:")

cm = confusion_matrix(all_labels, all_predictions)

print(cm)

print("\nModel Evaluation Completed!")

# ==========================================
# Step 17: Save Trained Model
# ==========================================

import os

# Create Models Directory
os.makedirs("models", exist_ok=True)

# Prepare Model Checkpoint
checkpoint = {
    "model_state_dict": model.state_dict(),
    "vocab": vocab,
    "label_mapping": label_mapping,
    "max_length": MAX_LENGTH,
    "vocab_size": VOCAB_SIZE,
    "embedding_dim": EMBEDDING_DIM,
    "hidden_dim": HIDDEN_DIM,
    "num_classes": NUM_CLASSES
}

# Save Checkpoint
torch.save(
    checkpoint,
    "models/phishguard_model.pth"
)

print("\nPhishGuard Model Saved Successfully!")
print("Location: models/phishguard_model.pth")