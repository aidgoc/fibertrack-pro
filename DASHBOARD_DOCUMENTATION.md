# Fiber Construction Vue.js Dashboard Documentation

A comprehensive, interactive dashboard built with Vue.js 3 and Frappe UI components for real-time fiber optic construction project management with advanced mapping and mobile capabilities.

## 🎯 **Dashboard Overview**

### **Key Features**
- ✅ **Interactive Map**: Real-time project visualization with Leaflet.js
- ✅ **Advanced Filtering**: Date, location, status, and crew-based filtering
- ✅ **Real-time Updates**: Live data synchronization with WebSocket support
- ✅ **Mobile Responsive**: Touch-optimized interface with GPS integration
- ✅ **Project Analytics**: Comprehensive statistics and progress tracking
- ✅ **Offline Support**: Basic offline functionality with data caching

### **Technology Stack**
- **Frontend**: Vue.js 3 (Composition API)
- **Mapping**: Leaflet.js with OpenStreetMap
- **Styling**: Custom CSS with Frappe UI components
- **Backend Integration**: Frappe REST API
- **Mobile**: Native geolocation and touch gestures

## 📁 **File Structure**

```
fiber_construction_ext/
├── www/dashboard/
│   ├── __init__.py                    # Python module marker
│   ├── index.html                     # Main dashboard HTML
│   └── index.py                       # Dashboard page controller
├── public/
│   ├── js/
│   │   ├── dashboard.js               # Main Vue.js dashboard component
│   │   └── dashboard-mobile.js        # Mobile enhancements and GPS
│   └── css/
│       └── dashboard.css              # Custom styling and responsive design
└── api/                               # Backend API (covered in API docs)
```

## 🚀 **Setup and Installation**

### **1. Frappe App Installation**
```bash
# Install the fiber construction extension
bench get-app https://github.com/your-repo/fiber_construction_ext
bench install-app fiber_construction_ext

# Enable the dashboard
bench --site your-site migrate
```

### **2. Access the Dashboard**
```
https://your-erpnext-site.com/dashboard
```

### **3. Required Permissions**
- **Project**: Read access (minimum)
- **Task**: Read access for assignments
- **Daily Report**: Read access for daily reports

## 💻 **Vue.js Component Architecture**

### **Main Dashboard Component** (`dashboard.js`)

#### **Reactive State Management**
```javascript
const { createApp, ref, reactive, computed, onMounted, watch, nextTick } = Vue;

// Main application state
const state = reactive({
    projects: [],              // Project data array
    dailyReports: [],         // Daily reports array
    crewAssignments: [],      // Crew assignments array
    summary: {},              // Summary statistics
    loading: false,           // Loading state
    error: null,              // Error messages
    lastUpdate: null,         // Last update timestamp
    mapCenter: [40.7128, -74.0060], // Map center coordinates
    mapZoom: 12               // Map zoom level
});

// Filter state
const filters = reactive({
    dateFrom: new Date().toISOString().split('T')[0],
    dateTo: new Date().toISOString().split('T')[0],
    status: '',
    crewMember: '',
    location: {
        latitude: '',
        longitude: '',
        radius: 25
    },
    includeProgress: true,
    includeReports: true,
    includeAssignments: true
});

// Map and UI state
const mapState = reactive({
    map: null,                // Leaflet map instance
    markers: new Map(),       // Project markers collection
    selectedProject: null,    // Currently selected project
    showSidebar: true        // Sidebar visibility
});
```

