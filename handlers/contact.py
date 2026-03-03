from db import get_collection
from auth import extract_user_from_request
from models import Contact, ValidationError
from utils import json_response, error_response, parse_json_body, convert_object_id

def handle_submit_contact(body: str) -> tuple:
    """Submit a contact message."""
    try:
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        message = data.get('message', '').strip()
        phone = data.get('phone', '').strip()
        
        # Validate contact data
        try:
            Contact.validate({'name': name, 'email': email, 'message': message})
        except ValidationError as e:
            return error_response("Validation failed", 422, e.args[0])
        
        contact_doc = Contact.create_document(name, email, message, phone)
        
        contacts_collection = get_collection('contacts')
        result = contacts_collection.insert_one(contact_doc)
        
        return json_response({
            'messageId': str(result.inserted_id)
        }, 201, "Contact message submitted successfully")
    
    except Exception as e:
        return error_response(f"Failed to submit contact: {str(e)}", 500)

def handle_get_contacts(headers: dict) -> tuple:
    """Get all contact messages (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        contacts_collection = get_collection('contacts')
        contacts = list(contacts_collection.find({}))
        
        return json_response(convert_object_id(contacts), 200)
    
    except Exception as e:
        return error_response(f"Failed to get contacts: {str(e)}", 500)

def handle_mark_contact_read(headers: dict, contact_id: str) -> tuple:
    """Mark contact message as read (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        from bson import ObjectId
        contacts_collection = get_collection('contacts')
        result = contacts_collection.update_one(
            {'_id': ObjectId(contact_id)},
            {'$set': {'read': True}}
        )
        
        if result.matched_count == 0:
            return error_response("Contact message not found", 404)
        
        return json_response(None, 200, "Contact marked as read")
    
    except Exception as e:
        return error_response(f"Failed to mark contact read: {str(e)}", 500)
