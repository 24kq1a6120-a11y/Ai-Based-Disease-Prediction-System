// Prediction functionality

// List of common symptoms
const SYMPTOMS = [
    'fever', 'cough', 'headache', 'fatigue', 'nausea',
    'vomiting', 'diarrhea', 'rash', 'joint_pain', 'muscle_pain',
    'sore_throat', 'shortness_of_breath', 'chest_pain', 'dizziness',
    'confusion', 'seizures', 'paralysis', 'numbness', 'vision_blurred',
    'hearing_loss', 'weight_loss', 'weight_gain', 'appetite_loss',
    'sleep_disturbance', 'anxiety', 'depression', 'mood_swings',
    'chills', 'sweating', 'dehydration', 'jaundice', 'abdominal_pain',
    'constipation', 'stiffness_morning', 'joint_swelling', 'wheezing',
    'sensitivity_light', 'loss_taste_smell', 'night_sweats', 'palpitations',
    'thirst_increased', 'urination_frequent', 'muscle_cramps'
];

// Symptom display names (human readable)
const SYMPTOM_DISPLAY_NAMES = {
    'fever': 'Fever',
    'cough': 'Cough',
    'headache': 'Headache',
    'fatigue': 'Fatigue',
    'nausea': 'Nausea',
    'vomiting': 'Vomiting',
    'diarrhea': 'Diarrhea',
    'rash': 'Skin Rash',
    'joint_pain': 'Joint Pain',
    'muscle_pain': 'Muscle Pain',
    'sore_throat': 'Sore Throat',
    'shortness_of_breath': 'Shortness of Breath',
    'chest_pain': 'Chest Pain',
    'dizziness': 'Dizziness',
    'confusion': 'Confusion',
    'seizures': 'Seizures',
    'paralysis': 'Paralysis',
    'numbness': 'Numbness',
    'vision_blurred': 'Blurred Vision',
    'hearing_loss': 'Hearing Loss',
    'weight_loss': 'Weight Loss',
    'weight_gain': 'Weight Gain',
    'appetite_loss': 'Loss of Appetite',
    'sleep_disturbance': 'Sleep Disturbance',
    'anxiety': 'Anxiety',
    'depression': 'Depression',
    'mood_swings': 'Mood Swings',
    'chills': 'Chills',
    'sweating': 'Sweating',
    'dehydration': 'Dehydration',
    'jaundice': 'Jaundice',
    'abdominal_pain': 'Abdominal Pain',
    'constipation': 'Constipation',
    'stiffness_morning': 'Morning Stiffness',
    'joint_swelling': 'Joint Swelling',
    'wheezing': 'Wheezing',
    'sensitivity_light': 'Sensitivity to Light',
    'loss_taste_smell': 'Loss of Taste/Smell',
    'night_sweats': 'Night Sweats',
    'palpitations': 'Palpitations',
    'thirst_increased': 'Increased Thirst',
    'urination_frequent': 'Frequent Urination',
    'muscle_cramps': 'Muscle Cramps'
};

document.addEventListener('DOMContentLoaded', function() {
    // Check if user is logged in
    const user = sessionStorage.getItem('user');
    if (!user) {
        window.location.href = 'login.html';
        return;
    }
    
    // Initialize symptoms grid
    initializeSymptomsGrid();
    
    // Handle form submission
    const predictForm = document.getElementById('predictForm');
    if (predictForm) {
        predictForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            await handlePrediction();
        });
    }
});

function initializeSymptomsGrid() {
    const grid = document.getElementById('symptomsGrid');
    if (!grid) return;
    
    grid.innerHTML = '';
    
    // Sort symptoms alphabetically by display name
    const sortedSymptoms = [...SYMPTOMS].sort((a, b) => {
        return SYMPTOM_DISPLAY_NAMES[a].localeCompare(SYMPTOM_DISPLAY_NAMES[b]);
    });
    
    sortedSymptoms.forEach(symptom => {
        const div = document.createElement('div');
        div.className = 'symptom-item';
        
        const checkbox = document.createElement('input');
        checkbox.type = 'checkbox';
        checkbox.id = `symptom_${symptom}`;
        checkbox.name = symptom;
        checkbox.value = '1';
        
        const label = document.createElement('label');
        label.htmlFor = `symptom_${symptom}`;
        label.textContent = SYMPTOM_DISPLAY_NAMES[symptom] || symptom;
        
        div.appendChild(checkbox);
        div.appendChild(label);
        grid.appendChild(div);
    });
}

