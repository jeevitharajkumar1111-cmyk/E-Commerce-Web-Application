
import streamlit as st
import sqlite3
import pandas as pd
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Online Shopping",
    page_icon="🛍️",
    layout="wide"
)

# Database connection
conn = sqlite3.connect("ecommerce.db")

# Create product table
conn.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    price REAL,
    stock INTEGER
)
""")

conn.commit()
conn.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    email TEXT,
    products TEXT,
    total_amount REAL,
    order_date TEXT
)
""")

conn.commit()

# Add sample products only if table is empty
count = conn.execute(
    "SELECT COUNT(*) FROM products"
).fetchone()[0]

if count == 0:
    products = [
        ("Laptop", "Electronics", 45000, 10),
        ("Mobile Phone", "Electronics", 15000, 15),
        ("Headphones", "Electronics", 1200, 20),
        ("T-Shirt", "Fashion", 500, 30),
        ("Shoes", "Fashion", 1800, 12),
        ("Watch", "Accessories", 2500, 8)
    ]

    conn.executemany("""
    INSERT INTO products (name, category, price, stock)
    VALUES (?, ?, ?, ?)
    """, products)

    conn.commit()

# Application heading
st.title("🛍️ Online Shopping System")
st.write("Welcome! Explore our products.")

st.divider()

# Display products

# Display products
st.subheader("Available Products")

data = pd.read_sql_query(
    "SELECT * FROM products",
    conn
)

# Search products
search = st.text_input("🔍 Search Products")

# Category filter
categories = ["All"] + data["category"].unique().tolist()

category = st.selectbox(
    "Select Category",
    categories,
    key="product_category"
)

# Filter products
if search:
    data = data[
        data["name"].str.contains(search, case=False, na=False)
    ]

if category != "All":
    data = data[data["category"] == category]

if data.empty:
    st.warning("No products found.")


# Product display
# Initialize shopping cart
if "cart" not in st.session_state:
    st.session_state.cart = {}

# Product display
cols = st.columns(3)

for index, product in data.iterrows():

    with cols[index % 3]:

        st.markdown(f"### {product['name']}")
        st.write("Category:", product["category"])
        st.write("Price: ₹", product["price"])
        st.write("Available Stock:", product["stock"])

        
if st.button(
    "🛒 Add to Cart",
    key=f"cart_{product['id']}"
):
    product_id = int(product["id"])

    if product_id in st.session_state.cart:
        st.session_state.cart[product_id]["quantity"] += 1
    else:
        st.session_state.cart[product_id] = {
            "name": product["name"],
            "price": float(product["price"]),
            "quantity": 1
        }

    st.success("Product added to cart!")

        
st.divider()


st.header("🛒 My Shopping Cart")

if st.session_state.cart:
    total = 0

    for item in st.session_state.cart.values():
        subtotal = item["price"] * item["quantity"]
        total += subtotal

        st.write(
            f"{item['name']} - "
            f"₹{item['price']} × {item['quantity']} "
            f"= ₹{subtotal}"
        )

    st.subheader(f"Total Amount: ₹{total}")

else:
    st.info("Your cart is empty.")

st.divider()
st.header("💳 Checkout")

if st.session_state.cart:
    customer_name = st.text_input("Customer Name")
    email = st.text_input("Email Address")

    if st.button("Place Order"):
        if customer_name and email:
            st.success("Order placed successfully!")
            st.session_state.cart = {}
            st.rerun()
        else:
            st.error("Please enter your name and email.")

else:
    st.info("Add products to your cart before checkout.")

conn.close()
