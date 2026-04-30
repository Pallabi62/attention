const videoElement = document.getElementById('webcam');
const canvasElement = document.getElementById('output_canvas');
const canvasCtx = canvasElement.getContext('2d');

let lastSendTime = 0;
const SEND_INTERVAL = 1000; // Send data to backend every 1 second

// Initialize MediaPipe Face Mesh
const faceMesh = new FaceMesh({locateFile: (file) => {
  return `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`;
}});

faceMesh.setOptions({
  maxNumFaces: 1,
  refineLandmarks: true, // Needed for iris tracking
  minDetectionConfidence: 0.5,
  minTrackingConfidence: 0.5
});

faceMesh.onResults(onResults);

// Start Camera
const camera = new Camera(videoElement, {
  onFrame: async () => {
    await faceMesh.send({image: videoElement});
  },
  width: 640,
  height: 480
});
camera.start();

function onResults(results) {
  // Setup canvas for drawing
  canvasElement.width = videoElement.videoWidth;
  canvasElement.height = videoElement.videoHeight;
  canvasCtx.save();
  canvasCtx.clearRect(0, 0, canvasElement.width, canvasElement.height);

  if (results.multiFaceLandmarks && results.multiFaceLandmarks.length > 0) {
    const landmarks = results.multiFaceLandmarks[0];

    // Draw landmarks
    drawConnectors(canvasCtx, landmarks, FACEMESH_TESSELATION,
                   {color: '#45f3ff', lineWidth: 1});
    drawConnectors(canvasCtx, landmarks, FACEMESH_RIGHT_EYE, {color: '#9d4edd'});
    drawConnectors(canvasCtx, landmarks, FACEMESH_LEFT_EYE, {color: '#9d4edd'});
    drawConnectors(canvasCtx, landmarks, FACEMESH_RIGHT_IRIS, {color: '#ffffff'});
    drawConnectors(canvasCtx, landmarks, FACEMESH_LEFT_IRIS, {color: '#ffffff'});

    // Calculate generic gaze approximation
    // Using the nose tip (landmark 1) as a proxy for head pose/gaze center
    const noseTip = landmarks[1];
    const gaze_x = noseTip.x; // Normalized 0.0 to 1.0
    const gaze_y = noseTip.y; // Normalized 0.0 to 1.0

    // Send data to backend periodically
    const currentTime = Date.now();
    if (currentTime - lastSendTime >= SEND_INTERVAL) {
        lastSendTime = currentTime;
        sendAttentionData(gaze_x, gaze_y);
    }
  }
  canvasCtx.restore();
}

async function sendAttentionData(gaze_x, gaze_y) {
    try {
        const response = await fetch('http://localhost:5000/api/attention', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                gaze_x: gaze_x,
                gaze_y: gaze_y,
                context: 'webcam_session' // Could be dynamic based on app state
            })
        });

        if (response.ok) {
            const data = await response.json();
            // Update UI with the score returned from backend
            if(window.updateUI) {
                window.updateUI(data.attention_score);
            }
        } else {
            console.error('Backend returned an error:', response.status);
        }
    } catch (error) {
        console.error('Error sending data to backend:', error);
    }
}
