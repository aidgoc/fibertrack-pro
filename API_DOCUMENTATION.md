# Fiber Construction Real-time API Documentation

A comprehensive REST API for real-time updates on fiber optic construction projects, daily reports, and crew assignments with advanced filtering capabilities.

## 🚀 **API Overview**

### **Base URL**
```
https://your-erpnext-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates
```

### **Authentication**
The API uses Frappe's standard authentication methods:

**API Key Authentication:**
```bash
curl -H "Authorization: token api_key:api_secret" \
     "https://your-site.com/api/method/..."
```

**Session Authentication:**
```bash
curl -H "Cookie: sid=your_session_id" \
     "https://your-site.com/api/method/..."
```

## 📊 **Endpoints**

### **1. Get Real-time Updates**

**Endpoint:** `GET /get_realtime_updates`

**Description:** Retrieve comprehensive real-time updates for fiber construction projects with advanced filtering by date, location, and project criteria.

#### **Parameters**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `date_from` | string | No | today | Start date filter (YYYY-MM-DD) |
| `date_to` | string | No | today | End date filter (YYYY-MM-DD) |
| `latitude` | float | No | - | Center latitude for location filtering (-90 to 90) |
| `longitude` | float | No | - | Center longitude for location filtering (-180 to 180) |
| `radius` | float | No | 10 | Search radius in kilometers (0.1 to 1000) |
| `project_ids` | string/array | No | - | Comma-separated project IDs or JSON array |
| `include_progress` | boolean | No | true | Include project progress data |
| `include_reports` | boolean | No | true | Include daily reports data |
| `include_assignments` | boolean | No | true | Include crew assignments data |
| `limit` | integer | No | 100 | Maximum records per section (1 to 1000) |
| `offset` | integer | No | 0 | Pagination offset |

#### **Example Requests**

**Basic Request - Today's Updates:**
```bash
curl -H "Authorization: token api_key:api_secret" \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates"
```

**Location-Based Filtering:**
```bash
curl -H "Authorization: token api_key:api_secret" \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates?latitude=40.7128&longitude=-74.0060&radius=25"
```

**Date Range with Specific Projects:**
```bash
curl -H "Authorization: token api_key:api_secret" \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates?date_from=2024-01-01&date_to=2024-01-31&project_ids=PROJ-2024-001,PROJ-2024-002"
```

#### **Response Structure**

