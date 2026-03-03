import { connectDB } from '../lib/db.js';
import { verifyToken } from '../lib/authMiddleware.js';
import Booking from '../models/Booking.js';
import Venue from '../models/Venue.js';

export default async function handler(req, res) {
  await connectDB();

  const { id } = req.query;

  // GET bookings
  if (req.method === 'GET') {
    try {
      const user = verifyToken(req);
      if (!user) {
        return res.status(401).json({ error: 'Unauthorized' });
      }

      // Admin gets all bookings
      if (user.role === 'admin') {
        const { page = 1, limit = 10, status } = req.query;
        const skip = (page - 1) * limit;
        let query = {};

        if (status) {
          query.status = status;
        }

        const bookings = await Booking.find(query)
          .populate('user', 'firstName lastName email')
          .populate('venue', 'name city')
          .skip(skip)
          .limit(parseInt(limit))
          .sort({ createdAt: -1 });

        const total = await Booking.countDocuments(query);

        return res.status(200).json({
          bookings,
          pagination: {
            total,
            page: parseInt(page),
            limit: parseInt(limit),
            pages: Math.ceil(total / limit),
          },
        });
      }

      // Users get their own bookings
      const userBookings = await Booking.find({ user: user._id })
        .populate('venue', 'name city')
        .populate('package', 'name price')
        .sort({ createdAt: -1 });

      return res.status(200).json(userBookings);
    } catch (error) {
      console.error('Get bookings error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // POST create new booking
  if (req.method === 'POST') {
    try {
      const user = verifyToken(req);
      if (!user) {
        return res.status(401).json({ error: 'Unauthorized' });
      }

      const {
        venue,
        package: packageId,
        eventDate,
        eventTime,
        numberOfGuests,
        totalPrice,
        specialRequests,
      } = req.body;

      if (!venue || !eventDate || !eventTime || !numberOfGuests || !totalPrice) {
        return res
          .status(400)
          .json({ error: 'Missing required fields' });
      }

      const venueExists = await Venue.findById(venue);
      if (!venueExists) {
        return res.status(404).json({ error: 'Venue not found' });
      }

      const booking = new Booking({
        user: user._id,
        venue,
        package: packageId,
        eventDate: new Date(eventDate),
        eventTime,
        numberOfGuests,
        totalPrice,
        specialRequests,
      });

      await booking.save();
      await booking.populate('venue', 'name city');

      return res.status(201).json({
        message: 'Booking created successfully',
        booking,
      });
    } catch (error) {
      console.error('Create booking error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // PUT update booking status (admin only)
  if (req.method === 'PUT') {
    try {
      const user = verifyToken(req);
      if (!user || user.role !== 'admin') {
        return res.status(403).json({ error: 'Admin access required' });
      }

      if (!id) {
        return res.status(400).json({ error: 'Booking ID required' });
      }

      const { status, paymentStatus } = req.body;
      const updateData = {};

      if (status) updateData.status = status;
      if (paymentStatus) updateData.paymentStatus = paymentStatus;

      const booking = await Booking.findByIdAndUpdate(id, updateData, {
        new: true,
      })
        .populate('user', 'firstName lastName email')
        .populate('venue', 'name city');

      if (!booking) {
        return res.status(404).json({ error: 'Booking not found' });
      }

      return res.status(200).json({
        message: 'Booking updated successfully',
        booking,
      });
    } catch (error) {
      console.error('Update booking error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // DELETE booking
  if (req.method === 'DELETE') {
    try {
      const user = verifyToken(req);
      if (!user) {
        return res.status(401).json({ error: 'Unauthorized' });
      }

      if (!id) {
        return res.status(400).json({ error: 'Booking ID required' });
      }

      const booking = await Booking.findById(id);
      if (!booking) {
        return res.status(404).json({ error: 'Booking not found' });
      }

      if (booking.user.toString() !== user._id && user.role !== 'admin') {
        return res.status(403).json({ error: 'Unauthorized' });
      }

      await Booking.findByIdAndDelete(id);

      return res.status(200).json({ message: 'Booking deleted successfully' });
    } catch (error) {
      console.error('Delete booking error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  return res.status(405).json({ error: 'Method not allowed' });
}
