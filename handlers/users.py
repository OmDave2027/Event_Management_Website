from db import get_collection
from auth import extract_user_from_request
from models import User, ValidationError
from utils import json_response, error_response, parse_json_body, validate_object_id
from bson import ObjectId

def handle_get_profile(headers: dict) -> tuple:
    """Get current user profile."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data:
            return error_response("Unauthorized", 401)
        
        users_collection = get_collection('users')
        user = users_collection.find_one({'_id': ObjectId(user_data['sub'])})
        
        if not user:
            return error_response("User not found", 404)
        
        return json_response({
            'userId': str(user['_id']),
            'email': user['email'],
            'name': user['name'],
            'phone': user.get('phone', ''),
            'role': user.get('role', 'user')
        }, 200)
    
    except Exception as e:
        return error_response(f"Failed to get profile: {str(e)}", 500)

def handle_update_profile(headers: dict, body: str) -> tuple:
    """Update user profile."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data:
            return error_response("Unauthorized", 401)
        
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        # Validate update data
        update_data = {}
        if 'name' in data:
            if len(data['name']) < 2:
                return error_response("Name must be at least 2 characters", 422)
            update_data['name'] = data['name']
        
        if 'phone' in data:
            update_data['phone'] = data['phone']
        
        if not update_data:
            return error_response("No valid fields to update", 400)
        
        users_collection = get_collection('users')
        result = users_collection.update_one(
            {'_id': ObjectId(user_data['sub'])},
            {'$set': update_data}
        )
        
        if result.matched_count == 0:
            return error_response("User not found", 404)
        
        # Get updated user
        user = users_collection.find_one({'_id': ObjectId(user_data['sub'])})
        
        return json_response({
            'userId': str(user['_id']),
            'email': user['email'],
            'name': user['name'],
            'phone': user.get('phone', '')
        }, 200, "Profile updated successfully")
    
    except Exception as e:
        return error_response(f"Failed to update profile: {str(e)}", 500)

def handle_get_user(user_id: str) -> tuple:
    """Get user by ID (admin only)."""
    try:
        if not validate_object_id(user_id):
            return error_response("Invalid user ID", 400)
        
        users_collection = get_collection('users')
        user = users_collection.find_one({'_id': ObjectId(user_id)})
        
        if not user:
            return error_response("User not found", 404)
        
        return json_response({
            'userId': str(user['_id']),
            'email': user['email'],
            'name': user['name'],
            'role': user.get('role', 'user'),
            'createdAt': user.get('createdAt').isoformat() if 'createdAt' in user else None
        }, 200)
    
    except Exception as e:
        return error_response(f"Failed to get user: {str(e)}", 500)
