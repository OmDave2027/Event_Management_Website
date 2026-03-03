import { connectDB } from '../lib/db.js';
import { requireAdmin, verifyToken } from '../lib/authMiddleware.js';
import Venue from '../models/Venue.js';

export default async function handler(req, res) {
  await connectDB();

  const { id } = req.query;

  // GET all venues with pagination and search
  if (req.method === 'GET') {
    try {
      const { page = 1, limit = 10, search, city } = req.query;
      const skip = (page - 1) * limit;
      let query = {};

      if (search) {
        query.$or = [
          { name: { $regex: search, $options: 'i' } },
          { location: { $regex: search, $options: 'i' } },
          { city: { $regex: search, $options: 'i' } },
        ];
      }

      if (city) {
        query.city = { $regex: city, $options: 'i' };
      }

      const venues = await Venue.find(query)
        .skip(skip)
        .limit(parseInt(limit))
        .sort({ createdAt: -1 });

      const total = await Venue.countDocuments(query);

      return res.status(200).json({
        venues,
        pagination: {
          total,
          page: parseInt(page),
          limit: parseInt(limit),
          pages: Math.ceil(total / limit),
        },
      });
    } catch (error) {
      console.error('Get venues error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // POST create new venue (admin only)
  if (req.method === 'POST') {
    try {
      const user = verifyToken(req);
      if (!user || user.role !== 'admin') {
        return res.status(403).json({ error: 'Admin access required' });
      }

      const {
        name,
        location,
        city,
        state,
        capacity,
        pricePerPerson,
        amenities,
        description,
        imageUrl,
      } = req.body;

      if (!name || !location || !city || !capacity || !pricePerPerson) {
        return res
          .status(400)
          .json({ error: 'Missing required fields' });
      }

      const venue = new Venue({
        name,
        location,
        city,
        state,
        capacity,
        pricePerPerson,
        amenities: amenities || [],
        description,
        imageUrl,
      });

      await venue.save();

      return res.status(201).json({
        message: 'Venue created successfully',
        venue,
      });
    } catch (error) {
      console.error('Create venue error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // PUT update venue (admin only)
  if (req.method === 'PUT') {
    try {
      const user = verifyToken(req);
      if (!user || user.role !== 'admin') {
        return res.status(403).json({ error: 'Admin access required' });
      }

      if (!id) {
        return res.status(400).json({ error: 'Venue ID required' });
      }

      const updateData = req.body;
      const venue = await Venue.findByIdAndUpdate(id, updateData, {
        new: true,
      });

      if (!venue) {
        return res.status(404).json({ error: 'Venue not found' });
      }

      return res.status(200).json({
        message: 'Venue updated successfully',
        venue,
      });
    } catch (error) {
      console.error('Update venue error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // DELETE venue (admin only)
  if (req.method === 'DELETE') {
    try {
      const user = verifyToken(req);
      if (!user || user.role !== 'admin') {
        return res.status(403).json({ error: 'Admin access required' });
      }

      if (!id) {
        return res.status(400).json({ error: 'Venue ID required' });
      }

      const venue = await Venue.findByIdAndDelete(id);
      if (!venue) {
        return res.status(404).json({ error: 'Venue not found' });
      }

      return res.status(200).json({ message: 'Venue deleted successfully' });
    } catch (error) {
      console.error('Delete venue error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  return res.status(405).json({ error: 'Method not allowed' });
}
