/**
 * Service Worker for Fiber Construction Field App
 * Provides offline functionality, caching, and background sync
 */

const CACHE_NAME = 'fiber-field-v1.2.0';
const DATA_CACHE_NAME = 'fiber-data-v1.0.0';
const STATIC_CACHE_NAME = 'fiber-static-v1.0.0';

// Files to cache for offline functionality
const STATIC_FILES = [
  '/field/',
  '/field/index.html',
  '/assets/fiber_construction_ext/css/field-app.css',
  '/assets/fiber_construction_ext/js/field-app.js',
  '/assets/fiber_construction_ext/js/offline-storage.js',
  '/assets/frappe/css/frappe-web.css',
  'https://cdn.tailwindcss.com/3.3.0',
  'https://unpkg.com/vue@3/dist/vue.global.js',
  'https://unpkg.com/@heroicons/vue@2.0.18/24/outline/index.js',
  '/assets/fiber_construction_ext/icons/icon-192x192.png',
  '/assets/fiber_construction_ext/icons/icon-512x512.png'
];

// API endpoints that can be cached
const API_ENDPOINTS = [
  '/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates',
  '/api/method/frappe.desk.form.load.getdoc'
];

// Install event - cache static resources
self.addEventListener('install', (event) => {
  console.log('[SW] Installing service worker...');
  
  event.waitUntil(
    Promise.all([
      // Cache static files
      caches.open(STATIC_CACHE_NAME).then((cache) => {
        console.log('[SW] Caching static files...');
        return cache.addAll(STATIC_FILES);
      }),
      
      // Skip waiting to activate immediately
      self.skipWaiting()
    ])
  );
});

// Activate event - clean up old caches
self.addEventListener('activate', (event) => {
  console.log('[SW] Activating service worker...');
  
  event.waitUntil(
    Promise.all([
      // Clean up old caches
      caches.keys().then((cacheNames) => {
        return Promise.all(
          cacheNames
            .filter((cacheName) => {
              return cacheName !== CACHE_NAME && 
                     cacheName !== DATA_CACHE_NAME && 
                     cacheName !== STATIC_CACHE_NAME;
            })
            .map((cacheName) => {
              console.log('[SW] Deleting old cache:', cacheName);
              return caches.delete(cacheName);
            })
        );
      }),
      
      // Claim clients immediately
      self.clients.claim()
    ])
  );
});

// Fetch event - implement caching strategies
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);
  
  // Handle different types of requests with appropriate strategies
  if (isAPIRequest(url)) {
    event.respondWith(handleAPIRequest(request));
  } else if (isStaticResource(url)) {
    event.respondWith(handleStaticResource(request));
  } else if (isHTMLRequest(request)) {
    event.respondWith(handleHTMLRequest(request));
  } else {
    event.respondWith(handleOtherRequests(request));
  }
});

// Background sync for offline data
self.addEventListener('sync', (event) => {
  console.log('[SW] Background sync triggered:', event.tag);
  
  if (event.tag === 'daily-report-sync') {
    event.waitUntil(syncDailyReports());
  } else if (event.tag === 'photo-upload-sync') {
    event.waitUntil(syncPhotoUploads());
  } else if (event.tag === 'task-update-sync') {
    event.waitUntil(syncTaskUpdates());
  }
});

// Push notifications
self.addEventListener('push', (event) => {
  console.log('[SW] Push notification received:', event);
  
  if (event.data) {
    const data = event.data.json();
    
    event.waitUntil(
      self.registration.showNotification(data.title, {
        body: data.body,
        icon: '/assets/fiber_construction_ext/icons/icon-192x192.png',
        badge: '/assets/fiber_construction_ext/icons/badge-72x72.png',
        vibrate: [200, 100, 200],
        data: data.data,
        actions: [
          {
            action: 'view',
            title: 'View Details',
            icon: '/assets/fiber_construction_ext/icons/action-view.png'
          },
          {
            action: 'dismiss',
            title: 'Dismiss',
            icon: '/assets/fiber_construction_ext/icons/action-dismiss.png'
          }
        ],
        requireInteraction: true,
        tag: data.tag || 'fiber-notification'
      })
    );
  }
});

// Notification click handling
self.addEventListener('notificationclick', (event) => {
  console.log('[SW] Notification clicked:', event);
  
  event.notification.close();
  
  if (event.action === 'view') {
    const urlToOpen = event.notification.data?.url || '/field/';
    
    event.waitUntil(
      clients.matchAll({ type: 'window', includeUncontrolled: true })
        .then((clientList) => {
          // Try to focus existing window
          for (let client of clientList) {
            if (client.url.includes('/field/') && 'focus' in client) {
              return client.focus();
            }
          }
          
          // Open new window if none exists
          if (clients.openWindow) {
            return clients.openWindow(urlToOpen);
          }
        })
    );
  }
});

