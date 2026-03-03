import json
from typing import Dict, Any, Tuple, Optional
from bson import ObjectId
from models import ValidationError

class JSONEncoder(json.JSONEncoder):
    """Custom JSON encoder for MongoDB ObjectId and datetime."""
    def default(self, o):
        if isinstance(o, ObjectId):
            return str(o)
        from datetime import datetime
        if isinstance(o, datetime):
            return o.isoformat()
        return super().default(o)

def json_response(data: Any = None, status_code: int = 200, message: str = "") -> Tuple[str, int, Dict]:
    """Create a standardized JSON response."""
    response = {
        'status': 'success' if status_code < 400 else 'error',
        'statusCode': status_code,
        'data': data,
        'message': message
    }
    
    headers = {'Content-Type': 'application/json'}
    return json.dumps(response, cls=JSONEncoder), status_code, headers

def error_response(message: str, status_code: int = 400, errors: Dict = None) -> Tuple[str, int, Dict]:
    """Create an error JSON response."""
    response = {
        'status': 'error',
        'statusCode': status_code,
        'message': message,
    }
    
    if errors:
        response['errors'] = errors
    
    headers = {'Content-Type': 'application/json'}
    return json.dumps(response, cls=JSONEncoder), status_code, headers

def parse_json_body(body: str) -> Optional[Dict]:
    """Parse JSON body safely."""
    try:
        if not body:
            return {}
        return json.loads(body)
    except json.JSONDecodeError:
        return None

def get_pagination_params(query_string: str = "") -> Tuple[int, int]:
    """Extract pagination parameters from query string."""
    page = 1
    limit = 10
    
    if not query_string:
        return page, limit
    
    params = {}
    for param in query_string.split('&'):
        if '=' in param:
            key, value = param.split('=', 1)
            params[key] = value
    
    try:
        if 'page' in params:
            page = max(1, int(params['page']))
        if 'limit' in params:
            limit = min(100, max(1, int(params['limit'])))
    except ValueError:
        pass
    
    return page, limit

def get_skip_limit(page: int, limit: int) -> Tuple[int, int]:
    """Calculate skip and limit for database queries."""
    skip = (page - 1) * limit
    return skip, limit

def validate_object_id(id_str: str) -> bool:
    """Validate if string is a valid MongoDB ObjectId."""
    try:
        ObjectId(id_str)
        return True
    except:
        return False

def convert_object_id(obj: Any) -> Any:
    """Recursively convert ObjectId to string in dictionaries and lists."""
    if isinstance(obj, ObjectId):
        return str(obj)
    elif isinstance(obj, dict):
        return {k: convert_object_id(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_object_id(item) for item in obj]
    return obj
