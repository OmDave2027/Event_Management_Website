from db import get_collection
from auth import extract_user_from_request
from models import Booking, ValidationError
from utils import (json_response, error_response, parse_json_body, 
                   validate_object_id, convert_object_id)
from bson import ObjectId

def handle_get_user_bookings(headers: dict) -> tuple:
    """Get all bookings for current user."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data:
            return error_response("Unauthorized", 401)
        
        bookings_collection = get_collection('bookings')
        bookings = list(bookings_collection.find({'userId': ObjectId(user_data['sub'])}))
        
        return json_response(convert_object_id(bookings), 200)
    
    except Exception as e:
        return error_response(f"Failed to get bookings: {str(e)}", 500)

def handle_get_all_bookings(headers: dict) -> tuple:
    """Get all bookings (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        bookings_collection = get_collection('bookings')
        bookings = list(bookings_collection.find({}))
        
        return json_response(convert_object_id(bookings), 200)
    
    except Exception as e:
        return error_response(f"Failed to get bookings: {str(e)}", 500)

def handle_get_booking(booking_id: str, headers: dict = None) -> tuple:
    """Get booking by ID."""
    try:
        if not validate_object_id(booking_id):
            return error_response("Invalid booking ID", 400)
        
        bookings_collection = get_collection('bookings')
        booking = bookings_collection.find_one({'_id': ObjectId(booking_id)})
        
        if not booking:
            return error_response("Booking not found", 404)
        
        # Check authorization if headers provided
        if headers:
            user_data = extract_user_from_request(headers)
            if user_data:
                is_owner = str(booking['userId']) == user_data['sub']
                is_admin = user_data.get('role') == 'admin'
                if not (is_owner or is_admin):
                    return error_response("Not authorized to view this booking", 403)
        
        return json_response(convert_object_id(booking), 200)
    
    except Exception as e:
        return error_response(f"Failed to get booking: {str(e)}", 500)

def handle_create_booking(headers: dict, body: str) -> tuple:
    """Create a new booking."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data:
            return error_response("Unauthorized", 401)
        
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        # Validate booking data
        try:
            Booking.validate(data)
        except ValidationError as e:
            return error_response("Validation failed", 422, e.args[0])
        
        # Validate IDs
        for id_field in ['venueId', 'packageId']:
            if not validate_object_id(data.get(id_field, '')):
                return error_response(f"Invalid {id_field}", 400)
        
        booking_doc = Booking.create_document(
            user_data['sub'],
            data.get('venueId'),
            data.get('packageId'),
            data.get('eventDate'),
            int(data.get('guestCount', 0)),
            float(data.get('totalPrice', 0)),
            data.get('notes', '')
        )
        
        bookings_collection = get_collection('bookings')
        result = bookings_collection.insert_one(booking_doc)
        
        return json_response({
            'bookingId': str(result.inserted_id),
            'bookingReference': booking_doc['bookingReference']
        }, 201, "Booking created successfully")
    
    except Exception as e:
        return error_response(f"Failed to create booking: {str(e)}", 500)

def handle_update_booking_status(headers: dict, booking_id: str, body: str) -> tuple:
    """Update booking status (admin only)."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data or user_data.get('role') != 'admin':
            return error_response("Admin access required", 403)
        
        if not validate_object_id(booking_id):
            return error_response("Invalid booking ID", 400)
        
        data = parse_json_body(body)
        if not data or 'status' not in data:
            return error_response("Status is required", 400)
        
        status = data.get('status')
        if status not in Booking.STATUSES:
            return error_response(f"Invalid status. Must be one of: {', '.join(Booking.STATUSES)}", 400)
        
        bookings_collection = get_collection('bookings')
        result = bookings_collection.update_one(
            {'_id': ObjectId(booking_id)},
            {'$set': {'status': status}}
        )
        
        if result.matched_count == 0:
            return error_response("Booking not found", 404)
        
        return json_response(None, 200, f"Booking status updated to {status}")
    
    except Exception as e:
        return error_response(f"Failed to update booking: {str(e)}", 500)

def handle_cancel_booking(headers: dict, booking_id: str) -> tuple:
    """Cancel a booking."""
    try:
        user_data = extract_user_from_request(headers)
        if not user_data:
            return error_response("Unauthorized", 401)
        
        if not validate_object_id(booking_id):
            return error_response("Invalid booking ID", 400)
        
        bookings_collection = get_collection('bookings')
        booking = bookings_collection.find_one({'_id': ObjectId(booking_id)})
        
        if not booking:
            return error_response("Booking not found", 404)
        
        # Check authorization
        is_owner = str(booking['userId']) == user_data['sub']
        is_admin = user_data.get('role') == 'admin'
        if not (is_owner or is_admin):
            return error_response("Not authorized to cancel this booking", 403)
        
        if booking['status'] == 'cancelled':
            return error_response("Booking is already cancelled", 400)
        
        result = bookings_collection.update_one(
            {'_id': ObjectId(booking_id)},
            {'$set': {'status': 'cancelled'}}
        )
        
        return json_response(None, 200, "Booking cancelled successfully")
    
    except Exception as e:
        return error_response(f"Failed to cancel booking: {str(e)}", 500)
