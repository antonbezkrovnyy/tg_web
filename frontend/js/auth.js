/**
 * Authentication utilities for frontend
 */

// Check if user is authenticated
function isAuthenticated() {
    const token = localStorage.getItem('access_token');
    return token !== null;
}

// Get current user data
function getCurrentUser() {
    const userStr = localStorage.getItem('user');
    if (!userStr) return null;
    try {
        return JSON.parse(userStr);
    } catch {
        return null;
    }
}

// Check if user is admin
function isAdmin() {
    const user = getCurrentUser();
    return user && user.role === 'admin';
}

// Logout
async function logout() {
    const refreshToken = localStorage.getItem('refresh_token');
    
    if (refreshToken) {
        try {
            await fetch('/api/auth/logout', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ refresh_token: refreshToken })
            });
        } catch (error) {
            console.error('Logout error:', error);
        }
    }
    
    // Clear local storage
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    
    // Redirect to login
    window.location.href = '/login.html';
}

// Make authenticated API request
async function authenticatedFetch(url, options = {}) {
    const token = localStorage.getItem('access_token');
    
    if (!token) {
        window.location.href = '/login.html';
        throw new Error('Not authenticated');
    }
    
    // Add authorization header
    options.headers = options.headers || {};
    options.headers['Authorization'] = `Bearer ${token}`;
    
    const response = await fetch(url, options);
    
    // If unauthorized, redirect to login
    if (response.status === 401) {
        // Try to refresh token
        const refreshed = await tryRefreshToken();
        if (refreshed) {
            // Retry request with new token
            const newToken = localStorage.getItem('access_token');
            options.headers['Authorization'] = `Bearer ${newToken}`;
            return await fetch(url, options);
        } else {
            localStorage.removeItem('access_token');
            localStorage.removeItem('refresh_token');
            localStorage.removeItem('user');
            window.location.href = '/login.html';
            throw new Error('Session expired');
        }
    }
    
    return response;
}

// Try to refresh access token
async function tryRefreshToken() {
    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) return false;
    
    try {
        const response = await fetch('/api/auth/refresh', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ refresh_token: refreshToken })
        });
        
        if (!response.ok) return false;
        
        const data = await response.json();
        localStorage.setItem('access_token', data.access_token);
        return true;
    } catch {
        return false;
    }
}

// Require authentication (call on page load)
function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = '/login.html';
    }
}

// Require admin role (call on page load)
function requireAdmin() {
    requireAuth();
    if (!isAdmin()) {
        alert('Admin access required');
        window.location.href = '/';
    }
}
