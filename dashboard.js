// Dashboard functionality

document.addEventListener('DOMContentLoaded', async function() {
    // Check if user is logged in
    const user = sessionStorage.getItem('user');
    if (!user) {
        window.location.href = 'login.html';
        return;
    }
    
    const userData = JSON.parse(user);
    
    // Display user name
    const userNameSpan = document.getElementById('userName');
    if (userNameSpan) {
        userNameSpan.textContent = userData.full_name || userData.username;
    }
    
    // Load dashboard data
    await loadDashboardData();
});

async function loadDashboardData() {
    try {
        // Get user predictions
        const predictions = await api.getPredictions();
        
        // Update stats
        const totalPredictions = document.getElementById('totalPredictions');
        const highRiskPredictions = document.getElementById('highRiskPredictions');
        const recentPrediction = document.getElementById('recentPrediction');
        
        if (totalPredictions) {
            totalPredictions.textContent = predictions.length;
        }
        
        if (highRiskPredictions) {
            const highRisk = predictions.filter(p => p.risk_level === 'High');
            highRiskPredictions.textContent = highRisk.length;
        }
        
        if (recentPrediction && predictions.length > 0) {
            const latest = predictions[0];
            recentPrediction.textContent = latest.disease;
        } else if (recentPrediction) {
            recentPrediction.textContent = 'No predictions yet';
        }
        
        // If on history page, display full history
        const historyList = document.getElementById('historyList');
        if (historyList) {
            displayHistory(predictions);
        }
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        const historyList = document.getElementById('historyList');
        if (historyList) {
            historyList.innerHTML = `
                <div class="error-message" style="display:block; text-align:center;">
                    Failed to load history. Please try refreshing the page.
                </div>
            `;
        }
    }
}

function displayHistory(predictions) {
    const historyList = document.getElementById('historyList');
    
    if (!historyList) return;
    
    if (predictions.length === 0) {
        historyList.innerHTML = `
            <div style="text-align: center; padding: 3rem; color: #718096;">
                <h3>No predictions yet</h3>
                <p>Start by making your first disease prediction!</p>
                <a href="predict.html" class="btn btn-primary" style="margin-top: 1rem;">Make a Prediction</a>
            </div>
        `;
        return;
    }
    
    let html = '';
    predictions.forEach(pred => {
        let riskClass = 'risk-low';
        if (pred.risk_level === 'High') riskClass = 'risk-high';
        else if (pred.risk_level === 'Medium') riskClass = 'risk-medium';
        
        const confidencePercent = (pred.confidence * 100).toFixed(1);
        
        html += `
            <div class="history-item">
                <div class="history-item-header">
                    <div>
                        <span class="history-item-disease">${pred.disease}</span>
                        <span class="risk-badge ${riskClass}">${pred.risk_level}</span>
                    </div>
                    <span class="history-item-date">${pred.date}</span>
                </div>
                <div class="history-item-details">
                    <p><strong>Confidence:</strong> ${confidencePercent}%</p>
                    <p><strong>Recommendations:</strong> ${pred.recommendations || 'No recommendations available'}</p>
                </div>
            </div>
        `;
    });
    
    historyList.innerHTML = html;
}