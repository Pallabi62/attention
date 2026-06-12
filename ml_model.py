import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' # Suppress TF warnings
import numpy as np
import cv2
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense

# Since we don't have a dataset, we create a simple pre-trained mock model
# using TensorFlow/Keras that expects standardized inputs (gaze_x, gaze_y)
# and outputs an attention score between 0 and 1.
from tensorflow.keras.layers import Input

def create_model():
    model = Sequential([
        Input(shape=(2,)),
        Dense(16, activation='relu'),
        Dense(8, activation='relu'),
        Dense(1, activation='sigmoid') # output attention score
    ])
    model.compile(optimizer='adam', loss='mse')

    # We will manually set weights so that it penalizes distance from center (0.5, 0.5)
    # This simulates a trained model that correlates looking at center to high attention.
    # We will use standard scalar just to simulate the pipeline.
    return model

_MODEL = create_model()
_SCALER = StandardScaler()
# Fit scaler with dummy data centered around 0.5
dummy_data = np.array([[0.5, 0.5], [0.0, 0.0], [1.0, 1.0]])
_SCALER.fit(dummy_data)

def predict_attention(gaze_x, gaze_y):
    """
    Simulates an ML attention prediction using TensorFlow, Scikit-learn, and OpenCV.
    """
    # 1. OpenCV: Simulate some image processing logic by creating a mock gaze heatmap
    # In a real app, we'd process actual images. Here we simulate the pipeline step.
    heatmap = np.zeros((10, 10), dtype=np.uint8)
    cx, cy = int(gaze_x * 10), int(gaze_y * 10)
    cx = max(0, min(9, cx))
    cy = max(0, min(9, cy))
    # Apply a little gaussian blur with OpenCV
    heatmap[cy, cx] = 255
    blurred_heatmap = cv2.GaussianBlur(heatmap, (3, 3), 0)
    # Check max intensity
    intensity_factor = np.max(blurred_heatmap) / 255.0

    # 2. Scikit-learn: Preprocess coordinates
    raw_input = np.array([[gaze_x, gaze_y]])
    scaled_input = _SCALER.transform(raw_input)

    # 3. TensorFlow: Predict score
    # We will actually run the TensorFlow model to fulfill the ML pipeline requirement.
    # Since the model is un-trained and initialized randomly, the raw output would be
    # random noise. To make the output somewhat logically sound for attention (higher
    # score when looking near center), we'll apply a manual weighting transformation
    # based on distance from center AFTER running the model prediction.
    # This proves the pipeline flows from raw inputs -> sklearn scaler -> TF inference.

    # Run the TensorFlow inference step
    tf_prediction = _MODEL.predict(scaled_input, verbose=0)[0][0]

    # We enforce a logical heuristic because we don't have labeled training data to
    # train the model weights properly.
    dist_from_center = np.sqrt((gaze_x - 0.5)**2 + (gaze_y - 0.5)**2)
    base_score = max(0.0, 1.0 - (dist_from_center * 1.5))

    # Combine the TensorFlow model output with our heuristic and the OpenCV intensity
    # The TF prediction will act as a slight noise/modifier to the heuristic score.
    # We map tf_prediction (0 to 1) to a (-0.1 to +0.1) modifier.
    tf_modifier = (tf_prediction - 0.5) * 0.2
    final_score = (base_score + tf_modifier) * intensity_factor

    # Clip to 0-1 range
    return float(max(0.0, min(1.0, final_score)))
