import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' # Suppress TF warnings
import numpy as np

# In a real system, imports like scikit-learn and tensorflow would go here
# and load pre-trained weights. For the mock, we use a simple heuristic.

def predict_attention(gaze_x, gaze_y):
    """
    Simulates an ML attention prediction.
    It penalizes looking away from the center of the screen (0.5, 0.5).
    """
    dist_from_center = np.sqrt((gaze_x - 0.5)**2 + (gaze_y - 0.5)**2)
    score = max(0.0, 1.0 - (dist_from_center * 1.5))

    return float(score)
