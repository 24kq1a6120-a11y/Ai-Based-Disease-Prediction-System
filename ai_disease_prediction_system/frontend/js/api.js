// API Configuration
const API_BASE_URL = 'http://127.0.0.1:5000/api';

// API Service
class ApiService {
    constructor() {
        this.baseUrl = API_BASE_URL;
    }

    async request(endpoint, method = 'GET', data = null) {
        const url = `${this.baseUrl}${endpoint}`;
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include'
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        try {
            const response = await fetch(url, options);
            const responseData = await response.json();
            
            if (!response.ok) {
                throw new Error(responseData.error || 'Request failed');
            }
            
            return responseData;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }

    // Auth endpoints
    async register(userData) {
        return this.request('/register', 'POST', userData);
    }

    async login(credentials) {
        return this.request('/login', 'POST', credentials);
    }

    async logout() {
        return this.request('/logout', 'POST');
    }

    // Prediction endpoints
    async predict(symptoms) {
        return this.request('/predict', 'POST', { symptoms });
    }

    async getPredictions() {
        return this.request('/predictions', 'GET');
    }

    // User endpoints
    async getUserProfile() {
        return this.request('/user/profile', 'GET');
    }
}

// Create global API instance
const api = new ApiService();

// Helper function to check if user is logged in
function isLoggedIn() {
    return document.cookie.split(';').some(cookie => cookie.trim().startsWith('session='));
}