// Message handling from main thread
self.addEventListener('message', (event) => {
  console.log('[SW] Message received:', event.data);
  
  if (event.data && event.data.type === 'SKIP_WAITING') {
    self.skipWaiting();
  } else if (event.data && event.data.type === 'CACHE_UPDATE') {
    updateCache(event.data.url, event.data.data);
  }
});

// Utility functions

function isAPIRequest(url) {
  return url.pathname.startsWith('/api/') || 
         API_ENDPOINTS.some(endpoint => url.pathname.includes(endpoint));
}

function isStaticResource(url) {
  return url.pathname.startsWith('/assets/') ||
         url.pathname.endsWith('.css') ||
         url.pathname.endsWith('.js') ||
         url.pathname.endsWith('.png') ||
         url.pathname.endsWith('.jpg') ||
         url.pathname.endsWith('.svg') ||
         url.hostname.includes('cdn.tailwindcss.com') ||
         url.hostname.includes('unpkg.com');
}

function isHTMLRequest(request) {
  return request.headers.get('Accept')?.includes('text/html');
}

// API request handler - Network first, then cache
async function handleAPIRequest(request) {
  try {
    // Try network first
    const networkResponse = await fetch(request);
    
    if (networkResponse.ok) {
      // Cache successful responses
      const cache = await caches.open(DATA_CACHE_NAME);
      cache.put(request, networkResponse.clone());
      return networkResponse;
    }
    
    throw new Error('Network response not ok');
  } catch (error) {
    console.log('[SW] Network failed, trying cache for:', request.url);
    
    // Fallback to cache
    const cachedResponse = await caches.match(request);
    if (cachedResponse) {
      return cachedResponse;
    }
    
    // Return offline response for specific endpoints
    return createOfflineResponse(request);
  }
}

// Static resource handler - Cache first, then network
async function handleStaticResource(request) {
  const cachedResponse = await caches.match(request);
  
  if (cachedResponse) {
    return cachedResponse;
  }
  
  try {
    const networkResponse = await fetch(request);
    
    if (networkResponse.ok) {
      const cache = await caches.open(STATIC_CACHE_NAME);
      cache.put(request, networkResponse.clone());
    }
    
    return networkResponse;
  } catch (error) {
    console.log('[SW] Failed to fetch static resource:', request.url);
    
    // Return placeholder for images
    if (request.url.includes('.png') || request.url.includes('.jpg')) {
      return new Response('', { 
        status: 200, 
        statusText: 'OK',
        headers: { 'Content-Type': 'image/svg+xml' }
      });
    }
    
    throw error;
  }
}

// HTML request handler - Network first with offline fallback
async function handleHTMLRequest(request) {
  try {
    const networkResponse = await fetch(request);
    
    if (networkResponse.ok) {
      const cache = await caches.open(CACHE_NAME);
      cache.put(request, networkResponse.clone());
      return networkResponse;
    }
    
    throw new Error('Network response not ok');
  } catch (error) {
    console.log('[SW] Network failed for HTML, trying cache:', request.url);
    
    const cachedResponse = await caches.match(request);
    if (cachedResponse) {
      return cachedResponse;
    }
    
    // Return offline page
    return caches.match('/field/') || createOfflinePage();
  }
}

// Other requests handler
async function handleOtherRequests(request) {
  try {
    return await fetch(request);
  } catch (error) {
    const cachedResponse = await caches.match(request);
    return cachedResponse || new Response('Offline', { status: 503 });
  }
}

// Create offline response for API endpoints
function createOfflineResponse(request) {
  const url = new URL(request.url);
  
  if (url.pathname.includes('get_realtime_updates')) {
    return new Response(JSON.stringify({
      status: 'offline',
      message: 'Currently offline. Showing cached data.',
      data: {
        project_progress: { count: 0, projects: [] },
        daily_reports: { count: 0, reports: [] },
        crew_assignments: { count: 0, assignments: [] },
        summary: {
          total_projects: 0,
          active_projects: 0,
          offline_mode: true
        }
      }
    }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' }
    });
  }
  
  return new Response(JSON.stringify({
    status: 'offline',
    message: 'This feature requires an internet connection.'
  }), {
    status: 503,
    headers: { 'Content-Type': 'application/json' }
  });
}

// Create offline page
function createOfflinePage() {
  const offlineHTML = `
    <!DOCTYPE html>
    <html>
    <head>
      <title>Fiber Field - Offline</title>
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <style>
        body { 
          font-family: system-ui, sans-serif; 
          display: flex; 
          justify-content: center; 
          align-items: center; 
          height: 100vh; 
          margin: 0; 
          background: #f3f4f6;
        }
        .offline-container { 
          text-align: center; 
          padding: 2rem; 
          background: white; 
          border-radius: 0.5rem; 
          box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }
      </style>
    </head>
    <body>
      <div class="offline-container">
        <h1>You're Offline</h1>
        <p>Please check your internet connection and try again.</p>
        <button onclick="window.location.reload()">Retry</button>
      </div>
    </body>
    </html>
  `;
  
  return new Response(offlineHTML, {
    status: 200,
    headers: { 'Content-Type': 'text/html' }
  });
}

