from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId
import re

class ValidationError(Exception):
    """Custom validation error."""
    pass

class User:
    """User model with validation."""
    
    ROLES = ['admin', 'user']
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate user data."""
        errors = {}
        
        # Email validation
        if 'email' in data:
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', data['email']):
                errors['email'] = 'Invalid email format'
        
        # Password validation
        if 'password' in data:
            if len(data['password']) < 6:
                errors['password'] = 'Password must be at least 6 characters'
        
        # Name validation
        if 'name' in data:
            if not data['name'] or len(data['name']) < 2:
                errors['name'] = 'Name must be at least 2 characters'
        
        # Phone validation
        if 'phone' in data and data['phone']:
            if not re.match(r'^\+?[\d\s\-()]{10,}$', data['phone']):
                errors['phone'] = 'Invalid phone number format'
        
        if errors:
            raise ValidationError(errors)
        
        return data
    
    @staticmethod
    def create_document(email: str, password_hash: str, name: str, phone: str = "", role: str = "user") -> Dict[str, Any]:
        """Create a user document."""
        return {
            'email': email,
            'password': password_hash,
            'name': name,
            'phone': phone,
            'role': role,
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }

class Venue:
    """Venue model with validation."""
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate venue data."""
        errors = {}
        
        if 'name' in data:
            if not data['name'] or len(data['name']) < 2:
                errors['name'] = 'Name must be at least 2 characters'
        
        if 'location' in data:
            if not data['location']:
                errors['location'] = 'Location is required'
        
        if 'capacity' in data:
            try:
                capacity = int(data['capacity'])
                if capacity <= 0:
                    errors['capacity'] = 'Capacity must be greater than 0'
            except (ValueError, TypeError):
                errors['capacity'] = 'Capacity must be a number'
        
        if 'pricePerHead' in data:
            try:
                price = float(data['pricePerHead'])
                if price < 0:
                    errors['pricePerHead'] = 'Price cannot be negative'
            except (ValueError, TypeError):
                errors['pricePerHead'] = 'Price must be a valid number'
        
        if errors:
            raise ValidationError(errors)
        
        return data
    
    @staticmethod
    def create_document(name: str, location: str, capacity: int, pricePerHead: float, 
                       amenities: List[str] = None, photos: List[str] = None) -> Dict[str, Any]:
        """Create a venue document."""
        return {
            'name': name,
            'location': location,
            'capacity': capacity,
            'pricePerHead': pricePerHead,
            'amenities': amenities or [],
            'photos': photos or [],
            'rating': 0,
            'reviews': 0,
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }

class Package:
    """Package model with validation."""
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate package data."""
        errors = {}
        
        if 'name' in data:
            if not data['name'] or len(data['name']) < 2:
                errors['name'] = 'Name must be at least 2 characters'
        
        if 'description' in data:
            if not data['description']:
                errors['description'] = 'Description is required'
        
        if 'price' in data:
            try:
                price = float(data['price'])
                if price < 0:
                    errors['price'] = 'Price cannot be negative'
            except (ValueError, TypeError):
                errors['price'] = 'Price must be a valid number'
        
        if errors:
            raise ValidationError(errors)
        
        return data
    
    @staticmethod
    def create_document(name: str, description: str, price: float, 
                       venueId: str, features: List[str] = None) -> Dict[str, Any]:
        """Create a package document."""
        return {
            'name': name,
            'description': description,
            'price': price,
            'venueId': ObjectId(venueId) if isinstance(venueId, str) else venueId,
            'features': features or [],
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }

class Booking:
    """Booking model with validation."""
    
    STATUSES = ['pending', 'confirmed', 'cancelled', 'completed']
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate booking data."""
        errors = {}
        
        if 'eventDate' in data:
            if not data['eventDate']:
                errors['eventDate'] = 'Event date is required'
        
        if 'guestCount' in data:
            try:
                count = int(data['guestCount'])
                if count <= 0:
                    errors['guestCount'] = 'Guest count must be greater than 0'
            except (ValueError, TypeError):
                errors['guestCount'] = 'Guest count must be a number'
        
        if errors:
            raise ValidationError(errors)
        
        return data
    
    @staticmethod
    def create_document(userId: str, venueId: str, packageId: str, 
                       eventDate: str, guestCount: int, 
                       totalPrice: float, notes: str = "") -> Dict[str, Any]:
        """Create a booking document."""
        return {
            'userId': ObjectId(userId) if isinstance(userId, str) else userId,
            'venueId': ObjectId(venueId) if isinstance(venueId, str) else venueId,
            'packageId': ObjectId(packageId) if isinstance(packageId, str) else packageId,
            'bookingReference': f"BK{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            'eventDate': eventDate,
            'guestCount': guestCount,
            'totalPrice': totalPrice,
            'notes': notes,
            'status': 'pending',
            'createdAt': datetime.utcnow(),
            'updatedAt': datetime.utcnow()
        }

class Contact:
    """Contact model with validation."""
    
    @staticmethod
    def validate(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate contact data."""
        errors = {}
        
        if 'name' in data:
            if not data['name'] or len(data['name']) < 2:
                errors['name'] = 'Name must be at least 2 characters'
        
        if 'email' in data:
            if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', data['email']):
                errors['email'] = 'Invalid email format'
        
        if 'message' in data:
            if not data['message'] or len(data['message']) < 10:
                errors['message'] = 'Message must be at least 10 characters'
        
        if errors:
            raise ValidationError(errors)
        
        return data
    
    @staticmethod
    def create_document(name: str, email: str, message: str, phone: str = "") -> Dict[str, Any]:
        """Create a contact message document."""
        return {
            'name': name,
            'email': email,
            'phone': phone,
            'message': message,
            'createdAt': datetime.utcnow(),
            'read': False
        }
