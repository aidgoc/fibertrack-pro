"""
Add MySQL function for distance calculation using Haversine formula
This patch creates a database function to calculate distances between GPS coordinates
"""

import frappe

def execute():
    """Create the calculate_distance MySQL function"""
    
    # SQL function for Haversine distance calculation
    distance_function_sql = """
    CREATE FUNCTION IF NOT EXISTS calculate_distance(
        lat1 DOUBLE,
        lon1 DOUBLE, 
        lat2 DOUBLE,
        lon2 DOUBLE
    ) RETURNS DOUBLE
    READS SQL DATA
    DETERMINISTIC
    BEGIN
        DECLARE distance DOUBLE;
        DECLARE earth_radius DOUBLE DEFAULT 6371; -- Earth's radius in kilometers
        DECLARE dlat DOUBLE;
        DECLARE dlon DOUBLE;
        DECLARE a DOUBLE;
        DECLARE c DOUBLE;
        
        -- Check for NULL values
        IF lat1 IS NULL OR lon1 IS NULL OR lat2 IS NULL OR lon2 IS NULL THEN
            RETURN NULL;
        END IF;
        
        -- Convert degrees to radians
        SET dlat = RADIANS(lat2 - lat1);
        SET dlon = RADIANS(lon2 - lon1);
        SET lat1 = RADIANS(lat1);
        SET lat2 = RADIANS(lat2);
        
        -- Haversine formula
        SET a = SIN(dlat/2) * SIN(dlat/2) + COS(lat1) * COS(lat2) * SIN(dlon/2) * SIN(dlon/2);
        SET c = 2 * ATAN2(SQRT(a), SQRT(1-a));
        SET distance = earth_radius * c;
        
        RETURN ROUND(distance, 2);
    END
    """
    
    try:
        # Execute the function creation
        frappe.db.sql(distance_function_sql)
        frappe.db.commit()
        
        print("Successfully created calculate_distance MySQL function")
        
        # Test the function
        test_result = frappe.db.sql("""
            SELECT calculate_distance(40.7128, -74.0060, 40.7589, -73.9851) as test_distance
        """, as_dict=True)
        
        if test_result:
            print(f"Function test successful. Distance between NYC coordinates: {test_result[0]['test_distance']} km")
        
    except Exception as e:
        print(f"Error creating distance calculation function: {e}")
        # Don't raise exception to prevent installation failure
        frappe.log_error(f"Distance function creation failed: {e}")

def validate():
    """Validate that the function was created successfully"""
    try:
        # Check if function exists
        result = frappe.db.sql("""
            SELECT ROUTINE_NAME 
            FROM information_schema.ROUTINES 
            WHERE ROUTINE_SCHEMA = DATABASE() 
            AND ROUTINE_NAME = 'calculate_distance'
            AND ROUTINE_TYPE = 'FUNCTION'
        """)
        
        if result:
            print("Distance calculation function verified successfully")
            return True
        else:
            print("Warning: Distance calculation function not found")
            return False
            
    except Exception as e:
        print(f"Error validating distance function: {e}")
        return False


