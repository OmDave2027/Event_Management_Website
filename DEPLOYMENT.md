# Event Management Website - Python Backend Deployment Guide

## Project Overview

This is a pure Python MongoDB-backed REST API for an Event Management website built without any framework. The backend uses:
- **Python 3.11** - Core language
- **MongoDB** - Database
- **PyJWT** - JSON Web Token authentication
- **bcrypt** - Password hashing
- **Vercel** - Hosting platform

## Prerequisites

Before deploying, ensure you have:
1. A MongoDB Atlas account (free tier available)
2. A Vercel account
3. Git repository connected to Vercel
4. Python 3.11+ installed locally

## Local Development Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:
```
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB=event_management
JWT_SECRET=your-super-secret-key-at-least-32-characters-long
```

### 3. Test Locally

Run a simple test:
```bash
python -c "from db import get_db; db = get_db(); print('Connected to MongoDB:', db.name)"
```

## MongoDB Atlas Setup

### Step 1: Create a Cluster

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Sign up or log in
3. Create a new project
4. Build a Database (free M0 cluster)
5. Select your preferred region
6. Wait for cluster to be deployed (typically 2-5 minutes)

### Step 2: Create Database User

1. Go to Database Access in the left sidebar
2. Create Database User
3. Username: `event_admin`
4. Password: Generate a strong password
5. Database User Privileges: `readWriteAnyDatabase`
6. Add User

### Step 3: Whitelist IP Address

1. Go to Network Access
2. Click "Add IP Address"
3. For development: Add your IP address
4. For production on Vercel: Add `0.0.0.0/0` (allow all IPs) - note: this is less secure but necessary for serverless

### Step 4: Get Connection String

1. Click "Clusters" in the left sidebar
2. Click "Connect" on your cluster
3. Select "Drivers" connection method
4. Copy the connection string
5. Replace `<username>` and `<password>` with your database user credentials
6. Replace `<dbname>` with `event_management`

Example:
```
mongodb+srv://event_admin:your_password@cluster0.xxxxx.mongodb.net/event_management?retryWrites=true&w=majority
```

## Vercel Deployment

### Step 1: Connect Git Repository

1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Click "Add New Project"
3. Select your GitHub repository
4. Configure project settings:
   - Framework: Other (custom)
   - Build Command: `pip install -r requirements.txt`
   - Output Directory: `.`

### Step 2: Add Environment Variables

1. In Vercel dashboard, go to Settings → Environment Variables
2. Add the following variables:
   - `MONGODB_URI`: Your MongoDB connection string
   - `MONGODB_DB`: `event_management`
   - `JWT_SECRET`: Your JWT secret (at least 32 characters)

### Step 3: Deploy

1. Click "Deploy"
2. Wait for deployment to complete
3. Your API will be available at: `https://your-project-name.vercel.app/api`

## API Endpoints

### Authentication

#### Register User
```
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123",
  "name": "John Doe",
  "phone": "+1234567890"
}

Response: 201 Created
{
  "status": "success",
  "statusCode": 201,
  "data": {
    "userId": "507f1f77bcf86cd799439011",
    "email": "user@example.com",
    "name": "John Doe",
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

#### Login User
```
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}

