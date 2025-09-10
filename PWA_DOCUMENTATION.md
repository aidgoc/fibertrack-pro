# Fiber Construction PWA Documentation

A comprehensive Progressive Web App (PWA) for fiber construction field workers, built with Vue.js 3, Tailwind CSS, and Frappe integration. Features offline-first architecture, camera integration, GPS tracking, and real-time synchronization.

## 🎯 **PWA Overview**

### **Key Features**
- ✅ **Offline-First Architecture**: Complete functionality without internet connection
- ✅ **Native Camera Integration**: Capture work progress photos with GPS tagging
- ✅ **Daily Report Management**: Create and submit comprehensive daily reports
- ✅ **Task Management**: View and update assigned tasks with progress tracking
- ✅ **Real-time Synchronization**: Automatic background sync when connected
- ✅ **Installation Support**: Install as native app on mobile devices
- ✅ **Push Notifications**: Background notifications for task updates

### **Technology Stack**
- **Frontend**: Vue.js 3 (Composition API) + Tailwind CSS
- **PWA Features**: Service Worker + Web App Manifest
- **Offline Storage**: IndexedDB for persistent data
- **Backend**: Frappe REST API integration
- **Mobile APIs**: Camera, Geolocation, Push Notifications

## 📁 **PWA Architecture**

```
fiber_construction_ext/
├── www/field/                         # PWA Application
│   ├── index.html                     # Main PWA entry point
│   ├── index.py                       # Server-side page controller
│   ├── manifest.json                  # PWA manifest for installation
│   └── sw.js                         # Service Worker for offline support
├── public/
│   ├── js/
│   │   ├── field-app.js               # Main Vue.js PWA component
│   │   └── offline-storage.js         # IndexedDB storage manager
│   └── icons/                         # PWA icons (various sizes)
├── api/v1/
│   └── field_api.py                   # PWA-specific API endpoints
└── PWA_DOCUMENTATION.md              # This documentation
```

## 🚀 **Installation & Setup**

### **1. Frappe App Installation**
```bash
# Install the fiber construction extension
bench get-app https://github.com/your-repo/fiber_construction_ext
bench install-app fiber_construction_ext

# Apply PWA-specific patches
bench --site your-site migrate
```

### **2. PWA Access**
```
https://your-erpnext-site.com/field/
```

### **3. Mobile Installation**
1. **Chrome/Edge (Android/Windows)**:
   - Visit the PWA URL
   - Tap "Install" banner or menu → "Add to Home Screen"

2. **Safari (iOS)**:
   - Visit the PWA URL
   - Tap Share button → "Add to Home Screen"

3. **Installation Features**:
   - Standalone app window (no browser UI)
   - App icons on home screen
   - Splash screen on launch
   - Background sync and notifications

## 📱 **PWA Manifest Configuration**

### **Manifest.json Features**
```json
{
  "name": "Fiber Construction Field App",
  "short_name": "FiberField",
  "display": "standalone",
  "orientation": "portrait-primary",
  "theme_color": "#1f2937",
  "background_color": "#ffffff",
  "start_url": "/field/",
  "scope": "/field/",
  "shortcuts": [
    {
      "name": "New Daily Report",
      "url": "/field/?action=new_report",
      "icons": [{"src": "/assets/icons/shortcut-report.png", "sizes": "96x96"}]
    },
    {
      "name": "My Tasks", 
      "url": "/field/?action=tasks"
    },
    {
      "name": "Take Photo",
      "url": "/field/?action=camera"
    }
  ],
  "file_handlers": [
    {
      "action": "/field/",
      "accept": {"image/*": [".jpg", ".jpeg", ".png", ".webp"]}
    }
  ],
  "share_target": {
    "action": "/field/share",
    "method": "POST",
    "params": {
      "files": [{"name": "photos", "accept": ["image/*"]}]
    }
  }
}
```

### **Advanced PWA Features**
- **App Shortcuts**: Quick actions from home screen
- **File Handling**: Open image files directly in PWA
- **Share Target**: Receive photos from other apps
- **Protocol Handlers**: Custom URL schemes for deep linking

## 🔧 **Service Worker Implementation**