#### **API Integration Class**
```javascript
class FiberAPI {
    constructor() {
        this.baseUrl = window.location.origin;
    }
    
    async callAPI(endpoint, params = {}) {
        const url = new URL(`${this.baseUrl}/api/method/${endpoint}`);
        
        // Add parameters to URL
        Object.entries(params).forEach(([key, value]) => {
            if (value !== null && value !== undefined && value !== '') {
                if (Array.isArray(value)) {
                    url.searchParams.append(key, value.join(','));
                } else {
                    url.searchParams.append(key, value);
                }
            }
        });
        
        const response = await fetch(url, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'X-Frappe-CSRF-Token': frappe.csrf_token || ''
            },
            credentials: 'include'
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        return data.message || data;
    }
    
    // API method examples
    async getRealtimeUpdates(filters = {}) {
        return this.callAPI('fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates', filters);
    }
    
    async getLocationUpdates(latitude, longitude, radius = 50) {
        return this.callAPI('fiber_construction_ext.api.v1.realtime_updates.get_location_updates', {
            latitude, longitude, radius
        });
    }
}
```

#### **Computed Properties for Data Processing**
```javascript
// Filtered projects based on active filters
const filteredProjects = computed(() => {
    let projects = state.projects;
    
    if (filters.status) {
        projects = projects.filter(p => p.status === filters.status);
    }
    
    if (filters.crewMember) {
        projects = projects.filter(p => 
            state.crewAssignments.some(a => 
                a.project === p.project_id && 
                a.assigned_to === filters.crewMember
            )
        );
    }
    
    return projects;
});

// Projects with valid GPS coordinates
const projectsWithLocation = computed(() => {
    return filteredProjects.value.filter(p => 
        p.start_lat && p.start_lng
    );
});

// Dashboard statistics
const dashboardStats = computed(() => {
    const projects = filteredProjects.value;
    
    return {
        totalProjects: projects.length,
        activeProjects: projects.filter(p => p.status === 'Working').length,
        completedProjects: projects.filter(p => p.status === 'Completed').length,
        averageProgress: projects.length > 0 
            ? Math.round(projects.reduce((sum, p) => sum + (p.percent_complete || 0), 0) / projects.length)
            : 0,
        totalFiberInstalled: Math.round((state.summary.total_fiber_installed || 0) / 1000 * 100) / 100,
        activeCrew: state.summary.active_crew_members || 0,
        safetyIncidents: state.summary.safety_incidents || 0
    };
});
```

### **Map Integration** (Leaflet.js)

#### **Map Initialization**
```javascript
const initializeMap = async () => {
    await nextTick();
    
    const mapElement = document.getElementById('project-map');
    if (!mapElement) return;
    
    // Initialize Leaflet map
    mapState.map = L.map('project-map').setView(state.mapCenter, state.mapZoom);
    
    // Add OpenStreetMap tile layer
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: ' OpenStreetMap contributors'
    }).addTo(mapState.map);
    
    // Add custom controls
    addMapControls();
    
    // Add event listeners
    mapState.map.on('moveend', onMapMove);
    mapState.map.on('zoomend', onMapZoom);
};
```

