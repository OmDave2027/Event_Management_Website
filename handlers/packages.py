from db import get_collection
from auth import extract_user_from_request
from models import Package, ValidationError
from utils import (json_response, error_response, parse_json_body, 
                   validate_object_id, convert_object_id)
from bson import ObjectId

def handle_get_packages(venue_id: str = "") -> tuple:
    """Get all packages, optionally filtered by venue."""
    try:
        packages_collection = get_collection('packages')
        
        filter_query = {}
        if venue_id:
            if not validate_object_id(venue_id):
                return error_response("Invalid venue ID", 400)
            filter_query['venueId'] = ObjectId(venue_id)
        
        packages = list(packages_collection.find(filter_query))
        return json_response(convert_object_id(packages), 200)
    
    except Exception as e:
        return error_response(f"Failed to get packages: {str(e)}", 500)

def handle_get_package(package_id: str) -> tuple:
    """Get package by ID."""
    try:
        if not validate_object_id(package_id):
            return error_response("Invalid package ID", 400)
        
        packages_collection = get_collection('packages')
        package = packages_collection.find_one({'_id': ObjectId(package_id)})
        
        if not package:
            return error_response("Package not found", 404)
        
        return json_response(convert_object_id(package), 200)
    
    except Exception as e:
        return error_response(f"Failed to get package: {str(e)}", 500)

def handle_create_package(headers: dict, body: str) -> tuple:
    """Create a new package (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        # Validate package data
        try:
            Package.validate(data)
        except ValidationError as e:
            return error_response("Validation failed", 422, e.args[0])
        
        if not validate_object_id(data.get('venueId', '')):
            return error_response("Invalid venue ID", 400)
        
        package_doc = Package.create_document(
            data.get('name'),
            data.get('description'),
            float(data.get('price', 0)),
            data.get('venueId'),
            data.get('features', [])
        )
        
        packages_collection = get_collection('packages')
        result = packages_collection.insert_one(package_doc)
        
        return json_response({'packageId': str(result.inserted_id)}, 201, "Package created successfully")
    
    except Exception as e:
        return error_response(f"Failed to create package: {str(e)}", 500)

def handle_update_package(headers: dict, package_id: str, body: str) -> tuple:
    """Update a package (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        if not validate_object_id(package_id):
            return error_response("Invalid package ID", 400)
        
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        # Only allow updating certain fields
        update_data = {}
        for key in ['name', 'description', 'price', 'features']:
            if key in data:
                update_data[key] = data[key]
        
        if not update_data:
            return error_response("No valid fields to update", 400)
        
        packages_collection = get_collection('packages')
        result = packages_collection.update_one(
            {'_id': ObjectId(package_id)},
            {'$set': update_data}
        )
        
        if result.matched_count == 0:
            return error_response("Package not found", 404)
        
        return json_response(None, 200, "Package updated successfully")
    
    except Exception as e:
        return error_response(f"Failed to update package: {str(e)}", 500)

def handle_delete_package(headers: dict, package_id: str) -> tuple:
    """Delete a package (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        if not validate_object_id(package_id):
            return error_response("Invalid package ID", 400)
        
        packages_collection = get_collection('packages')
        result = packages_collection.delete_one({'_id': ObjectId(package_id)})
        
        if result.deleted_count == 0:
            return error_response("Package not found", 404)
        
        return json_response(None, 200, "Package deleted successfully")
    
    except Exception as e:
        return error_response(f"Failed to delete package: {str(e)}", 500)
