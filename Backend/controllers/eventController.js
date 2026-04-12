const pool = require('../config/database');

// GET ALL EVENTS
exports.getAllEvents = async (req, res) => {
  try {
    const connection = await pool.getConnection();
    const [events] = await connection.query('SELECT * FROM events ORDER BY event_date ASC');
    connection.release();

    res.json({
      success: true,
      events
    });
  } catch (error) {
    console.error('Error fetching events:', error);
    res.status(500).json({
      success: false,
      message: 'Error fetching events'
    });
  }
};

// GET SINGLE EVENT
exports.getEventById = async (req, res) => {
  try {
    const { id } = req.params;
    const connection = await pool.getConnection();
    const [events] = await connection.query('SELECT * FROM events WHERE id = ?', [id]);
    connection.release();

    if (events.length === 0) {
      return res.status(404).json({
        success: false,
        message: 'Event not found'
      });
    }

    res.json({
      success: true,
      event: events[0]
    });
  } catch (error) {
    console.error('Error fetching event:', error);
    res.status(500).json({
      success: false,
      message: 'Error fetching event'
    });
  }
};

// REGISTER FOR EVENT
exports.registerEvent = async (req, res) => {
  try {
    const { id } = req.params;
    const userId = req.user.id;
    const { attendees = 1 } = req.body;

    const connection = await pool.getConnection();

    // Check if already registered
    const [existing] = await connection.query(
      'SELECT * FROM event_registrations WHERE user_id = ? AND event_id = ?',
      [userId, id]
    );

    if (existing.length > 0) {
      connection.release();
      return res.status(400).json({
        success: false,
        message: 'You are already registered for this event'
      });
    }

    // Register user
    const [result] = await connection.query(
      'INSERT INTO event_registrations (user_id, event_id, number_of_attendees) VALUES (?, ?, ?)',
      [userId, id, attendees]
    );

    connection.release();

    res.json({
      success: true,
      message: 'Registered successfully',
      registrationId: result.insertId
    });
  } catch (error) {
    console.error('Error registering event:', error);
    res.status(500).json({
      success: false,
      message: 'Error registering for event'
    });
  }
};

// CREATE EVENT (Admin only)
exports.createEvent = async (req, res) => {
  try {
    const { title, description, event_date, location, category, max_attendees, ticket_price, is_free } = req.body;
    const userId = req.user.id;

    if (!title || !event_date || !location) {
      return res.status(400).json({
        success: false,
        message: 'Please provide title, date, and location'
      });
    }

    const connection = await pool.getConnection();
    const [result] = await connection.query(
      'INSERT INTO events (title, description, event_date, location, category, max_attendees, ticket_price, is_free, organizer_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
      [title, description, event_date, location, category, max_attendees, ticket_price, is_free, userId]
    );
    connection.release();

    res.json({
      success: true,
      message: 'Event created successfully',
      eventId: result.insertId
    });
  } catch (error) {
    console.error('Error creating event:', error);
    res.status(500).json({
      success: false,
      message: 'Error creating event'
    });
  }
};
