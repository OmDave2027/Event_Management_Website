import { connectDB } from '../lib/db.js';
import { requireAuth } from '../lib/authMiddleware.js';
import User from '../models/User.js';

async function handler(req, res) {
  await connectDB();

  const { id } = req.query;

  if (req.method === 'GET') {
    try {
      if (!id) {
        return res.status(400).json({ error: 'User ID required' });
      }

      const user = await User.findById(id).select('-password');
      if (!user) {
        return res.status(404).json({ error: 'User not found' });
      }

      return res.status(200).json(user);
    } catch (error) {
      console.error('Get user error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  if (req.method === 'PUT') {
    try {
      if (!id) {
        return res.status(400).json({ error: 'User ID required' });
      }

      if (req.user._id !== id && req.user.role !== 'admin') {
        return res.status(403).json({ error: 'Unauthorized' });
      }

      const { firstName, lastName, phone } = req.body;
      const updateData = {};

      if (firstName) updateData.firstName = firstName;
      if (lastName) updateData.lastName = lastName;
      if (phone) updateData.phone = phone;

      const user = await User.findByIdAndUpdate(id, updateData, {
        new: true,
      }).select('-password');

      if (!user) {
        return res.status(404).json({ error: 'User not found' });
      }

      return res.status(200).json({
        message: 'User updated successfully',
        user,
      });
    } catch (error) {
      console.error('Update user error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  if (req.method === 'DELETE') {
    try {
      if (!id) {
        return res.status(400).json({ error: 'User ID required' });
      }

      if (req.user._id !== id && req.user.role !== 'admin') {
        return res.status(403).json({ error: 'Unauthorized' });
      }

      const user = await User.findByIdAndDelete(id);
      if (!user) {
        return res.status(404).json({ error: 'User not found' });
      }

      return res.status(200).json({ message: 'User deleted successfully' });
    } catch (error) {
      console.error('Delete user error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  return res.status(405).json({ error: 'Method not allowed' });
}

export default requireAuth(handler);
