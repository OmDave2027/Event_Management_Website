from db import get_collection
from auth import hash_password, verify_password, create_token
from models import User, ValidationError
from utils import json_response, error_response, parse_json_body
from bson import ObjectId

def handle_register(body: str) -> tuple:
    """Handle user registration."""
    try:
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        name = data.get('name', '').strip()
        phone = data.get('phone', '').strip()
        
        # Validate input
        try:
            User.validate({'email': email, 'password': password, 'name': name})
        except ValidationError as e:
            return error_response("Validation failed", 422, e.args[0])
        
        # Check if email already exists
        users_collection = get_collection('users')
        existing = users_collection.find_one({'email': email})
        if existing:
            return error_response("Email already exists", 409)
        
        # Create user
        password_hash = hash_password(password)
        user_doc = User.create_document(email, password_hash, name, phone)
        result = users_collection.insert_one(user_doc)
        
        # Create token
        token = create_token({'sub': str(result.inserted_id), 'email': email, 'role': 'user'})
        
        return json_response({
            'userId': str(result.inserted_id),
            'email': email,
            'name': name,
            'token': token
        }, 201, "User registered successfully")
    
    except Exception as e:
        return error_response(f"Registration failed: {str(e)}", 500)

def handle_login(body: str) -> tuple:
    """Handle user login."""
    try:
        data = parse_json_body(body)
        if not data:
            return error_response("Invalid JSON", 400)
        
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        if not email or not password:
            return error_response("Email and password are required", 400)
        
        # Find user
        users_collection = get_collection('users')
        user = users_collection.find_one({'email': email})
        
        if not user or not verify_password(password, user['password']):
            return error_response("Invalid credentials", 401)
        
        # Create token
        token = create_token({
            'sub': str(user['_id']),
            'email': user['email'],
            'role': user.get('role', 'user')
        })
        
        return json_response({
            'userId': str(user['_id']),
            'email': user['email'],
            'name': user['name'],
            'role': user.get('role', 'user'),
            'token': token
        }, 200, "Login successful")
    
    except Exception as e:
        return error_response(f"Login failed: {str(e)}", 500)
