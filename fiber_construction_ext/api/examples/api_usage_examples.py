"""
API Usage Examples for Fiber Construction Real-time Updates
"""

import requests
import json
from datetime import datetime, timedelta

# Configuration
BASE_URL = "https://your-erpnext-site.com"
API_KEY = "your-api-key"
API_SECRET = "your-api-secret"

# Authentication header
HEADERS = {
    "Authorization": f"token {API_KEY}:{API_SECRET}",
    "Content-Type": "application/json"
}

class FiberConstructionAPI:
    def __init__(self, base_url, api_key, api_secret):
        self.base_url = base_url.rstrip('/')
        self.headers = {
            "Authorization": f"token {api_key}:{api_secret}",
            "Content-Type": "application/json"
        }
    
    def get_realtime_updates(self, **kwargs):
        """
        Get real-time updates with filtering options
        
        Args:
            date_from (str): Start date (YYYY-MM-DD)
            date_to (str): End date (YYYY-MM-DD)
            latitude (float): Center latitude
            longitude (float): Center longitude
            radius (float): Search radius in km
            project_ids (list): List of project IDs
            include_progress (bool): Include project progress
            include_reports (bool): Include daily reports
            include_assignments (bool): Include crew assignments
            limit (int): Maximum records per section
            offset (int): Pagination offset
        
        Returns:
            dict: API response with real-time updates
        """
        
        endpoint = f"{self.base_url}/api/method/fiber_construction_ext.api.v1.realtime_updates.get_realtime_updates"
        
        # Build query parameters
        params = {}
        for key, value in kwargs.items():
            if value is not None:
                if isinstance(value, list):
                    params[key] = ",".join(map(str, value))
                else:
                    params[key] = value
        
        try:
            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def get_location_updates(self, latitude, longitude, radius=50):
        """
        Get real-time location updates for active tasks
        
        Args:
            latitude (float): Center latitude
            longitude (float): Center longitude
            radius (float): Search radius in km
        
        Returns:
            dict: Location updates response
        """
        
        endpoint = f"{self.base_url}/api/method/fiber_construction_ext.api.v1.realtime_updates.get_location_updates"
        
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "radius": radius
        }
        
        try:
            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}
    
    def update_task_location(self, task_id, latitude, longitude, **kwargs):
        """
        Update task location from mobile device
        
        Args:
            task_id (str): Task ID to update
            latitude (float): New latitude
            longitude (float): New longitude
            timestamp (str): Optional timestamp
            accuracy (float): Optional GPS accuracy
        
        Returns:
            dict: Update confirmation response
        """
        
        endpoint = f"{self.base_url}/api/method/fiber_construction_ext.api.v1.realtime_updates.update_task_location"
        
        data = {
            "task_id": task_id,
            "latitude": latitude,
            "longitude": longitude,
            **kwargs
        }
        
        try:
            response = requests.post(endpoint, headers=self.headers, json=data)
            response.raise_for_status()
            return response.json()
        
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status_code": getattr(e.response, 'status_code', None)}

# Example Usage Functions

def example_1_get_today_updates():
    """Example 1: Get all updates for today"""
    
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET)
    
    today = datetime.now().strftime("%Y-%m-%d")
    
    result = api.get_realtime_updates(
        date_from=today,
        date_to=today,
        include_progress=True,
        include_reports=True,
        include_assignments=True,
        limit=50
    )
    
    print("=== Today's Updates ===")
    print(json.dumps(result, indent=2))
    
    return result