Response: 200 OK
{
  "status": "success",
  "data": {
    "userId": "507f1f77bcf86cd799439011",
    "email": "user@example.com",
    "name": "John Doe",
    "role": "user",
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

### Users

#### Get Current User Profile
```
GET /api/users/profile
Authorization: Bearer YOUR_JWT_TOKEN

Response: 200 OK
{
  "status": "success",
  "data": {
    "userId": "507f1f77bcf86cd799439011",
    "email": "user@example.com",
    "name": "John Doe",
    "phone": "+1234567890",
    "role": "user"
  }
}
```

#### Update User Profile
```
PUT /api/users/profile
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json

{
  "name": "Jane Doe",
  "phone": "+0987654321"
}

Response: 200 OK
```

### Venues

#### Get All Venues
```
GET /api/venues?page=1&limit=10&location=New%20York

Response: 200 OK
{
  "status": "success",
  "data": {
    "venues": [...],
    "pagination": {...}
  }
}
```

#### Create Venue (Admin Only)
```
POST /api/venues
Authorization: Bearer YOUR_ADMIN_TOKEN
Content-Type: application/json

{
  "name": "Grand Ballroom",
  "location": "New York, NY",
  "capacity": 500,
  "pricePerHead": 150.00,
  "amenities": ["WiFi", "Parking"],
  "photos": []
}

Response: 201 Created
```

#### Get Venue Details
```
GET /api/venues/507f1f77bcf86cd799439011

Response: 200 OK
```

#### Update Venue (Admin Only)
```
PUT /api/venues/507f1f77bcf86cd799439011
Authorization: Bearer YOUR_ADMIN_TOKEN
Content-Type: application/json

{
  "capacity": 600,
  "pricePerHead": 175.00
}

Response: 200 OK
```

#### Delete Venue (Admin Only)
```
DELETE /api/venues/507f1f77bcf86cd799439011
Authorization: Bearer YOUR_ADMIN_TOKEN

Response: 200 OK
```

### Packages

#### Get Packages
```
GET /api/packages?venueId=507f1f77bcf86cd799439011

Response: 200 OK
```

#### Create Package (Admin Only)
```
POST /api/packages
Authorization: Bearer YOUR_ADMIN_TOKEN
Content-Type: application/json

{
  "name": "Gold Package",
  "description": "Premium event package",
  "price": 10000,
  "venueId": "507f1f77bcf86cd799439011",
  "features": ["Premium Decoration", "Catering", "DJ"]
}

Response: 201 Created
```

### Bookings

#### Get User Bookings
```
GET /api/bookings
Authorization: Bearer YOUR_JWT_TOKEN

Response: 200 OK
```

#### Create Booking
```
POST /api/bookings
Authorization: Bearer YOUR_JWT_TOKEN
Content-Type: application/json

{
  "venueId": "507f1f77bcf86cd799439011",
  "packageId": "507f1f77bcf86cd799439012",
  "eventDate": "2024-06-15",
  "guestCount": 150,
  "totalPrice": 15000,
  "notes": "Please arrange vegetarian options"
}

Response: 201 Created
```

#### Cancel Booking
```
DELETE /api/bookings/507f1f77bcf86cd799439013
Authorization: Bearer YOUR_JWT_TOKEN

Response: 200 OK
```

### Contact Messages

#### Submit Contact Message
```
POST /api/contact
Content-Type: application/json

{
  "name": "John Smith",
  "email": "john@example.com",
  "phone": "+1234567890",
  "message": "I would like to inquire about your wedding packages for June 2024."
}

Response: 201 Created
```

### Health Check

```
GET /api/health

Response: 200 OK
{"status": "ok"}
```

## Database Schema

### Users Collection
```javascript
{
  _id: ObjectId,
  email: String (unique),
  password: String (hashed with bcrypt),
  name: String,
  phone: String,
  role: String (admin, user),
  createdAt: Date,
  updatedAt: Date
}
```

### Venues Collection
```javascript
{
  _id: ObjectId,
  name: String,
  location: String,
  capacity: Number,
  pricePerHead: Number,
  amenities: [String],
  photos: [String],
  rating: Number,
  reviews: Number,
  createdAt: Date,
  updatedAt: Date
}
```

### Packages Collection
```javascript
{
  _id: ObjectId,
  name: String,
  description: String,
  price: Number,
  venueId: ObjectId (reference to Venues),
  features: [String],
  createdAt: Date,
  updatedAt: Date
}
```

### Bookings Collection
```javascript
{
  _id: ObjectId,
  userId: ObjectId (reference to Users),
  venueId: ObjectId (reference to Venues),
  packageId: ObjectId (reference to Packages),
  bookingReference: String (unique),
  eventDate: String,
  guestCount: Number,
  totalPrice: Number,
  notes: String,
  status: String (pending, confirmed, cancelled, completed),
  createdAt: Date,
  updatedAt: Date
}
```

### Contacts Collection
```javascript
{
  _id: ObjectId,
  name: String,
  email: String,
  phone: String,
  message: String,
  read: Boolean,
  createdAt: Date
}
```

## Troubleshooting

### MongoDB Connection Errors

**Error**: "Failed to connect to MongoDB"
- Verify `MONGODB_URI` is correct
- Check if whitelist includes your IP (or 0.0.0.0/0 for Vercel)
- Ensure database user credentials are correct

### JWT Token Errors

**Error**: "Unauthorized"
- Ensure `JWT_SECRET` is set in environment variables
- Check token format: `Authorization: Bearer <token>`
- Verify token hasn't expired

### Admin Access Errors

**Error**: "Admin access required"
- Ensure user has `role: "admin"` in the database
- Update user role in MongoDB directly:
  ```
  db.users.updateOne({email: "admin@example.com"}, {$set: {role: "admin"}})
  ```

## Production Checklist

- [ ] Change JWT_SECRET to a strong random string (min 32 chars)
- [ ] Verify MongoDB IP whitelist is properly configured
- [ ] Test all endpoints in production
- [ ] Monitor MongoDB performance
- [ ] Enable error logging
- [ ] Back up MongoDB data regularly
- [ ] Set up automated monitoring alerts

## Performance Tips

1. **Index frequently queried fields** - Already indexed in models
2. **Use pagination** - Always paginate venue listings
3. **Cache responses** - Implement caching on frontend
4. **Monitor database** - Check MongoDB Atlas metrics

## Security Best Practices

1. **Never commit `.env` file** - Keep secrets out of version control
2. **Change JWT_SECRET** - Use a unique, strong secret (minimum 32 characters)
3. **Use HTTPS** - Vercel provides free HTTPS
4. **Whitelist IPs carefully** - For production, consider VPN or private networks
5. **Regular backups** - MongoDB Atlas provides automated backups
6. **Monitor access** - Review logs regularly

## Additional Resources

- [MongoDB Atlas Documentation](https://docs.atlas.mongodb.com/)
- [Vercel Python Support](https://vercel.com/docs/functions/serverless-functions/python)
- [PyJWT Documentation](https://pyjwt.readthedocs.io/)
- [bcrypt Documentation](https://github.com/pyca/bcrypt)

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review MongoDB Atlas logs
3. Check Vercel deployment logs
4. Verify environment variables are correctly set
