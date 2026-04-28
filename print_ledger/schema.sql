PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    customer_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL,
    phone        TEXT,
    email        TEXT,
    address      TEXT,
    created_at   TEXT    DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS orders (
    order_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id  INTEGER NOT NULL,
    order_date   TEXT    DEFAULT (date('now')),
    due_date     TEXT,
    status       TEXT    DEFAULT 'pending'
                         CHECK(status IN ('pending','in_progress','completed','delivered','cancelled')),
    total_amount REAL    NOT NULL DEFAULT 0,
    paid_amount  REAL    NOT NULL DEFAULT 0,
    notes        TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE IF NOT EXISTS order_items (
    item_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id     INTEGER NOT NULL,
    description  TEXT    NOT NULL,
    quantity     INTEGER NOT NULL DEFAULT 1,
    unit_price   REAL    NOT NULL,
    subtotal     REAL    NOT NULL DEFAULT 0,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

CREATE TABLE IF NOT EXISTS payments (
    payment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id     INTEGER NOT NULL,
    amount       REAL    NOT NULL CHECK(amount > 0),
    payment_date TEXT    DEFAULT (date('now')),
    method       TEXT    DEFAULT 'cash'
                         CHECK(method IN ('cash','bank_transfer','upi','cheque','other')),
    reference    TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

CREATE TABLE IF NOT EXISTS vendors (
    vendor_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    phone      TEXT,
    category   TEXT
);

CREATE TABLE IF NOT EXISTS expenses (
    expense_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    vendor_id    INTEGER,
    description  TEXT NOT NULL,
    amount       REAL NOT NULL CHECK(amount > 0),
    expense_date TEXT DEFAULT (date('now')),
    category     TEXT DEFAULT 'general',
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
);

CREATE TABLE IF NOT EXISTS recurring_expense_types (
    type_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT NOT NULL UNIQUE,
    default_amount REAL NOT NULL,
    frequency      TEXT DEFAULT 'monthly'
                        CHECK(frequency IN ('monthly','quarterly','yearly'))
);

CREATE TABLE IF NOT EXISTS recurring_expense_logs (
    log_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    type_id     INTEGER NOT NULL,
    amount      REAL    NOT NULL,
    period_date TEXT    NOT NULL,
    notes       TEXT,
    FOREIGN KEY (type_id) REFERENCES recurring_expense_types(type_id)
);

CREATE TABLE IF NOT EXISTS ledger_entries (
    entry_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    entry_date   TEXT    DEFAULT (date('now')),
    entry_type   TEXT    NOT NULL,
    debit_credit TEXT    NOT NULL CHECK(debit_credit IN ('credit','debit')),
    amount       REAL    NOT NULL CHECK(amount > 0),
    ref_id       INTEGER,
    ref_table    TEXT,
    description  TEXT
);

CREATE TRIGGER IF NOT EXISTS trg_after_payment
AFTER INSERT ON payments
BEGIN
    INSERT INTO ledger_entries (entry_date, entry_type, debit_credit, amount, ref_id, ref_table, description)
    VALUES (NEW.payment_date, 'payment', 'credit', NEW.amount, NEW.payment_id, 'payments',
            'Payment received for Order #' || NEW.order_id);
    UPDATE orders SET paid_amount = paid_amount + NEW.amount WHERE order_id = NEW.order_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_after_expense
AFTER INSERT ON expenses
BEGIN
    INSERT INTO ledger_entries (entry_date, entry_type, debit_credit, amount, ref_id, ref_table, description)
    VALUES (NEW.expense_date, 'expense', 'debit', NEW.amount, NEW.expense_id, 'expenses', NEW.description);
END;

CREATE TRIGGER IF NOT EXISTS trg_after_recurring
AFTER INSERT ON recurring_expense_logs
BEGIN
    INSERT INTO ledger_entries (entry_date, entry_type, debit_credit, amount, ref_id, ref_table, description)
    VALUES (NEW.period_date, 'recurring', 'debit', NEW.amount, NEW.log_id, 'recurring_expense_logs',
            'Recurring expense log #' || NEW.log_id);
END;

INSERT OR IGNORE INTO recurring_expense_types (name, default_amount, frequency) VALUES
    ('Rent', 15000, 'monthly'),
    ('Electricity', 2500, 'monthly'),
    ('Internet', 1200, 'monthly'),
    ('Salaries', 45000, 'monthly');

INSERT OR IGNORE INTO customers (name, phone, email, address) VALUES
    ('Ravi Kumar', '9876543210', 'ravi@example.com', 'Chennai'),
    ('Priya Designs', '9123456780', 'priya@designs.com', 'Bangalore'),
    ('Sri Traders', '9001234567', 'sri@traders.com', 'Coimbatore');

INSERT OR IGNORE INTO vendors (name, phone, category) VALUES
    ('Paper Mart', '9988776655', 'Materials'),
    ('Ink Supplies Co', '9871234560', 'Materials'),
    ('Design Studio', '9765432100', 'Outsourcing');


CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TEXT DEFAULT (date('now'))
);