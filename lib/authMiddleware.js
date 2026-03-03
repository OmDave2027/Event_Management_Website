import jwt from 'jsonwebtoken';

export function verifyToken(req) {
  try {
    const token = req.headers.authorization?.split(' ')[1];

    if (!token) {
      return null;
    }

    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    return decoded;
  } catch (error) {
    return null;
  }
}

export function verifyAdminToken(req) {
  const user = verifyToken(req);
  if (!user || user.role !== 'admin') {
    return null;
  }
  return user;
}

export function requireAuth(handler) {
  return async (req, res) => {
    const user = verifyToken(req);
    if (!user) {
      return res.status(401).json({ error: 'Unauthorized' });
    }
    req.user = user;
    return handler(req, res);
  };
}

export function requireAdmin(handler) {
  return async (req, res) => {
    const user = verifyAdminToken(req);
    if (!user) {
      return res.status(403).json({ error: 'Forbidden: Admin access required' });
    }
    req.user = user;
    return handler(req, res);
  };
}
