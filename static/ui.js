// Global variables to control 3D animation from tracking.js
let currentAttentionScore = 0.5;

// Initialize Three.js scene
const initThreeJS = () => {
    const container = document.getElementById('three-container');

    // Scene
    const scene = new THREE.Scene();

    // Camera
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.z = 5;

    // Renderer
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(renderer.domElement);

    // Geometry - Abstract shape (TorusKnot)
    const geometry = new THREE.TorusKnotGeometry(1.5, 0.4, 128, 32);

    // Materials - Neon Purple and Blue wireframe
    const materialBlue = new THREE.MeshBasicMaterial({
        color: 0x45f3ff,
        wireframe: true,
        transparent: true,
        opacity: 0.5
    });

    const materialPurple = new THREE.MeshBasicMaterial({
        color: 0x9d4edd,
        wireframe: true,
        transparent: true,
        opacity: 0.5
    });

    const mesh1 = new THREE.Mesh(geometry, materialBlue);
    const mesh2 = new THREE.Mesh(geometry, materialPurple);

    // Slightly offset the second mesh for a cool effect
    mesh2.scale.set(1.05, 1.05, 1.05);

    // Group them
    const group = new THREE.Group();
    group.add(mesh1);
    group.add(mesh2);

    // Position it slightly to the right to balance UI
    group.position.x = 2;
    scene.add(group);

    // Animation Loop
    const animate = () => {
        requestAnimationFrame(animate);

        // Rotation speed based on attention score
        // High attention = faster rotation and expanding
        const speed = 0.005 + (currentAttentionScore * 0.02);

        group.rotation.x += speed;
        group.rotation.y += speed;

        // Scale based on attention score
        const scale = 1 + (currentAttentionScore * 0.5);
        group.scale.set(scale, scale, scale);

        // Opacity based on attention score
        mesh1.material.opacity = 0.3 + (currentAttentionScore * 0.7);
        mesh2.material.opacity = 0.3 + (currentAttentionScore * 0.7);

        renderer.render(scene, camera);
    };

    animate();

    // Handle Resize
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });
};

// Update UI elements based on score
const updateUI = (score) => {
    currentAttentionScore = score;

    // Update text
    const scoreElement = document.getElementById('attention-score');
    scoreElement.innerText = score.toFixed(2);

    // Change color based on score threshold
    if(score > 0.7) {
        scoreElement.style.color = 'var(--accent-blue)';
    } else if (score > 0.4) {
        scoreElement.style.color = 'var(--accent-purple)';
    } else {
        scoreElement.style.color = '#ff4d4d'; // Red for low attention
    }

    // Update progress bar
    const progressFill = document.getElementById('progress-fill');
    progressFill.style.width = `${score * 100}%`;
};

// Expose updateUI globally so tracking.js can call it
window.updateUI = updateUI;

// Initialize on load
window.addEventListener('load', initThreeJS);
