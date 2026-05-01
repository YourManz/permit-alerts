CREATE TABLE IF NOT EXISTS permits (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    permit_id       TEXT    NOT NULL,
    city            TEXT    NOT NULL,
    address         TEXT,
    postal_code     TEXT,
    permit_type     TEXT,
    permit_class    TEXT,
    status          TEXT,
    issued_date     TEXT,
    description     TEXT,
    contractor      TEXT,
    value_cad       REAL,
    raw_json        TEXT,
    fetched_at      TEXT    NOT NULL,
    notified_at     TEXT,
    UNIQUE(city, permit_id)
);

CREATE INDEX IF NOT EXISTS idx_permits_city        ON permits(city);
CREATE INDEX IF NOT EXISTS idx_permits_postal      ON permits(postal_code);
CREATE INDEX IF NOT EXISTS idx_permits_notified    ON permits(notified_at);
CREATE INDEX IF NOT EXISTS idx_permits_issued_date ON permits(issued_date);

CREATE TABLE IF NOT EXISTS subscribers (
    id                   INTEGER PRIMARY KEY AUTOINCREMENT,
    email                TEXT    NOT NULL UNIQUE,
    stripe_customer_id   TEXT,
    stripe_sub_id        TEXT,
    plan                 TEXT    NOT NULL DEFAULT 'basic',
    status               TEXT    NOT NULL DEFAULT 'active',
    cities               TEXT    NOT NULL,
    postal_prefixes      TEXT,
    permit_types         TEXT,
    created_at           TEXT    NOT NULL,
    updated_at           TEXT    NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_subscribers_status ON subscribers(status);
CREATE INDEX IF NOT EXISTS idx_subscribers_stripe ON subscribers(stripe_customer_id);

CREATE TABLE IF NOT EXISTS digest_log (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    subscriber_id       INTEGER NOT NULL REFERENCES subscribers(id),
    sent_at             TEXT    NOT NULL,
    permit_count        INTEGER NOT NULL,
    resend_message_id   TEXT
);
