import os
from urllib.parse import urlparse, parse_qs
from handlers.auth import handle_register, handle_login
from handlers.users import handle_get_profile, handle_update_profile, handle_get_user
from handlers.venues import (handle_get_venues, handle_get_venue, handle_create_venue, 
                             handle_update_venue, handle_delete_venue)
from handlers.packages import (handle_get_packages, handle_get_package, handle_create_package, 
                               handle_update_package, handle_delete_package)
from handlers.bookings import (handle_get_user_bookings, handle_get_all_bookings, handle_get_booking, 
                               handle_create_booking, handle_update_booking_status, handle_cancel_booking)
from handlers.contact import handle_submit_contact, handle_get_contacts, handle_mark_contact_read
from utils import error_response

def parse_path_and_query(path: str) -> tuple:
    """Parse path and extract query string."""
    if '?' in path:
        path_part, query = path.split('?', 1)
        return path_part, query
    return path, ""

def application(environ, start_response):
    """WSGI application entry point."""
    try:
        method = environ.get('REQUEST_METHOD', 'GET')
        path = environ.get('PATH_INFO', '/')
        
        # Parse headers
        headers = {}
        for key, value in environ.items():
            if key.startswith('HTTP_'):
                header_name = key[5:].replace('_', '-').lower()
                headers[header_name] = value
        
        # Get request body
        try:
            content_length = int(environ.get('CONTENT_LENGTH', 0))
        except ValueError:
            content_length = 0
        
        body = environ['wsgi.input'].read(content_length).decode('utf-8') if content_length > 0 else ""
        
        # Parse path and query
        path_part, query_string = parse_path_and_query(path)
        
        # Route handling
        response = None
        
        # Authentication routes
        if path_part == '/api/auth/register' and method == 'POST':
            response = handle_register(body)
        
        elif path_part == '/api/auth/login' and method == 'POST':
            response = handle_login(body)
        
        # User routes
        elif path_part == '/api/users/profile' and method == 'GET':
            response = handle_get_profile(headers)
        
        elif path_part == '/api/users/profile' and method == 'PUT':
            response = handle_update_profile(headers, body)
        
        elif path_part.startswith('/api/users/') and method == 'GET':
            user_id = path_part.split('/')[-1]
            response = handle_get_user(user_id)
        
        # Venue routes
        elif path_part == '/api/venues' and method == 'GET':
            response = handle_get_venues(query_string)
        
        elif path_part == '/api/venues' and method == 'POST':
            response = handle_create_venue(headers, body)
        
        elif path_part.startswith('/api/venues/') and method == 'GET':
            venue_id = path_part.split('/')[-1]
            response = handle_get_venue(venue_id)
        
        elif path_part.startswith('/api/venues/') and method == 'PUT':
            venue_id = path_part.split('/')[-1]
            response = handle_update_venue(headers, venue_id, body)
        
        elif path_part.startswith('/api/venues/') and method == 'DELETE':
            venue_id = path_part.split('/')[-1]
            response = handle_delete_venue(headers, venue_id)
        
        # Package routes
        elif path_part == '/api/packages' and method == 'GET':
            venue_id = parse_qs(query_string).get('venueId', [''])[0]
            response = handle_get_packages(venue_id)
        
        elif path_part == '/api/packages' and method == 'POST':
            response = handle_create_package(headers, body)
        
        elif path_part.startswith('/api/packages/') and method == 'GET':
            package_id = path_part.split('/')[-1]
            response = handle_get_package(package_id)
        
        elif path_part.startswith('/api/packages/') and method == 'PUT':
            package_id = path_part.split('/')[-1]
            response = handle_update_package(headers, package_id, body)
        
        elif path_part.startswith('/api/packages/') and method == 'DELETE':
            package_id = path_part.split('/')[-1]
            response = handle_delete_package(headers, package_id)
        
        # Booking routes
        elif path_part == '/api/bookings' and method == 'GET':
            is_admin = 'admin' in query_string
            if is_admin:
                response = handle_get_all_bookings(headers)
            else:
                response = handle_get_user_bookings(headers)
        
        elif path_part == '/api/bookings' and method == 'POST':
            response = handle_create_booking(headers, body)
        
        elif path_part.startswith('/api/bookings/') and method == 'GET':
            booking_id = path_part.split('/')[-1]
            response = handle_get_booking(booking_id, headers)
        
        elif path_part.startswith('/api/bookings/') and 'status' in query_string and method == 'PUT':
            booking_id = path_part.split('/')[-1]
            response = handle_update_booking_status(headers, booking_id, body)
        
        elif path_part.startswith('/api/bookings/') and method == 'DELETE':
            booking_id = path_part.split('/')[-1]
            response = handle_cancel_booking(headers, booking_id)
        
        # Contact routes
        elif path_part == '/api/contact' and method == 'POST':
            response = handle_submit_contact(body)
        
        elif path_part == '/api/contact' and method == 'GET':
            response = handle_get_contacts(headers)
        
        elif path_part.startswith('/api/contact/') and method == 'PUT':
            contact_id = path_part.split('/')[-1]
            response = handle_mark_contact_read(headers, contact_id)
        
        # Health check
        elif path_part == '/api/health' and method == 'GET':
            response = ('{"status": "ok"}', 200, {'Content-Type': 'application/json'})
        
        # Not found
        else:
            response = error_response(f"Route not found: {path_part}", 404)
        
        # Send response
        body_str, status_code, response_headers = response
        status = f"{status_code} {'OK' if status_code < 400 else 'ERROR'}"
        
        start_response(status, [(k, v) for k, v in response_headers.items()])
        return [body_str.encode('utf-8')]
    
    except Exception as e:
        error_body, error_status, error_headers = error_response(f"Internal server error: {str(e)}", 500)
        start_response(f"{error_status} ERROR", [(k, v) for k, v in error_headers.items()])
        return [error_body.encode('utf-8')]
