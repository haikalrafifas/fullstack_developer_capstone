/**
 * Cars Dealership REST API (Express + MongoDB/Mongoose).
 *
 * When MONGODB_URI is configured (e.g. via docker-compose or Code Engine),
 * data is stored in MongoDB through Mongoose. Otherwise a seeded in-memory
 * repository backed by data/*.json is used so the API also runs locally
 * without Docker.
 */

const express = require('express');
const cors = require('cors');
const fs = require('fs');
const path = require('path');
const mongoose = require('mongoose');

const app = express();
const port = Number(process.env.PORT || 3030);
const dataDir = path.join(__dirname, 'data');

const loadJson = (filename, key) =>
  JSON.parse(fs.readFileSync(path.join(dataDir, filename), 'utf8'))[key];

const seededReviews = loadJson('reviews.json', 'reviews');
const seededDealerships = loadJson('dealerships.json', 'dealerships');
const seededCars = loadJson('car_records.json', 'cars');

const Reviews = require('./review');
const Dealerships = require('./dealership');

function createStore(mode) {
  return {
    mode,
    async listDealerships() {
      if (mode === 'mongo') return Dealerships.find().sort({ id: 1 });
      return [...seededDealerships];
    },
    async listDealershipsByState(state) {
      if (mode === 'mongo') {
        return Dealerships.find({
          $or: [
            { state: new RegExp(`^${escapeRegex(state)}$`, 'i') },
            { st: new RegExp(`^${escapeRegex(state)}$`, 'i') },
          ],
        }).sort({ id: 1 });
      }
      return seededDealerships.filter(
        (d) => d.state.toLowerCase() === state.toLowerCase() ||
               (d.st || '').toLowerCase() === state.toLowerCase()
      );
    },
    async findDealership(id) {
      const numericId = Number(id);
      if (mode === 'mongo') return Dealerships.find({ id: numericId });
      return seededDealerships.filter((d) => d.id === numericId);
    },
    async listAllReviews() {
      if (mode === 'mongo') return Reviews.find().sort({ id: 1 });
      return [...seededReviews];
    },
    async listReviews(dealerId) {
      const numericId = Number(dealerId);
      if (mode === 'mongo') return Reviews.find({ dealership: numericId }).sort({ id: 1 });
      return seededReviews.filter((r) => r.dealership === numericId);
    },
    async insertReview(data) {
      if (mode === 'mongo') {
        const documents = await Reviews.find().sort({ id: -1 }).limit(1);
        const newId = documents.length ? documents[0].id + 1 : 1;
        const review = new Reviews({ ...data, id: newId });
        return review.save();
      }
      const newId = seededReviews.reduce((max, r) => Math.max(max, r.id), 0) + 1;
      const review = {
        id: newId,
        name: String(data.name),
        dealership: Number(data.dealership),
        review: String(data.review),
        purchase: Boolean(data.purchase),
        purchase_date: String(data.purchase_date || ''),
        car_make: String(data.car_make || ''),
        car_model: String(data.car_model || ''),
        car_year: Number(data.car_year),
      };
      seededReviews.push(review);
      return review;
    },
    async listCarMakes() {
      const pairs = new Map();
      for (const car of seededCars) {
        if (!pairs.has(car.make)) pairs.set(car.make, new Set());
        pairs.get(car.make).add(car.model);
      }
      return Array.from(pairs, ([make, models]) => ({
        make,
        models: Array.from(models).sort(),
      }));
    },
  };
}

function escapeRegex(value) {
  return String(value).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

async function start() {
  let store;
  const mongoUri = process.env.MONGODB_URI;
  if (mongoUri) {
    try {
      await mongoose.connect(mongoUri, {
        dbName: process.env.MONGODB_DB || 'dealershipsDB',
        serverSelectionTimeoutMS: 5000,
      });
      await Promise.all([
        Reviews.deleteMany({}),
        Dealerships.deleteMany({}),
      ]);
      await Promise.all([
        Reviews.insertMany(seededReviews),
        Dealerships.insertMany(seededDealerships),
      ]);
      store = createStore('mongo');
      console.log('Connected to MongoDB via Mongoose');
    } catch (error) {
      console.error('MongoDB unavailable, falling back to JSON store:', error.message);
      store = createStore('json');
    }
  } else {
    store = createStore('json');
    console.log('MONGODB_URI not set; using seeded JSON store');
  }

  app.use(cors());
  app.use(express.json());
  app.use(express.urlencoded({ extended: false }));

  app.get('/', (req, res) => res.send('Welcome to the Cars Dealership Mongoose API'));

  app.get('/fetchReviews', async (req, res) => {
    try {
      res.json(await store.listAllReviews());
    } catch (error) {
      res.status(500).json({ error: 'Error fetching documents' });
    }
  });

  app.get('/fetchReviews/dealer/:id', async (req, res) => {
    res.json(await store.listReviews(req.params.id));
  });

  app.get('/fetchDealers', async (req, res) => {
    res.json(await store.listDealerships());
  });

  app.get('/fetchDealers/:state', async (req, res) => {
    res.json(await store.listDealershipsByState(req.params.state));
  });

  app.get('/fetchDealer/:id', async (req, res) => {
    res.json(await store.findDealership(req.params.id));
  });

  app.get('/getcarmakes', async (req, res) => {
    res.json(await store.listCarMakes());
  });

  app.post('/insert_review', async (req, res) => {
    try {
      const data = typeof req.body === 'string' ? JSON.parse(req.body) : req.body;
      for (const field of ['name', 'dealership', 'review', 'car_year']) {
        if (data[field] === undefined || data[field] === '') {
          return res.status(400).json({ error: `Missing required field: ${field}` });
        }
      }
      const saved = await store.insertReview(data);
      res.status(201).json(saved);
    } catch (error) {
      console.error(error);
      res.status(500).json({ error: 'Error inserting review' });
    }
  });

  app.listen(port, () => {
    console.log(`Server is running on http://localhost:${port} (store: ${store.mode})`);
  });
}

start();
