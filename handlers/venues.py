from db import get_collection
from auth import extract_user_from_request
from models import Venue, ValidationError
from utils import (json_response, error_response, parse_json_body, 
                   validate_object_id, get_pagination_params, get_skip_limit, convert_object_id)
from bson import ObjectId

def handle_get_venues(query_string: str = "") -> tuple:
    """Get all venues with pagination and search."""
    try:
        page, limit = get_pagination_params(query_string)
        skip, limit = get_skip_limit(page, limit)
        
        venues_collection = get_collection('venues')
        
        # Build search filter
        filter_query = {}
        if 'location' in query_string:
            location = query_string.split('location=')[1].split('&')[0] if 'location=' in query_string else ""
            if location:
                filter_query['location'] = {'$regex': location, '$options': 'i'}
        
        total = venues_collection.count_documents(filter_query)
        venues = list(venues_collection.find(filter_query).skip(skip).limit(limit))
        
        return json_response({
            'venues': convert_object_id(venues),
            'pagination': {
                'page': page,
                'limit': limit,
                'total': total,
                'pages': (total + limit - 1) // limit
            }
        }, 200)
    
    except Exception as e:
        return error_response(f"Failed to get venues: {str(e)}", 500)

def handle_get_venue(venue_id: str) -> tuple:
    """Get venue by ID."""
    try:
        if not validate_object_id(venue_id):
            return error_response("Invalid venue ID", 400)
        
        venues_collection = get_collection('venues')
        venue = venues_collection.find_one({'_id': ObjectId(venue_id)})
        
        if not venue:
            return error_response("Venue not found", 404)
        
        return json_response(convert_object_id(venue), 200)
    
    except Exception as e:
        return error_response(f"Failed to get venue: {str(e)}", 500)

def handle_create_venue(headers: dict, body: str) -> tuple:
    """Create a new venue (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        # Validate venue data
        try:
            Venue.validate(data)
        except ValidationError as e:
            return error_response("Validation failed", 422, e.args[0])
        
        venue_doc = Venue.create_document(
            data.get('name'),
            data.get('location'),
            int(data.get('capacity', 0)),
            float(data.get('pricePerHead', 0)),
            data.get('amenities', []),
            data.get('photos', [])
        )
        
        venues_collection = get_collection('venues')
        result = venues_collection.insert_one(venue_doc)
        
        return json_response({'venueId': str(result.inserted_id)}, 201, "Venue created successfully")
    
    except Exception as e:
        return error_response(f"Failed to create venue: {str(e)}", 500)

def handle_update_venue(headers: dict, venue_id: str, body: str) -> tuple:
    """Update a venue (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        if not validate_object_id(venue_id):
            return error_response("Invalid venue ID", 400)
        
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        # Only allow updating certain fields
        update_data = {}
        for key in ['name', 'location', 'capacity', 'pricePerHead', 'amenities', 'photos', 'rating', 'reviews']:
            if key in data:
                update_data[key] = data[key]
        
        if not update_data:
            return error_response("No valid fields to update", 400)
        
        venues_collection = get_collection('venues')
        result = venues_collection.update_one(
            {'_id': ObjectId(venue_id)},
            {'$set': update_data}
        )
        
        if result.matched_count == 0:
            return error_response("Venue not found", 404)
        
        return json_response(None, 200, "Venue updated successfully")
    
    except Exception as e:
        return error_response(f"Failed to update venue: {str(e)}", 500)

def handle_delete_venue(headers: dict, venue_id: str) -> tuple:
    """Delete a venue (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        if not validate_object_id(venue_id):
            return error_response("Invalid venue ID", 400)
        
        venues_collection = get_collection('venues')
        result = venues_collection.delete_one({'_id': ObjectId(venue_id)})
        
        if result.deleted_count == 0:
            return error_response("Venue not found", 404)
        
        return json_response(None, 200, "Venue deleted successfully")
    
    except Exception as e:
        return error_response(f"Failed to delete venue: {str(e)}", 500)