```json
{
  "status": "success",
  "timestamp": "2024-01-15T10:30:00",
  "filters_applied": {
    "date_from": "2024-01-15",
    "date_to": "2024-01-15",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "radius": 25.0,
    "project_ids": ["PROJ-2024-001"],
    "include_progress": true,
    "include_reports": true,
    "include_assignments": true,
    "limit": 100,
    "offset": 0
  },
  "data": {
    "project_progress": {
      "count": 3,
      "projects": [
        {
          "project_id": "PROJ-2024-001",
          "project_name": "Metro Fiber Network Phase 1",
          "status": "Working",
          "percent_complete": 65.5,
          "fiber_type": "Single Mode",
          "route_length": 15.2,
          "installation_method": "Trenching",
          "start_lat": 40.7128,
          "start_lng": -74.0060,
          "end_lat": 40.7589,
          "end_lng": -73.9851,
          "expected_end_date": "2024-03-15",
          "last_updated": "2024-01-15T09:45:00",
          "budget": 250000.00,
          "project_manager": "pm@company.com",
          "completed_tasks": 8,
          "total_tasks": 12,
          "fiber_installed_meters": 9500.0,
          "task_completion_rate": 66.7,
          "fiber_completion_rate": 62.5,
          "distance_from_center": 2.3,
          "recent_activities": [
            {
              "type": "task_update",
              "description": "Task completed: Fiber Installation - Main Street",
              "timestamp": "2024-01-15T09:30:00",
              "user": "tech@company.com"
            }
          ]
        }
      ]
    },
    "daily_reports": {
      "count": 2,
      "reports": [
        {
          "report_id": "DR-2024-01-15-001",
          "report_date": "2024-01-15",
          "project": "PROJ-2024-001",
          "project_name": "Metro Fiber Network Phase 1",
          "reporting_person": "supervisor@company.com",
          "shift": "Day Shift",
          "weather_conditions": "Clear",
          "total_fiber_installed": 250.0,
          "total_distance_covered": 0.25,
          "hours_worked": 24.0,
          "overtime_hours": 2.0,
          "daily_progress": 15.0,
          "work_summary": "Completed trenching and conduit installation",
          "issues_encountered": "Minor delay due to utility marking",
          "next_day_plan": "Begin fiber cable pulling",
          "last_updated": "2024-01-15T16:30:00",
          "crew_count": 4,
          "safety_incidents": 0,
          "photos_count": 6,
          "safety_status": "safe",
          "crew_members": [
            {
              "crew_member": "CREW-2024-001",
              "crew_role": "Crew Leader",
              "hours_worked": 8.0,
              "performance_rating": "Excellent"
            }
          ],
          "materials_used": [
            {
              "material_name": "HDPE Conduit 100mm",
              "quantity_used": 250.0,
              "unit_of_measure": "meters",
              "total_cost": 3125.00
            }
          ],
          "equipment_used": [
            {
              "equipment_name": "Trenching Machine TM-200",
              "hours_used": 4.0,
              "condition_status": "Good"
            }
          ]
        }
      ]
    },
    "crew_assignments": {
      "count": 5,
      "assignments": [
        {
          "task_id": "TASK-2024-001",
          "task_name": "Fiber Installation - Main Street",
          "project": "PROJ-2024-001",
          "status": "Working",
          "priority": "High",
          "assigned_to": "tech@company.com",
          "assigned_to_name": "John Smith",
          "assigned_to_email": "tech@company.com",
          "exp_start_date": "2024-01-15",
          "exp_end_date": "2024-01-18",
          "task_lat": 40.7128,
          "task_lng": -74.0060,
          "location_desc": "Main Street between 1st and 2nd Avenue",
          "fiber_installed": 150.0,
          "crew_size": 3,
          "weather": "Clear",
          "safety_complete": true,
          "progress": 75.0,
          "last_updated": "2024-01-15T14:20:00",
          "project_name": "Metro Fiber Network Phase 1",
          "days_until_due": 3,
          "urgency": "upcoming",
          "distance_from_center": 1.2,
          "equipment_assigned": [
            {
              "equipment_name": "Fusion Splicer FS-001",
              "equipment_id": "EQ-001",
              "start_time": "2024-01-15T08:00:00",
              "end_time": "2024-01-15T16:00:00",
              "condition_before": "Good",
              "condition_after": "Good"
            }
          ],
          "last_location_update": {
            "custom_task_latitude": 40.7128,
            "custom_task_longitude": -74.0060,
            "modified": "2024-01-15T14:20:00"
          }
        }
      ]
    },
    "summary": {
      "total_projects": 3,
      "total_reports": 2,
      "total_assignments": 5,
      "average_progress": 67.5,
      "total_fiber_installed": 15750.0,
      "active_crew_members": 8,
      "safety_incidents": 0
    }
  }
}
```

### **2. Get Location Updates**

**Endpoint:** `GET /get_location_updates`

**Description:** Get real-time GPS locations of active tasks and crew members within a specified radius.

#### **Parameters**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `latitude` | float | Yes | Center latitude for search |
| `longitude` | float | Yes | Center longitude for search |
| `radius` | float | No | Search radius in km (default: 50) |

#### **Example Request**

```bash
curl -H "Authorization: token api_key:api_secret" \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.get_location_updates?latitude=40.7128&longitude=-74.0060&radius=30"
```

#### **Response Structure**

```json
{
  "status": "success",
  "timestamp": "2024-01-15T10:30:00",
  "search_center": {
    "latitude": 40.7128,
    "longitude": -74.0060
  },
  "radius_km": 30.0,
  "active_tasks": [
    {
      "task_id": "TASK-2024-001",
      "task_name": "Fiber Installation - Main Street",
      "project": "PROJ-2024-001",
      "project_name": "Metro Fiber Network Phase 1",
      "status": "Working",
      "assigned_to": "tech@company.com",
      "assigned_to_name": "John Smith",
      "latitude": 40.7128,
      "longitude": -74.0060,
      "last_update": "2024-01-15T10:25:00",
      "distance_km": 2.3
    }
  ],
  "count": 1
}
```

### **3. Update Task Location**

**Endpoint:** `POST /update_task_location`

**Description:** Update the GPS location of a task from a mobile device or field application.

#### **Request Body**

```json
{
  "task_id": "TASK-2024-001",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "timestamp": "2024-01-15T10:30:00",
  "accuracy": 5.0
}
```

#### **Parameters**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `task_id` | string | Yes | Task ID to update |
| `latitude` | float | Yes | New latitude coordinate |
| `longitude` | float | Yes | New longitude coordinate |
| `timestamp` | string | No | Timestamp of location capture (ISO format) |
| `accuracy` | float | No | GPS accuracy in meters |

#### **Example Request**

```bash
curl -X POST \
  -H "Authorization: token api_key:api_secret" \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "TASK-2024-001",
    "latitude": 40.7128,
    "longitude": -74.0060,
    "timestamp": "2024-01-15T10:30:00",
    "accuracy": 5.0
  }' \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.update_task_location"
```

#### **Response Structure**

