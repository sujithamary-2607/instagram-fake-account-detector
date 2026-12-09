from sklearn.ensemble import RandomForestClassifier
import joblib
import numpy as np
import os

# Dummy data [followers, following, posts, verified, private, name_len, bio_len]
X = np.array([
    [1000, 150, 25, 0, 1, 10, 50],    # real
    [50, 2000, 1, 0, 1, 3, 5],         # fake
    [12000, 300, 60, 1, 0, 15, 100],   # real
    [10, 5000, 1, 0, 1, 2, 2],         # fake
    [5000, 200, 100, 0, 0, 12, 80],    # real
    [100, 1500, 2, 0, 1, 5, 10],       # fake
    [20000, 500, 200, 1, 0, 20, 150],  # real
    [30, 3000, 0, 0, 1, 4, 3]          # fake
])
y = [0, 1, 0, 1, 0, 1, 0, 1]  # 0 = real, 1 = fake

model = RandomForestClassifier()
model.fit(X, y)

# Create model directory if it doesn't exist
os.makedirs('model', exist_ok=True)

joblib.dump(model, 'model/fake_account_model.pkl')
print("✅ Model trained and saved.")