async function handlePrediction() {
    // Get selected symptoms
    const checkboxes = document.querySelectorAll('#symptomsGrid input[type="checkbox"]');
    const symptoms = {};
    
    checkboxes.forEach(checkbox => {
        symptoms[checkbox.name] = checkbox.checked ? 1 : 0;
    });
    
    // Check if any symptoms are selected
    const selectedSymptoms = Object.values(symptoms).filter(v => v === 1);
    if (selectedSymptoms.length === 0) {
        alert('Please select at least one symptom before analyzing.');
        return;
    }
    
    // Show loading state
    const resultsContainer = document.getElementById('resultsContainer');
    const resultsDiv = document.getElementById('predictionResults');
    
    resultsContainer.style.display = 'block';
    resultsDiv.innerHTML = '<div class="loading">Analyzing symptoms with AI...</div>';
    
    try {
        // Make prediction
        const result = await api.predict(symptoms);
        
        // Display results
        displayResults(result, symptoms);
    } catch (error) {
        resultsDiv.innerHTML = `
            <div class="error-message" style="display:block;">
                Error: ${error.message || 'Failed to get prediction. Please try again.'}
            </div>
        `;
    }
}

function displayResults(result, symptoms) {
    const resultsDiv = document.getElementById('predictionResults');
    
    const prediction = result.prediction;
    const diseaseInfo = result.disease_info;
    const recommendations = result.recommendations;
    
    // Get risk level class
    let riskClass = 'risk-low';
    if (prediction.risk_level === 'High') riskClass = 'risk-high';
    else if (prediction.risk_level === 'Medium') riskClass = 'risk-medium';
    
    // Format confidence percentage
    const confidencePercent = (prediction.confidence * 100).toFixed(1);
    
    // Build HTML
    let html = `
        <div class="prediction-result">
            <div class="prediction-disease">${prediction.disease}</div>
            <div class="prediction-confidence">
                Confidence: ${confidencePercent}%
                <span class="risk-badge ${riskClass}">${prediction.risk_level} Risk</span>
            </div>
        </div>
        
        <div class="disease-info">
            <h4>About ${prediction.disease}</h4>
            <p><strong>Description:</strong> ${diseaseInfo.description}</p>
            <p><strong>Symptoms:</strong> ${diseaseInfo.symptoms}</p>
            <p><strong>Precautions:</strong> ${diseaseInfo.precautions}</p>
            <p><strong>Medications:</strong> ${diseaseInfo.medications}</p>
            <p><strong>Recommended Specialist:</strong> ${diseaseInfo.specialist}</p>
        </div>
        
        <div class="recommendations">
            <h4>Recommendations</h4>
            <ul>
    `;
    
    recommendations.forEach(rec => {
        html += `<li>${rec}</li>`;
    });
    
    html += `
            </ul>
        </div>
        
        <div style="margin-top: 1.5rem; text-align: center;">
            <button onclick="resetForm()" class="btn btn-secondary">New Prediction</button>
        </div>
    `;
    
    resultsDiv.innerHTML = html;
    
    // Scroll to results
    document.getElementById('resultsContainer').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function resetForm() {
    // Uncheck all checkboxes
    document.querySelectorAll('#symptomsGrid input[type="checkbox"]').forEach(checkbox => {
        checkbox.checked = false;
    });
    
    // Hide results
    document.getElementById('resultsContainer').style.display = 'none';
    
    // Scroll to top of form
    document.querySelector('.predict-card').scrollIntoView({ behavior: 'smooth' });
}

// Function to get symptom display name
function getSymptomDisplayName(symptom) {
    return SYMPTOM_DISPLAY_NAMES[symptom] || symptom;
}

// Function to get selected symptoms as array
function getSelectedSymptoms() {
    const checkboxes = document.querySelectorAll('#symptomsGrid input[type="checkbox"]:checked');
    return Array.from(checkboxes).map(cb => cb.name);
}

// Function to select random symptoms (for demo/testing)
function selectRandomSymptoms(count = 5) {
    // Uncheck all first
    document.querySelectorAll('#symptomsGrid input[type="checkbox"]').forEach(checkbox => {
        checkbox.checked = false;
    });
    
    // Get random symptoms
    const shuffled = [...SYMPTOMS].sort(() => 0.5 - Math.random());
    const selected = shuffled.slice(0, Math.min(count, shuffled.length));
    
    selected.forEach(symptom => {
        const checkbox = document.getElementById(`symptom_${symptom}`);
        if (checkbox) {
            checkbox.checked = true;
        }
    });
}

// Add a small demo button (optional)
document.addEventListener('DOMContentLoaded', function() {
    // Add demo button if not in production
    const formActions = document.querySelector('.form-actions');
    if (formActions) {
        const demoBtn = document.createElement('button');
        demoBtn.type = 'button';
        demoBtn.className = 'btn btn-secondary';
        demoBtn.textContent = 'Select Random Symptoms (Demo)';
        demoBtn.onclick = function() {
            selectRandomSymptoms(6);
        };
        // Insert before the analyze button
        const analyzeBtn = formActions.querySelector('.btn-primary');
        if (analyzeBtn) {
            formActions.insertBefore(demoBtn, analyzeBtn);
        }
    }
});