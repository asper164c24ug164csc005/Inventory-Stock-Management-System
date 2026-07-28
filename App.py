import streamlit as st
import pandas as pd
from datetime import date
import io

st.set_page_config(page_title="Inventory Management System", page_icon="📦", layout="wide")

if "products" not in st.session_state:
    st.session_state.products = [
        {"id": 1, "name": "Notebook (200 pages)", "category": "Stationery", "quantity": 120, "price": 45.0, "reorder_level": 30, "image": None},
        {"id": 2, "name": "USB Cable Type-C", "category": "Electronics", "quantity": 15, "price": 199.0, "reorder_level": 20, "image": None},
    ]
if "transactions" not in st.session_state:
    st.session_state.transactions = []
if "next_id" not in st.session_state:
    st.session_state.next_id = 3
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = None

USERS = {
    "admin": {"password": "admin123", "role": "Admin"},
    "staff": {"password": "staff123", "role": "Staff"},
}

categories = ["Electronics", "Groceries", "Stationery", "Clothing", "Furniture", "Other"]

def apply_theme():
    if st.session_state.dark_mode:
        bg, card_bg, text = "#1a1a2e", "#22223b", "#f1f1f1"
    else:
        bg, card_bg, text = "#f8f9fb", "white", "#1a1a2e"

    st.markdown(f"""
        <style>
        .main {{ background-color: {bg}; color: {text}; }}
        div[data-testid="stMetric"] {{
            background-color: {card_bg};
            border: 1px solid #e6e6e6;
            border-radius: 12px;
            padding: 15px 10px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        }}
        .stButton>button {{ border-radius: 8px; font-weight: 600; height: 2.6em; }}
        button[kind="primary"] {{
            background-color: #4C6EF5 !important;
            border-color: #4C6EF5 !important;
        }}
        h1, h2, h3 {{ color: {text}; }}
        </style>
    """, unsafe_allow_html=True)

apply_theme()

def login_screen():
    st.title("📦 Inventory Management System")
    st.subheader("🔐 Login")
    with st.container(border=True):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Login", type="primary"):
            user = USERS.get(username)
            if user and user["password"] == password:
                st.session_state.logged_in = True
                st.session_state.role = user["role"]
                st.session_state.username = username
                st.rerun()
            else:
                st.error("Invalid username or password.")
        st.caption("Demo logins — Admin: `admin` / `admin123`  |  Staff: `staff` / `staff123`")

if not st.session_state.logged_in:
    login_screen()
    st.stop()

with st.sidebar:
    st.markdown(f"👤 **{st.session_state.username}** ({st.session_state.role})")
    st.session_state.dark_mode = st.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
    st.divider()
    if st.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.rerun()

apply_theme()

st.title("📦 Inventory & Stock Management System")
st.caption("Track products, monitor stock levels, and manage purchases & sales in real time.")
st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "🗂️ Products", "🔄 Stock In/Out", "📜 Transaction History"])

with tab1:
    df = pd.DataFrame(st.session_state.products)

    total_products = len(df)
    total_stock_value = (df["quantity"] * df["price"]).sum() if not df.empty else 0
    low_stock = df[df["quantity"] <= df["reorder_level"]] if not df.empty else pd.DataFrame()

    c1, c2, c3 = st.columns(3)
    c1.metric("📦 Total Products", total_products)
    c2.metric("💰 Total Stock Value", f"₹{total_stock_value:,.0f}")
    c3.metric("⚠️ Low Stock Items", len(low_stock))

    st.write("")

    if not low_stock.empty:
        st.warning("⚠️ **Low Stock Alert** — the following items need restocking:")
        st.dataframe(low_stock[["name", "category", "quantity", "reorder_level"]], use_container_width=True, hide_index=True)
    else:
        st.success("✅ All products are sufficiently stocked.")

    st.write("")
    col_left, col_right = st.columns(2)
    with col_left:
        with st.container(border=True):
            st.markdown("**📊 Stock Quantity by Product**")
            if not df.empty:
                st.bar_chart(df.set_index("name")["quantity"], color="#4C6EF5")
    with col_right:
        with st.container(border=True):
            st.markdown("**🏷️ Stock Value by Category**")
            if not df.empty:
                df["value"] = df["quantity"] * df["price"]
                st.bar_chart(df.groupby("category")["value"].sum(), color="#F76707")

    if st.session_state.transactions:
        st.write("")
        with st.container(border=True):
            st.markdown("**📈 Sales & Purchase Trend**")
            tdf = pd.DataFrame(st.session_state.transactions)
            tdf["date"] = pd.to_datetime(tdf["date"])
            trend = tdf.groupby([tdf["date"].dt.date, "type"])["quantity"].sum().unstack(fill_value=0)
            st.line_chart(trend)

