// Where orders and volunteer sign-ups are saved.
// - Upstash Redis when its env vars are set (used on Vercel, where files written at runtime are lost).
// - Local JSON-lines files otherwise (for running on your own computer).
const fs = require("fs");
const path = require("path");

function fileStore(dir) {
  fs.mkdirSync(dir, { recursive: true });
  const ORDERS = path.join(dir, "orders.jsonl");
  const VOLS = path.join(dir, "volunteers.jsonl");
  const read = (f) => (fs.existsSync(f)
    ? fs.readFileSync(f, "utf8").split("\n").filter((l) => l.trim()).flatMap((l) => { try { return [JSON.parse(l)]; } catch { return []; } })
    : []);
  const recorded = new Set(read(ORDERS).map((r) => r.id));
  const vols = read(VOLS);
  const count = (ev) => vols.filter((v) => v.event === ev).reduce((n, v) => n + v.people, 0);
  return {
    kind: `files in ${dir}`,
    async recordOnce(entry) {
      if (recorded.has(entry.id)) return false;
      fs.appendFileSync(ORDERS, JSON.stringify(entry) + "\n");
      recorded.add(entry.id);
      return true;
    },
    async volunteerCount(ev) { return count(ev); },
    async addVolunteer(entry, capacity) {
      if (vols.some((v) => v.event === entry.event && v.phone === entry.phone)) return "duplicate";
      if (count(entry.event) + entry.people > capacity) return "full";
      fs.appendFileSync(VOLS, JSON.stringify(entry) + "\n");
      vols.push(entry);
      return "ok";
    },
  };
}

function redisStore(url, token) {
  const { Redis } = require("@upstash/redis");
  const r = new Redis({ url, token });
  const K = {
    rec: (id) => `fasilty:recorded:${id}`,
    orders: "fasilty:orders",
    vols: (ev) => `fasilty:volunteers:${ev}`,
    count: (ev) => `fasilty:volunteer-count:${ev}`,
  };
  return {
    kind: "Upstash Redis",
    async recordOnce(entry) {
      // SET NX makes Stripe's retried webhooks harmless.
      const first = await r.set(K.rec(entry.id), 1, { nx: true });
      if (!first) return false;
      await r.rpush(K.orders, JSON.stringify(entry));
      return true;
    },
    async volunteerCount(ev) { return Number(await r.get(K.count(ev))) || 0; },
    async addVolunteer(entry, capacity) {
      if (await r.hexists(K.vols(entry.event), entry.phone)) return "duplicate";
      if ((await this.volunteerCount(entry.event)) + entry.people > capacity) return "full";
      const added = await r.hsetnx(K.vols(entry.event), entry.phone, JSON.stringify(entry));
      if (!added) return "duplicate";
      const after = await r.incrby(K.count(entry.event), entry.people);
      if (after > capacity) {
        // Two sign-ups raced for the last spots: undo this one.
        await r.hdel(K.vols(entry.event), entry.phone);
        await r.incrby(K.count(entry.event), -entry.people);
        return "full";
      }
      return "ok";
    },
  };
}

function createStore(baseDir) {
  // Vercel's Upstash integration sets KV_REST_API_*; a direct Upstash setup uses UPSTASH_REDIS_REST_*.
  const url = process.env.UPSTASH_REDIS_REST_URL || process.env.KV_REST_API_URL;
  const token = process.env.UPSTASH_REDIS_REST_TOKEN || process.env.KV_REST_API_TOKEN;
  if (url && token) return redisStore(url, token);
  if (process.env.VERCEL) {
    // Vercel's file system is read-only except /tmp, which is wiped between requests.
    console.warn("No Redis configured on Vercel: orders and volunteer sign-ups are NOT saved permanently. Add Upstash Redis in the Vercel dashboard.");
    return fileStore("/tmp/fasilty-data");
  }
  return fileStore(process.env.DATA_DIR || path.join(baseDir, "data"));
}

module.exports = { createStore };
