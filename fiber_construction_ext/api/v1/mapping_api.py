"""
Mapping API endpoints for Fiber Route Management
Provides geospatial operations and route management functionality
"""

import frappe
from frappe import _
from frappe.utils import now, getdate, flt, cint, get_fullname
import json
import math
import requests
from geopy.distance import geodesic
from geopy import Point

@frappe.whitelist(allow_guest=False)
def get_route_data(**kwargs):
    """
    Get comprehensive route data with geospatial information
    
    Args:
        route_id (str): Optional specific route ID
        project_id (str): Optional project filter
        bounds (dict): Optional map bounds for filtering
        include_waypoints (bool): Include waypoint data
        include_elevation (bool): Include elevation data
    
    Returns:
        dict: Route data with coordinates and metadata
    """
    
    try:
        route_id = kwargs.get('route_id')
        project_id = kwargs.get('project_id')
        bounds = kwargs.get('bounds')
        include_waypoints = kwargs.get('include_waypoints', True)
        include_elevation = kwargs.get('include_elevation', False)
        
        # Base route query
        route_conditions = ["fr.docstatus <= 1"]
        route_values = []
        
        if route_id:
            route_conditions.append("fr.name = %s")
            route_values.append(route_id)
        
        if project_id:
            route_conditions.append("fr.project = %s")
            route_values.append(project_id)
        
        # Get routes with basic information
        routes = frappe.db.sql(f"""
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
                fr.estimated_completion_time,
                fr.actual_completion_time,
                fr.installation_method,
                fr.cable_type,
                fr.depth_requirement,
                fr.special_requirements,
                fr.creation,
                fr.modified,
                p.project_name,
                p.project_manager
            FROM `tabFiber Route` fr
            LEFT JOIN `tabProject` p ON p.name = fr.project
            WHERE {' AND '.join(route_conditions)}
            ORDER BY fr.modified DESC
        """, route_values, as_dict=True)
        
        route_data = {}
        
        for route in routes:
            route_info = {
                'route_id': route['route_id'],
                'route_name': route['route_name'],
                'project': route['project'],
                'project_name': route['project_name'],
                'route_type': route['route_type'],
                'status': route['status'],
                'total_distance': flt(route['total_distance']),
                'start_point': {
                    'lat': flt(route['start_point_lat']),
                    'lng': flt(route['start_point_lng'])
                } if route['start_point_lat'] and route['start_point_lng'] else None,
                'end_point': {
                    'lat': flt(route['end_point_lat']),
                    'lng': flt(route['end_point_lng'])
                } if route['end_point_lat'] and route['end_point_lng'] else None,
                'installation_method': route['installation_method'],
                'cable_type': route['cable_type'],
                'depth_requirement': flt(route['depth_requirement']),
                'special_requirements': route['special_requirements'],
                'estimated_completion_time': route['estimated_completion_time'],
                'actual_completion_time': route['actual_completion_time'],
                'project_manager': route['project_manager'],
                'creation': route['creation'],
                'modified': route['modified'],
                'waypoints': [],
                'elevation_profile': None,
                'statistics': {}
            }
            
            # Get waypoints if requested
            if include_waypoints:
                waypoints = frappe.db.sql("""
                    SELECT 
                        rw.waypoint_name,
                        rw.latitude,
                        rw.longitude,
                        rw.waypoint_type,
                        rw.sequence_number,
                        rw.elevation,
                        rw.notes,
                        rw.installation_date,
                        rw.equipment_type,
                        rw.cable_length,
                        rw.depth,
                        rw.soil_type,
                        rw.obstacles,
                        rw.access_method
                    FROM `tabRoute Waypoint` rw
                    WHERE rw.parent = %s
                    ORDER BY rw.sequence_number ASC
                """, (route['route_id'],), as_dict=True)
                
                # Filter waypoints by bounds if provided
                if bounds:
                    waypoints = [wp for wp in waypoints if is_point_in_bounds(
                        flt(wp['latitude']), flt(wp['longitude']), bounds
                    )]
                
                route_info['waypoints'] = waypoints
                
                # Calculate route statistics
                if waypoints:
                    route_info['statistics'] = calculate_route_statistics(waypoints)
            
            # Get elevation profile if requested
            if include_elevation and route_info['waypoints']:
                route_info['elevation_profile'] = get_elevation_profile(route_info['waypoints'])
            
            route_data[route['route_id']] = route_info
        
        return {
            "status": "success",
            "data": {
                "routes": route_data,
                "count": len(routes),
                "bounds": calculate_data_bounds(routes) if routes else None
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get route data: {str(e)}")
        frappe.throw(_("Failed to get route data: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def save_route(**kwargs):
    """
    Save or update a fiber route with waypoints
    
    Args:
        route_data (dict): Route information
        waypoints (list): List of waypoint coordinates and data
        calculate_distance (bool): Auto-calculate route distance
    
    Returns:
        dict: Saved route information
    """
    
    if not frappe.has_permission("Fiber Route", "write"):
        frappe.throw(_("Not permitted to create/update routes"), frappe.PermissionError)
    
    try:
        route_data = kwargs.get('route_data', {})
        waypoints = kwargs.get('waypoints', [])
        calculate_distance = kwargs.get('calculate_distance', True)
        route_id = route_data.get('route_id')
        
        # Create or update route document
        if route_id:
            route_doc = frappe.get_doc("Fiber Route", route_id)
            if not frappe.has_permission("Fiber Route", "write", route_id):
                frappe.throw(_("Not permitted to update this route"), frappe.PermissionError)
        else:
            route_doc = frappe.new_doc("Fiber Route")
        
        # Update route fields
        route_doc.route_name = route_data.get('route_name')
        route_doc.project = route_data.get('project')
        route_doc.route_type = route_data.get('route_type', 'Underground')
        route_doc.status = route_data.get('status', 'Planned')
        route_doc.installation_method = route_data.get('installation_method')
        route_doc.cable_type = route_data.get('cable_type')
        route_doc.depth_requirement = flt(route_data.get('depth_requirement', 0))
        route_doc.special_requirements = route_data.get('special_requirements', '')
        
        # Set start and end points from waypoints if available
        if waypoints:
            sorted_waypoints = sorted(waypoints, key=lambda x: x.get('sequence_number', 0))
            if sorted_waypoints:
                first_wp = sorted_waypoints[0]
                last_wp = sorted_waypoints[-1]
                
                route_doc.start_point_lat = flt(first_wp.get('latitude'))
                route_doc.start_point_lng = flt(first_wp.get('longitude'))
                route_doc.end_point_lat = flt(last_wp.get('latitude'))
                route_doc.end_point_lng = flt(last_wp.get('longitude'))
        
        # Calculate total distance if requested
        if calculate_distance and waypoints:
            total_distance = calculate_route_distance_from_waypoints(waypoints)
            route_doc.total_distance = total_distance
        
        # Save route document
        if route_id:
            route_doc.save()
        else:
            route_doc.insert()
            route_id = route_doc.name
        
        # Clear existing waypoints if updating
        if route_id:
            frappe.db.sql("DELETE FROM `tabRoute Waypoint` WHERE parent = %s", (route_id,))
        
        # Add waypoints
        for i, waypoint in enumerate(waypoints):
            waypoint_doc = frappe.new_doc("Route Waypoint")
            waypoint_doc.parent = route_id
            waypoint_doc.parenttype = "Fiber Route"
            waypoint_doc.parentfield = "waypoints"
            waypoint_doc.waypoint_name = waypoint.get('waypoint_name', f"Waypoint {i+1}")
            waypoint_doc.latitude = flt(waypoint.get('latitude'))
            waypoint_doc.longitude = flt(waypoint.get('longitude'))
            waypoint_doc.waypoint_type = waypoint.get('waypoint_type', 'Standard')
            waypoint_doc.sequence_number = waypoint.get('sequence_number', i + 1)
            waypoint_doc.elevation = flt(waypoint.get('elevation', 0))
            waypoint_doc.notes = waypoint.get('notes', '')
            waypoint_doc.equipment_type = waypoint.get('equipment_type', '')
            waypoint_doc.cable_length = flt(waypoint.get('cable_length', 0))
            waypoint_doc.depth = flt(waypoint.get('depth', 0))
            waypoint_doc.soil_type = waypoint.get('soil_type', '')
            waypoint_doc.obstacles = waypoint.get('obstacles', '')
            waypoint_doc.access_method = waypoint.get('access_method', '')
            waypoint_doc.insert()
        
        frappe.db.commit()
        
        # Get updated route data
        updated_route = get_route_data(route_id=route_id, include_waypoints=True)
        
        return {
            "status": "success",
            "message": f"Route {'updated' if route_data.get('route_id') else 'created'} successfully",
            "route_id": route_id,
            "route_data": updated_route['data']['routes'].get(route_id, {})
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to save route: {str(e)}")
        frappe.throw(_("Failed to save route: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def update_waypoint(**kwargs):
    """
    Update a specific waypoint
    
    Args:
        waypoint_id (str): Waypoint ID
        waypoint_data (dict): Updated waypoint data
    
    Returns:
        dict: Updated waypoint information
    """
    
    try:
        waypoint_id = kwargs.get('waypoint_id')
        waypoint_data = kwargs.get('waypoint_data', {})
        
        if not waypoint_id:
            frappe.throw(_("Waypoint ID is required"))
        
        # Get waypoint document
        waypoint_doc = frappe.get_doc("Route Waypoint", waypoint_id)
        
        # Check permissions via parent route
        if not frappe.has_permission("Fiber Route", "write", waypoint_doc.parent):
            frappe.throw(_("Not permitted to update this waypoint"), frappe.PermissionError)
        
        # Update waypoint fields
        if 'latitude' in waypoint_data:
            waypoint_doc.latitude = flt(waypoint_data['latitude'])
        if 'longitude' in waypoint_data:
            waypoint_doc.longitude = flt(waypoint_data['longitude'])
        if 'waypoint_name' in waypoint_data:
            waypoint_doc.waypoint_name = waypoint_data['waypoint_name']
        if 'waypoint_type' in waypoint_data:
            waypoint_doc.waypoint_type = waypoint_data['waypoint_type']
        if 'elevation' in waypoint_data:
            waypoint_doc.elevation = flt(waypoint_data['elevation'])
        if 'notes' in waypoint_data:
            waypoint_doc.notes = waypoint_data['notes']
        if 'equipment_type' in waypoint_data:
            waypoint_doc.equipment_type = waypoint_data['equipment_type']
        if 'depth' in waypoint_data:
            waypoint_doc.depth = flt(waypoint_data['depth'])
        if 'soil_type' in waypoint_data:
            waypoint_doc.soil_type = waypoint_data['soil_type']
        
        waypoint_doc.save()
        frappe.db.commit()
        
        return {
            "status": "success",
            "message": "Waypoint updated successfully",
            "waypoint_data": waypoint_doc.as_dict()
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to update waypoint: {str(e)}")
        frappe.throw(_("Failed to update waypoint: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def get_elevation_data(**kwargs):
    """
    Get elevation data for coordinates using external elevation service
    
    Args:
        coordinates (list): List of [lat, lng] coordinates
        service (str): Elevation service to use ('open-elevation', 'google')
    
    Returns:
        dict: Elevation data for coordinates
    """
    
    try:
        coordinates = kwargs.get('coordinates', [])
        service = kwargs.get('service', 'open-elevation')
        
        if not coordinates:
            frappe.throw(_("Coordinates are required"))
        
        elevation_data = []
        
        if service == 'open-elevation':
            elevation_data = get_elevation_open_elevation(coordinates)
        elif service == 'google':
            elevation_data = get_elevation_google(coordinates)
        else:
            frappe.throw(_("Unsupported elevation service"))
        
        return {
            "status": "success",
            "data": {
                "elevations": elevation_data,
                "service_used": service,
                "coordinate_count": len(coordinates)
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get elevation data: {str(e)}")
        frappe.throw(_("Failed to get elevation data: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def calculate_route_distance(**kwargs):
    """
    Calculate distance between coordinates using geodesic calculation
    
    Args:
        coordinates (list): List of [lat, lng] coordinates
        unit (str): Distance unit ('km', 'm', 'mi')
    
    Returns:
        dict: Distance calculation results
    """
    
    try:
        coordinates = kwargs.get('coordinates', [])
        unit = kwargs.get('unit', 'km')
        
        if len(coordinates) < 2:
            frappe.throw(_("At least 2 coordinates are required"))
        
        total_distance = 0
        segment_distances = []
        
        for i in range(1, len(coordinates)):
            point1 = (coordinates[i-1][0], coordinates[i-1][1])
            point2 = (coordinates[i][0], coordinates[i][1])
            
            # Calculate geodesic distance
            distance = geodesic(point1, point2)
            
            if unit == 'km':
                segment_distance = distance.kilometers
            elif unit == 'm':
                segment_distance = distance.meters
            elif unit == 'mi':
                segment_distance = distance.miles
            else:
                segment_distance = distance.kilometers
            
            segment_distances.append(segment_distance)
            total_distance += segment_distance
        
        return {
            "status": "success",
            "data": {
                "total_distance": total_distance,
                "segment_distances": segment_distances,
                "unit": unit,
                "coordinate_count": len(coordinates),
                "segment_count": len(segment_distances)
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to calculate route distance: {str(e)}")
        frappe.throw(_("Failed to calculate route distance: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def get_nearby_equipment(**kwargs):
    """
    Get equipment near a specific location
    
    Args:
        latitude (float): Center latitude
        longitude (float): Center longitude
        radius_km (float): Search radius in kilometers
        equipment_types (list): Optional equipment type filter
    
    Returns:
        dict: Nearby equipment data
    """
    
    try:
        latitude = flt(kwargs.get('latitude'))
        longitude = flt(kwargs.get('longitude'))
        radius_km = flt(kwargs.get('radius_km', 1.0))
        equipment_types = kwargs.get('equipment_types', [])
        
        if not latitude or not longitude:
            frappe.throw(_("Latitude and longitude are required"))
        
        # Build equipment query
        conditions = ["e.latitude IS NOT NULL", "e.longitude IS NOT NULL", "e.docstatus <= 1"]
        values = []
        
        if equipment_types:
            conditions.append("e.equipment_type IN ({})".format(', '.join(['%s'] * len(equipment_types))))
            values.extend(equipment_types)
        
        # Get equipment within rough bounding box (for performance)
        lat_offset = radius_km / 111.0  # Approximate degrees per km
        lng_offset = radius_km / (111.0 * math.cos(math.radians(latitude)))
        
        conditions.extend([
            "e.latitude BETWEEN %s AND %s",
            "e.longitude BETWEEN %s AND %s"
        ])
        values.extend([
            latitude - lat_offset, latitude + lat_offset,
            longitude - lng_offset, longitude + lng_offset
        ])
        
        equipment = frappe.db.sql(f"""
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
                p.project_name
            FROM `tabFiber Equipment` e
            LEFT JOIN `tabProject` p ON p.name = e.project
            WHERE {' AND '.join(conditions)}
        """, values, as_dict=True)
        
        # Calculate exact distances and filter by radius
        nearby_equipment = []
        center_point = (latitude, longitude)
        
        for item in equipment:
            item_point = (flt(item['latitude']), flt(item['longitude']))
            distance_km = geodesic(center_point, item_point).kilometers
            
            if distance_km <= radius_km:
                item['distance_km'] = distance_km
                nearby_equipment.append(item)
        
        # Sort by distance
        nearby_equipment.sort(key=lambda x: x['distance_km'])
        
        return {
            "status": "success",
            "data": {
                "equipment": nearby_equipment,
                "center": {"latitude": latitude, "longitude": longitude},
                "radius_km": radius_km,
                "count": len(nearby_equipment)
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to get nearby equipment: {str(e)}")
        frappe.throw(_("Failed to get nearby equipment: {0}").format(str(e)))

@frappe.whitelist(allow_guest=False)
def optimize_route(**kwargs):
    """
    Optimize route waypoints for shortest path
    
    Args:
        waypoints (list): List of waypoint coordinates
        start_point (dict): Fixed start point
        end_point (dict): Fixed end point
        optimization_type (str): 'distance' or 'time'
    
    Returns:
        dict: Optimized route data
    """
    
    try:
        waypoints = kwargs.get('waypoints', [])
        start_point = kwargs.get('start_point')
        end_point = kwargs.get('end_point')
        optimization_type = kwargs.get('optimization_type', 'distance')
        
        if len(waypoints) < 2:
            frappe.throw(_("At least 2 waypoints are required"))
        
        # Simple optimization using nearest neighbor algorithm
        # For production, consider using more sophisticated algorithms like:
        # - Traveling Salesman Problem (TSP) solvers
        # - A* pathfinding
        # - External routing services (Google Directions, OSRM)
        
        if start_point:
            optimized_waypoints = [start_point]
            remaining_waypoints = waypoints.copy()
        else:
            optimized_waypoints = [waypoints[0]]
            remaining_waypoints = waypoints[1:].copy()
        
        current_point = optimized_waypoints[0]
        
        while remaining_waypoints:
            # Find nearest unvisited waypoint
            nearest_point = None
            nearest_distance = float('inf')
            nearest_index = -1
            
            for i, waypoint in enumerate(remaining_waypoints):
                distance = geodesic(
                    (current_point['latitude'], current_point['longitude']),
                    (waypoint['latitude'], waypoint['longitude'])
                ).kilometers
                
                if distance < nearest_distance:
                    nearest_distance = distance
                    nearest_point = waypoint
                    nearest_index = i
            
            if nearest_point:
                optimized_waypoints.append(nearest_point)
                current_point = nearest_point
                remaining_waypoints.pop(nearest_index)
        
        if end_point and end_point != optimized_waypoints[-1]:
            optimized_waypoints.append(end_point)
        
        # Calculate optimized route statistics
        total_distance = calculate_route_distance_from_waypoints(optimized_waypoints)
        
        return {
            "status": "success",
            "data": {
                "optimized_waypoints": optimized_waypoints,
                "total_distance": total_distance,
                "optimization_type": optimization_type,
                "original_waypoint_count": len(waypoints),
                "optimized_waypoint_count": len(optimized_waypoints)
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to optimize route: {str(e)}")
        frappe.throw(_("Failed to optimize route: {0}").format(str(e)))

# Helper functions

def is_point_in_bounds(lat, lng, bounds):
    """Check if a point is within the given bounds"""
    return (bounds['south'] <= lat <= bounds['north'] and 
            bounds['west'] <= lng <= bounds['east'])

def calculate_data_bounds(data_points):
    """Calculate bounding box for a set of data points"""
    if not data_points:
        return None
    
    lats = []
    lngs = []
    
    for point in data_points:
        if point.get('start_point_lat') and point.get('start_point_lng'):
            lats.append(flt(point['start_point_lat']))
            lngs.append(flt(point['start_point_lng']))
        if point.get('end_point_lat') and point.get('end_point_lng'):
            lats.append(flt(point['end_point_lat']))
            lngs.append(flt(point['end_point_lng']))
        if point.get('latitude') and point.get('longitude'):
            lats.append(flt(point['latitude']))
            lngs.append(flt(point['longitude']))
    
    if not lats or not lngs:
        return None
    
    return {
        'south': min(lats),
        'north': max(lats),
        'west': min(lngs),
        'east': max(lngs)
    }

def calculate_route_statistics(waypoints):
    """Calculate route statistics from waypoints"""
    if not waypoints or len(waypoints) < 2:
        return {}
    
    # Sort waypoints by sequence
    sorted_waypoints = sorted(waypoints, key=lambda x: x.get('sequence_number', 0))
    
    total_distance = calculate_route_distance_from_waypoints(sorted_waypoints)
    
    # Calculate elevation statistics
    elevations = [flt(wp.get('elevation', 0)) for wp in sorted_waypoints if wp.get('elevation')]
    elevation_gain = 0
    elevation_loss = 0
    
    if elevations:
        for i in range(1, len(elevations)):
            diff = elevations[i] - elevations[i-1]
            if diff > 0:
                elevation_gain += diff
            else:
                elevation_loss += abs(diff)
    
    # Analyze waypoint types
    waypoint_types = {}
    for wp in sorted_waypoints:
        wp_type = wp.get('waypoint_type', 'Standard')
        waypoint_types[wp_type] = waypoint_types.get(wp_type, 0) + 1
    
    return {
        'total_distance_km': total_distance,
        'waypoint_count': len(sorted_waypoints),
        'elevation_gain_m': elevation_gain,
        'elevation_loss_m': elevation_loss,
        'min_elevation_m': min(elevations) if elevations else 0,
        'max_elevation_m': max(elevations) if elevations else 0,
        'waypoint_types': waypoint_types
    }

def calculate_route_distance_from_waypoints(waypoints):
    """Calculate total distance from waypoint list"""
    if not waypoints or len(waypoints) < 2:
        return 0
    
    total_distance = 0
    
    for i in range(1, len(waypoints)):
        point1 = (flt(waypoints[i-1]['latitude']), flt(waypoints[i-1]['longitude']))
        point2 = (flt(waypoints[i]['latitude']), flt(waypoints[i]['longitude']))
        
        distance = geodesic(point1, point2).kilometers
        total_distance += distance
    
    return total_distance

def get_elevation_profile(waypoints):
    """Generate elevation profile for route waypoints"""
    if not waypoints:
        return None
    
    sorted_waypoints = sorted(waypoints, key=lambda x: x.get('sequence_number', 0))
    
    profile_data = []
    cumulative_distance = 0
    
    for i, waypoint in enumerate(sorted_waypoints):
        if i > 0:
            # Calculate distance from previous waypoint
            prev_wp = sorted_waypoints[i-1]
            distance = geodesic(
                (flt(prev_wp['latitude']), flt(prev_wp['longitude'])),
                (flt(waypoint['latitude']), flt(waypoint['longitude']))
            ).kilometers
            cumulative_distance += distance
        
        profile_data.append({
            'waypoint_name': waypoint.get('waypoint_name', f'Waypoint {i+1}'),
            'distance_km': cumulative_distance,
            'elevation_m': flt(waypoint.get('elevation', 0)),
            'latitude': flt(waypoint['latitude']),
            'longitude': flt(waypoint['longitude'])
        })
    
    return profile_data

def get_elevation_open_elevation(coordinates):
    """Get elevation data from Open Elevation API"""
    try:
        # Format coordinates for API
        locations = []
        for coord in coordinates:
            locations.append({"latitude": coord[0], "longitude": coord[1]})
        
        # Make API request
        response = requests.post(
            'https://api.open-elevation.com/api/v1/lookup',
            json={"locations": locations},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            return [{"elevation": result["elevation"]} for result in data["results"]]
        else:
            frappe.throw(_("Elevation service unavailable"))
            
    except Exception as e:
        frappe.log_error(f"Open Elevation API error: {str(e)}")
        # Return zero elevations as fallback
        return [{"elevation": 0} for _ in coordinates]

def get_elevation_google(coordinates):
    """Get elevation data from Google Elevation API"""
    try:
        # Note: Requires Google Maps API key
        api_key = frappe.conf.get('google_maps_api_key')
        if not api_key:
            frappe.throw(_("Google Maps API key not configured"))
        
        # Format coordinates for API
        locations = "|".join([f"{coord[0]},{coord[1]}" for coord in coordinates])
        
        # Make API request
        url = f"https://maps.googleapis.com/maps/api/elevation/json?locations={locations}&key={api_key}"
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data["status"] == "OK":
                return [{"elevation": result["elevation"]} for result in data["results"]]
            else:
                frappe.throw(_("Google Elevation API error: {0}").format(data.get("error_message", "Unknown error")))
        else:
            frappe.throw(_("Google Elevation service unavailable"))
            
    except Exception as e:
        frappe.log_error(f"Google Elevation API error: {str(e)}")
        # Return zero elevations as fallback
        return [{"elevation": 0} for _ in coordinates]

@frappe.whitelist(allow_guest=False)
def export_route_kml(**kwargs):
    """
    Export route data as KML file
    
    Args:
        route_id (str): Route ID to export
        include_waypoints (bool): Include waypoint markers
        include_elevation (bool): Include elevation data
    
    Returns:
        dict: KML file data
    """
    
    try:
        route_id = kwargs.get('route_id')
        include_waypoints = kwargs.get('include_waypoints', True)
        include_elevation = kwargs.get('include_elevation', False)
        
        if not route_id:
            frappe.throw(_("Route ID is required"))
        
        # Get route data
        route_response = get_route_data(
            route_id=route_id, 
            include_waypoints=include_waypoints,
            include_elevation=include_elevation
        )
        
        route_data = route_response['data']['routes'].get(route_id)
        if not route_data:
            frappe.throw(_("Route not found"))
        
        # Generate KML content
        kml_content = generate_kml_content(route_data, include_waypoints, include_elevation)
        
        return {
            "status": "success",
            "data": {
                "kml_content": kml_content,
                "filename": f"route_{route_id}.kml",
                "route_name": route_data['route_name']
            }
        }
        
    except Exception as e:
        frappe.log_error(f"Failed to export route KML: {str(e)}")
        frappe.throw(_("Failed to export route KML: {0}").format(str(e)))

def generate_kml_content(route_data, include_waypoints, include_elevation):
    """Generate KML content for route data"""
    
    kml_template = """<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>{route_name}</name>
    <description>Fiber Route: {route_name}</description>
    
    {placemarks}
    
    {route_line}
  </Document>
</kml>"""
    
    placemarks = ""
    route_line = ""
    
    # Add waypoint placemarks
    if include_waypoints and route_data.get('waypoints'):
        for waypoint in route_data['waypoints']:
            elevation_str = f",{waypoint.get('elevation', 0)}" if include_elevation else ""
            
            placemark = f"""
    <Placemark>
      <name>{waypoint.get('waypoint_name', 'Waypoint')}</name>
      <description>Type: {waypoint.get('waypoint_type', 'Standard')}</description>
      <Point>
        <coordinates>{waypoint['longitude']},{waypoint['latitude']}{elevation_str}</coordinates>
      </Point>
    </Placemark>"""
            placemarks += placemark
    
    # Add route line
    if route_data.get('waypoints'):
        coordinates = []
        for waypoint in sorted(route_data['waypoints'], key=lambda x: x.get('sequence_number', 0)):
            elevation_str = f",{waypoint.get('elevation', 0)}" if include_elevation else ""
            coordinates.append(f"{waypoint['longitude']},{waypoint['latitude']}{elevation_str}")
        
        route_line = f"""
    <Placemark>
      <name>{route_data['route_name']} - Route Path</name>
      <description>Route Type: {route_data.get('route_type', 'Unknown')}</description>
      <LineString>
        <coordinates>{' '.join(coordinates)}</coordinates>
      </LineString>
    </Placemark>"""
    
    return kml_template.format(
        route_name=route_data['route_name'],
        placemarks=placemarks,
        route_line=route_line
    )