```json
{
  "status": "success",
  "message": "Location updated successfully",
  "task_id": "TASK-2024-001",
  "coordinates": {
    "latitude": 40.7128,
    "longitude": -74.0060
  },
  "timestamp": "2024-01-15T10:30:00"
}
```

## 🔧 **Client Code Examples**

### **Python Client**

```python
import requests
import json
from datetime import datetime

class FiberConstructionAPI:
    def __init__(self, base_url, api_key, api_secret):
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Authorization": f"token {api_key}:{api_secret}",
            "Content-Type": "application/json"
        }
    
    def get_realtime_updates(self, **kwargs):
        endpoint = f"{self.base_url}/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates"
        
        params = {}
        for key, value in kwargs.items():
            if value is not None:
                if isinstance(value, list):
                    params[key] = ",".join(map(str, value))
                else:
                    params[key] = value
        
        response = requests.get(endpoint, headers=self.headers, params=params)
        response.raise_for_status()
        return response.json()
    
    def update_task_location(self, task_id, latitude, longitude, **kwargs):
        endpoint = f"{self.base_url}/api/method/fiber_construction_ext.api.v1.realtime_updates.update_task_location"
        
        data = {
            "task_id": task_id,
            "latitude": latitude,
            "longitude": longitude,
            **kwargs
        }
        
        response = requests.post(endpoint, headers=self.headers, json=data)
        response.raise_for_status()
        return response.json()

# Usage
api = FiberConstructionAPI("https://your-site.com", "api_key", "api_secret")

# Get today's updates
result = api.get_realtime_updates(
    date_from=datetime.now().strftime("%Y-%m-%d"),
    include_progress=True,
    include_reports=True,
    limit=50
)

# Update task location
location_result = api.update_task_location(
    "TASK-2024-001",
    40.7128,
    -74.0060,
    timestamp=datetime.now().isoformat(),
    accuracy=5.0
)
```

### **JavaScript Client**

```javascript
class FiberConstructionAPI {
    constructor(baseUrl, apiKey, apiSecret) {
        this.baseUrl = baseUrl.replace(/\/$/, '');
        this.authHeader = `token ${apiKey}:${apiSecret}`;
    }
    
    async get_realtime_updates(options = {}) {
        const params = new URLSearchParams();
        
        Object.entries(options).forEach(([key, value]) => {
            if (value !== null && value !== undefined) {
                if (Array.isArray(value)) {
                    params.append(key, value.join(','));
                } else {
                    params.append(key, value);
                }
            }
        });
        
        const url = `${this.baseUrl}/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates?${params}`;
        
        const response = await fetch(url, {
            headers: {
                'Authorization': this.authHeader,
                'Content-Type': 'application/json'
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        return await response.json();
    }
    
    async update_task_location(taskId, latitude, longitude, options = {}) {
        const url = `${this.baseUrl}/api/method/fiber_construction_ext.api.v1.realtime_updates.update_task_location`;
        
        const data = {
            task_id: taskId,
            latitude: latitude,
            longitude: longitude,
            ...options
        };
        
        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Authorization': this.authHeader,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        return await response.json();
    }
    
    // GPS capture for mobile
    async capture_and_update_location(taskId) {
        if (!navigator.geolocation) {
            throw new Error('Geolocation not supported');
        }
        
        return new Promise((resolve, reject) => {
            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    try {
                        const result = await this.update_task_location(
                            taskId,
                            position.coords.latitude,
                            position.coords.longitude,
                            {
                                timestamp: new Date().toISOString(),
                                accuracy: position.coords.accuracy
                            }
                        );
                        resolve(result);
                    } catch (error) {
                        reject(error);
                    }
                },
                (error) => reject(new Error(`GPS Error: ${error.message}`)),
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 60000
                }
            );
        });
    }
}

// Usage
const api = new FiberConstructionAPI(
    'https://your-site.com',
    'your-api-key',
    'your-api-secret'
);

// Get location-based updates
api.get_realtime_updates({
    latitude: 40.7128,
    longitude: -74.0060,
    radius: 25,
    include_progress: true,
    limit: 50
}).then(result => {
    console.log('Projects:', result.data.project_progress);
    console.log('Summary:', result.data.summary);
});

// Mobile location update
document.getElementById('update-location').onclick = async () => {
    try {
        const result = await api.capture_and_update_location('TASK-2024-001');
        alert('Location updated successfully!');
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
};
```

### **cURL Examples**

**Get Today's Updates:**
```bash
curl -H "Authorization: token api_key:api_secret" \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates"
```

**Location-Based Query:**
```bash
curl -H "Authorization: token api_key:api_secret" \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates?latitude=40.7128&longitude=-74.0060&radius=25&limit=50"
```

