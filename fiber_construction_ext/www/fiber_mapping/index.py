"""
Fiber Route Mapping Page Controller
Handles geospatial mapping for fiber route management
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, get_fullname, flt
import json
import math

def get_context(context):
    """Set up fiber mapping page context"""
    
    # Check if user is logged in
    if frappe.session.user == 'Guest':
        frappe.local.flags.redirect_location = '/login?redirect-to=/fiber_mapping/'
        raise frappe.Redirect
    
    # Check mapping permissions
    if not frappe.has_permission("Project", "read"):
        frappe.throw("Not permitted to access fiber mapping", frappe.PermissionError)
    
    context.title = "Fiber Route Mapping"
    context.no_cache = 1
    context.show_sidebar = 0
    
    # Get user information
    user = frappe.get_doc("User", frappe.session.user)
    
    # Get fiber projects with route data
    fiber_projects = frappe.db.sql("""
        SELECT DISTINCT 
            p.name as project_id,
            p.project_name,
            p.status,
            p.custom_fiber_type as fiber_type,
            p.custom_installation_method as installation_method,
            p.custom_start_latitude as start_lat,
            p.custom_start_longitude as start_lng,
            p.custom_end_latitude as end_lat,
            p.custom_end_longitude as end_lng,
            p.custom_route_distance as route_distance,
            p.custom_route_status as route_status,
            p.expected_start_date,
            p.expected_end_date,
            p.percent_complete,
            p.project_manager,
            p.creation,
            p.modified
        FROM `tabProject` p
        WHERE p.custom_fiber_type IS NOT NULL
        AND p.docstatus <= 1
        AND (p.custom_start_latitude IS NOT NULL OR p.custom_end_latitude IS NOT NULL)
        ORDER BY p.modified DESC
        LIMIT 100
    """, as_dict=True)
    
    # Get fiber routes with waypoints
    fiber_routes = frappe.db.sql("""
        SELECT 
            fr.name as route_id,
            fr.route_name,
            fr.project,
            fr.route_type,
            fr.total_distance,
            fr.status,
            fr.start_point_lat,
            fr.start_point_lng,
            fr.end_point_lat,
            fr.end_point_lng,
            fr.creation,
            fr.modified
        FROM `tabFiber Route` fr
        WHERE fr.docstatus <= 1
        ORDER BY fr.modified DESC
        LIMIT 200
    """, as_dict=True)
    
    # Get equipment and markers
    equipment_markers = frappe.db.sql("""
        SELECT 
            e.name as equipment_id,
            e.equipment_name,
            e.equipment_type,
            e.project,
            e.latitude,
            e.longitude,
            e.status,
            e.installation_date,
            e.notes,
            e.creation
        FROM `tabFiber Equipment` e
        WHERE e.latitude IS NOT NULL 
        AND e.longitude IS NOT NULL
        AND e.docstatus <= 1
        ORDER BY e.creation DESC
        LIMIT 500
    """, as_dict=True)
    
    # Get splice points
    splice_points = frappe.db.sql("""
        SELECT 
            sp.name as splice_id,
            sp.splice_name,
            sp.project,
            sp.route,
            sp.latitude,
            sp.longitude,
            sp.splice_type,
            sp.fiber_count,
            sp.status,
            sp.installation_date,
            sp.notes
        FROM `tabSplice Point` sp
        WHERE sp.latitude IS NOT NULL 
        AND sp.longitude IS NOT NULL
        AND sp.docstatus <= 1
        ORDER BY sp.installation_date DESC
        LIMIT 300
    """, as_dict=True)
    
    # Get waypoints for routes
    route_waypoints = {}
    for route in fiber_routes:
        waypoints = frappe.db.sql("""
            SELECT 
                rw.waypoint_name,
                rw.latitude,
                rw.longitude,
                rw.waypoint_type,
                rw.sequence_number,
                rw.notes,
                rw.elevation
            FROM `tabRoute Waypoint` rw
            WHERE rw.parent = %s
            ORDER BY rw.sequence_number ASC
        """, (route['route_id'],), as_dict=True)
        route_waypoints[route['route_id']] = waypoints
    
    # Calculate map bounds from all coordinates
    all_coordinates = []
    
    # Add project coordinates
    for project in fiber_projects:
        if project.get('start_lat') and project.get('start_lng'):
            all_coordinates.append([flt(project['start_lat']), flt(project['start_lng'])])
        if project.get('end_lat') and project.get('end_lng'):
            all_coordinates.append([flt(project['end_lat']), flt(project['end_lng'])])
    
    # Add equipment coordinates
    for equipment in equipment_markers:
        if equipment.get('latitude') and equipment.get('longitude'):
            all_coordinates.append([flt(equipment['latitude']), flt(equipment['longitude'])])
    
    # Add splice point coordinates
    for splice in splice_points:
        if splice.get('latitude') and splice.get('longitude'):
            all_coordinates.append([flt(splice['latitude']), flt(splice['longitude'])])
    
    # Calculate default map center and bounds
    if all_coordinates:
        center_lat = sum(coord[0] for coord in all_coordinates) / len(all_coordinates)
        center_lng = sum(coord[1] for coord in all_coordinates) / len(all_coordinates)
        
        # Calculate bounds
        min_lat = min(coord[0] for coord in all_coordinates)
        max_lat = max(coord[0] for coord in all_coordinates)
        min_lng = min(coord[1] for coord in all_coordinates)
        max_lng = max(coord[1] for coord in all_coordinates)
        
        map_bounds = {
            'south': min_lat,
            'north': max_lat,
            'west': min_lng,
            'east': max_lng
        }
    else:
        # Default to San Francisco area if no coordinates
        center_lat = 37.7749
        center_lng = -122.4194
        map_bounds = {
            'south': 37.7,
            'north': 37.8,
            'west': -122.5,
            'east': -122.3
        }
    
    # Get layer configurations
    layer_configs = frappe.db.sql("""
        SELECT 
            layer_name,
            layer_type,
            is_visible,
            color,
            opacity,
            z_index,
            configuration
        FROM `tabMap Layer Config`
        WHERE is_active = 1
        ORDER BY z_index ASC
    """, as_dict=True)
    
    # Mapping configuration
    context.mapping_config = {
        "user": {
            "email": frappe.session.user,
            "full_name": get_fullname(frappe.session.user),
            "roles": frappe.get_roles(frappe.session.user)
        },
        "map_settings": {
            "center": [center_lat, center_lng],
            "zoom": 12,
            "bounds": map_bounds,
            "tile_layers": {
                "osm": {
                    "name": "OpenStreetMap",
                    "url": "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
                    "attribution": "© OpenStreetMap contributors"
                },
                "satellite": {
                    "name": "Satellite",
                    "url": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                    "attribution": "© Esri"
                },
                "terrain": {
                    "name": "Terrain",
                    "url": "https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png",
                    "attribution": "© OpenTopoMap contributors"
                }
            },
            "default_layer": "osm"
        },
        "data": {
            "projects": fiber_projects,
            "routes": fiber_routes,
            "route_waypoints": route_waypoints,
            "equipment": equipment_markers,
            "splice_points": splice_points
        },
        "layer_configs": layer_configs,
        "marker_types": {
            "project_start": {
                "icon": "map-pin",
                "color": "green",
                "size": "large"
            },
            "project_end": {
                "icon": "flag",
                "color": "red",
                "size": "large"
            },
            "equipment": {
                "icon": "cog",
                "color": "blue",
                "size": "medium"
            },
            "splice_point": {
                "icon": "link",
                "color": "orange",
                "size": "small"
            },
            "waypoint": {
                "icon": "circle",
                "color": "purple",
                "size": "small"
            }
        },
        "route_styles": {
            "planned": {
                "color": "#3b82f6",
                "weight": 4,
                "opacity": 0.8,
                "dashArray": "10,5"
            },
            "in_progress": {
                "color": "#f59e0b",
                "weight": 5,
                "opacity": 0.9
            },
            "completed": {
                "color": "#10b981",
                "weight": 5,
                "opacity": 0.9
            },
            "maintenance": {
                "color": "#ef4444",
                "weight": 4,
                "opacity": 0.7,
                "dashArray": "5,5"
            }
        },
        "api_endpoints": {
            "routes": "/api/method/fiber_construction_ext.api.v1.mapping_api.get_route_data",
            "save_route": "/api/method/fiber_construction_ext.api.v1.mapping_api.save_route",
            "update_waypoint": "/api/method/fiber_construction_ext.api.v1.mapping_api.update_waypoint",
            "get_elevation": "/api/method/fiber_construction_ext.api.v1.mapping_api.get_elevation_data",
            "calculate_distance": "/api/method/fiber_construction_ext.api.v1.mapping_api.calculate_route_distance"
        },
        "features": {
            "route_editing": True,
            "elevation_profile": True,
            "gps_tracking": True,
            "distance_measurement": True,
            "area_measurement": True,
            "drawing_tools": True,
            "export_data": True,
            "offline_maps": False
        },
        "csrf_token": frappe.sessions.get_csrf_token()
    }
    
    # Handle URL parameters
    project_id = frappe.form_dict.get('project')
    route_id = frappe.form_dict.get('route')
    if project_id:
        context.mapping_config['initial_project'] = project_id
    if route_id:
        context.mapping_config['initial_route'] = route_id
    
    return context


