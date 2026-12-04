
CREATE TABLE IF NOT EXISTS tanks (
    tank_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fuel_type TEXT NOT NULL UNIQUE
        CHECK (fuel_type IN ('Petrol', 'Diesel', 'Premium')),
    current_liters REAL NOT NULL DEFAULT 0
        CHECK (current_liters >= 0),
    max_capacity REAL NOT NULL
        CHECK (max_capacity > 0 AND current_liters <= max_capacity)
);

CREATE TABLE IF NOT EXISTS nozzles (
    nozzle_id INTEGER PRIMARY KEY AUTOINCREMENT,
    tank_id INTEGER NOT NULL,
    dispenser_name TEXT NOT NULL UNIQUE,
    FOREIGN KEY (tank_id) REFERENCES tanks(tank_id)
);

CREATE TABLE IF NOT EXISTS daily_readings (
    reading_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nozzle_id INTEGER NOT NULL,
    shift_date TEXT NOT NULL,
    shift_name TEXT NOT NULL,
    start_reading REAL NOT NULL,
    end_reading REAL NOT NULL,
    liters_dispensed REAL NOT NULL,
    fuel_price REAL NOT NULL,
    total_sales_amount REAL NOT NULL,
    CHECK (end_reading >= start_reading),
    CHECK (liters_dispensed > 0),
    CHECK (fuel_price > 0),
    FOREIGN KEY (nozzle_id) REFERENCES nozzles(nozzle_id)
);

CREATE TABLE IF NOT EXISTS stock_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    tank_id INTEGER NOT NULL,
    transaction_type TEXT NOT NULL
        CHECK (transaction_type IN ('PURCHASE', 'ADJUSTMENT')),
    liters REAL NOT NULL CHECK (liters > 0),
    transaction_date TEXT NOT NULL,
    notes TEXT,
    FOREIGN KEY (tank_id) REFERENCES tanks(tank_id)
);

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'ADMIN'
        CHECK (role IN ('ADMIN', 'STAFF')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