### **Caching Strategies**
```javascript
// Network-first for API calls
async function handleAPIRequest(request) {
    try {
        const networkResponse = await fetch(request);
        if (networkResponse.ok) {
            const cache = await caches.open(DATA_CACHE_NAME);
            cache.put(request, networkResponse.clone());
            return networkResponse;
        }
        throw new Error('Network response not ok');
    } catch (error) {
        // Fallback to cache
        const cachedResponse = await caches.match(request);
        if (cachedResponse) {
            return cachedResponse;
        }
        return createOfflineResponse(request);
    }
}

// Cache-first for static resources
async function handleStaticResource(request) {
    const cachedResponse = await caches.match(request);
    if (cachedResponse) {
        return cachedResponse;
    }
    
    const networkResponse = await fetch(request);
    if (networkResponse.ok) {
        const cache = await caches.open(STATIC_CACHE_NAME);
        cache.put(request, networkResponse.clone());
    }
    return networkResponse;
}
```

### **Background Sync**
```javascript
// Register background sync for offline data
self.addEventListener('sync', (event) => {
    if (event.tag === 'daily-report-sync') {
        event.waitUntil(syncDailyReports());
    } else if (event.tag === 'photo-upload-sync') {
        event.waitUntil(syncPhotoUploads());
    } else if (event.tag === 'task-update-sync') {
        event.waitUntil(syncTaskUpdates());
    }
});

// Sync pending daily reports
async function syncDailyReports() {
    const db = await openDB();
    const pendingReports = await getAllFromStore(db, 'pending_reports');
    
    for (const report of pendingReports) {
        try {
            const response = await fetch('/api/method/fiber_construction_ext.api.v1.field_api.submit_daily_report', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(report.data)
            });
            
            if (response.ok) {
                await removeFromPendingReports(report.id);
            }
        } catch (error) {
            console.error('Sync failed:', error);
        }
    }
}
```

### **Push Notifications**
```javascript
// Handle push notifications
self.addEventListener('push', (event) => {
    if (event.data) {
        const data = event.data.json();
        
        event.waitUntil(
            self.registration.showNotification(data.title, {
                body: data.body,
                icon: '/assets/icons/icon-192x192.png',
                badge: '/assets/icons/badge-72x72.png',
                vibrate: [200, 100, 200],
                data: data.data,
                actions: [
                    {action: 'view', title: 'View Details'},
                    {action: 'dismiss', title: 'Dismiss'}
                ]
            })
        );
    }
});
```

## 💾 **Offline Storage (IndexedDB)**

### **Storage Structure**
```javascript
class OfflineStorage {
    constructor() {
        this.stores = {
            tasks: 'tasks',                    // Cached task assignments
            dailyReports: 'daily_reports',     // Offline daily reports
            photos: 'photos',                  // Captured photos with metadata
            pendingSync: 'pending_sync',       // Queue for background sync
            userPreferences: 'user_preferences', // App settings
            appData: 'app_data'               // Cached API responses
        };
    }
    
    // Task management
    async saveTasks(tasks) {
        const timestamp = new Date().toISOString();
        return this.performTransaction('tasks', 'readwrite', (store) => {
            tasks.forEach(task => {
                task.lastUpdated = timestamp;
                task.cached = true;
                store.put(task);
            });
        });
    }
    
    // Daily report management
    async saveDailyReport(report) {
        const reportData = {
            ...report,
            id: this.generateId(),
            timestamp: new Date().toISOString(),
            synced: false,
            needsSync: true
        };
        
        await this.performTransaction('daily_reports', 'readwrite', (store) => {
            store.put(reportData);
        });
        
        // Add to sync queue
        await this.addToSyncQueue({
            type: 'daily_report',
            data: reportData,
            priority: 2
        });
        
        return reportData.id;
    }
    
    // Photo management with base64 conversion
    async savePhoto(photoData) {
        const photo = {
            ...photoData,
            id: this.generateId(),
            timestamp: new Date().toISOString(),
            synced: false
        };
        
        // Convert blob to base64 for storage
        if (photoData.blob) {
            photo.base64 = await this.blobToBase64(photoData.blob);
            photo.size = photoData.blob.size;
            photo.type = photoData.blob.type;
            delete photo.blob;
        }
        
        await this.performTransaction('photos', 'readwrite', (store) => {
            store.put(photo);
        });
        
        return photo.id;
    }
}
```

