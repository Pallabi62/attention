// Set up Three.js Scene
const canvas = document.getElementById('threejs-canvas');
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
const renderer = new THREE.WebGLRenderer({ canvas: canvas, alpha: true, antialias: true });

renderer.setSize(window.innerWidth, window.innerHeight);
camera.position.z = 5;

// Create a classical smooth Torus Knot
const geometry = new THREE.TorusKnotGeometry(1.2, 0.4, 128, 32);
// Use a Standard material with light colors and lighting
const material = new THREE.MeshStandardMaterial({
    color: 0xa8c0ff, // Soft light blue
    roughness: 0.2,
    metalness: 0.8
});
const object3d = new THREE.Mesh(geometry, material);
scene.add(object3d);

// Add lighting to make the Standard material visible
const ambientLight = new THREE.AmbientLight(0xffffff, 1.5); // Increase ambient light intensity
scene.add(ambientLight);

const directionalLight = new THREE.DirectionalLight(0xffffff, 1.2);
directionalLight.position.set(5, 5, 5);
scene.add(directionalLight);

const pointLight = new THREE.PointLight(0xffffff, 1.0);
pointLight.position.set(-5, 5, 5);
scene.add(pointLight);

// Set clear color to transparent so CSS background shows through
renderer.setClearColor(0x000000, 0);

// Animation Loop
let currentAttentionScore = 0.5; // Starts at neutral

function animate() {
    requestAnimationFrame(animate);

    // Rotate object
    object3d.rotation.x += 0.005;
    object3d.rotation.y += 0.005;

    // React to attention score:
    // Smooth pulse size based on attention score
    const scale = 1 + (currentAttentionScore * 0.2) + Math.sin(Date.now() * 0.003) * 0.03;
    object3d.scale.set(scale, scale, scale);

    // Color transition: High score = light blue (#a8c0ff), Low score = soft pink (#ffafbd)
    // RGB for light blue: (168, 192, 255)
    // RGB for soft pink: (255, 175, 189)
    const r = Math.floor(255 + (168 - 255) * currentAttentionScore);
    const g = Math.floor(175 + (192 - 175) * currentAttentionScore);
    const b = Math.floor(189 + (255 - 189) * currentAttentionScore);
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
        statusDisplay.innerText = "Tracking Face & Eyes";
        const landmarks = results.multiFaceLandmarks[0];

        // Enhance tracking by using the iris landmarks for gaze detection.
        // MediaPipe refineLandmarks=true provides left iris center at 468, right iris center at 473.
        let gazeX = 0.5;
        let gazeY = 0.5;

        if (landmarks.length > 473) {
            const leftIris = landmarks[468];
            const rightIris = landmarks[473];
            // Average the coordinates of both irises for a more stable gaze point
            gazeX = (leftIris.x + rightIris.x) / 2;
            gazeY = (leftIris.y + rightIris.y) / 2;
        } else {
            // Fallback to nose if iris landmarks are missing
            const nose = landmarks[1];
            gazeX = nose.x;
            gazeY = nose.y;
        }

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
