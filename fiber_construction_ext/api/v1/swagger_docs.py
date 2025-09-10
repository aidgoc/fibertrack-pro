"""
Swagger/OpenAPI Documentation for Fiber Construction API
"""

import frappe

def get_openapi_spec():
    """Generate OpenAPI 3.0 specification for Fiber Construction API"""
    
    return {
        "openapi": "3.0.0",
        "info": {
            "title": "Fiber Construction Real-time API",
            "description": "REST API for real-time updates on fiber optic construction projects, daily reports, and crew assignments",
            "version": "1.0.0",
            "contact": {
                "name": "API Support",
                "email": "api-support@yourcompany.com"
            },
            "license": {
                "name": "MIT",
                "url": "https://opensource.org/licenses/MIT"
            }
        },
        "servers": [
            {
                "url": "/api/method/fiber_construction_ext.api.v1.realtime_updates",
                "description": "Production server"
            }
        ],
        "security": [
            {
                "ApiKeyAuth": []
            },
            {
                "BearerAuth": []
            }
        ],
        "paths": {
            "/get_realtime_updates": {
                "get": {
                    "summary": "Get real-time fiber construction updates",
                    "description": "Retrieve real-time updates for project progress, daily reports, and crew assignments with optional filtering by date and location",
                    "tags": ["Real-time Updates"],
                    "parameters": [
                        {
                            "name": "date_from",
                            "in": "query",
                            "description": "Start date for filtering (YYYY-MM-DD)",
                            "required": False,
                            "schema": {
                                "type": "string",
                                "format": "date",
                                "example": "2024-01-01"
                            }
                        },
                        {
                            "name": "date_to", 
                            "in": "query",
                            "description": "End date for filtering (YYYY-MM-DD)",
                            "required": False,
                            "schema": {
                                "type": "string",
                                "format": "date",
                                "example": "2024-01-31"
                            }
                        },
                        {
                            "name": "latitude",
                            "in": "query",
                            "description": "Center latitude for location-based filtering",
                            "required": False,
                            "schema": {
                                "type": "number",
                                "format": "float",
                                "minimum": -90,
                                "maximum": 90,
                                "example": 40.7128
                            }
                        },
                        {
                            "name": "longitude",
                            "in": "query", 
                            "description": "Center longitude for location-based filtering",
                            "required": False,
                            "schema": {
                                "type": "number",
                                "format": "float", 
                                "minimum": -180,
                                "maximum": 180,
                                "example": -74.0060
                            }
                        },
                        {
                            "name": "radius",
                            "in": "query",
                            "description": "Search radius in kilometers (used with latitude/longitude)",
                            "required": False,
                            "schema": {
                                "type": "number",
                                "format": "float",
                                "minimum": 0.1,
                                "maximum": 1000,
                                "default": 10,
                                "example": 25.5
                            }
                        },
                        {
                            "name": "project_ids",
                            "in": "query",
                            "description": "Comma-separated list of project IDs to filter",
                            "required": False,
                            "schema": {
                                "type": "string",
                                "example": "PROJ-2024-001,PROJ-2024-002"
                            }
                        },
                        {
                            "name": "include_progress",
                            "in": "query",
                            "description": "Include project progress data",
                            "required": False,
                            "schema": {
                                "type": "boolean",
                                "default": True
                            }
                        },
                        {
                            "name": "include_reports",
                            "in": "query",
                            "description": "Include daily reports data",
                            "required": False,
                            "schema": {
                                "type": "boolean", 
                                "default": True
                            }
                        },
                        {
                            "name": "include_assignments",
                            "in": "query",
                            "description": "Include crew assignments data",
                            "required": False,
                            "schema": {
                                "type": "boolean",
                                "default": True
                            }
                        },
                        {
                            "name": "limit",
                            "in": "query",
                            "description": "Maximum number of records per section",
                            "required": False,
                            "schema": {
                                "type": "integer",
                                "minimum": 1,
                                "maximum": 1000,
                                "default": 100,
                                "example": 50
                            }
                        },
                        {
                            "name": "offset",
                            "in": "query",
                            "description": "Number of records to skip (pagination)",
                            "required": False,
                            "schema": {
                                "type": "integer",
                                "minimum": 0,
                                "default": 0,
                                "example": 0
                            }
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Successful response with real-time updates",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/RealtimeUpdatesResponse"
                                    },
                                    "examples": {
                                        "success": {
                                            "summary": "Successful response",
                                            "value": {
                                                "status": "success",
                                                "timestamp": "2024-01-15T10:30:00",
                                                "filters_applied": {
                                                    "date_from": "2024-01-15",
                                                    "date_to": "2024-01-15",
                                                    "latitude": 40.7128,
                                                    "longitude": -74.0060,
                                                    "radius": 25.0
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
                                                                "completed_tasks": 8,
                                                                "total_tasks": 12,
                                                                "fiber_installed_meters": 9500,
                                                                "task_completion_rate": 66.7,
                                                                "fiber_completion_rate": 62.5
                                                            }
                                                        ]
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "400": {
                            "description": "Bad request - Invalid parameters",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            }
                        },
                        "401": {
                            "description": "Unauthorized - Invalid or missing authentication",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            }
                        },
                        "403": {
                            "description": "Forbidden - Insufficient permissions",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/ErrorResponse"
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/get_location_updates": {
                "get": {
                    "summary": "Get real-time location updates",
                    "description": "Retrieve current GPS locations of active tasks and crew members within a specified radius",
                    "tags": ["Location Tracking"],
                    "parameters": [
                        {
                            "name": "latitude",
                            "in": "query",
                            "description": "Center latitude for location search",
                            "required": True,
                            "schema": {
                                "type": "number",
                                "format": "float",
                                "minimum": -90,
                                "maximum": 90
                            }
                        },
                        {
                            "name": "longitude", 
                            "in": "query",
                            "description": "Center longitude for location search",
                            "required": True,
                            "schema": {
                                "type": "number",
                                "format": "float",
                                "minimum": -180,
                                "maximum": 180
                            }
                        },
                        {
                            "name": "radius",
                            "in": "query",
                            "description": "Search radius in kilometers",
                            "required": False,
                            "schema": {
                                "type": "number",
                                "format": "float",
                                "default": 50,
                                "minimum": 0.1,
                                "maximum": 500
                            }
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Successful location updates",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/LocationUpdatesResponse"
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/update_task_location": {
                "post": {
                    "summary": "Update task location",
                    "description": "Update the GPS location of a task from a mobile device",
                    "tags": ["Location Tracking"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "$ref": "#/components/schemas/LocationUpdateRequest"
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Location updated successfully",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "$ref": "#/components/schemas/LocationUpdateResponse"
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "components": {
            "securitySchemes": {
                "ApiKeyAuth": {
                    "type": "apiKey",
                    "in": "header",
                    "name": "Authorization",
                    "description": "API Key authentication. Format: 'token api_key:api_secret'"
                },
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "description": "JWT Bearer token authentication"
                }
            },
            "schemas": {
                "RealtimeUpdatesResponse": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "enum": ["success", "error"],
                            "example": "success"
                        },
                        "timestamp": {
                            "type": "string",
                            "format": "date-time",
                            "example": "2024-01-15T10:30:00"
                        },
                        "filters_applied": {
                            "$ref": "#/components/schemas/AppliedFilters"
                        },
                        "data": {
                            "type": "object",
                            "properties": {
                                "project_progress": {
                                    "$ref": "#/components/schemas/ProjectProgressData"
                                },
                                "daily_reports": {
                                    "$ref": "#/components/schemas/DailyReportsData"
                                },
                                "crew_assignments": {
                                    "$ref": "#/components/schemas/CrewAssignmentsData"
                                },
                                "summary": {
                                    "$ref": "#/components/schemas/SummaryStatistics"
                                }
                            }
                        }
                    }
                },
                "AppliedFilters": {
                    "type": "object",
                    "properties": {
                        "date_from": {
                            "type": "string",
                            "format": "date"
                        },
                        "date_to": {
                            "type": "string",
                            "format": "date"
                        },
                        "latitude": {
                            "type": "number",
                            "format": "float"
                        },
                        "longitude": {
                            "type": "number", 
                            "format": "float"
                        },
                        "radius": {
                            "type": "number",
                            "format": "float"
                        },
                        "project_ids": {
                            "type": "array",
                            "items": {
                                "type": "string"
                            }
                        }
                    }
                },
                "ProjectProgressData": {
                    "type": "object",
                    "properties": {
                        "count": {
                            "type": "integer",
                            "example": 3
                        },
                        "projects": {
                            "type": "array",
                            "items": {
                                "$ref": "#/components/schemas/ProjectProgress"
                            }
                        }
                    }
                },
                "ProjectProgress": {
                    "type": "object",
                    "properties": {
                        "project_id": {
                            "type": "string",
                            "example": "PROJ-2024-001"
                        },
                        "project_name": {
                            "type": "string",
                            "example": "Metro Fiber Network Phase 1"
                        },
                        "status": {
                            "type": "string",
                            "enum": ["Open", "Working", "Completed", "Cancelled"],
                            "example": "Working"
                        },
                        "percent_complete": {
                            "type": "number",
                            "format": "float",
                            "minimum": 0,
                            "maximum": 100,
                            "example": 65.5
                        },
                        "fiber_type": {
                            "type": "string",
                            "example": "Single Mode"
                        },
                        "route_length": {
                            "type": "number",
                            "format": "float",
                            "description": "Route length in kilometers",
                            "example": 15.2
                        },
                        "installation_method": {
                            "type": "string",
                            "example": "Trenching"
                        },
                        "start_lat": {
                            "type": "number",
                            "format": "float",
                            "example": 40.7128
                        },
                        "start_lng": {
                            "type": "number",
                            "format": "float", 
                            "example": -74.0060
                        },
                        "end_lat": {
                            "type": "number",
                            "format": "float",
                            "example": 40.7589
                        },
                        "end_lng": {
                            "type": "number",
                            "format": "float",
                            "example": -73.9851
                        },
                        "completed_tasks": {
                            "type": "integer",
                            "example": 8
                        },
                        "total_tasks": {
                            "type": "integer", 
                            "example": 12
                        },
                        "fiber_installed_meters": {
                            "type": "number",
                            "format": "float",
                            "example": 9500.0
                        },
                        "task_completion_rate": {
                            "type": "number",
                            "format": "float",
                            "example": 66.7
                        },
                        "fiber_completion_rate": {
                            "type": "number",
                            "format": "float",
                            "example": 62.5
                        },
                        "distance_from_center": {
                            "type": "number",
                            "format": "float",
                            "description": "Distance from search center in kilometers",
                            "example": 2.5
                        },
                        "recent_activities": {
                            "type": "array",
                            "items": {
                                "$ref": "#/components/schemas/RecentActivity"
                            }
                        }
                    }
                },
                "DailyReportsData": {
                    "type": "object",
                    "properties": {
                        "count": {
                            "type": "integer"
                        },
                        "reports": {
                            "type": "array",
                            "items": {
                                "$ref": "#/components/schemas/DailyReport"
                            }
                        }
                    }
                },
                "DailyReport": {
                    "type": "object",
                    "properties": {
                        "report_id": {
                            "type": "string",
                            "example": "DR-2024-01-15-001"
                        },
                        "report_date": {
                            "type": "string",
                            "format": "date",
                            "example": "2024-01-15"
                        },
                        "project": {
                            "type": "string",
                            "example": "PROJ-2024-001"
                        },
                        "project_name": {
                            "type": "string",
                            "example": "Metro Fiber Network Phase 1"
                        },
                        "reporting_person": {
                            "type": "string",
                            "example": "john.supervisor@company.com"
                        },
                        "shift": {
                            "type": "string",
                            "example": "Day Shift"
                        },
                        "weather_conditions": {
                            "type": "string",
                            "example": "Clear"
                        },
                        "total_fiber_installed": {
                            "type": "number",
                            "format": "float",
                            "description": "Fiber installed in meters",
                            "example": 250.0
                        },
                        "hours_worked": {
                            "type": "number",
                            "format": "float",
                            "example": 24.0
                        },
                        "crew_count": {
                            "type": "integer",
                            "example": 4
                        },
                        "safety_incidents": {
                            "type": "integer",
                            "example": 0
                        },
                        "safety_status": {
                            "type": "string",
                            "enum": ["safe", "incidents_reported"],
                            "example": "safe"
                        },
                        "crew_members": {
                            "type": "array",
                            "items": {
                                "$ref": "#/components/schemas/CrewMember"
                            }
                        }
                    }
                },
                "CrewAssignmentsData": {
                    "type": "object",
                    "properties": {
                        "count": {
                            "type": "integer"
                        },
                        "assignments": {
                            "type": "array",
                            "items": {
                                "$ref": "#/components/schemas/CrewAssignment"
                            }
                        }
                    }
                },
                "CrewAssignment": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "example": "TASK-2024-001"
                        },
                        "task_name": {
                            "type": "string",
                            "example": "Fiber Installation - Main Street"
                        },
                        "project": {
                            "type": "string",
                            "example": "PROJ-2024-001"
                        },
                        "status": {
                            "type": "string",
                            "enum": ["Open", "Working", "Completed", "Cancelled"],
                            "example": "Working"
                        },
                        "assigned_to": {
                            "type": "string",
                            "example": "tech@company.com"
                        },
                        "assigned_to_name": {
                            "type": "string",
                            "example": "John Smith"
                        },
                        "task_lat": {
                            "type": "number",
                            "format": "float",
                            "example": 40.7128
                        },
                        "task_lng": {
                            "type": "number",
                            "format": "float",
                            "example": -74.0060
                        },
                        "location_desc": {
                            "type": "string",
                            "example": "Main Street between 1st and 2nd Avenue"
                        },
                        "fiber_installed": {
                            "type": "number",
                            "format": "float",
                            "example": 150.0
                        },
                        "crew_size": {
                            "type": "integer",
                            "example": 3
                        },
                        "weather": {
                            "type": "string",
                            "example": "Clear"
                        },
                        "safety_complete": {
                            "type": "boolean",
                            "example": True
                        },
                        "progress": {
                            "type": "number",
                            "format": "float",
                            "minimum": 0,
                            "maximum": 100,
                            "example": 75.0
                        },
                        "days_until_due": {
                            "type": "integer",
                            "example": 3
                        },
                        "urgency": {
                            "type": "string",
                            "enum": ["overdue", "due_today", "due_tomorrow", "urgent", "upcoming", "normal"],
                            "example": "upcoming"
                        },
                        "equipment_assigned": {
                            "type": "array",
                            "items": {
                                "$ref": "#/components/schemas/EquipmentAssignment"
                            }
                        }
                    }
                },
                "SummaryStatistics": {
                    "type": "object",
                    "properties": {
                        "total_projects": {
                            "type": "integer",
                            "example": 5
                        },
                        "total_reports": {
                            "type": "integer",
                            "example": 12
                        },
                        "total_assignments": {
                            "type": "integer",
                            "example": 28
                        },
                        "average_progress": {
                            "type": "number",
                            "format": "float",
                            "example": 67.5
                        },
                        "total_fiber_installed": {
                            "type": "number",
                            "format": "float",
                            "description": "Total fiber installed in meters",
                            "example": 15750.0
                        },
                        "active_crew_members": {
                            "type": "integer",
                            "example": 15
                        },
                        "safety_incidents": {
                            "type": "integer",
                            "example": 2
                        }
                    }
                },
                "LocationUpdatesResponse": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "example": "success"
                        },
                        "timestamp": {
                            "type": "string",
                            "format": "date-time"
                        },
                        "search_center": {
                            "type": "object",
                            "properties": {
                                "latitude": {
                                    "type": "number",
                                    "format": "float"
                                },
                                "longitude": {
                                    "type": "number",
                                    "format": "float"
                                }
                            }
                        },
                        "radius_km": {
                            "type": "number",
                            "format": "float"
                        },
                        "active_tasks": {
                            "type": "array",
                            "items": {
                                "$ref": "#/components/schemas/TaskLocation"
                            }
                        },
                        "count": {
                            "type": "integer"
                        }
                    }
                },
                "LocationUpdateRequest": {
                    "type": "object",
                    "required": ["task_id", "latitude", "longitude"],
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "example": "TASK-2024-001"
                        },
                        "latitude": {
                            "type": "number",
                            "format": "float",
                            "example": 40.7128
                        },
                        "longitude": {
                            "type": "number",
                            "format": "float",
                            "example": -74.0060
                        },
                        "timestamp": {
                            "type": "string",
                            "format": "date-time",
                            "description": "Optional timestamp of location capture"
                        },
                        "accuracy": {
                            "type": "number",
                            "format": "float",
                            "description": "GPS accuracy in meters"
                        }
                    }
                },
                "LocationUpdateResponse": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "example": "success"
                        },
                        "message": {
                            "type": "string",
                            "example": "Location updated successfully"
                        },
                        "task_id": {
                            "type": "string",
                            "example": "TASK-2024-001"
                        },
                        "coordinates": {
                            "type": "object",
                            "properties": {
                                "latitude": {
                                    "type": "number",
                                    "format": "float"
                                },
                                "longitude": {
                                    "type": "number",
                                    "format": "float"
                                }
                            }
                        },
                        "timestamp": {
                            "type": "string",
                            "format": "date-time"
                        }
                    }
                },
                "TaskLocation": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string"
                        },
                        "task_name": {
                            "type": "string"
                        },
                        "project": {
                            "type": "string"
                        },
                        "status": {
                            "type": "string"
                        },
                        "assigned_to": {
                            "type": "string"
                        },
                        "latitude": {
                            "type": "number",
                            "format": "float"
                        },
                        "longitude": {
                            "type": "number",
                            "format": "float"
                        },
                        "last_update": {
                            "type": "string",
                            "format": "date-time"
                        },
                        "distance_km": {
                            "type": "number",
                            "format": "float"
                        }
                    }
                },
                "RecentActivity": {
                    "type": "object",
                    "properties": {
                        "type": {
                            "type": "string",
                            "example": "task_update"
                        },
                        "description": {
                            "type": "string",
                            "example": "Task completed: Fiber Installation"
                        },
                        "timestamp": {
                            "type": "string",
                            "format": "date-time"
                        },
                        "user": {
                            "type": "string",
                            "example": "tech@company.com"
                        }
                    }
                },
                "CrewMember": {
                    "type": "object",
                    "properties": {
                        "crew_member": {
                            "type": "string",
                            "example": "CREW-2024-001"
                        },
                        "crew_role": {
                            "type": "string",
                            "example": "Fiber Technician"
                        },
                        "hours_worked": {
                            "type": "number",
                            "format": "float",
                            "example": 8.0
                        },
                        "performance_rating": {
                            "type": "string",
                            "enum": ["Excellent", "Good", "Satisfactory", "Needs Improvement", "Poor"],
                            "example": "Excellent"
                        }
                    }
                },
                "EquipmentAssignment": {
                    "type": "object",
                    "properties": {
                        "equipment_name": {
                            "type": "string",
                            "example": "Fusion Splicer FS-001"
                        },
                        "equipment_id": {
                            "type": "string",
                            "example": "EQ-001"
                        },
                        "start_time": {
                            "type": "string",
                            "format": "date-time"
                        },
                        "end_time": {
                            "type": "string",
                            "format": "date-time"
                        },
                        "condition_before": {
                            "type": "string",
                            "enum": ["Excellent", "Good", "Fair", "Poor"],
                            "example": "Good"
                        },
                        "condition_after": {
                            "type": "string",
                            "enum": ["Excellent", "Good", "Fair", "Poor", "Damaged"],
                            "example": "Good"
                        }
                    }
                },
                "ErrorResponse": {
                    "type": "object",
                    "properties": {
                        "status": {
                            "type": "string",
                            "example": "error"
                        },
                        "message": {
                            "type": "string",
                            "example": "Invalid parameters provided"
                        },
                        "error_code": {
                            "type": "string",
                            "example": "INVALID_PARAMS"
                        },
                        "timestamp": {
                            "type": "string",
                            "format": "date-time"
                        }
                    }
                }
            }
        }
    }

@frappe.whitelist(allow_guest=True)
def get_api_documentation():
    """Return the OpenAPI specification as JSON"""
    return get_openapi_spec()


