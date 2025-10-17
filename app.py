import joblib
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

# --- Configuration ---
TRUECALLER_API_KEY = "g6xWIf08ef2924bbb4cfbb19b741559604929"
TRUECALLER_API_URL = "https://api-v1.dipanjan.com/v2/search"

# --- Known Sender ID Database ---
# A simple dictionary to check against known legitimate or spammy alphanumeric sender IDs.
KNOWN_LEGIT_SENDERS = {
    "VM-KOTAKB": "Kotak Bank", "AD-AMZPAY": "Amazon Pay", "JP-JIO": "Jio",
    "BP-Myntra": "Myntra", "VK-HDFCBK": "HDFC Bank", "JK-SBIUPI-S": "SBI UPI",
    "JD-SBIUPI-S": "SBI UPI", "VK-SBIUPI-S": "SBI UPI", "AD-ATMSBI-S": "SBI ATM",
    "AD-AXISBK": "Axis Bank", "AD-ICICIB": "ICICI Bank", "AD-YESBNK": "Yes Bank",
    "AD-DBSBNK": "DBS Bank", "AD-INDUSINDB": "IndusInd Bank", "AX-CBSSBI-S": "SBI Transaction",
    "AX-AXISBK": "Axis Bank", "AX-ICICIB": "ICICI Bank", "AX-YESBNK": "Yes Bank",
    "AX-DBSBNK": "DBS Bank", "AX-INDUSINDB": "IndusInd Bank", "VM-ICICIB": "ICICI Bank",
    "VM-AXISBK": "Axis Bank", "VM-YESBNK": "Yes Bank", "VM-DBSBNK": "DBS Bank",
    "VM-INDUSINDB": "IndusInd Bank", "JP-ICICIB": "ICICI Bank", "JP-AXISBK": "Axis Bank",
    "JP-YESBNK": "Yes Bank", "JP-DBSBNK": "DBS Bank", "JP-INDUSINDB": "IndusInd Bank",
    "JD-ICICIB": "ICICI Bank", "JD-AXISBK": "Axis Bank", "JD-YESBNK": "Yes Bank",
}
KNOWN_SPAM_SENDERS = {
    "QP-FLPMNY": "Known Spam Sender", "TX-CASHBK": "Known Spam Sender",
    "BP-GAMZON": "Known Gaming Spam",
    "VK-MYGOVT": "Known Promotional Sender",
    "JD-GBTECH": "Known Admission Spamer",
    "CP-TRUVAL": "Car Fraud",
    "TT-TVSMOT": "TVS Fraud",
    "CP-MSNEXA": "Maruti Suzuki Fraud"
}

# --- Initialize Flask App ---
app = Flask(__name__)
CORS(app) # Enable Cross-Origin Resource Sharing

# --- Load Model and Vectorizer ---
try:
    model_path = os.path.join('model', 'spam_detector_model.joblib')
    vectorizer_path = os.path.join('model', 'tfidf_vectorizer.joblib')
    model = joblib.load(model_path)
    tfidf_vectorizer = joblib.load(vectorizer_path)
except FileNotFoundError:
    print("Error: Model or vectorizer not found.")
    print("Please run 'train_model.py' first to train and save the model.")
    exit()

# --- Prediction Endpoint ---
@app.route('/predict', methods=['POST'])
def predict():
    """Receives message and sender info, returns a full analysis."""
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({'error': "Missing 'message' in request body"}), 400

    phone_or_id = data.get('phone_number', '').strip().upper() # Standardize for lookup
    message = data.get('message', '').strip()

    # --- 1. Message Content Analysis (ML Model) ---
    message_processed = tfidf_vectorizer.transform([message])
    prediction = model.predict(message_processed)[0]
    model_pred = 'spam' if prediction == 1 else 'ham'
    confidence_score = max(model.predict_proba(message_processed)[0]) * 100

    # --- 2. Sender Reputation Analysis ---
    sender_analysis = {'name': 'N/A', 'spamScore': 0}

    if phone_or_id and phone_or_id.startswith('+'):
        try: # Truecaller API Logic
            headers = {'Authorization': f'Bearer {TRUECALLER_API_KEY}'}
            params = {'q': phone_or_id, 'countryCode': '', 'type': 4}
            response = requests.get(TRUECALLER_API_URL, headers=headers, params=params)
            response.raise_for_status()
            truecaller_data = response.json()
            if truecaller_data.get('data') and len(truecaller_data['data']) > 0:
                caller_info = truecaller_data['data'][0]
                sender_analysis['name'] = caller_info.get('name', 'N/A')
                if 'spamInfo' in caller_info:
                    sender_analysis['spamScore'] = caller_info['spamInfo'].get('spamScore', 0)
        except Exception as e:
            print(f"Warning: Truecaller API error. {e}")
    elif phone_or_id in KNOWN_LEGIT_SENDERS:
        sender_analysis['name'] = KNOWN_LEGIT_SENDERS[phone_or_id]
        sender_analysis['spamScore'] = 0
    elif phone_or_id in KNOWN_SPAM_SENDERS:
        sender_analysis['name'] = KNOWN_SPAM_SENDERS[phone_or_id]
        sender_analysis['spamScore'] = 100

    # --- 3. Hybrid Verdict Logic ---
    is_spam_content = (model_pred == 'spam' and confidence_score > 60)
    is_known_spammer = sender_analysis['spamScore'] > 80
    is_suspicious_sender = sender_analysis['spamScore'] > 40
    is_known_legit_sender = phone_or_id in KNOWN_LEGIT_SENDERS

    final_verdict = 'Likely Safe'
    verdict_reason = 'Message content seems legitimate and sender is not a known spammer.'
    
    if is_known_spammer:
        final_verdict = 'High Risk'
        verdict_reason = f"Sender ({sender_analysis['name']}) is a confirmed spammer."
    elif is_spam_content and not is_known_legit_sender:
        final_verdict = 'High Risk'
        verdict_reason = 'The message content is highly suspicious.'
    elif is_suspicious_sender and not is_known_legit_sender:
        final_verdict = 'Suspicious Sender'
        verdict_reason = 'The message content seems okay, but the sender has a reputation for spam.'

    # --- 4. Prepare and Send JSON Response ---
    response_data = {
        'final_verdict': final_verdict,
        'verdict_reason': verdict_reason,
        'model_analysis': {
            'prediction': model_pred,
            'confidence': f"{confidence_score:.2f}"
        },
        'sender_analysis': sender_analysis
    }
    return jsonify(response_data)

# --- Main Execution ---
if __name__ == '__main__':
    print("Starting Flask server... Go to your index.html to use the application.")
    app.run(port=5000, debug=True)

