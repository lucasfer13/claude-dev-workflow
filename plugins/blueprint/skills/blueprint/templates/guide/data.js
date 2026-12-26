// Example data: replace all of it. Texts and labels go in the user's language. The page lists broken references at the top.
const GUIDE = {
  lang: "en",
  title: "How the bookshop works",
  intro: "To understand what is going to be built before approving each plan.",
  // Take them from DESIGN.md when there is one. fontsHref is optional.
  look: { paper: "#eef1f4", ink: "#17233a", accent: "#a81457", line: "#aab6c4", soft: "#52617a", display: "inherit", text: "'Segoe UI', system-ui, sans-serif", fontsHref: "" },
  labels: {}, // translations of LABELS, in index.html
};

// Tasks in the order they are built, later deliveries included, and the finished ones.
const ORDER = ["T-1", "T-2", "T-3"];
const DONE = ["T-1"];

// at: [column, row] on the map, from 0. task: the one that brings it.
const PIECES = {
  buyer: { at: [0, 0], name: "Buyer", role: "browser", task: "T-1", does: "Orders a book.", keeps: "Nothing.", why: "It is outside the system: it only speaks HTTP." },
  shop: { at: [1, 0], name: "Shop", role: "orders", task: "T-1", does: "Checks the stock and stores the order.", keeps: "Orders and stock.", why: "The rules live here." },
  db: { at: [1, 1], name: "PostgreSQL", role: "database", task: "T-1", store: true, does: "Stores what must survive a restart.", keeps: "Orders and stock.", why: "An order and its stock change together, or not at all." },
  queue: { at: [2, 0], name: "Queue", role: "pending mail", task: "T-2", does: "Keeps each message until somebody handles it.", keeps: "Pending messages.", why: "The buyer does not wait for the mail." },
  mailer: { at: [3, 0], name: "Mailer", role: "sends mail", task: "T-2", does: "Sends the confirmation.", keeps: "Nothing.", why: "If the mail provider is down, orders still work." },
};

// from, to, label, task. Optional: until (the task that removes it), over (an arc above the pieces between), both (two heads).
const LINKS = {
  order: { from: "buyer", to: "shop", label: "HTTP", task: "T-1" },
  store: { from: "shop", to: "db", label: "SQL", task: "T-1" },
  announce: { from: "shop", to: "queue", label: "message", task: "T-2" },
  deliver: { from: "queue", to: "mailer", label: "message", task: "T-2" },
};

// track: what the reader follows. Each step: links it uses ("-id" runs backwards), text, why (optional), data, now (one value per track), down (pieces that fail).
const JOURNEYS = {
  normal: {
    name: "A normal order", intro: "Everything works, from the order to the mail.", track: ["Order", "Stock"],
    steps: [
      { task: "T-1", title: "The buyer orders", links: ["order"], text: "A normal web request.", data: 'POST /orders\n{ "book": "dune" }', now: ["None", "3"] },
      { task: "T-1", title: "The order is stored", links: ["store", "-order"], text: "The order and the stock are saved together.", why: "Otherwise a crash in between would sell a book twice.", data: "stock 3 → 2", now: ["Confirmed", "2"] },
      { task: "T-2", title: "The mail goes out", links: ["announce", "deliver"], text: "The mailer takes the message and sends the mail.", why: "The buyer already has an answer: this can take its time.", data: "order-confirmed", now: ["Confirmed", "2"] },
    ],
  },
};

// Only pending tasks need the detail. touches: existing links that change. asks: likely questions, never decisions taken.
const TASKS = {
  "T-2": {
    title: "The buyer gets a confirmation", before: "The order is stored and nobody tells the buyer.", after: "A mail arrives a few seconds later.",
    example: "You order Dune at 10:00:00 and the mail arrives at 10:00:03.", fails: "With the mail provider down, the message waits in the queue.",
    touches: [], words: ["queue"], asks: ["How many times to retry."],
  },
};
const TODAY = "You can order a book, and the stock goes down.";

// Optional sections: leave the list empty to hide them. code: the name in the code. moves: [from, to, what causes it].
const STATES = {
  pending: { at: [0, 0], name: "Pending", code: "Pending", task: "T-1", text: "Received, not stored yet." },
  confirmed: { at: [1, 0], name: "Confirmed", code: "Confirmed", task: "T-1", text: "Stored, with its book set aside." },
};
const MOVES = [["pending", "confirmed", "stored"]];

// [channel, who uses it, does the sender wait?, if the other side is down, why there]
const CHANNELS = [
  ["HTTP", "Buyer → Shop", "Yes", "The buyer sees an error and tries again", "Any browser speaks it"],
  ["Queue", "Shop → Mailer", "No", "The message waits", "Nothing depends on it being instant"],
];

const WORDS = { "queue": "A place where messages wait on disk until somebody handles them." };