**Update Task Location:**
```bash
curl -X POST \
  -H "Authorization: token api_key:api_secret" \
  -H "Content-Type: application/json" \
  -d '{"task_id":"TASK-2024-001","latitude":40.7128,"longitude":-74.0060}' \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.update_task_location"
```

## 📊 **OpenAPI/Swagger Specification**

The API includes a complete OpenAPI 3.0 specification available at:

**Endpoint:** `GET /api/method/fiber_construction_ext.api.v1.swagger_docs.get_api_documentation`

This provides machine-readable API documentation that can be used with Swagger UI, Postman, or other API tools.

## 🔐 **Authentication & Security**

### **API Key Authentication**
1. Generate API key/secret in ERPNext: `Settings > API Access`
2. Use in header: `Authorization: token api_key:api_secret`

### **Permissions**
- **Read Access**: Requires "Project" read permission
- **Write Access**: Requires "Task" write permission for location updates
- **Role-Based**: Access filtered by user roles and project assignments

### **Rate Limiting**
- Default: 100 requests per minute per user
- Configurable via ERPNext settings

### **Data Security**
- HTTPS required for production
- GPS coordinates stored with 6-decimal precision
- Audit trail for all location updates

## 🚨 **Error Handling**

### **HTTP Status Codes**
- `200`: Success
- `400`: Bad Request (invalid parameters)
- `401`: Unauthorized (authentication failed)
- `403`: Forbidden (insufficient permissions)
- `404`: Not Found (invalid endpoint)
- `500`: Internal Server Error

### **Error Response Format**
```json
{
  "status": "error",
  "message": "Invalid coordinates provided",
  "error_code": "INVALID_COORDS",
  "timestamp": "2024-01-15T10:30:00"
}
```

### **Common Error Scenarios**

**Invalid Coordinates:**
```json
{
  "status": "error",
  "message": "Latitude must be between -90 and 90 degrees",
  "error_code": "INVALID_LATITUDE"
}
```

**Permission Denied:**
```json
{
  "status": "error", 
  "message": "Not permitted to access project data",
  "error_code": "PERMISSION_DENIED"
}
```

**Invalid Date Format:**
```json
{
  "status": "error",
  "message": "Invalid date format. Use YYYY-MM-DD",
  "error_code": "INVALID_DATE"
}
```

## 🔄 **Real-time Features**

### **WebSocket Notifications**
The API integrates with Frappe's real-time system for push notifications:

```javascript
// Subscribe to real-time updates
frappe.realtime.on('task_location_updated', (data) => {
    console.log('Task location updated:', data);
    updateMapMarker(data.task_id, data.latitude, data.longitude);
});

frappe.realtime.on('project_milestone', (data) => {
    console.log('Project milestone reached:', data);
    showNotification(`${data.project_name} reached ${data.milestone}% completion`);
});
```

### **Caching Strategy**
- **Location Data**: Cached for 60 seconds
- **Project Progress**: Cached for 5 minutes
- **Daily Reports**: Cached for 30 minutes

## 📈 **Performance Optimization**

### **Database Optimization**
- Spatial indexes on GPS coordinate fields
- Composite indexes on date and project filters
- Query optimization for distance calculations

### **Response Optimization**
- Pagination for large datasets
- Optional data sections to reduce payload
- Gzip compression for responses

### **Monitoring**
- API response times logged
- Usage analytics available in ERPNext
- Error rate monitoring and alerting

## 🧪 **Testing**

### **API Testing**
```bash
# Health check
curl "https://your-site.com/api/method/ping"

# Authentication test
curl -H "Authorization: token api_key:api_secret" \
  "https://your-site.com/api/method/frappe.auth.get_logged_user"

# API functionality test
curl -H "Authorization: token api_key:api_secret" \
  "https://your-site.com/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates?limit=1"
```

### **Integration Testing**
Use the provided Python client library for automated testing:

```python
import pytest
from api_client import FiberConstructionAPI

def test_api_authentication():
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET)
    result = api.get_realtime_updates(limit=1)
    assert result["status"] == "success"

def test_location_filtering():
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET) 
    result = api.get_realtime_updates(
        latitude=40.7128,
        longitude=-74.0060,
        radius=10
    )
    assert "data" in result
```

## 📚 **Additional Resources**

- **ERPNext API Documentation**: [https://frappeframework.com/docs/user/en/api](https://frappeframework.com/docs/user/en/api)
- **Frappe Framework Guide**: [https://frappeframework.com/docs](https://frappeframework.com/docs)
- **OpenAPI Specification**: Available via `/get_api_documentation` endpoint
- **Sample Code Repository**: Complete examples in multiple languages

---

**This API provides comprehensive real-time access to fiber construction data with advanced filtering, location-based queries, and mobile integration capabilities.**


