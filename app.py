from flask import Flask, render_template, request, redirect, url_for, session
import requests
import joblib
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_this_in_production'

# ✅ Load trained ML model
try:
    model = joblib.load('model/fake_account_model.pkl')
except:
    print("Model not found. Please train the model first.")
    model = None

# ✅ Instagram API configuration
API_URL = "https://instagram-premium-api-2023.p.rapidapi.com/v1/user/by/username"
HEADERS = {
    "x-rapidapi-host": "instagram-premium-api-2023.p.rapidapi.com",
    "x-rapidapi-key": "YOUR API KEY HERE"        #need to add your api key here
}

# Dummy user database (in production, use a real database)
users = {
    'admin': {'password': 'password123', 'name': 'Admin User'},
    'test': {'password': 'test123', 'name': 'Test User'}
}

# User detection history
user_history = {}

# ✅ Convert Instagram data to ML features
def extract_features(data):
    return [
        int(data.get("follower_count", 0)),
        int(data.get("following_count", 0)),
        int(data.get("media_count", 0)),
        int(data.get("is_verified", False)),
        int(data.get("is_private", False)),
        len(data.get("full_name", "")),
        len(data.get("biography", ""))
    ]

@app.route('/')
def home():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template("index.html", username=session.get('username'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username in users and users[username]['password'] == password:
            session['username'] = username
            return redirect(url_for('home'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        name = request.form['name']
        
        if username in users:
            return render_template('register.html', error='Username already exists')
        
        users[username] = {'password': password, 'name': name}
        session['username'] = username
        return redirect(url_for('home'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/about')
def about():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template("about.html", username=session.get('username'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    username = session['username']
    history = user_history.get(username, [])
    
    return render_template("dashboard.html", username=username, history=history)

@app.route('/detect', methods=['GET', 'POST'])
def detect():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    profile = None
    prediction = None
    error = None
    profile_pic_url = None
    confidence_score = None
    
    if request.method == 'POST':
        username = request.form['username']
        response = requests.get(f"{API_URL}?username={username}", headers=HEADERS)

        try:
            data = response.json()
            profile = data.get("profile", data)

            if "username" not in profile:
                error = "❌ Invalid username or no profile data found."
            else:
                # Get profile picture URL
                profile_pic_url = profile.get("profile_pic_url") or profile.get("profile_pic_url_hd")
                
                # Extract features for prediction
                if model:
                    features = extract_features(profile)
                    prediction = model.predict([features])[0]
                    confidence = model.predict_proba([features])[0]
                    confidence_score = max(confidence) * 100
                    prediction = "Fake" if prediction == 1 else "Real"
                    
                    # Save to history
                    username_key = session['username']
                    if username_key not in user_history:
                        user_history[username_key] = []
                    
                    history_entry = {
                        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'profile': profile,
                        'prediction': prediction,
                        'confidence': confidence_score,
                        'profile_pic_url': profile_pic_url
                    }
                    
                    user_history[username_key].append(history_entry)
                    # Keep only last 10 entries
                    if len(user_history[username_key]) > 10:
                        user_history[username_key] = user_history[username_key][-10:]
                else:
                    error = "Model not loaded. Please train the model first."

        except Exception as e:
            error = f"❌ Error: {str(e)}"

    return render_template("detect.html", profile=profile, prediction=prediction, 
                          profile_pic_url=profile_pic_url, confidence=confidence_score,
                          error=error, username=session.get('username'))

if __name__ == '__main__':
    app.run(debug=True)