### **Data Synchronization**
```javascript
// Automatic sync when online
async function syncPendingData() {
    if (!navigator.onLine) return;
    
    const pendingItems = await offlineStorage.getPendingSync();
    
    for (const item of pendingItems) {
        try {
            switch (item.type) {
                case 'daily_report':
                    await syncDailyReport(item.data);
                    break;
                case 'photo_upload':
                    await syncPhoto(item.data);
                    break;
                case 'task_update':
                    await syncTaskUpdate(item.data);
                    break;
            }
            
            await offlineStorage.markSyncComplete(item.id);
        } catch (error) {
            await offlineStorage.incrementSyncAttempt(item.id);
        }
    }
}
```

## 📱 **Vue.js PWA Component**

### **Component Structure**
```javascript
const FiberFieldApp = {
    setup() {
        const { ref, reactive, computed, onMounted, watch } = Vue;
        
        // Reactive state
        const state = reactive({
            currentView: 'dashboard',      // Current app view
            isOnline: navigator.onLine,   // Connection status
            isLoading: false,             // Loading state
            tasks: [],                    // User's task assignments
            dailyReports: [],            // Daily reports
            photos: [],                  // Captured photos
            syncStatus: 'idle',          // Sync status
            notifications: []            // In-app notifications
        });
        
        // Camera state
        const camera = reactive({
            isActive: false,             // Camera active state
            stream: null,                // Camera stream
            photoMode: 'task',           // Photo context
            targetId: null,              // Related document ID
            capturedPhotos: []           // Session photos
        });
        
        // Daily report form
        const reportForm = reactive({
            isOpen: false,               // Form visibility
            isEditing: false,            // Edit vs create mode
            data: {                      // Form data
                report_date: new Date().toISOString().split('T')[0],
                project: '',
                work_summary: '',
                hours_worked: 8,
                completion_percentage: 0,
                weather_conditions: 'Clear',
                photos: []
            }
        });
        
        return {
            state, camera, reportForm,
            // Methods exposed to template
            navigateTo, loadData, syncData,
            openCamera, capturePhoto, closeCamera,
            openReportForm, saveReport,
            updateTaskProgress, selectTask
        };
    }
}
```

### **Camera Integration**
```javascript
// Open camera with environment facing
const openCamera = async (mode = 'general', targetId = null) => {
    try {
        camera.photoMode = mode;
        camera.targetId = targetId;
        camera.isActive = true;
        
        await nextTick();
        
        const video = document.getElementById('camera-preview');
        const stream = await navigator.mediaDevices.getUserMedia({
            video: { 
                facingMode: 'environment',    // Back camera
                width: { ideal: 1920 },       // High resolution
                height: { ideal: 1080 }
            },
            audio: false
        });
        
        camera.stream = stream;
        video.srcObject = stream;
        
    } catch (error) {
        console.error('Camera access failed:', error);
        showNotification('Failed to access camera', 'error');
    }
};

// Capture photo with GPS tagging
const capturePhoto = async () => {
    try {
        const video = document.getElementById('camera-preview');
        const canvas = document.createElement('canvas');
        const context = canvas.getContext('2d');
        
        // Set canvas to video dimensions
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        // Draw video frame to canvas
        context.drawImage(video, 0, 0);
        
        // Convert to blob with compression
        const blob = await new Promise(resolve => {
            canvas.toBlob(resolve, 'image/jpeg', 0.8);
        });
        
        // Create photo object with metadata
        const photo = {
            blob,
            filename: `photo_${Date.now()}.jpg`,
            timestamp: new Date().toISOString(),
            mode: camera.photoMode,
            task_id: camera.targetId,
            location: await getCurrentLocation()  // GPS coordinates
        };
        
        // Save to offline storage
        const photoId = await offlineStorage.savePhoto(photo);
        photo.id = photoId;
        
        // Add to local state
        state.photos.unshift(photo);
        camera.capturedPhotos.push(photo);
        
        // Haptic feedback
        if (navigator.vibrate) {
            navigator.vibrate(100);
        }
        
        showNotification('Photo captured successfully', 'success');
        
    } catch (error) {
        console.error('Photo capture failed:', error);
        showNotification('Failed to capture photo', 'error');
    }
};
```

### **GPS Integration**
```javascript
// Get current GPS location
const getCurrentLocation = () => {
    return new Promise((resolve) => {
        if (!navigator.geolocation) {
            resolve(null);
            return;
        }
        
        navigator.geolocation.getCurrentPosition(
            (position) => {
                resolve({
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy,
                    timestamp: position.timestamp
                });
            },
            () => resolve(null),
            {
                enableHighAccuracy: true,  // Use GPS if available
                timeout: 10000,            // 10 second timeout
                maximumAge: 60000          // Accept 1 minute old position
            }
        );
    });
};
```

