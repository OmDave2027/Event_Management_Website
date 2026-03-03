# Event Management Backend - Deployment Guide

## Overview
This guide covers how to deploy the Event Management backend to Vercel and set up the MongoDB database.

## Prerequisites
- Vercel account (free tier available at vercel.com)
- MongoDB Atlas account (free tier available at mongodb.com/cloud/atlas)
- Node.js 18+ installed locally
- Git repository with this code

## Step 1: Set Up MongoDB Atlas

### Create a MongoDB Cluster
1. Go to [MongoDB Atlas](https://mongodb.com/cloud/atlas)
2. Sign up or log in
3. Click "Create" to build a new cluster
4. Choose "Free" tier (M0)
5. Select your preferred region
6. Click "Create Cluster"

### Create Database User
1. In the left sidebar, go to "Security" → "Database Access"
2. Click "Add New Database User"
3. Choose "Password" authentication
4. Create a username and secure password (save these!)
5. Ensure user has "Read and write to any database" permission
6. Click "Add User"

### Get Connection String
1. Go to "Deployment" → "Database"
2. Click "Connect" on your cluster
3. Select "Drivers"
4. Copy the connection string (it will look like: `mongodb+srv://username:password@cluster.mongodb.net/`)
5. Replace `<username>` and `<password>` with your actual credentials
6. Add `/dreamevents` at the end (or your desired database name)

Example:
```
mongodb+srv://admin:securepassword@cluster-name.mongodb.net/dreamevents
```

### Whitelist IP Addresses
1. Go to "Security" → "Network Access"
2. Click "Add IP Address"
3. For development: Add your local machine IP
4. For production: Click "Allow access from anywhere" (0.0.0.0/0)

## Step 2: Deploy to Vercel

### Option A: Using Vercel CLI (Recommended)
```bash
# Install Vercel CLI
npm install -g vercel

# Login to Vercel
vercel login

# Deploy from project directory
vercel

# Follow prompts to complete deployment
```

### Option B: Connect GitHub Repository
1. Push your code to GitHub
2. Go to [Vercel Dashboard](https://vercel.com/dashboard)
3. Click "Add New Project"
4. Select your GitHub repository
5. Configure build settings:
   - Build Command: `npm run build:css`
   - Output Directory: `.`
6. Click "Deploy"

## Step 3: Set Environment Variables

### In Vercel Dashboard
1. Go to your project settings
2. Navigate to "Environment Variables"
3. Add the following variables:

```
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/dreamevents
JWT_SECRET=your-very-secure-secret-key-here-change-this
JWT_EXPIRY=7d
NODE_ENV=production
```

### Local Development
1. Create a `.env.local` file in the project root:
```bash
MONGODB_URI=your_local_mongodb_url
JWT_SECRET=your_test_secret_key
JWT_EXPIRY=7d
NODE_ENV=development
```

2. Never commit `.env.local` to git (it's in .gitignore)

## Step 4: Verify Deployment

### Check Deployment Status
1. Visit your Vercel project dashboard
2. Check the latest deployment status
3. View deployment logs if needed

### Test API Endpoints
```bash
# Example: Test registration
curl -X POST https://your-app.vercel.app/api/auth \
  -H "Content-Type: application/json" \
  -d '{
    "action": "register",
    "email": "test@example.com",
    "password": "password123",
    "firstName": "John",
    "lastName": "Doe"
  }'
```

## API Documentation

### Authentication Endpoints

#### POST /api/auth
Register or login users

**Register:**
```json
{
  "action": "register",
  "email": "user@example.com",
  "password": "password123",
  "firstName": "John",
  "lastName": "Doe"
}
```

**Login:**
```json
{
  "action": "login",
  "email": "user@example.com",
  "password": "password123"
}
```

Response includes JWT token - use in Authorization header as: `Bearer <token>`

### Venues Endpoints

#### GET /api/venues
Get all venues with pagination and search

**Query Parameters:**
- `page` (default: 1)
- `limit` (default: 10)
- `search` - Search by name, location, or city
- `city` - Filter by city

#### POST /api/venues (Admin only)
Create a new venue

**Required Fields:**
- name, location, city, capacity, pricePerPerson

#### PUT /api/venues/:id (Admin only)
Update venue details

#### DELETE /api/venues/:id (Admin only)
Delete a venue

### Packages Endpoints

#### GET /api/packages
Get all active packages

**Query Parameters:**
- `page` (default: 1)
- `limit` (default: 10)
- `venueId` - Filter by venue

#### POST /api/packages (Admin only)
Create a new package

**Required Fields:**
- name, venue, price, duration

#### PUT /api/packages/:id (Admin only)
Update package details

#### DELETE /api/packages/:id (Admin only)
Delete a package

### Bookings Endpoints

#### GET /api/bookings (Authenticated)
Get user's bookings or all bookings (if admin)

#### POST /api/bookings (Authenticated)
Create a new booking

**Required Fields:**
- venue, eventDate, eventTime, numberOfGuests, totalPrice

#### PUT /api/bookings/:id (Admin only)
Update booking status

**Fields:**
- status (pending, confirmed, cancelled, completed)
- paymentStatus (unpaid, partial, paid)

#### DELETE /api/bookings/:id (Authenticated)
Cancel a booking

### Users Endpoints

#### GET /api/users/:id (Authenticated)
Get user profile

#### PUT /api/users/:id (Authenticated)
Update user profile

**Fields:**
- firstName, lastName, phone

#### DELETE /api/users/:id (Authenticated)
Delete user account

### Contact Endpoints

#### POST /api/contact
Submit a contact form

**Required Fields:**
- name, email, subject, message

**Optional:**
- phone

## Troubleshooting

### MongoDB Connection Issues
- Verify connection string is correct
- Check IP whitelist includes your server
- Ensure database user password is correct
- Check NODE_ENV variable is set

### JWT Token Errors
- Verify JWT_SECRET is set in environment
- Ensure token includes "Bearer " prefix in Authorization header
- Check token hasn't expired (default 7 days)

### 404 Errors on API Routes
- Verify vercel.json routing configuration
- Check file names match route structure
- Ensure files are in `/api` directory

### CORS Issues
- If frontend is on different domain, update API routes to include CORS headers
- Add this to api functions: `res.setHeader('Access-Control-Allow-Origin', '*');`

## Production Checklist
- [ ] Change JWT_SECRET to a strong random string
- [ ] Set NODE_ENV to "production"
- [ ] Review all environment variables
- [ ] Enable MongoDB IP whitelist (don't use 0.0.0.0/0)
- [ ] Test all endpoints in production
- [ ] Set up monitoring/logging
- [ ] Back up MongoDB data regularly
- [ ] Review security middleware in auth functions

## Local Development

### Install Dependencies
```bash
npm install
```

### Run CSS Build
```bash
npm run watch:css
```

### Test API Locally
```bash
# You can use Postman or curl to test endpoints
# Make sure MongoDB is running and .env.local is configured
```

## Support
For issues or questions:
1. Check MongoDB Atlas documentation: https://docs.atlas.mongodb.com
2. Check Vercel documentation: https://vercel.com/docs
3. Review API error responses for specific error messages
