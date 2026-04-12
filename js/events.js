// ============================================
// EVENT MANAGEMENT & BOOKING LOGIC
// ============================================

const API_BASE = "http://localhost:5000/api";

function getAuthToken() {
    return localStorage.getItem("authToken");
}

async function apiCall(endpoint, method = "GET", body = null) {
    const token = getAuthToken();
    const headers = { "Content-Type": "application/json" };
    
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
// FETCH ALL EVENTS
// ============================================
async function fetchAllEvents() {
    try {
        const result = await apiCall("/events");
        return result.success ? result.events : [];
    } catch (error) {
        console.error("Error fetching events:", error);
        return [];
    }
}

// ============================================
// FETCH SINGLE EVENT
// ============================================
async function fetchEventById(eventId) {
    try {
        const result = await apiCall(`/events/${eventId}`);
        return result.success ? result.event : null;
    } catch (error) {
        console.error("Error fetching event:", error);
        return null;
    }
}

// ============================================
// BOOK EVENT
// ============================================
window.bookEvent = async function(eventId) {
    const token = getAuthToken();
    
    if (!token) {
        alert("You must log in first!");
        window.location.href = "login.html";
        return;
    }
    
    try {
        const result = await apiCall(`/events/${eventId}/register`, "POST", {
            attendees: 1
        });
        
        if (result.success) {
            alert("Event booked successfully!");
            window.location.href = "booking_confirmation.html";
        } else {
            alert(result.message || "Booking failed. Please try again.");
        }
    } catch (error) {
        alert("Error booking event. Please try again.");
        console.error(error);
    }
};

// ============================================
// RENDER EVENTS ON PAGE
// ============================================
async function renderEvents(containerId = "event-categories-grid") {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const events = await fetchAllEvents();
    
    if (events.length === 0) {
        container.innerHTML = "<p style='grid-column: 1/-1; text-align: center; color: #6B7280;'>No events available at the moment.</p>";
        return;
    }
    
    container.innerHTML = events.map(event => `
        <div class="event-card group" onclick="selectEventType('${event.id}')">
            <div class="card overflow-hidden cursor-pointer transition-all duration-300 hover:shadow-xl">
                <div class="relative h-64 overflow-hidden">
                    <img src="${event.image_url || 'https://via.placeholder.com/400'}" 
                         alt="${event.title}" 
                         class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
                         style="width: 100%; height: 100%; object-fit: cover;">
                    <div class="absolute top-4 right-4 bg-#D4A574 text-#2D5A87 px-3 py-1 rounded-full text-sm font-semibold shadow-lg">
                        ${event.category}
                    </div>
                </div>
                <div class="p-6">
                    <h3 class="text-2xl font-semibold text-#2D5A87 group-hover:text-secondary transition-colors" style="color: #2D5A87; margin-bottom: 10px;">
                        ${event.title}
                    </h3>
                    <p class="text-#6B7280 mb-4" style="color: #6B7280;">
                        ${event.description || 'Premium event planning services'}
                    </p>
                    <div style="display: flex; justify-content: space-between; padding-top: 15px; border-top: 1px solid #E5E7EB;">
                        <span style="color: #2D5A87; font-weight: 600;">From ₹${event.ticket_price || event.min_price || '0'}</span>
                        <button onclick="bookEvent('${event.id}')" style="
                            background: #2D5A87;
                            color: white;
                            border: none;
                            padding: 8px 16px;
                            border-radius: 6px;
                            cursor: pointer;
                            font-weight: 600;
                            transition: all 0.3s;
                        " onmouseover="this.style.background='#1A3048'" onmouseout="this.style.background='#2D5A87'">
                            Book Event
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `).join("");
}

// ============================================
// AUTO-RENDER EVENTS ON PAGE LOAD
// ============================================
document.addEventListener("DOMContentLoaded", () => {
    if (document.getElementById("event-categories-grid")) {
        renderEvents("event-categories-grid");
    }
});
