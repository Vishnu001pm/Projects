// Guestbook - a small 2-tier web app (Express + MongoDB).
// Serves the front end from ./public and a JSON API.
// Configuration lives in settings.js. Logs go to stdout.

const path = require("path");
const express = require("express");
const { MongoClient, ObjectId } = require("mongodb");
const settings = require("./settings");

function log(level, message) {
  console.log(`${new Date().toISOString()} ${level} ${message}`);
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

let client;
let entries;

async function connectWithRetry() {
  const { host, port, db } = settings.MONGO;
  for (let attempt = 1; attempt <= settings.DB_CONNECT_RETRIES; attempt++) {
    try {
      client = new MongoClient(settings.MONGO_URI, { serverSelectionTimeoutMS: 3000 });
      await client.connect();
      await client.db(db).command({ ping: 1 });
      entries = client.db(db).collection("entries");
      log("INFO", `Connected to database at ${host}:${port}`);
      return;
    } catch (err) {
      log(
        "WARN",
        `Database not ready (attempt ${attempt}/${settings.DB_CONNECT_RETRIES}) at ${host}:${port} - ${err.message}`
      );
      if (client) await client.close().catch(() => {});
      await sleep(settings.DB_CONNECT_DELAY_MS);
    }
  }
  log("ERROR", `Giving up: database unreachable at ${host}:${port}`);
  process.exit(1);
}

function serialize(doc) {
  return {
    id: doc._id.toString(),
    name: doc.name,
    created_at: doc.created_at.toISOString(),
  };
}

// Lets async route handlers pass errors to the error middleware.
const wrap = (fn) => (req, res, next) => fn(req, res, next).catch(next);

const app = express();
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

app.get(
  "/health",
  wrap(async (req, res) => {
    try {
      await client.db(settings.MONGO.db).command({ ping: 1 });
      res.json({ status: "ok", database: "up" });
    } catch (err) {
      log("ERROR", `Health check failed: ${err.message}`);
      res.status(503).json({ status: "unhealthy", database: "down" });
    }
  })
);

app.get(
  "/api/entries",
  wrap(async (req, res) => {
    const docs = await entries.find().sort({ _id: -1 }).toArray();
    res.json(docs.map(serialize));
  })
);

app.post(
  "/api/entries",
  wrap(async (req, res) => {
    const name = String((req.body || {}).name ?? "").trim();
    if (!name || name.length > 100) {
      return res.status(400).json({ error: "name is required (max 100 characters)" });
    }
    const doc = { name, created_at: new Date() };
    const result = await entries.insertOne(doc);
    doc._id = result.insertedId;
    log("INFO", `Entry created id=${doc._id}`);
    res.status(201).json(serialize(doc));
  })
);

app.delete(
  "/api/entries/:id",
  wrap(async (req, res) => {
    if (!ObjectId.isValid(req.params.id)) {
      return res.status(404).json({ error: "entry not found" });
    }
    const result = await entries.deleteOne({ _id: new ObjectId(req.params.id) });
    if (result.deletedCount === 0) {
      return res.status(404).json({ error: "entry not found" });
    }
    log("INFO", `Entry deleted id=${req.params.id}`);
    res.status(204).end();
  })
);

// Unknown routes
app.use((req, res) => res.status(404).json({ error: "not found" }));

// Errors
app.use((err, req, res, next) => {
  if (err.type === "entity.parse.failed") {
    return res.status(400).json({ error: "invalid JSON" });
  }
  log("ERROR", `Unhandled error: ${err.stack || err.message}`);
  res.status(500).json({ error: "internal server error" });
});

async function main() {
  await connectWithRetry();
  app.listen(settings.PORT, "0.0.0.0", () => {
    log("INFO", `Listening on port ${settings.PORT}`);
  });
}

main();
