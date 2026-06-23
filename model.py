from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

# Load iris dataset
iris = load_iris()
X = iris.data
y = iris.target

# Split dataset into training set and test set
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=1)

# Create a Logistic Regression object and fit it to the training data
log_reg = LogisticRegression(max_iter=1000)
log_reg.fit(X_train, y_train)

# Save the model to a file
import pickle
with open('model.pkl', 'wb') as f:
    pickle.dump(log_reg, f)