// ============================================
// AUTHENTICATION & USER STATE MANAGEMENT
// ============================================

const API_BASE = "http://localhost:5000/api";

// ============================================
// HELPER: Show/Hide Messages
// ============================================
function showError(message) {
    const errorDiv = document.getElementById("errorMessage");
    if (errorDiv) {
        errorDiv.textContent = message;
        errorDiv.style.display = "block";
        setTimeout(() => errorDiv.style.display = "none", 5000);
    }
}

function showSuccess(message) {
    const successDiv = document.getElementById("successMessage");
    if (successDiv) {
        successDiv.textContent = message;
        successDiv.style.display = "block";
        setTimeout(() => successDiv.style.display = "none", 5000);
    }
}

// ============================================
// HELPER: Get Stored Auth Token
// ============================================
function getAuthToken() {
    return localStorage.getItem("authToken");
}

function getUserData() {
    const userData = localStorage.getItem("userData");
    return userData ? JSON.parse(userData) : null;
}

// ============================================
// HELPER: Make API Calls with Auth
// ============================================
async function apiCall(endpoint, method = "GET", body = null) {
    const token = getAuthToken();
    const headers = {
        "Content-Type": "application/json"
    };
    
    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }
    
    const options = { method, headers };
    if (body) {
        options.body = JSON.stringify(body);
    }
    
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        return await response.json();
    } catch (error) {
        console.error("API Error:", error);
        throw error;
    }
}

// ============================================
// LOGIN HANDLER
// ============================================
document.addEventListener("DOMContentLoaded", () => {
    const loginForm = document.getElementById("loginForm");
    
    if (loginForm) {
        loginForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            
            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value.trim();
            const submitBtn = document.getElementById("submitBtn");
            const loading = document.getElementById("loading");
            
            // Validation
            if (!email || !password) {
                showError("Please fill in all fields");
                return;
            }
            
            if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
                showError("Please enter a valid email address");
                return;
            }
            
            // Disable button & show loading
            submitBtn.disabled = true;
            loading.style.display = "block";
            
            try {
                const result = await apiCall("/auth/login", "POST", { email, password });
                
                if (result.success) {
                    // Store auth data
                    localStorage.setItem("authToken", result.token);
                    localStorage.setItem("userData", JSON.stringify(result.user));
                    
                    showSuccess("Login successful! Redirecting...");
                    setTimeout(() => {
                        window.location.href = "homepage.html";
                    }, 1500);
                } else {
                    showError(result.message || "Login failed. Please try again.");
                }
            } catch (error) {
                showError("Network error. Please check your connection and try again.");
                console.error(error);
            } finally {
                submitBtn.disabled = false;
                loading.style.display = "none";
            }
        });
    }
});

// ============================================
// SIGNUP HANDLER
// ============================================
document.addEventListener("DOMContentLoaded", () => {
    const signupForm = document.getElementById("signupForm");
    
    if (signupForm) {
        signupForm.addEventListener("submit", async (e) => {
            e.preventDefault();
            
            const firstName = document.getElementById("firstName").value.trim();
            const lastName = document.getElementById("lastName").value.trim();
            const username = document.getElementById("username").value.trim();
            const email = document.getElementById("email").value.trim();
            const password = document.getElementById("password").value;
            const confirmPassword = document.getElementById("confirmPassword").value;
            const submitBtn = document.getElementById("submitBtn");
            const loading = document.getElementById("loading");
            
            // Validation
            if (!firstName || !lastName || !username || !email || !password || !confirmPassword) {
                showError("Please fill in all fields");
                return;
            }
            
            if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
                showError("Please enter a valid email address");
                return;
            }
            
            if (password.length < 6) {
                showError("Password must be at least 6 characters long");
                return;
            }
            
            if (password !== confirmPassword) {
                showError("Passwords do not match");
                return;
            }
            
            if (!/^[a-zA-Z0-9_]{3,}$/.test(username)) {
                showError("Username must be at least 3 characters and contain only letters, numbers, and underscores");
                return;
            }
            
            // Disable button & show loading
            submitBtn.disabled = true;
            loading.style.display = "block";
            
            try {
                const result = await apiCall("/auth/signup", "POST", {
                    firstName,
                    lastName,
                    username,
                    email,
                    password,
                    confirmPassword
                });
                
                if (result.success) {
                    // Store auth data
                    localStorage.setItem("authToken", result.token);
                    localStorage.setItem("userData", JSON.stringify(result.user));
                    
                    showSuccess("Account created successfully! Redirecting...");
                    setTimeout(() => {
                        window.location.href = "homepage.html";
                    }, 1500);
                } else {
                    showError(result.message || "Signup failed. Please try again.");
                }
            } catch (error) {
                showError("Network error. Please check your connection and try again.");
                console.error(error);
            } finally {
                submitBtn.disabled = false;
                loading.style.display = "none";
            }
        });
    }
});

// ============================================
// LOGOUT HANDLER
// ============================================
window.logoutUser = function() {
    localStorage.removeItem("authToken");
    localStorage.removeItem("userData");
    window.location.href = "login.html";
};

// ============================================
// UPDATE NAVBAR WITH USER INFO
// ============================================
document.addEventListener("DOMContentLoaded", () => {
    const user = getUserData();
    const navProfile = document.getElementById("nav-profile");
    
    if (user && navProfile) {
        navProfile.innerHTML = `
            <div style="display: flex; align-items: center; gap: 10px; color: #2D5A87;">
                <span>${user.username || user.email}</span>
                <button onclick="logoutUser()" style="
                    background: #DC2626;
                    color: white;
                    border: none;
                    padding: 6px 12px;
                    border-radius: 6px;
                    cursor: pointer;
                    font-size: 12px;
                    font-weight: 600;
                ">Logout</button>
            </div>
        `;
    }
});

// ============================================
// PROTECT AUTHENTICATED ROUTES
// ============================================
function requireAuth() {
    if (!getAuthToken()) {
        showError("You must be logged in to access this page");
        setTimeout(() => {
            window.location.href = "login.html";
        }, 1500);
    }
}
