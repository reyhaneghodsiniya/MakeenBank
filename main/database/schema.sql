CREATE TYPE transaction_type_enum AS ENUM (
    'deposit',
    'withdraw',
    'transfer'
);

CREATE TYPE transaction_category_enum AS ENUM (
    'food',
    'shopping',
    'transport',
    'health',
    'services',
    'cash_withdrawal',
    'other'
);

CREATE TABLE users(
	user_id SERIAL PRIMARY KEY,
	telegram_id BIGINT UNIQUE NOT NULL, -- اعداد صحیح با محدوده خیلی بزرگ 
	pin VARCHAR(60) NOT NULL,
	email VARCHAR(254) UNIQUE,
	account_number VARCHAR(16) UNIQUE NOT NULL,
	created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,--NOW()
	balance  NUMERIC(18,2)NOT NULL DEFAULT 0 CHECK(balance>=0), --اعداد اعشاری رو با دقت بالایی دخیره میک
	role VARCHAR(10) NOT NULL DEFAULT 'user',
	is_active BOOLEAN NOT NULL DEFAULT True
);


CREATE TABLE transactions(
	transaction_id SERIAL PRIMARY KEY,
	user_id INT NOT NULL REFERENCES users(user_id),
	transaction_type transaction_type_enum NOT NULL,
	amount NUMERIC(18,2) NOT NULL CHECK(amount>0),
	transaction_category transaction_category_enum,
	created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE shared_expenses(
	expense_id SERIAL PRIMARY KEY,
	creator_id INT NOT NULL REFERENCES users(user_id),
	total_amount NUMERIC(18,2) NOT NULL CHECK(total_amount>0),
	created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE expense_participants(
	participant_id SERIAL PRIMARY KEY,
	expense_id INT NOT NULL REFERENCES shared_expenses(expense_id) ON DELETE CASCADE ,
	user_id INT NOT NULL REFERENCES users(user_id),
	amount NUMERIC(18,2) NOT NULL CHECK(amount>0),
	is_paid BOOLEAN NOT NULL DEFAULT False,
	UNIQUE (expense_id,user_id)
);