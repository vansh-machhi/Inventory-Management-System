import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# -----------------------
# Database Connection
# -----------------------
conn = sqlite3.connect("inventory.db", check_same_thread=False)
cursor = conn.cursor()

# -----------------------
# Create Tables
# -----------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS products(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    category TEXT,
    price REAL,
    quantity INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS sales(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    quantity_sold INTEGER,
    sale_date TEXT
)
""")

conn.commit()

# -----------------------
# App Title
# -----------------------
st.title("📦 Inventory Management System")

menu = st.sidebar.selectbox(
    "Select Option",
    ["Add Product", "Update Product", "Delete Product",
     "View Inventory", "Sales Entry", "Dashboard"]
)

# -----------------------
# Add Product
# -----------------------
if menu == "Add Product":
    st.subheader("Add New Product")

    name = st.text_input("Product Name")
    category = st.text_input("Category")
    price = st.number_input("Price", min_value=0.0)
    quantity = st.number_input("Quantity", min_value=0)

    if st.button("Add Product"):
        cursor.execute(
            "INSERT INTO products (name, category, price, quantity) VALUES (?, ?, ?, ?)",
            (name, category, price, quantity)
        )
        conn.commit()
        st.success("Product Added Successfully!")

# -----------------------
# Update Product
# -----------------------
elif menu == "Update Product":
    st.subheader("Update Product")

    products = pd.read_sql("SELECT * FROM products", conn)
    st.dataframe(products)

    product_id = st.number_input("Enter Product ID to Update", min_value=1)
    new_price = st.number_input("New Price", min_value=0.0)
    new_quantity = st.number_input("New Quantity", min_value=0)

    if st.button("Update"):
        cursor.execute(
            "UPDATE products SET price=?, quantity=? WHERE id=?",
            (new_price, new_quantity, product_id)
        )
        conn.commit()
        st.success("Product Updated Successfully!")

# -----------------------
# Delete Product
# -----------------------
elif menu == "Delete Product":
    st.subheader("Delete Product")

    products = pd.read_sql("SELECT * FROM products", conn)
    st.dataframe(products)

    product_id = st.number_input("Enter Product ID to Delete", min_value=1)

    if st.button("Delete"):
        cursor.execute("DELETE FROM products WHERE id=?", (product_id,))
        conn.commit()
        st.success("Product Deleted Successfully!")

# -----------------------
# View Inventory
# -----------------------
elif menu == "View Inventory":
    st.subheader("Inventory List")

    df = pd.read_sql("SELECT * FROM products", conn)
    st.dataframe(df)

    # Low stock alert
    low_stock = df[df["quantity"] < 5]
    if not low_stock.empty:
        st.warning("⚠ Low Stock Alert!")
        st.dataframe(low_stock)

# -----------------------
# Sales Entry
# -----------------------
elif menu == "Sales Entry":
    st.subheader("Enter Sale")

    products = pd.read_sql("SELECT * FROM products", conn)
    product_list = products["name"].tolist()

    selected_product = st.selectbox("Select Product", product_list)
    quantity_sold = st.number_input("Quantity Sold", min_value=1)

    if st.button("Submit Sale"):
        product = products[products["name"] == selected_product].iloc[0]

        if product["quantity"] >= quantity_sold:
            new_quantity = product["quantity"] - quantity_sold

            cursor.execute(
                "UPDATE products SET quantity=? WHERE id=?",
                (new_quantity, product["id"])
            )

            cursor.execute(
                "INSERT INTO sales (product_id, quantity_sold, sale_date) VALUES (?, ?, DATE('now'))",
                (product["id"], quantity_sold)
            )

            conn.commit()
            st.success("Sale Recorded Successfully!")
        else:
            st.error("Not Enough Stock!")

# -----------------------
# Dashboard
# -----------------------
elif menu == "Dashboard":
    st.subheader("Inventory Dashboard")

    total_products = pd.read_sql("SELECT COUNT(*) as count FROM products", conn)
    total_sales = pd.read_sql("SELECT SUM(quantity_sold) as total FROM sales", conn)

    st.metric("Total Products", int(total_products["count"][0]))

    total_sales_value = total_sales["total"][0]
    if total_sales_value is None:
        total_sales_value = 0

    st.metric("Total Items Sold", int(total_sales_value))

    # Chart
    df = pd.read_sql("SELECT name, quantity FROM products", conn)

    if not df.empty:
        fig, ax = plt.subplots()
        ax.bar(df["name"], df["quantity"])
        ax.set_xlabel("Product")
        ax.set_ylabel("Stock Quantity")
        ax.set_title("Current Stock Levels")
        st.pyplot(fig)

# -----------------------
# Close Connection
# -----------------------
conn.close()
