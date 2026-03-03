import { connectDB } from '../lib/db.js';
import { verifyToken } from '../lib/authMiddleware.js';
import Package from '../models/Package.js';

export default async function handler(req, res) {
  await connectDB();

  const { id } = req.query;

  // GET all packages with pagination
  if (req.method === 'GET') {
    try {
      const { page = 1, limit = 10, venueId } = req.query;
      const skip = (page - 1) * limit;
      let query = { isActive: true };

      if (venueId) {
        query.venue = venueId;
      }

      const packages = await Package.find(query)
        .populate('venue', 'name city')
        .skip(skip)
        .limit(parseInt(limit))
        .sort({ createdAt: -1 });

      const total = await Package.countDocuments(query);

      return res.status(200).json({
        packages,
        pagination: {
          total,
          page: parseInt(page),
          limit: parseInt(limit),
          pages: Math.ceil(total / limit),
        },
      });
    } catch (error) {
      console.error('Get packages error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // POST create new package (admin only)
  if (req.method === 'POST') {
    try {
      const user = verifyToken(req);
      if (!user || user.role !== 'admin') {
        return res.status(403).json({ error: 'Admin access required' });
      }

      const {
        name,
        venue,
        description,
        price,
        duration,
        durationUnit,
        features,
        maxGuests,
        minGuests,
      } = req.body;

      if (!name || !venue || !price || !duration) {
        return res
          .status(400)
          .json({ error: 'Missing required fields' });
      }

      const packageData = new Package({
        name,
        venue,
        description,
        price,
        duration,
        durationUnit: durationUnit || 'hours',
        features: features || [],
        maxGuests,
        minGuests,
      });

      await packageData.save();
      await packageData.populate('venue', 'name city');

      return res.status(201).json({
        message: 'Package created successfully',
        package: packageData,
      });
    } catch (error) {
      console.error('Create package error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // PUT update package (admin only)
  if (req.method === 'PUT') {
    try {
      const user = verifyToken(req);
      if (!user || user.role !== 'admin') {
        return res.status(403).json({ error: 'Admin access required' });
      }

      if (!id) {
        return res.status(400).json({ error: 'Package ID required' });
      }

      const packageData = await Package.findByIdAndUpdate(id, req.body, {
        new: true,
      }).populate('venue', 'name city');

      if (!packageData) {
        return res.status(404).json({ error: 'Package not found' });
      }

      return res.status(200).json({
        message: 'Package updated successfully',
        package: packageData,
      });
    } catch (error) {
      console.error('Update package error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // DELETE package (admin only)
  if (req.method === 'DELETE') {
    try {
      const user = verifyToken(req);
      if (!user || user.role !== 'admin') {
        return res.status(403).json({ error: 'Admin access required' });
      }

      if (!id) {
        return res.status(400).json({ error: 'Package ID required' });
      }

      const packageData = await Package.findByIdAndDelete(id);
      if (!packageData) {
        return res.status(404).json({ error: 'Package not found' });
      }

      return res.status(200).json({ message: 'Package deleted successfully' });
    } catch (error) {
      console.error('Delete package error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  return res.status(405).json({ error: 'Method not allowed' });
}
