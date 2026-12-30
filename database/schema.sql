CREATE TABLE IF NOT EXISTS crops (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 name TEXT NOT NULL, plot TEXT NOT NULL,
 area REAL NOT NULL CHECK(area > 0),
 planted TEXT NOT NULL, expected_harvest TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('Planned','Growing','Ready','Harvested')),
 notes TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS activities (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 crop_id INTEGER NOT NULL REFERENCES crops(id) ON DELETE RESTRICT,
 kind TEXT NOT NULL CHECK(kind IN ('Irrigation','Fertilizer')),
 due_date TEXT NOT NULL,
 quantity REAL NOT NULL CHECK(quantity > 0),
 cost_paise INTEGER NOT NULL CHECK(cost_paise >= 0),
 status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Completed')),
 notes TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS harvests (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 crop_id INTEGER NOT NULL REFERENCES crops(id) ON DELETE RESTRICT,
 harvest_date TEXT NOT NULL, quantity REAL NOT NULL CHECK(quantity > 0),
 price_paise INTEGER NOT NULL CHECK(price_paise >= 0),
 revenue_paise INTEGER NOT NULL CHECK(revenue_paise >= 0),
 notes TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS expenses (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 expense_date TEXT NOT NULL, category TEXT NOT NULL,
 amount_paise INTEGER NOT NULL CHECK(amount_paise > 0),
 notes TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_activity_due ON activities(due_date);
CREATE INDEX IF NOT EXISTS idx_harvest_date ON harvests(harvest_date);
CREATE INDEX IF NOT EXISTS idx_expense_date ON expenses(expense_date);