#### **Project Markers Creation**
```javascript
const createProjectMarker = (project) => {
    const statusClass = `marker-${project.status.toLowerCase().replace(' ', '-')}`;
    
    // Create custom icon based on project status
    const icon = L.divIcon({
        className: `project-marker ${statusClass}`,
        html: `<div style="width: 20px; height: 20px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>`,
        iconSize: [26, 26],
        iconAnchor: [13, 13]
    });
    
    const marker = L.marker([project.start_lat, project.start_lng], { icon });
    
    // Create detailed popup content
    const popupContent = createPopupContent(project);
    marker.bindPopup(popupContent, {
        maxWidth: 400,
        className: 'project-popup'
    });
    
    // Add click event
    marker.on('click', () => {
        selectProject(project);
    });
    
    return marker;
};
```

#### **Dynamic Popup Content**
```javascript
const createPopupContent = (project) => {
    const progressColor = getProgressColor(project.percent_complete);
    
    return `
        <div class="project-popup">
            <h3 style="margin: 0 0 10px 0; color: #333;">
                ${project.project_name}
            </h3>
            
            <div style="margin-bottom: 10px;">
                <span class="badge badge-${getStatusBadgeClass(project.status)}">
                    ${project.status}
                </span>
            </div>
            
            <div style="margin-bottom: 10px;">
                <strong>Progress: ${project.percent_complete || 0}%</strong>
                <div class="progress-bar" style="margin-top: 5px;">
                    <div class="progress-fill" style="width: ${project.percent_complete || 0}%; background-color: ${progressColor};"></div>
                </div>
            </div>
            
            <div style="margin-bottom: 10px;">
                <div><strong>Type:</strong> ${project.fiber_type || 'N/A'}</div>
                <div><strong>Length:</strong> ${project.route_length || 0} km</div>
                <div><strong>Method:</strong> ${project.installation_method || 'N/A'}</div>
            </div>
            
            <div style="text-align: center; margin-top: 15px;">
                <button onclick="viewProjectDetails('${project.project_id}')" 
                        class="btn btn-primary btn-sm">
                    View Details
                </button>
            </div>
        </div>
    `;
};
```

## 📱 **Mobile Enhancements** (`dashboard-mobile.js`)

### **Mobile-Specific Features**

#### **Touch Gesture Support**
```javascript
class MobileDashboardEnhancements {
    setupTouchGestures() {
        let startY = 0;
        let isDragging = false;
        
        // Swipe to open/close sidebar on mobile
        document.addEventListener('touchstart', (e) => {
            if (window.innerWidth <= 768) {
                startY = e.touches[0].clientY;
                const startX = e.touches[0].clientX;
                
                // Only handle swipes from left edge
                if (startX < 50) {
                    isDragging = true;
                }
            }
        }, { passive: true });
        
        document.addEventListener('touchmove', (e) => {
            if (!isDragging || window.innerWidth > 768) return;
            
            const deltaX = e.touches[0].clientX;
            
            // Horizontal swipe detection
            if (deltaX > 100) {
                e.preventDefault();
                this.toggleMobileSidebar(true);
                isDragging = false;
            }
        }, { passive: false });
    }
}
```

#### **GPS Integration**
```javascript
setupGeolocationTracking() {
    // Enhanced geolocation for mobile devices
    this.getCurrentLocation = () => {
        return new Promise((resolve, reject) => {
            if (!navigator.geolocation) {
                reject(new Error('Geolocation not supported'));
                return;
            }
            
            const options = {
                enableHighAccuracy: true,
                timeout: 15000,
                maximumAge: 30000
            };
            
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    resolve({
                        latitude: position.coords.latitude,
                        longitude: position.coords.longitude,
                        accuracy: position.coords.accuracy,
                        timestamp: position.timestamp
                    });
                },
                (error) => {
                    reject(new Error(`Geolocation error: ${error.message}`));
                },
                options
            );
        });
    };
}
```

#### **Haptic Feedback and Notifications**
```javascript
addMobileButtonHandlers() {
    // Add haptic feedback for supported devices
    const addHapticFeedback = (element) => {
        element.addEventListener('touchstart', () => {
            if (navigator.vibrate) {
                navigator.vibrate(10);
            }
        });
    };
    
    // Apply to all buttons
    document.querySelectorAll('.btn').forEach(addHapticFeedback);
}

