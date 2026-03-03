import mongoose from 'mongoose';

const venueSchema = new mongoose.Schema(
  {
    name: {
      type: String,
      required: true,
    },
    location: {
      type: String,
      required: true,
    },
    city: {
      type: String,
      required: true,
    },
    state: {
      type: String,
    },
    capacity: {
      type: Number,
      required: true,
    },
    pricePerPerson: {
      type: Number,
      required: true,
    },
    amenities: {
      type: [String],
      default: [],
    },
    description: {
      type: String,
    },
    imageUrl: {
      type: String,
    },
    rating: {
      type: Number,
      default: 0,
      min: 0,
      max: 5,
    },
    reviews: {
      type: Number,
      default: 0,
    },
    isAvailable: {
      type: Boolean,
      default: true,
    },
  },
  { timestamps: true }
);

// Index for search queries
venueSchema.index({ name: 'text', location: 'text', city: 'text' });
venueSchema.index({ city: 1 });

export default mongoose.models.Venue || mongoose.model('Venue', venueSchema);