// Background sync functions

async function syncDailyReports() {
  console.log('[SW] Syncing daily reports...');
  
  try {
    // Get pending reports from IndexedDB
    const db = await openDB();
    const transaction = db.transaction(['pending_reports'], 'readonly');
    const store = transaction.objectStore('pending_reports');
    const pendingReports = await getAllFromStore(store);
    
    for (const report of pendingReports) {
      try {
        const response = await fetch('/api/method/fiber_construction_ext.api.submit_daily_report', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Frappe-CSRF-Token': await getCSRFToken()
          },
          body: JSON.stringify(report.data)
        });
        
        if (response.ok) {
          // Remove from pending queue
          await removeFromPendingReports(report.id);
          console.log('[SW] Daily report synced:', report.id);
        }
      } catch (error) {
        console.error('[SW] Failed to sync report:', report.id, error);
      }
    }
  } catch (error) {
    console.error('[SW] Daily report sync failed:', error);
  }
}

async function syncPhotoUploads() {
  console.log('[SW] Syncing photo uploads...');
  
  try {
    const db = await openDB();
    const transaction = db.transaction(['pending_photos'], 'readonly');
    const store = transaction.objectStore('pending_photos');
    const pendingPhotos = await getAllFromStore(store);
    
    for (const photo of pendingPhotos) {
      try {
        const formData = new FormData();
        formData.append('file', photo.blob, photo.filename);
        formData.append('doctype', photo.doctype);
        formData.append('docname', photo.docname);
        
        const response = await fetch('/api/method/upload_file', {
          method: 'POST',
          headers: {
            'X-Frappe-CSRF-Token': await getCSRFToken()
          },
          body: formData
        });
        
        if (response.ok) {
          await removeFromPendingPhotos(photo.id);
          console.log('[SW] Photo synced:', photo.id);
        }
      } catch (error) {
        console.error('[SW] Failed to sync photo:', photo.id, error);
      }
    }
  } catch (error) {
    console.error('[SW] Photo sync failed:', error);
  }
}

async function syncTaskUpdates() {
  console.log('[SW] Syncing task updates...');
  
  try {
    const db = await openDB();
    const transaction = db.transaction(['pending_tasks'], 'readonly');
    const store = transaction.objectStore('pending_tasks');
    const pendingTasks = await getAllFromStore(store);
    
    for (const task of pendingTasks) {
      try {
        const response = await fetch('/api/method/fiber_construction_ext.api.update_task', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Frappe-CSRF-Token': await getCSRFToken()
          },
          body: JSON.stringify(task.data)
        });
        
        if (response.ok) {
          await removeFromPendingTasks(task.id);
          console.log('[SW] Task update synced:', task.id);
        }
      } catch (error) {
        console.error('[SW] Failed to sync task:', task.id, error);
      }
    }
  } catch (error) {
    console.error('[SW] Task sync failed:', error);
  }
}

// IndexedDB helper functions

function openDB() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open('FiberFieldDB', 1);
    
    request.onerror = () => reject(request.error);
    request.onsuccess = () => resolve(request.result);
    
    request.onupgradeneeded = (event) => {
      const db = event.target.result;
      
      if (!db.objectStoreNames.contains('pending_reports')) {
        db.createObjectStore('pending_reports', { keyPath: 'id' });
      }
      
      if (!db.objectStoreNames.contains('pending_photos')) {
        db.createObjectStore('pending_photos', { keyPath: 'id' });
      }
      
      if (!db.objectStoreNames.contains('pending_tasks')) {
        db.createObjectStore('pending_tasks', { keyPath: 'id' });
      }
    };
  });
}

function getAllFromStore(store) {
  return new Promise((resolve, reject) => {
    const request = store.getAll();
    request.onerror = () => reject(request.error);
    request.onsuccess = () => resolve(request.result);
  });
}

async function removeFromPendingReports(id) {
  const db = await openDB();
  const transaction = db.transaction(['pending_reports'], 'readwrite');
  const store = transaction.objectStore('pending_reports');
  await store.delete(id);
}

async function removeFromPendingPhotos(id) {
  const db = await openDB();
  const transaction = db.transaction(['pending_photos'], 'readwrite');
  const store = transaction.objectStore('pending_photos');
  await store.delete(id);
}

async function removeFromPendingTasks(id) {
  const db = await openDB();
  const transaction = db.transaction(['pending_tasks'], 'readwrite');
  const store = transaction.objectStore('pending_tasks');
  await store.delete(id);
}

async function getCSRFToken() {
  try {
    const response = await fetch('/api/method/frappe.sessions.get_csrf_token');
    const data = await response.json();
    return data.message;
  } catch (error) {
    console.error('[SW] Failed to get CSRF token:', error);
    return '';
  }
}

// Cache update utility
async function updateCache(url, data) {
  const cache = await caches.open(DATA_CACHE_NAME);
  const response = new Response(JSON.stringify(data), {
    headers: { 'Content-Type': 'application/json' }
  });
  await cache.put(url, response);
}


