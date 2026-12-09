# ==========================================
# PhishGuard AI
# Machine Learning Training
# ==========================================

import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer


# ==========================================
# Step 1: Load Dataset
# ==========================================

data = pd.read_csv("dataset/Phishing_Email.csv")


# ==========================================
# Step 2: Data Cleaning
# ==========================================

# Remove rows with missing email text
data = data.dropna(subset=["Email Text"])

# Remove unnecessary column
data = data.drop(columns=["Unnamed: 0"])


# ==========================================
# Step 3: Text Preprocessing
# ==========================================

data["Email Text"] = data["Email Text"].str.lower()

data["Email Text"] = data["Email Text"].str.strip()


# ==========================================
# Step 4: Separate Features and Labels
# ==========================================

X = data["Email Text"]

y = data["Email Type"]


# ==========================================
# Step 5: Train Test Split
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)


# ==========================================
# Step 6: Display Split Results
# ==========================================

print("\nTraining Data Shape:", X_train.shape)

print("Testing Data Shape:", X_test.shape)

print("\nTraining Labels Distribution:")
print(y_train.value_counts())

print("\nTesting Labels Distribution:")
print(y_test.value_counts())

# ==========================================
# Step 7: TF-IDF Vectorization
# ==========================================

# Create TF-IDF Vectorizer
vectorizer = TfidfVectorizer(max_features=5000)

# Learn vocabulary from training data
X_train_tfidf = vectorizer.fit_transform(X_train)

# Transform testing data using the same vocabulary
X_test_tfidf = vectorizer.transform(X_test)

# Display TF-IDF results
print("\nTraining TF-IDF Shape:", X_train_tfidf.shape)

print("Testing TF-IDF Shape:", X_test_tfidf.shape)