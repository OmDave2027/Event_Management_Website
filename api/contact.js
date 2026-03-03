import { connectDB } from '../lib/db.js';
import Contact from '../models/Contact.js';

export default async function handler(req, res) {
  await connectDB();

  // GET all contact messages (for admin)
  if (req.method === 'GET') {
    try {
      const messages = await Contact.find().sort({ createdAt: -1 });
      return res.status(200).json(messages);
    } catch (error) {
      console.error('Get contact messages error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  // POST save contact message
  if (req.method === 'POST') {
    try {
      const { name, email, phone, subject, message } = req.body;

      if (!name || !email || !subject || !message) {
        return res
          .status(400)
          .json({ error: 'Missing required fields' });
      }

      const contact = new Contact({
        name,
        email,
        phone,
        subject,
        message,
      });

      await contact.save();

      return res.status(201).json({
        message: 'Message received. We will contact you soon.',
        contactId: contact._id,
      });
    } catch (error) {
      console.error('Create contact message error:', error);
      return res.status(500).json({ error: 'Server error' });
    }
  }

  return res.status(405).json({ error: 'Method not allowed' });
}
