CREATE TABLE cities (
    city_id BIGINT PRIMARY KEY,
    city_name VARCHAR(255) NOT NULL,
    state VARCHAR(255) NOT NULL,
    region VARCHAR(255) NOT NULL
);

CREATE TABLE stores (
    store_id BIGINT PRIMARY KEY,
    store_name VARCHAR(255) NOT NULL,
    city_id BIGINT NOT NULL REFERENCES cities(city_id),
    pincode VARCHAR(255) NOT NULL,
    store_opening_date DATE NOT NULL,
    store_type VARCHAR(255) NOT NULL
);

CREATE TABLE categories (
    category_id BIGINT PRIMARY KEY,
    category_name VARCHAR(255) NOT NULL,
    parent_category VARCHAR(255) NOT NULL
);

CREATE TABLE products (
    product_id BIGINT PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category_id BIGINT NOT NULL REFERENCES categories(category_id),
    brand VARCHAR(255) NOT NULL,
    unit VARCHAR(255) NOT NULL,
    selling_price DECIMAL(12,2) NOT NULL,
    cost_price DECIMAL(12,2) NOT NULL,
    is_perishable BOOLEAN NOT NULL
);

CREATE TABLE customers (
    customer_id BIGINT PRIMARY KEY,
    customer_name VARCHAR(255) NOT NULL,
    gender VARCHAR(255) NOT NULL,
    age INTEGER NOT NULL,
    city_id BIGINT NOT NULL REFERENCES cities(city_id),
    signup_date DATE NOT NULL,
    acquisition_channel VARCHAR(255) NOT NULL
);

CREATE TABLE orders (
    order_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(customer_id),
    store_id BIGINT NOT NULL REFERENCES stores(store_id),
    order_date TIMESTAMP NOT NULL,
    order_status VARCHAR(255) NOT NULL,
    payment_method VARCHAR(255) NOT NULL,
    delivery_type VARCHAR(255) NOT NULL,
    delivery_time_minutes INTEGER,
    delivery_fee DECIMAL(12,2) NOT NULL,
    discount_amount DECIMAL(12,2) NOT NULL,
    tax_amount DECIMAL(12,2) NOT NULL,
    total_amount DECIMAL(12,2) NOT NULL
);

CREATE TABLE order_items (
    order_item_id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders(order_id),
    product_id BIGINT NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(12,2) NOT NULL,
    item_discount DECIMAL(12,2) NOT NULL,
    line_total DECIMAL(12,2) NOT NULL
);

CREATE TABLE payments (
    payment_id BIGINT PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders(order_id),
    payment_status VARCHAR(255) NOT NULL,
    payment_method VARCHAR(255) NOT NULL,
    transaction_date TIMESTAMP NOT NULL,
    transaction_amount DECIMAL(12,2) NOT NULL,
    refund_amount DECIMAL(12,2) NOT NULL
);

CREATE TABLE customer_sessions (
    session_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(customer_id),
    session_date TIMESTAMP NOT NULL,
    platform VARCHAR(255) NOT NULL,
    session_duration_minutes INTEGER NOT NULL,
    products_viewed INTEGER NOT NULL,
    cart_additions INTEGER NOT NULL,
    checkout_completed BOOLEAN NOT NULL
);

CREATE TABLE customer_reviews (
    review_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(customer_id),
    order_id BIGINT NOT NULL REFERENCES orders(order_id),
    product_id BIGINT NOT NULL REFERENCES products(product_id),
    rating INTEGER NOT NULL,
    review_text VARCHAR(255) NOT NULL,
    review_date TIMESTAMP NOT NULL
);

CREATE TABLE marketing_campaigns (
    campaign_id BIGINT PRIMARY KEY,
    campaign_name VARCHAR(255) NOT NULL,
    campaign_channel VARCHAR(255) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    campaign_budget DECIMAL(12,2) NOT NULL
);

CREATE TABLE customer_campaigns (
    customer_campaign_id BIGINT PRIMARY KEY,
    customer_id BIGINT NOT NULL REFERENCES customers(customer_id),
    campaign_id BIGINT NOT NULL REFERENCES marketing_campaigns(campaign_id),
    conversion_status VARCHAR(255) NOT NULL,
    acquisition_or_retention VARCHAR(255) NOT NULL
);