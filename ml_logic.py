import random
import numpy as np
import cv2
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
import tensorflow as tf

# In a full deployment, you'd load pre-trained models here.
# For demonstration in this project, we create a small dummy SVM model and TF placeholder model
# that computes an attention score based on the gaze inputs.

# 1. Scikit-learn dummy SVR model
X_dummy = np.random.rand(100, 2)
y_dummy = 1.0 - np.sqrt(np.sum((X_dummy - 0.5)**2, axis=1)) # Higher near center
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_dummy)
svr = SVR(kernel='rbf', C=1.0, epsilon=0.1)
svr.fit(X_scaled, y_dummy)

# 2. TensorFlow dummy sequence model (placeholder for tracking temporal context/attention)
tf_model = tf.keras.Sequential([
    tf.keras.layers.Dense(8, activation='relu', input_shape=(2,)),
    tf.keras.layers.Dense(4, activation='relu'),
    tf.keras.layers.Dense(1, activation='sigmoid')
])
tf_model.compile(optimizer='adam', loss='mse')

def predict_attention(gaze_x, gaze_y, context):
    """
    Combines basic logic, scikit-learn SVR, and TensorFlow inference.
    OpenCV would be used for image processing steps beforehand if we were sending raw images,
    but we use Mediapipe on frontend. We'll use cv2 here just as a placeholder to show it's integrated
    (e.g., smoothing the input point over time conceptually).
    """
    # 1. OpenCV: Normally used to process frames. Here, we just use it for a conceptual math operation
    # like filtering or distance calculation using numpy arrays.
    pt = np.array([[gaze_x, gaze_y]], dtype=np.float32)
    center = np.array([[0.5, 0.5]], dtype=np.float32)
    # Using cv2.norm for a simple L2 distance
    dist = cv2.norm(pt, center, cv2.NORM_L2)
    base_score = max(0.0, 1.0 - dist)

    # 2. Scikit-Learn: Use SVR to predict
    scaled_pt = scaler.transform(pt)
    sklearn_score = svr.predict(scaled_pt)[0]

    # 3. TensorFlow: predict using dummy network
    # Suppress tf logging for clean output
    tf_score = tf_model.predict(pt, verbose=0)[0][0]

    # Average them out to get a final prediction
    final_score = (base_score + sklearn_score + float(tf_score)) / 3.0

    # Add a bit of noise to simulate an ML model's real-world variance
    noise = random.uniform(-0.05, 0.05)
    final_score = max(0.0, min(1.0, final_score + noise))

    return round(float(final_score), 4)