def example_2_get_location_based_updates():
    """Example 2: Get updates within 25km of a specific location"""
    
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET)
    
    # New York City coordinates
    latitude = 40.7128
    longitude = -74.0060
    radius = 25.0
    
    result = api.get_realtime_updates(
        latitude=latitude,
        longitude=longitude,
        radius=radius,
        date_from=(datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d"),
        date_to=datetime.now().strftime("%Y-%m-%d")
    )
    
    print(f"=== Updates within {radius}km of NYC ===")
    if result.get("status") == "success":
        data = result.get("data", {})
        
        # Project progress
        if "project_progress" in data:
            projects = data["project_progress"]["projects"]
            print(f"\nFound {len(projects)} projects:")
            for project in projects:
                print(f"- {project['project_name']}: {project['percent_complete']}% complete")
                if 'distance_from_center' in project:
                    print(f"  Distance: {project['distance_from_center']}km")
        
        # Daily reports
        if "daily_reports" in data:
            reports = data["daily_reports"]["reports"]
            print(f"\nFound {len(reports)} daily reports:")
            for report in reports:
                print(f"- {report['report_date']}: {report['project_name']}")
                print(f"  Fiber installed: {report.get('total_fiber_installed', 0)}m")
        
        # Summary
        if "summary" in data:
            summary = data["summary"]
            print(f"\nSummary:")
            print(f"- Active projects: {summary.get('total_projects', 0)}")
            print(f"- Total fiber installed: {summary.get('total_fiber_installed', 0)}m")
            print(f"- Active crew members: {summary.get('active_crew_members', 0)}")
    
    return result

def example_3_get_specific_projects():
    """Example 3: Get updates for specific projects only"""
    
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET)
    
    project_ids = ["PROJ-2024-001", "PROJ-2024-002", "PROJ-2024-003"]
    
    result = api.get_realtime_updates(
        project_ids=project_ids,
        include_progress=True,
        include_reports=False,
        include_assignments=True,
        limit=100
    )
    
    print("=== Specific Projects Updates ===")
    if result.get("status") == "success":
        data = result.get("data", {})
        
        if "project_progress" in data:
            projects = data["project_progress"]["projects"]
            print(f"\nProject Progress:")
            for project in projects:
                print(f"\n{project['project_name']} ({project['project_id']}):")
                print(f"  Status: {project['status']}")
                print(f"  Progress: {project['percent_complete']}%")
                print(f"  Fiber Type: {project.get('fiber_type', 'N/A')}")
                print(f"  Route Length: {project.get('route_length', 0)}km")
                print(f"  Completed Tasks: {project['completed_tasks']}/{project['total_tasks']}")
    
    return result

def example_4_get_location_updates():
    """Example 4: Get real-time location updates"""
    
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET)
    
    # San Francisco coordinates
    latitude = 37.7749
    longitude = -122.4194
    radius = 30.0
    
    result = api.get_location_updates(latitude, longitude, radius)
    
    print(f"=== Location Updates within {radius}km of San Francisco ===")
    if result.get("status") == "success":
        active_tasks = result.get("active_tasks", [])
        print(f"\nFound {len(active_tasks)} active tasks:")
        
        for task in active_tasks:
            print(f"\n- {task['task_name']} ({task['task_id']}):")
            print(f"  Project: {task.get('project_name', 'N/A')}")
            print(f"  Status: {task['status']}")
            print(f"  Assigned to: {task.get('assigned_to_name', 'Unassigned')}")
            print(f"  Location: {task['latitude']}, {task['longitude']}")
            print(f"  Distance: {task.get('distance_km', 0)}km")
            print(f"  Last update: {task['last_update']}")
    
    return result

def example_5_update_task_location():
    """Example 5: Update task location from mobile device"""
    
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET)
    
    task_id = "TASK-2024-001"
    new_latitude = 40.7589
    new_longitude = -73.9851
    
    result = api.update_task_location(
        task_id=task_id,
        latitude=new_latitude,
        longitude=new_longitude,
        timestamp=datetime.now().isoformat(),
        accuracy=5.0  # 5 meter accuracy
    )
    
    print("=== Task Location Update ===")
    if result.get("status") == "success":
        print(f"Successfully updated location for {task_id}")
        coords = result.get("coordinates", {})
        print(f"New coordinates: {coords.get('latitude')}, {coords.get('longitude')}")
        print(f"Timestamp: {result.get('timestamp')}")
    else:
        print(f"Error updating location: {result.get('message', 'Unknown error')}")
    
    return result

