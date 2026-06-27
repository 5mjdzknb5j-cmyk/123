ALTER TABLE orders ADD COLUMN stripe_session_id VARCHAR(255) DEFAULT NULL AFTER internal_note;
ALTER TABLE orders ADD COLUMN stripe_payment_intent VARCHAR(255) DEFAULT NULL AFTER stripe_session_id;
