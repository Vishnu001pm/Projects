// Application settings, read from environment variables.

const MONGO = {
  host: process.env.MONGO_HOST || "localhost",
  port: parseInt(process.env.MONGO_PORT || "27017", 10),
  db: process.env.MONGO_DB || "guestbookdb",
  user: process.env.MONGO_USER || "",
  password: process.env.MONGO_PASSWORD || "",
  authSource: process.env.MONGO_AUTH_SOURCE || "admin",
};

function buildMongoUri() {
  const creds = MONGO.user
    ? `${encodeURIComponent(MONGO.user)}:${encodeURIComponent(MONGO.password)}@`
    : "";
  const auth = MONGO.user ? `?authSource=${encodeURIComponent(MONGO.authSource)}` : "";
  return `mongodb://${creds}${MONGO.host}:${MONGO.port}/${MONGO.db}${auth}`;
}

module.exports = {
  PORT: parseInt(process.env.PORT || "3000", 10),
  MONGO,
  MONGO_URI: buildMongoUri(),

  // How long the app waits for the database at startup
  DB_CONNECT_RETRIES: parseInt(process.env.DB_CONNECT_RETRIES || "15", 10),
  DB_CONNECT_DELAY_MS: parseInt(process.env.DB_CONNECT_DELAY_MS || "2000", 10),
};