## 🎨 **Tailwind CSS Styling**

### **Mobile-First Design System**
```css
/* Base responsive layout */
.dashboard-layout {
    @apply min-h-screen bg-gray-50 pb-20;
}

/* Safe area handling for notched devices */
.safe-area-top {
    padding-top: env(safe-area-inset-top);
}

.safe-area-bottom {
    padding-bottom: env(safe-area-inset-bottom);
}

/* Touch-friendly interactive elements */
.touch-feedback:active {
    @apply scale-98 transition-transform duration-100;
}

/* Status badges with color coding */
.status-open { @apply bg-yellow-100 text-yellow-800; }
.status-working { @apply bg-blue-100 text-blue-800; }
.status-completed { @apply bg-green-100 text-green-800; }
.status-on-hold { @apply bg-red-100 text-red-800; }

/* Form styling */
.form-input {
    @apply w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent;
}

.form-textarea {
    @apply w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none;
}
```

### **Component Styles**
```css
/* Bottom navigation */
.bottom-nav {
    @apply fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200;
}

/* Camera interface */
.camera-controls {
    @apply absolute bottom-0 left-0 right-0 p-6 bg-gradient-to-t from-black/70 to-transparent;
}

/* Offline indicator */
.offline-banner {
    @apply fixed top-0 left-0 right-0 bg-red-600 text-white p-3 text-center z-50;
    background: linear-gradient(90deg, #ef4444, #dc2626);
    animation: pulse 2s infinite;
}

/* Progress bars */
.progress-bar {
    @apply h-1 bg-gray-200 rounded-full overflow-hidden;
}

.progress-fill {
    @apply h-full bg-gradient-to-r from-blue-500 to-blue-600 transition-all duration-300;
}
```

## 🔌 **API Integration**

### **Field-Specific Endpoints**
```python
# Submit daily report
@frappe.whitelist(allow_guest=False)
def submit_daily_report(**kwargs):
    """Submit comprehensive daily report from field"""
    report_data = kwargs.get('report_data') or kwargs
    
    daily_report = frappe.new_doc("Daily Report")
    daily_report.report_date = getdate(report_data.get('report_date'))
    daily_report.project = report_data.get('project')
    daily_report.work_summary = report_data.get('work_summary')
    daily_report.hours_worked = flt(report_data.get('hours_worked', 8))
    daily_report.completion_percentage = flt(report_data.get('completion_percentage'))
    daily_report.weather_conditions = report_data.get('weather_conditions')
    
    # Add crew members, materials, equipment
    for crew_data in report_data.get('crew_members', []):
        daily_report.append('crew_members', crew_data)
    
    daily_report.insert()
    daily_report.save()
    
    return {"status": "success", "report_id": daily_report.name}

# Update task progress
@frappe.whitelist(allow_guest=False)
def update_task_progress(**kwargs):
    """Update task progress with location data"""
    task = frappe.get_doc("Task", kwargs.get('task_id'))
    task.progress = flt(kwargs.get('progress'))
    task.status = kwargs.get('status')
    
    # Update GPS location
    location = kwargs.get('location')
    if location:
        task.custom_task_latitude = flt(location.get('latitude'))
        task.custom_task_longitude = flt(location.get('longitude'))
    
    task.save()
    return {"status": "success", "progress": task.progress}

# Upload field photo
@frappe.whitelist(allow_guest=False)
def upload_field_photo(**kwargs):
    """Upload photo with GPS metadata"""
    photo_data = kwargs.get('photo_data')  # Base64 encoded
    photo_bytes = base64.b64decode(photo_data.split(',')[1])
    
    file_doc = frappe.new_doc("File")
    file_doc.file_name = kwargs.get('filename')
    file_doc.content = photo_bytes
    file_doc.attached_to_doctype = kwargs.get('doctype')
    file_doc.attached_to_name = kwargs.get('docname')
    
    # Add GPS metadata
    location = kwargs.get('location')
    if location:
        file_doc.custom_latitude = flt(location.get('latitude'))
        file_doc.custom_longitude = flt(location.get('longitude'))
    
    file_doc.insert()
    return {"status": "success", "file_url": file_doc.file_url}
```

