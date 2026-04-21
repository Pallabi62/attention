const video = document.getElementById('webcam');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const contextSelect = document.getElementById('context');

// UI Elements
const scoreDisplay = document.getElementById('attentionScore');
const progressBar = document.getElementById('attentionProgress');
const statusText = document.getElementById('statusText');
const faceStatus = document.getElementById('faceStatus');
const lookStatus = document.getElementById('lookStatus');

let trackingInterval;
let isTracking = false;

// Configuration
const API_URL = 'http://localhost:5000/api/process-frame';
const FRAME_RATE = 1000; // Send frame every 1 second

async function setupCamera() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { width: 640, height: 480 }
        });
        video.srcObject = stream;
        return new Promise((resolve) => {
            video.onloadedmetadata = () => {
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                resolve(video);
            };
        });
    } catch (e) {
        console.error("Camera error:", e);
        statusText.textContent = "Camera access denied or error.";
        statusText.style.color = "red";
    }
}

function captureAndSendFrame() {
    if (!isTracking) return;

    // Draw video frame to canvas
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    // Convert to base64
    const imageData = canvas.toDataURL('image/jpeg', 0.8);
    const currentContext = contextSelect.value;

    // Send to backend
    fetch(API_URL, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            image: imageData,
            context: currentContext
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateUI(data.attention_score, data.metrics);
        } else {
            console.error("Backend error:", data.error);
        }
    })
    .catch(error => {
        console.error('Error sending frame:', error);
        statusText.textContent = "Server connection lost.";
        statusText.style.color = "red";
    });
}

function updateUI(score, metrics) {
    const percentage = Math.round(score * 100);

    // Update Score and Progress Bar
    scoreDisplay.textContent = percentage;
    progressBar.style.width = `${percentage}%`;

    // Color coding based on score
    if (percentage >= 70) {
        progressBar.style.backgroundColor = 'var(--success-color)';
        scoreDisplay.style.color = 'var(--success-color)';
    } else if (percentage >= 40) {
        progressBar.style.backgroundColor = 'var(--warning-color)';
        scoreDisplay.style.color = 'var(--warning-color)';
    } else {
        progressBar.style.backgroundColor = 'var(--danger-color)';
        scoreDisplay.style.color = 'var(--danger-color)';
    }

    // Update Status Indicators
    updateStatusIndicator(faceStatus, metrics.face_detected);
    updateStatusIndicator(lookStatus, metrics.looking_at_screen);

    statusText.textContent = "Tracking Active";
    statusText.style.color = "var(--success-color)";
}

function updateStatusIndicator(element, status) {
    element.textContent = status ? 'Yes' : 'No';
    element.className = status ? 'status-yes' : 'status-no';
}

startBtn.addEventListener('click', async () => {
    statusText.textContent = "Initializing camera...";
    await setupCamera();

    isTracking = true;
    startBtn.disabled = true;
    stopBtn.disabled = false;
    contextSelect.disabled = true;

    trackingInterval = setInterval(captureAndSendFrame, FRAME_RATE);
});

stopBtn.addEventListener('click', () => {
    isTracking = false;
    clearInterval(trackingInterval);

    startBtn.disabled = false;
    stopBtn.disabled = true;
    contextSelect.disabled = false;

    statusText.textContent = "Tracking Stopped";
    statusText.style.color = "var(--text-color)";

    // Reset UI
    scoreDisplay.textContent = "--";
    progressBar.style.width = "0%";
    progressBar.style.backgroundColor = "var(--primary-color)";
    scoreDisplay.style.color = "var(--primary-color)";

    updateStatusIndicator(faceStatus, false);
    updateStatusIndicator(lookStatus, false);

    // Stop camera stream
    const stream = video.srcObject;
    if (stream) {
        const tracks = stream.getTracks();
        tracks.forEach(track => track.stop());
        video.srcObject = null;
    }
});
