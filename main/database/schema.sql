CREATE TYPE transaction_type_enum AS ENUM (
    'deposit',
    'withdraw',
    'transfer',
	'payment'
);

CREATE TYPE transaction_category_enum AS ENUM (
    'mobile_charge',
    'bill_payment',
    'internet_package',
    'gift_card',
    'other'
);

CREATE TABLE users(
	user_id SERIAL PRIMARY KEY,
	telegram_id BIGINT UNIQUE NOT NULL, -- اعداد صحیح با محدوده خیلی بزرگ 
	pin VARCHAR(50) NOT NULL,
	role VARCHAR(10) NOT NULL DEFAULT 'user',
	account_number VARCHAR(16) UNIQUE NOT NULL,
	balance  NUMERIC(18,2)NOT NULL DEFAULT 0, --اعداد اعشاری رو با دقت بالایی دخیره میکنه
	created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP --NOW()
);

CREATE TABLE transactions(
	transaction_id SERIAL PRIMARY KEY,
	user_id INT NOT NULL REFERENCES users(user_id),
	transaction_type transaction_type_enum NOT NULL,
	amount NUMERIC(18,2) NOT NULL CHECK(amount>0),
	transaction_category transaction_category_enum,
	created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);