with tab2:
    if st.session_state.role == "Admin":
        st.subheader("➕ Add New Product")
        with st.container(border=True):
            c1, c2, c3, c4, c5 = st.columns(5)
            with c1:
                name = st.text_input("Product Name")
            with c2:
                category = st.selectbox("Category", categories)
            with c3:
                quantity = st.number_input("Initial Quantity", min_value=0, step=1)
            with c4:
                price = st.number_input("Unit Price (₹)", min_value=0.0, step=1.0)
            with c5:
                reorder_level = st.number_input("Reorder Level", min_value=0, step=1, value=10)

            product_image = st.file_uploader("Product Image (optional)", type=["jpg", "jpeg", "png"])

            if st.button("➕ Add Product", type="primary", use_container_width=True):
                if name.strip():
                    st.session_state.products.append({
                        "id": st.session_state.next_id,
                        "name": name.strip(),
                        "category": category,
                        "quantity": quantity,
                        "price": price,
                        "reorder_level": reorder_level,
                        "image": product_image.getvalue() if product_image else None,
                    })
                    st.session_state.next_id += 1
                    st.success(f"Added '{name}' to inventory.")
                    st.rerun()
                else:
                    st.warning("Please enter a product name.")
    else:
        st.info("🔒 Only Admins can add new products. You can view and search products below.")

    st.write("")
    st.subheader("🔍 Search & Filter Products")
    col_s1, col_s2 = st.columns([2, 1])
    with col_s1:
        search_term = st.text_input("Search by product name")
    with col_s2:
        filter_category = st.selectbox("Filter by category", ["All"] + categories)

    filtered = st.session_state.products
    if search_term:
        filtered = [p for p in filtered if search_term.lower() in p["name"].lower()]
    if filter_category != "All":
        filtered = [p for p in filtered if p["category"] == filter_category]

    st.write("")
    st.subheader(f"🗂️ Product List ({len(filtered)} items)")
    if filtered:
        display_df = pd.DataFrame(filtered).drop(columns=["image"], errors="ignore")
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        products_with_images = [p for p in filtered if p.get("image")]
        if products_with_images:
            st.write("**Product Images:**")
            cols = st.columns(4)
            for i, p in enumerate(products_with_images):
                with cols[i % 4]:
                    st.image(p["image"], caption=p["name"], use_container_width=True)

        excel_buffer = io.BytesIO()
        display_df.to_excel(excel_buffer, index=False, engine="openpyxl")
        st.download_button("⬇️ Export to Excel", excel_buffer.getvalue(), "inventory.xlsx",
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

        if st.session_state.role == "Admin":
            st.write("")
            st.subheader("🗑️ Remove a Product")
            product_names = [p["name"] for p in st.session_state.products]
            to_remove = st.selectbox("Select product to remove", product_names)
            if st.button("Remove Product"):
                st.session_state.products = [p for p in st.session_state.products if p["name"] != to_remove]
                st.success(f"Removed '{to_remove}'.")
                st.rerun()
    else:
        st.info("No products match your search.")

with tab3:
    st.subheader("🔄 Record Stock Movement")
    if st.session_state.products:
        product_names = [p["name"] for p in st.session_state.products]
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                selected_product = st.selectbox("Product", product_names)
            with c2:
                movement_type = st.selectbox("Movement Type", ["Purchase", "Sale"])
            with c3:
                move_qty = st.number_input("Quantity", min_value=1, step=1)
            with c4:
                move_date = st.date_input("Date", value=date.today())

            if st.button("✅ Record Movement", type="primary", use_container_width=True):
                product = next(p for p in st.session_state.products if p["name"] == selected_product)
                if movement_type == "Purchase":
                    product["quantity"] += move_qty
                    st.success(f"Added {move_qty} units to '{selected_product}'.")
                else:
                    if product["quantity"] >= move_qty:
                        product["quantity"] -= move_qty
                        st.success(f"Removed {move_qty} units from '{selected_product}'.")
                    else:
                        st.error(f"Not enough stock! Only {product['quantity']} units available.")
                        st.stop()

                st.session_state.transactions.append({
                    "date": move_date, "product": selected_product,
                    "type": movement_type, "quantity": move_qty,
                })
                st.rerun()
    else:
        st.info("Add a product first in the 'Products' tab.")

with tab4:
    st.subheader("📜 Transaction History")
    if st.session_state.transactions:
        tdf = pd.DataFrame(st.session_state.transactions)
        tdf["date"] = pd.to_datetime(tdf["date"])
        tdf = tdf.sort_values("date", ascending=False)
        st.dataframe(tdf, use_container_width=True, hide_index=True)

        csv = tdf.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download as CSV", csv, "transactions.csv", "text/csv")
    else:
        st.info("No stock movements recorded yet.")
