import cv2
import mediapipe as mp
import numpy as np
import math

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Constants for calculating gaze and head pose
# Indices for eyes and nose
LEFT_EYE = [ 362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385,384, 398 ]
RIGHT_EYE = [ 33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161 , 246 ]
NOSE_TIP = 1

def get_attention_score(frame):
    """
    Process frame using MediaPipe to determine an attention score based on head pose.
    Returns: score (0.0 to 1.0), metrics dict
    """
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(frame_rgb)

    metrics = {
        "face_detected": False,
        "looking_at_screen": False,
        "head_pitch": 0,
        "head_yaw": 0,
        "head_roll": 0
    }

    if not results.multi_face_landmarks:
        return 0.0, metrics

    metrics["face_detected"] = True
    face_landmarks = results.multi_face_landmarks[0]

    img_h, img_w, img_c = frame.shape
    face_3d = []
    face_2d = []

    # Simple Head Pose Estimation
    # Get 2D/3D coordinates for nose tip, chin, eye corners, mouth corners
    important_landmarks = [33, 263, 1, 61, 291, 199]

    for idx in important_landmarks:
        lm = face_landmarks.landmark[idx]
        x, y = int(lm.x * img_w), int(lm.y * img_h)
        face_2d.append([x, y])
        face_3d.append([x, y, lm.z])

    face_2d = np.array(face_2d, dtype=np.float64)
    face_3d = np.array(face_3d, dtype=np.float64)

    focal_length = 1 * img_w
    cam_matrix = np.array([
        [focal_length, 0, img_h / 2],
        [0, focal_length, img_w / 2],
        [0, 0, 1]
    ])
    dist_matrix = np.zeros((4, 1), dtype=np.float64)

    success, rot_vec, trans_vec = cv2.solvePnP(face_3d, face_2d, cam_matrix, dist_matrix)
    rmat, jac = cv2.Rodrigues(rot_vec)
    angles, mtxR, mtxQ, Qx, Qy, Qz = cv2.RQDecomp3x3(rmat)

    x_angle = angles[0] * 360  # Pitch
    y_angle = angles[1] * 360  # Yaw
    z_angle = angles[2] * 360  # Roll

    metrics["head_pitch"] = round(x_angle, 2)
    metrics["head_yaw"] = round(y_angle, 2)
    metrics["head_roll"] = round(z_angle, 2)

    # Calculate attention score based on angles
    # Ideal angles: Pitch ~0, Yaw ~0
    # Penalty for deviating from center

    pitch_penalty = min(abs(x_angle) / 30.0, 1.0) # Assume > 30 degrees is not looking
    yaw_penalty = min(abs(y_angle) / 30.0, 1.0)

    attention_score = 1.0 - max(pitch_penalty, yaw_penalty)
    attention_score = max(0.0, min(1.0, attention_score))

    if attention_score > 0.5:
        metrics["looking_at_screen"] = True

    return round(attention_score, 2), metrics