## 📊 **PWA Features**

### **Installation Prompts**
```javascript
// PWA installation banner
let deferredPrompt;
window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredPrompt = e;
    document.getElementById('install-banner').classList.remove('hidden');
});

document.getElementById('install-app').addEventListener('click', async () => {
    if (deferredPrompt) {
        deferredPrompt.prompt();
        const { outcome } = await deferredPrompt.userChoice;
        deferredPrompt = null;
        document.getElementById('install-banner').classList.add('hidden');
    }
});
```

### **Offline Notifications**
```javascript
// Connection status handling
window.addEventListener('online', () => {
    showNotification('Connection restored', 'success');
    syncData();
});

window.addEventListener('offline', () => {
    showNotification('Working offline - changes will sync when connected', 'warning');
});
```

### **App Shortcuts**
```json
{
  "shortcuts": [
    {
      "name": "New Daily Report",
      "short_name": "Daily Report", 
      "description": "Create a new daily progress report",
      "url": "/field/?action=new_report",
      "icons": [{"src": "/assets/icons/shortcut-report.png", "sizes": "96x96"}]
    },
    {
      "name": "My Tasks",
      "short_name": "Tasks",
      "url": "/field/?action=tasks"
    },
    {
      "name": "Take Photo",
      "short_name": "Camera", 
      "url": "/field/?action=camera"
    }
  ]
}
```

## 🔄 **Real-time Synchronization**

### **Sync Strategies**
1. **Immediate Sync**: When online, sync critical data immediately
2. **Background Sync**: Queue offline changes for background processing
3. **Periodic Sync**: Regular sync every 5 minutes when online
4. **Manual Sync**: User-triggered sync from profile page

### **Conflict Resolution**
```javascript
// Handle sync conflicts
const handleSyncConflict = (localData, serverData) => {
    // Last-write-wins for most fields
    const merged = { ...serverData };
    
    // Special handling for critical fields
    if (localData.progress > serverData.progress) {
        merged.progress = localData.progress;
    }
    
    // Preserve local photos that haven't synced
    merged.photos = [...(serverData.photos || []), ...(localData.photos || [])];
    
    return merged;
};
```

## 📱 **Mobile Optimizations**

### **Performance**
- **Lazy Loading**: Load components and images on demand
- **Image Compression**: Compress photos before storage/upload
- **Efficient Scrolling**: Virtual scrolling for large lists
- **Memory Management**: Clean up camera streams and large objects

### **UX Enhancements**
- **Haptic Feedback**: Vibration on button presses and photo capture
- **Touch Gestures**: Swipe navigation and pull-to-refresh
- **Loading States**: Clear feedback during operations
- **Error Handling**: User-friendly error messages

### **Accessibility**
- **Screen Reader Support**: Proper ARIA labels and roles
- **High Contrast**: Support for high contrast mode
- **Touch Targets**: Minimum 44px touch targets
- **Keyboard Navigation**: Full keyboard accessibility

## 🔐 **Security & Privacy**

### **Data Protection**
- **Encrypted Storage**: Sensitive data encrypted in IndexedDB
- **Secure Upload**: HTTPS-only file uploads with CSRF protection
- **Permission Checks**: Server-side permission validation
- **Data Retention**: Automatic cleanup of expired cached data

### **Privacy Features**
- **GPS Consent**: Explicit permission for location access
- **Photo Privacy**: Option to exclude GPS from photos
- **Data Control**: User can clear all offline data
- **Sync Control**: Manual control over data synchronization

## 🚀 **Deployment & Usage**

### **Production Deployment**
```bash
# Build and deploy PWA assets
bench build --app fiber_construction_ext

# Restart services
bench restart

# Verify PWA manifest
curl https://your-site.com/field/manifest.json
```

### **User Training**
1. **Initial Setup**: Guide users through installation and permissions
2. **Offline Usage**: Explain offline capabilities and sync behavior
3. **Photo Guidelines**: Best practices for work documentation
4. **Troubleshooting**: Common issues and solutions

### **Monitoring**
- **Usage Analytics**: Track PWA installation and usage
- **Error Tracking**: Monitor JavaScript errors and API failures
- **Performance Metrics**: Core Web Vitals and load times
- **Sync Success Rates**: Background sync completion rates

This PWA provides a comprehensive, native-like mobile experience for fiber construction field workers with robust offline capabilities, real-time synchronization, and modern web technologies.


