import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

# ==========================================
# Step 1: Load Dataset
# ==========================================

data = pd.read_csv("dataset/Phishing_Email.csv")


# ==========================================
# Step 2: Display First 5 Rows
# ==========================================

print("\nFirst 5 Emails:")
print(data.head())


# ==========================================
# Step 3: Dataset Exploration
# ==========================================

print("\nDataset Shape:", data.shape)

print("\nDataset Columns:")
print(data.columns)

print("\nDataset Information:")
data.info()


# ==========================================
# Step 4: Email Type Distribution
# ==========================================

print("\nEmail Type Distribution:")
print(data["Email Type"].value_counts())


# ==========================================
# Step 5: Missing Values Analysis
# ==========================================

print("\nMissing Values:")
print(data.isnull().sum())


# ==========================================
# Step 6: Data Cleaning
# ==========================================

# Remove rows with missing email text
data = data.dropna(subset=["Email Text"])

# Remove unnecessary column
data = data.drop(columns=["Unnamed: 0"])


print("\nCleaned Dataset Shape:", data.shape)

print("\nMissing Values After Cleaning:")
print(data.isnull().sum())


# ==========================================
# Step 7: Text Preprocessing
# ==========================================

# Convert email text to lowercase
data["Email Text"] = data["Email Text"].str.lower()

# Remove extra spaces
data["Email Text"] = data["Email Text"].str.strip()

print("\nCleaned Email Samples:")
print(data[["Email Text", "Email Type"]].head())
# ==========================================
# Step 8: TF-IDF Vectorization
# ==========================================

# Create TF-IDF Vectorizer
vectorizer = TfidfVectorizer(max_features=5000)

# Convert email text into numerical features
X = vectorizer.fit_transform(data["Email Text"])

# Display TF-IDF results
print("\nTF-IDF Shape:", X.shape)

print("\nFirst 10 Feature Names:")
print(vectorizer.get_feature_names_out()[:10])