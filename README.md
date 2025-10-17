Guardian AI - A Hybrid Scam Message & Caller Detection SystemGuardian AI is an intelligent web application designed to protect users from mobile scams by providing a multi-layered analysis of suspicious SMS messages and sender identities. It combines a machine learning model for content analysis with real-time sender verification to deliver a single, easy-to-understand risk verdict.Our key innovation is the ability to analyze not just phone numbers but also alphanumeric Sender IDs (e.g., "VM-KOTAKB"), a common blind spot in many standard detection tools.🚀 Live DemoYou can test the deployed application here!(Note: Replace the link above with your actual GitHub Pages URL after deployment.)✨ Key FeaturesHybrid Intelligence: The system doesn't just rely on one method. It combines three layers of defense for maximum accuracy:AI Content Analysis: A trained Multinomial Naive Bayes model reads the message text to detect suspicious language, threats, and scam patterns.Real-Time Caller ID: Integrates the Truecaller API to check the reputation and spam score of phone number-based senders.Alphanumeric Sender ID Verification: Our most unique feature. A custom-built database of known legitimate and spammy company sender IDs (e.g., banks, delivery services) to provide analysis where other tools fail.Intuitive "Glass Box" Verdict: Instead of just a "spam" label, users get a clear verdict ("High Risk," "Suspicious Sender," "Likely Safe") and a detailed breakdown of why the decision was made.Dynamic Visualizations: The frontend uses Chart.js to display interactive gauges for the AI's confidence score and the sender's reputation, making the results easy to understand at a glance.User-Friendly Interface: A clean, responsive, and modern UI with a cybersecurity theme.🛠️ How It Works (System Architecture)Guardian AI operates on a simple client-server model.Frontend (Client): A static index.html file captures the sender and message from the user.API Call: It sends this data to our backend via a fetch request.Backend (Server): A Python Flask server receives the request and performs the three-layered analysis.Verdict: The hybrid logic combines the results and sends a final JSON response back to the client.Display: The frontend JavaScript dynamically updates the UI with the verdict, reasons, and graph data.💻 Tech StackAreaTechnologiesBackend & AINLTK PandasFrontend & UIAPI & DataTruecaller for Developers⚙️ Setup and Installation (Local Development)To run this project on your local machine, follow these steps:Prerequisites:Python 3.8+Git1. Clone the Repositorygit clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
cd your-repo-name
2. Set Up a Virtual Environment# For Windows
python -m venv venv
.\venv\Scripts\activate

# For macOS/Linux
python3 -m venv venv
source venv/bin/activate
3. Install Dependenciespip install -r requirements.txt
4. Download the DatasetDownload the SMS Spam Collection Dataset.Unzip the file and place spam.csv in the root directory of the project.5. Set Up Environment Variables (API Key)You will need a Truecaller API key. For local development, you can add it directly to app.py. For deployment, it's recommended to use environment variables.6. Train the ModelThis is a one-time step. Run the training script to create the model files.python train_model.py
This will create a model/ directory with the .joblib files.7. Run the Backend Serverpython app.py
The server will start on http://127.0.0.1:5000.8. Launch the FrontendOpen the index.html file in your web browser. The application is now ready to use!📂 Project Structure├── model/
│   ├── spam_detector_model.joblib
│   └── tfidf_vectorizer.joblib
├── app.py                  # The Flask backend server
├── train_model.py          # The model training script
├── index.html              # The frontend application
├── requirements.txt        # Python dependencies
├── spam.csv                # The training dataset
└── README.md
