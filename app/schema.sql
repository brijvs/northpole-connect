-- North Pole Connect -- one household per installation.
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS settings (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS children (
  id     INTEGER PRIMARY KEY AUTOINCREMENT,
  name   TEXT NOT NULL,
  age    INTEGER,
  mode   TEXT NOT NULL DEFAULT 'big',   -- 'big' = can read | 'little' = pictures only
  accent TEXT NOT NULL DEFAULT '#ff5a5a',
  emoji  TEXT NOT NULL DEFAULT '⭐',
  sort   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS elves (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  name  TEXT NOT NULL,
  emoji TEXT NOT NULL DEFAULT '🧝',
  sort  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS daily_log (
  child_id  INTEGER NOT NULL REFERENCES children(id) ON DELETE CASCADE,
  day       TEXT    NOT NULL,
  nice      INTEGER,
  listening INTEGER,
  bedtime   INTEGER NOT NULL DEFAULT 0,
  shower    INTEGER NOT NULL DEFAULT 0,
  tidy      INTEGER NOT NULL DEFAULT 0,
  helping   INTEGER NOT NULL DEFAULT 0,
  note      TEXT,
  PRIMARY KEY (child_id, day)
);

CREATE TABLE IF NOT EXISTS parcels (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  child_id    INTEGER NOT NULL REFERENCES children(id) ON DELETE CASCADE,
  codename    TEXT NOT NULL,
  secret_name TEXT,
  stage       INTEGER NOT NULL DEFAULT 0,
  emoji       TEXT NOT NULL DEFAULT '🎁'
);

-- Either `day` (advent day 1..25, repeats every year) or `release_date` (a one-off).
CREATE TABLE IF NOT EXISTS santa_messages (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  day          INTEGER,
  release_date TEXT,
  subject      TEXT NOT NULL,
  body         TEXT NOT NULL,
  custom       INTEGER NOT NULL DEFAULT 0,
  created_at   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS letters (
  id               INTEGER PRIMARY KEY AUTOINCREMENT,
  child_id         INTEGER NOT NULL REFERENCES children(id) ON DELETE CASCADE,
  kind             TEXT NOT NULL DEFAULT 'text',
  body             TEXT NOT NULL,
  created_at       TEXT NOT NULL DEFAULT (datetime('now')),
  reply            TEXT,
  reply_visible_at TEXT
);

CREATE TABLE IF NOT EXISTS challenges (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  day         INTEGER NOT NULL UNIQUE,
  icon        TEXT NOT NULL,
  big_text    TEXT NOT NULL,
  little_text TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS challenge_done (
  day      INTEGER NOT NULL,
  child_id INTEGER NOT NULL REFERENCES children(id) ON DELETE CASCADE,
  done_at  TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (day, child_id)
);

CREATE TABLE IF NOT EXISTS elf_log (
  day         TEXT PRIMARY KEY,
  note        TEXT,
  photo       TEXT
);

-- where each elf was on a given day
CREATE TABLE IF NOT EXISTS elf_spots (
  day     TEXT NOT NULL,
  elf_id  INTEGER NOT NULL REFERENCES elves(id) ON DELETE CASCADE,
  spot    TEXT,
  PRIMARY KEY (day, elf_id)
);

CREATE TABLE IF NOT EXISTS events (
  id      INTEGER PRIMARY KEY AUTOINCREMENT,
  title   TEXT NOT NULL,
  on_date TEXT NOT NULL,
  emoji   TEXT NOT NULL DEFAULT '⭐'
);
