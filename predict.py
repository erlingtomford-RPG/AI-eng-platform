import pickle
from sklearn.linear_model import LogisticRegression

# Load the model from a file
with open('model.pkl', 'rb') as f:
    log_reg = pickle.load(f)

# Make predictions
features = [[5.1,3.5,1.4,0.2]]
predictions = log_reg.predict(features)
print(predictions)