def example_6_continuous_monitoring():
    """Example 6: Continuous monitoring with pagination"""
    
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET)
    
    print("=== Continuous Monitoring Example ===")
    
    # Get updates in batches
    limit = 20
    offset = 0
    all_projects = []
    
    while True:
        result = api.get_realtime_updates(
            date_from=(datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"),
            date_to=datetime.now().strftime("%Y-%m-%d"),
            include_progress=True,
            include_reports=False,
            include_assignments=False,
            limit=limit,
            offset=offset
        )
        
        if result.get("status") != "success":
            break
        
        projects = result.get("data", {}).get("project_progress", {}).get("projects", [])
        
        if not projects:
            break
        
        all_projects.extend(projects)
        print(f"Fetched {len(projects)} projects (offset: {offset})")
        
        # Continue with next batch
        offset += limit
        
        # Break if we got less than the limit (last page)
        if len(projects) < limit:
            break
    
    print(f"\nTotal projects fetched: {len(all_projects)}")
    
    # Analyze the data
    if all_projects:
        avg_progress = sum(p.get('percent_complete', 0) for p in all_projects) / len(all_projects)
        print(f"Average progress: {avg_progress:.1f}%")
        
        # Find projects needing attention
        behind_schedule = [p for p in all_projects if p.get('percent_complete', 0) < 50]
        print(f"Projects behind schedule (< 50%): {len(behind_schedule)}")
    
    return all_projects

def example_7_error_handling():
    """Example 7: Proper error handling"""
    
    api = FiberConstructionAPI(BASE_URL, API_KEY, API_SECRET)
    
    print("=== Error Handling Example ===")
    
    # Example with invalid coordinates
    result = api.get_realtime_updates(
        latitude=200,  # Invalid latitude
        longitude=-74.0060,
        radius=10
    )
    
    if "error" in result:
        print(f"API Error: {result['error']}")
        if "status_code" in result:
            print(f"Status Code: {result['status_code']}")
    elif result.get("status") == "error":
        print(f"Application Error: {result.get('message', 'Unknown error')}")
    else:
        print("Request successful")
    
    return result

# JavaScript/Frontend Integration Example
def generate_javascript_example():
    """Generate JavaScript example for frontend integration"""
    
    js_code = """
// JavaScript Example for Frontend Integration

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
        
        try {
            const response = await fetch(url, {
                method: 'GET',
                headers: {
                    'Authorization': this.authHeader,
                    'Content-Type': 'application/json'
                }
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            return { error: error.message };
        }
    }
    
    async update_task_location(taskId, latitude, longitude, options = {}) {
        const url = `${this.baseUrl}/api/method/fiber_construction_ext.api.v1.realtime_updates.update_task_location`;
        
        const data = {
            task_id: taskId,
            latitude: latitude,
            longitude: longitude,
            ...options
        };
        
        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Authorization': this.authHeader,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(data)
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API Error:', error);
            return { error: error.message };
        }
    }
    
    // GPS Location capture for mobile
    async capture_and_update_location(taskId) {
        if (!navigator.geolocation) {
            return { error: 'Geolocation not supported' };
        }
        
        return new Promise((resolve) => {
            navigator.geolocation.getCurrentPosition(
                async (position) => {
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
                },
                (error) => {
                    resolve({ error: `GPS Error: ${error.message}` });
                },
                {
                    enableHighAccuracy: true,
                    timeout: 10000,
                    maximumAge: 60000
                }
            );
        });
    }
}

// Usage Example
const api = new FiberConstructionAPI(
    'https://your-erpnext-site.com',
    'your-api-key',
    'your-api-secret'
);

// Get today's updates
api.get_realtime_updates({
    date_from: new Date().toISOString().split('T')[0],
    date_to: new Date().toISOString().split('T')[0],
    include_progress: true,
    include_reports: true,
    limit: 50
}).then(result => {
    if (result.status === 'success') {
        console.log('Projects:', result.data.project_progress);
        console.log('Reports:', result.data.daily_reports);
        console.log('Summary:', result.data.summary);
    } else {
        console.error('Error:', result.message || result.error);
    }
});

// Update location from mobile device
document.getElementById('update-location-btn').addEventListener('click', async () => {
    const taskId = 'TASK-2024-001';
    const result = await api.capture_and_update_location(taskId);
    
    if (result.status === 'success') {
        alert('Location updated successfully!');
    } else {
        alert(`Error: ${result.error || result.message}`);
    }
});
"""
    
    print("=== JavaScript Integration Example ===")
    print(js_code)
    return js_code

if __name__ == "__main__":
    # Run examples
    print("Running Fiber Construction API Examples...")
    
    try:
        # Example 1: Today's updates
        example_1_get_today_updates()
        
        # Example 2: Location-based updates
        example_2_get_location_based_updates()
        
        # Example 3: Specific projects
        example_3_get_specific_projects()
        
        # Example 4: Location updates
        example_4_get_location_updates()
        
        # Example 5: Update task location
        example_5_update_task_location()
        
        # Example 6: Continuous monitoring
        example_6_continuous_monitoring()
        
        # Example 7: Error handling
        example_7_error_handling()
        
        # Generate JavaScript example
        generate_javascript_example()
        
    except Exception as e:
        print(f"Error running examples: {e}")
"""


