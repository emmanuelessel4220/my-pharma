import streamlit as st
import pandas as pd
from datetime import datetime

# ---------------- CONFIG ----------------
st.set_page_config(page_title="Pharmacy System", layout="wide")

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    df = pd.read_csv("data.csv")
    df = df.sort_values("Drug")
    return df

df = load_data()

# ---------------- INIT SESSION ----------------
if "cart" not in st.session_state:
    st.session_state.cart = []

# ---------------- SIDEBAR ----------------
st.sidebar.title("📋 Pharmacy Menu")
menu = st.sidebar.radio(
    "Navigation",
    ["🏠 Dashboard", "💰 Sales", "🧾 Invoices", "📦 Orders"]
)

# ---------------- DASHBOARD ----------------
if menu == "🏠 Dashboard":
    st.title("💊 Pharmacy Dashboard")

    col1, col2, col3 = st.columns(3)

    try:
        sales = pd.read_csv("sales.csv")
        total_sales = sales["Total"].sum()
    except:
        total_sales = 0

    try:
        orders = pd.read_csv("orders.csv")
        total_orders = len(orders)
    except:
        total_orders = 0

    try:
        invoices = pd.read_csv("invoices.csv")
        total_invoices = len(invoices)
    except:
        total_invoices = 0

    col1.metric("💰 Total Sales", f"GHS {total_sales}")
    col2.metric("📦 Orders", total_orders)
    col3.metric("🧾 Invoices", total_invoices)

    st.markdown("---")

    # SEARCH VIEW
    st.subheader("🔍 Search Drugs")
    search = st.text_input("Search")

    filtered = df[df["Drug"].str.contains(search, case=False, na=False)]
    st.dataframe(filtered, use_container_width=True)

# ---------------- SALES (POS SYSTEM) ----------------
elif menu == "💰 Sales":
    st.title("💰 Sales / Invoice System")

    st.subheader("🔍 Add Drug")

    search = st.text_input("Search Drug")

    filtered_df = df[df["Drug"].str.contains(search, case=False, na=False)]

    if filtered_df.empty:
        st.warning("No drug found")
    else:
        drug = st.selectbox("Select Drug", filtered_df["Drug"])
        qty = st.number_input("Quantity", min_value=1)

        price = df[df["Drug"] == drug]["Price"].values[0]

        if st.button("➕ Add to Cart"):
            found = False

            for item in st.session_state.cart:
                if item["Drug"] == drug:
                    item["Qty"] += qty
                    item["Total"] = item["Qty"] * item["Unit Price"]
                    found = True
                    break

            if not found:
                st.session_state.cart.append({
                    "Drug": drug,
                    "Qty": qty,
                    "Unit Price": price,
                    "Total": price * qty
                })

            st.success(f"{drug} added")

    # CART DISPLAY
    st.markdown("---")
    st.subheader("🧾 Current Invoice")

    if st.session_state.cart:
        cart_df = pd.DataFrame(st.session_state.cart)

        total_items = cart_df["Qty"].sum()
        total_amount = cart_df["Total"].sum()

        st.dataframe(cart_df, use_container_width=True)

        col1, col2 = st.columns(2)
        col1.metric("Total Items", int(total_items))
        col2.metric("Total Amount (GHS)", float(total_amount))

        customer = st.text_input("Customer Name")

        if st.button("💾 Save Invoice"):
            if customer.strip() == "":
                st.error("Enter customer name")
            else:
                now = datetime.now()

                cart_df["Customer"] = customer
                cart_df["Date"] = now.strftime("%Y-%m-%d")
                cart_df["Time"] = now.strftime("%H:%M:%S")

                # Save invoice
                try:
                    inv = pd.read_csv("invoices.csv")
                    inv = pd.concat([inv, cart_df], ignore_index=True)
                except:
                    inv = cart_df

                inv.to_csv("invoices.csv", index=False)

                # Save sales
                try:
                    sales = pd.read_csv("sales.csv")
                    sales = pd.concat([sales, cart_df], ignore_index=True)
                except:
                    sales = cart_df

                sales.to_csv("sales.csv", index=False)

                st.success("✅ Invoice Saved")
                st.session_state.cart = []

    else:
        st.info("Cart is empty")

    # SALES HISTORY
    st.markdown("---")
    st.subheader("📊 Sales History")

    try:
        sales = pd.read_csv("sales.csv")
        st.dataframe(sales, use_container_width=True)
    except:
        st.warning("No sales yet")

# ---------------- INVOICES ----------------
elif menu == "🧾 Invoices":
    st.title("🧾 Invoice Records")

    try:
        invoices = pd.read_csv("invoices.csv")
        st.dataframe(invoices, use_container_width=True)
    except:
        st.warning("No invoices yet")

# ---------------- ORDERS ----------------
elif menu == "📦 Orders":
    st.title("📦 Customer Orders")

    name = st.text_input("Customer Name")

    search = st.text_input("Search Drug")
    filtered_df = df[df["Drug"].str.contains(search, case=False, na=False)]

    if filtered_df.empty:
        st.warning("No drug found")
    else:
        drug = st.selectbox("Drug", filtered_df["Drug"])
        qty = st.number_input("Quantity", min_value=1)

        if st.button("📥 Place Order"):
            if name.strip() == "":
                st.error("Enter customer name")
            else:
                now = datetime.now()

                order = pd.DataFrame({
                    "Customer": [name],
                    "Drug": [drug],
                    "Qty": [qty],
                    "Date": [now.strftime("%Y-%m-%d")],
                    "Time": [now.strftime("%H:%M:%S")]
                })

                try:
                    orders = pd.read_csv("orders.csv")
                    orders = pd.concat([orders, order], ignore_index=True)
                except:
                    orders = order

                orders.to_csv("orders.csv", index=False)

                st.success("✅ Order Placed")

    st.markdown("---")
    st.subheader("📋 Order History")

    try:
        orders = pd.read_csv("orders.csv")
        st.dataframe(orders, use_container_width=True)
    except:
        st.warning("No orders yet")