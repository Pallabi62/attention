// Set up Three.js Scene
const canvas = document.getElementById('threejs-canvas');
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });

renderer.setSize(window.innerWidth, window.innerHeight);
camera.position.z = 5;

// Create a glowing sphere
const geometry = new THREE.IcosahedronGeometry(1.5, 4);
const material = new THREE.MeshBasicMaterial({
    color: 0x4a00e0, // Default neon purple
    wireframe: true
});
const sphere = new THREE.Mesh(geometry, material);
scene.add(sphere);

// Animation Loop
let currentAttentionScore = 0.5; // Starts at neutral

function animate() {
    requestAnimationFrame(animate);

    // Rotate sphere
    sphere.rotation.x += 0.005;
    sphere.rotation.y += 0.005;

    // React to attention score:
    // Pulse size and shift color (Blue = high attention, Purple = low)
    const scale = 1 + (currentAttentionScore * 0.3) + Math.sin(Date.now() * 0.005) * 0.05;
    sphere.scale.set(scale, scale, scale);

    // Color transition: High score = #00f2fe (0, 242, 254), Low score = #4a00e0 (74, 0, 224)
    const r = Math.floor(74 + (0 - 74) * currentAttentionScore);
    const g = Math.floor(0 + (242 - 0) * currentAttentionScore);
    const b = Math.floor(224 + (254 - 224) * currentAttentionScore);
    material.color.setRGB(r / 255, g / 255, b / 255);

    renderer.render(scene, camera);
}
animate();

// Handle resizing
window.addEventListener('resize', () => {
    renderer.setSize(window.innerWidth, window.innerHeight);
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
});

// Setup MediaPipe Face Mesh for Gaze Detection
const videoElement = document.getElementById('webcam');
const statusDisplay = document.getElementById('status-display');
const scoreDisplay = document.getElementById('score-display');

let lastApiCallTime = 0;
const API_INTERVAL_MS = 1000; // Send data to backend every 1 second

function onResults(results) {
    if (results.multiFaceLandmarks && results.multiFaceLandmarks.length > 0) {
        statusDisplay.innerText = "Tracking Face";
        const landmarks = results.multiFaceLandmarks[0];

        // Approximate gaze using the tip of the nose (landmark 1)
        // In a full solution, you'd use iris landmarks (468, 473).
        // Coordinates are normalized [0.0, 1.0] by MediaPipe.
        const nose = landmarks[1];
        let gazeX = nose.x;
        let gazeY = nose.y;

        const now = Date.now();
        if (now - lastApiCallTime > API_INTERVAL_MS) {
            lastApiCallTime = now;
            sendDataToBackend(gazeX, gazeY);
        }
    } else {
        statusDisplay.innerText = "No face detected";
    }
}

const faceMesh = new FaceMesh({locateFile: (file) => {
    return `https://cdn.jsdelivr.net/npm/@mediapipe/face_mesh/${file}`;
}});
faceMesh.setOptions({
    maxNumFaces: 1,
    refineLandmarks: true, // Needed for iris tracking if we upgrade later
    minDetectionConfidence: 0.5,
    minTrackingConfidence: 0.5
});
faceMesh.onResults(onResults);

// Start Camera
const cameraObj = new Camera(videoElement, {
    onFrame: async () => {
        await faceMesh.send({image: videoElement});
    },
    width: 640,
    height: 480
});

cameraObj.start().then(() => {
    statusDisplay.innerText = "Camera Active";
}).catch(err => {
    console.error(err);
    statusDisplay.innerText = "Camera Access Denied";
});

// API Integration
async function sendDataToBackend(gazeX, gazeY) {
    try {
        const response = await fetch('/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                gaze_x: gazeX,
                gaze_y: gazeY
            })
        });

        if (response.ok) {
            const data = await response.json();
            currentAttentionScore = data.attention_score;
            scoreDisplay.innerText = currentAttentionScore.toFixed(2);
        }
    } catch (err) {
        console.error("Failed to send data to backend:", err);
        statusDisplay.innerText = "Backend disconnected";
    }
}