showToast(message, type = 'info') {
    // Create mobile-optimized toast notification
    const toast = document.createElement('div');
    toast.className = 'mobile-toast';
    
    const colors = {
        success: '#28a745',
        error: '#dc3545',
        warning: '#ffc107',
        info: '#17a2b8'
    };
    
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        left: 20px;
        right: 20px;
        background: ${colors[type] || colors.info};
        color: white;
        padding: 15px;
        border-radius: 8px;
        z-index: 3000;
        text-align: center;
        font-weight: 500;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        animation: toastSlideIn 0.3s ease;
    `;
    
    toast.textContent = message;
    document.body.appendChild(toast);
    
    // Auto-remove after 3 seconds
    setTimeout(() => toast.remove(), 3000);
}
```

## 🎨 **Styling and Responsive Design** (`dashboard.css`)

### **Responsive Breakpoints**
```css
/* Mobile Responsive Design */
@media (max-width: 768px) {
    .dashboard-layout {
        flex-direction: column;
    }
    
    .sidebar {
        width: 100%;
        height: auto;
        max-height: 50vh;
        position: fixed;
        top: 0;
        left: 0;
        z-index: 1000;
        transform: translateY(-100%);
        transition: transform 0.3s ease;
    }
    
    .sidebar.mobile-open {
        transform: translateY(0);
    }
}

@media (max-width: 480px) {
    .stats-grid {
        grid-template-columns: 1fr 1fr;
        gap: 8px;
    }
    
    .stat-value {
        font-size: 18px;
    }
}
```

### **Project Status Color Coding**
```css
.marker-planning { background-color: #ffc107; }
.marker-working { background-color: #007bff; }
.marker-completed { background-color: #28a745; }
.marker-on-hold { background-color: #dc3545; }

.badge-primary { background-color: #007bff; color: white; }
.badge-success { background-color: #28a745; color: white; }
.badge-warning { background-color: #ffc107; color: #212529; }
.badge-danger { background-color: #dc3545; color: white; }
```

## 🔌 **Backend API Integration**

### **Real-time Data Loading**
```javascript
const loadData = async () => {
    state.loading = true;
    state.error = null;
    
    try {
        const params = {
            date_from: filters.dateFrom,
            date_to: filters.dateTo,
            include_progress: filters.includeProgress,
            include_reports: filters.includeReports,
            include_assignments: filters.includeAssignments,
            limit: 100
        };
        
        // Add location filter if specified
        if (filters.location.latitude && filters.location.longitude) {
            params.latitude = parseFloat(filters.location.latitude);
            params.longitude = parseFloat(filters.location.longitude);
            params.radius = parseFloat(filters.location.radius);
        }
        
        const response = await api.getRealtimeUpdates(params);
        
        if (response.status === 'success') {
            // Update application state
            state.projects = response.data.project_progress?.projects || [];
            state.dailyReports = response.data.daily_reports?.reports || [];
            state.crewAssignments = response.data.crew_assignments?.assignments || [];
            state.summary = response.data.summary || {};
            state.lastUpdate = new Date();
            
            // Update UI components
            updateCrewMemberOptions();
            await nextTick();
            updateMapMarkers();
        }
        
    } catch (error) {
        state.error = error.message;
        console.error('Error loading data:', error);
    } finally {
        state.loading = false;
    }
};
```

### **WebSocket Real-time Updates**
```javascript
// Real-time updates via WebSocket
if (window.frappe && frappe.realtime) {
    frappe.realtime.on('project_milestone', (data) => {
        // Refresh data when project milestones are reached
        loadData();
    });
    
    frappe.realtime.on('task_location_updated', (data) => {
        // Update map markers when task locations change
        updateMapMarkers();
    });
}
```

## 🎯 **Key Dashboard Features**

### **1. Interactive Filtering**
- **Date Range**: Filter projects by start/end dates
- **Status Filter**: Filter by project status (Planning, Working, Completed, etc.)
- **Crew Filter**: Filter by assigned crew members
- **Location Filter**: GPS-based radius filtering
- **Data Sections**: Toggle project progress, daily reports, crew assignments

### **2. Real-time Map Visualization**
- **Project Markers**: Color-coded by status with custom icons
- **Popup Details**: Comprehensive project information
- **Location Tracking**: GPS coordinates with distance calculations
- **Interactive Controls**: Zoom, pan, fullscreen, legend

### **3. Mobile Optimization**
- **Touch Gestures**: Swipe navigation and touch controls
- **GPS Integration**: Native geolocation with accuracy indicators
- **Responsive Layout**: Adaptive design for all screen sizes
- **Offline Support**: Basic caching for offline viewing

### **4. Analytics Dashboard**
- **Project Statistics**: Total, active, completed projects
- **Progress Tracking**: Average completion percentages
- **Fiber Installation**: Total kilometers installed
- **Safety Monitoring**: Incident tracking and reporting

### **5. Data Export and Sharing**
- **JSON Export**: Complete data export for analysis
- **Print Support**: Print-optimized layouts
- **URL Sharing**: Shareable dashboard states

## 🚀 **Usage Examples**

### **Basic Dashboard Access**
```javascript
// Initialize dashboard with default settings
const dashboard = createApp(FiberDashboard).mount('#fiber-dashboard');
```

### **Custom Filtering**
```javascript
// Apply location-based filtering
filters.location.latitude = 40.7128;
filters.location.longitude = -74.0060;
filters.location.radius = 25;
loadData();
```

### **Mobile GPS Integration**
```javascript
// Capture user location on mobile
const location = await mobileEnhancements.getCurrentLocation();
dashboard.filters.location.latitude = location.latitude;
dashboard.filters.location.longitude = location.longitude;
```

### **Real-time Updates**
```javascript
// Auto-refresh every 5 minutes
setInterval(() => {
    if (!state.loading) {
        loadData();
    }
}, 5 * 60 * 1000);
```

## 🔧 **Customization and Extension**

### **Adding New Filters**
```javascript
// Add custom filter to reactive state
const customFilters = reactive({
    projectType: '',
    priorityLevel: '',
    // Add more filters as needed
});

// Update computed properties
const filteredProjects = computed(() => {
    let projects = state.projects;
    
    if (customFilters.projectType) {
        projects = projects.filter(p => p.project_type === customFilters.projectType);
    }
    
    return projects;
});
```

### **Custom Map Layers**
```javascript
// Add additional map layers
const addCustomLayers = () => {
    // Add satellite imagery
    const satellite = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}');
    
    // Add layer control
    const baseLayers = {
        "Street Map": streetMap,
        "Satellite": satellite
    };
    
    L.control.layers(baseLayers).addTo(mapState.map);
};
```

### **Extended Analytics**
```javascript
// Add custom analytics
const customAnalytics = computed(() => {
    return {
        projectsByType: groupProjectsByType(filteredProjects.value),
        averageInstallationTime: calculateAverageTime(state.projects),
        costPerKilometer: calculateCostEfficiency(state.projects)
    };
});
```

## 🔍 **Troubleshooting**

### **Common Issues**

#### **Map Not Loading**
```javascript
// Check map container existence
const mapElement = document.getElementById('project-map');
if (!mapElement) {
    console.error('Map container not found');
    return;
}

// Ensure Leaflet is loaded
if (typeof L === 'undefined') {
    console.error('Leaflet library not loaded');
    return;
}
```

#### **API Connection Issues**
```javascript
// Add comprehensive error handling
try {
    const response = await api.getRealtimeUpdates(params);
    // Handle response
} catch (error) {
    if (error.message.includes('Network')) {
        // Handle network errors
        showToast('Network connection error', 'error');
    } else if (error.message.includes('401')) {
        // Handle authentication errors
        window.location.href = '/login';
    } else {
        // Handle other errors
        console.error('API Error:', error);
    }
}
```

#### **Mobile Performance Issues**
```javascript
// Optimize for mobile performance
const optimizeForMobile = () => {
    // Reduce map update frequency
    const throttledUpdateMarkers = throttle(updateMapMarkers, 1000);
    
    // Limit marker count on mobile
    if (window.innerWidth <= 768) {
        maxMarkers = 50;
    }
    
    // Use requestAnimationFrame for smooth animations
    requestAnimationFrame(() => {
        updateUI();
    });
};
```

## 📈 **Performance Optimization**

### **Data Loading Optimization**
- **Pagination**: Load data in chunks to prevent memory issues
- **Caching**: Cache frequently accessed data in localStorage
- **Throttling**: Throttle API calls to prevent rate limiting
- **Lazy Loading**: Load map markers only when visible

### **Mobile Performance**
- **Touch Optimization**: Optimize touch event handlers
- **Memory Management**: Clean up event listeners and timers
- **Image Optimization**: Use appropriate image sizes for markers
- **Animation Performance**: Use CSS transforms instead of property changes

This Vue.js dashboard provides a comprehensive, real-time interface for fiber construction management with advanced mapping, filtering, and mobile capabilities, fully integrated with the Frappe backend API.


