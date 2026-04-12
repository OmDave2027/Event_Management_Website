// ============================================
// NAVIGATION & MOBILE MENU HANDLER
// ============================================

document.addEventListener("DOMContentLoaded", () => {
    // Mobile menu toggle
    const mobileMenuBtn = document.getElementById("mobile-menu-btn");
    const mobileMenu = document.getElementById("mobile-menu");
    
    if (mobileMenuBtn && mobileMenu) {
        mobileMenuBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            mobileMenu.classList.toggle("hidden");
        });
        
        // Close menu when clicking outside
        document.addEventListener("click", () => {
            if (!mobileMenu.classList.contains("hidden")) {
                mobileMenu.classList.add("hidden");
            }
        });
        
        // Close menu when clicking on a link
        mobileMenu.querySelectorAll("a").forEach(link => {
            link.addEventListener("click", () => {
                mobileMenu.classList.add("hidden");
            });
        });
    }
    
    // Update navbar with user profile if logged in
    updateNavbarProfile();
});

function updateNavbarProfile() {
    const user = localStorage.getItem("userData") ? JSON.parse(localStorage.getItem("userData")) : null;
    const navProfileDesktop = document.querySelector(".desktop-profile");
    const navProfileMobile = document.querySelector(".mobile-profile");
    
    if (user) {
        // Show logged-in user profile
        const profileHTML = `
            <span style="font-weight: 500;">${user.username || user.email}</span>
            <button onclick="logoutUser()" style="
                background: #DC2626;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 6px;
                cursor: pointer;
                font-size: 12px;
                margin-left: 10px;
            ">Logout</button>
        `;
        
        if (navProfileDesktop) navProfileDesktop.innerHTML = profileHTML;
        if (navProfileMobile) navProfileMobile.innerHTML = profileHTML;
    } else {
        // Show login/signup links
        const authHTML = `
            <a href="login.html" style="color: #2D5A87; text-decoration: none; font-weight: 600; margin-right: 15px;">Login</a>
            <a href="signup.html" style="color: white; background: #2D5A87; padding: 8px 16px; border-radius: 6px; text-decoration: none; font-weight: 600;">Sign Up</a>
        `;
        
        if (navProfileDesktop) navProfileDesktop.innerHTML = authHTML;
        if (navProfileMobile) navProfileMobile.innerHTML = authHTML;
    }
}

// Logout function
window.logoutUser = function() {
    localStorage.removeItem("authToken");
    localStorage.removeItem("userData");
    alert("Logged out successfully!");
    window.location.href = "homepage.html";
};
