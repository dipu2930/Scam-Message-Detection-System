import pandas as pd
import joblib
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report
import os


try:
    stopwords.words('english')
except LookupError:
    print("Downloading NLTK stopwords...")
    nltk.download('stopwords')
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    print("Downloading NLTK wordnet...")
    nltk.download('wordnet')

# --- Text Preprocessing Function ---
def preprocess_text(text):
    """Cleans and prepares text data for modeling."""
    # Remove non-alphabetic characters and convert to lowercase
    text = re.sub('[^a-zA-Z]', ' ', text).lower()
    
    # Tokenize
    words = text.split()
    
    # Remove stopwords and lemmatize
    lemmatizer = WordNetLemmatizer()
    words = [lemmatizer.lemmatize(word) for word in words if word not in set(stopwords.words('english'))]
    
    return ' '.join(words)

# --- Main Training Logic ---
def train_and_save_model():
    """Loads data, trains a Naive Bayes model, and saves it to disk."""
    
    # 1. Load the dataset
    dataset_path = 'spam.csv'
    if not os.path.exists(dataset_path):
        print(f"Error: '{dataset_path}' not found.")
        print("Please download the dataset from Kaggle and place it in the project directory.")
        print("URL: https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset")
        return

    print("Loading dataset...")
    df = pd.read_csv(dataset_path, encoding='latin1')
    df = df[['v1', 'v2']]
    df.columns = ['label', 'message']

    # 2. Preprocess the text data
    print("Preprocessing text data...")
    df['processed_message'] = df['message'].apply(preprocess_text)

    # 3. Feature Extraction (TF-IDF)
    print("Creating TF-IDF features...")
    tfidf_vectorizer = TfidfVectorizer(max_features=3000)
    X = tfidf_vectorizer.fit_transform(df['processed_message']).toarray()
    y = df['label'].map({'ham': 0, 'spam': 1})

    # 4. Split data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)

    # 5. Train the Model (Multinomial Naive Bayes)
    print("Training the Naive Bayes model...")
    model = MultinomialNB()
    model.fit(X_train, y_train)

    # 6. Evaluate the Model
    print("Evaluating the model...")
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy:.4f}")
    print("\nClassification Report:\n", classification_report(y_test, y_pred, target_names=['Ham', 'Spam']))

    # 7. Save the Model and the Vectorizer
    model_dir = 'model'
    os.makedirs(model_dir, exist_ok=True)
    
    model_path = os.path.join(model_dir, 'spam_detector_model.joblib')
    vectorizer_path = os.path.join(model_dir, 'tfidf_vectorizer.joblib')
    
    joblib.dump(model, model_path)
    joblib.dump(tfidf_vectorizer, vectorizer_path)
    
    print(f"\nModel saved to '{model_path}'")
    print(f"Vectorizer saved to '{vectorizer_path}'")
    print("\nTraining complete!")


if __name__ == '__main__':
    train_and_save_model()
