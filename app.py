import streamlit as st
import requests
import pandas as pd

# API configuration
API_BASE_URL = "http://localhost:8000/api"

# Initialize session state
if 'token' not in st.session_state:
    st.session_state.token = None
if 'user' not in st.session_state:
    st.session_state.user = None
if 'cart' not in st.session_state:
    st.session_state.cart = []

# API helper functions
def api_request(method, endpoint, data=None, token=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    url = f"{API_BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, json=data, headers=headers)
        elif method == "PUT":
            response = requests.put(url, json=data, headers=headers)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers)
        
        if response.status_code in [200, 201]:
            return response.json()
        else:
            st.error(f"API Error: {response.json().get('detail', 'Unknown error')}")
            return None
    except Exception as e:
        st.error(f"Connection error: {e}")
        return None

# Page config
st.set_page_config(page_title="E-Commerce Store", layout="wide")

# Sidebar for authentication
with st.sidebar:
    st.title("🛍️ E-Commerce Store")
    
    if not st.session_state.token:
        st.subheader("🔐 Authentication")
        auth_tab = st.radio("Choose", ["Login", "Register"])
        
        if auth_tab == "Login":
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            if st.button("Login", type="primary"):
                response = api_request("POST", "/auth/login", 
                                      data={"username": username, "password": password})
                if response:
                    st.session_state.token = response['access_token']
                    st.session_state.user = {
                        'id': response['user_id'],
                        'username': response['username'],
                        'role': response['role']
                    }
                    st.rerun()
        
        else:  # Register
            new_username = st.text_input("Username")
            new_email = st.text_input("Email")
            new_password = st.text_input("Password", type="password")
            role = st.selectbox("Role", ["user", "admin"])
            
            if st.button("Register"):
                response = api_request("POST", "/auth/register",
                                      data={
                                          "username": new_username,
                                          "email": new_email,
                                          "password": new_password,
                                          "role": role
                                      })
                if response:
                    st.success("Registration successful! Please login.")
    
    else:
        st.success(f"Welcome, {st.session_state.user['username']}!")
        st.info(f"Role: {st.session_state.user['role']}")
        if st.button("Logout"):
            st.session_state.token = None
            st.session_state.user = None
            st.session_state.cart = []
            st.rerun()

# Main content
st.title("🛒 E-Commerce Store")

if not st.session_state.token:
    st.info("👈 Please login or register from the sidebar to start shopping!")
    
    # Show product catalog even for non-logged users
    st.header("📦 Our Products")
    products = api_request("GET", "/products")
    if products:
        cols = st.columns(4)
        for idx, product in enumerate(products[:8]):
            with cols[idx % 4]:
                st.image(product['image_url'], width=150)
                st.subheader(product['name'])
                st.write(f"${product['price']:.2f}")
                st.caption(product['description'][:50])
    
else:
    # Navigation for logged-in users
    menu = ["Home", "Products", "Cart", "My Orders"]
    if st.session_state.user['role'] == 'admin':
        menu.append("Admin Panel")
    
    selection = st.sidebar.selectbox("Navigation", menu)
    
    if selection == "Home":
        st.header("Welcome to Our Store!")
        st.markdown("""
        ### Features:
        - Browse our product catalog
        - Add items to your cart
        - Secure checkout process
        - Track your orders
        
        ### Admin Features:
        - Add/Edit/Delete products
        - View all customer orders
        - Update order status
        """)
        
        products = api_request("GET", "/products", token=st.session_state.token)
        if products:
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Products", len(products))
            col2.metric("Cart Items", len(st.session_state.cart))
            col3.metric("Your Role", st.session_state.user['role'])
    
    elif selection == "Products":
        st.header("Product Catalog")
        
        products = api_request("GET", "/products", token=st.session_state.token)
        
        if products:
            cols = st.columns(4)
            for idx, product in enumerate(products):
                with cols[idx % 4]:
                    st.image(product['image_url'], width=150)
                    st.subheader(product['name'])
                    st.write(product['description'][:80] + "...")
                    st.write(f"**${product['price']:.2f}**")
                    st.caption(f"Stock: {product['stock']}")
                    
                    if product['stock'] > 0:
                        if st.button(f"Add to Cart 🛒", key=f"add_{product['id']}"):
                            existing = next((item for item in st.session_state.cart 
                                           if item['id'] == product['id']), None)
                            if existing:
                                existing['quantity'] += 1
                            else:
                                st.session_state.cart.append({
                                    'id': product['id'],
                                    'name': product['name'],
                                    'price': product['price'],
                                    'quantity': 1
                                })
                            st.success(f"Added {product['name']} to cart!")
                            st.rerun()
                    else:
                        st.error("Out of stock")
    
    elif selection == "Cart":
        st.header("🛒 Your Shopping Cart")
        
        if not st.session_state.cart:
            st.info("Your cart is empty. Start shopping!")
        else:
            cart_data = []
            total = 0
            for item in st.session_state.cart:
                subtotal = item['price'] * item['quantity']
                total += subtotal
                cart_data.append({
                    "Product": item['name'],
                    "Price": f"${item['price']:.2f}",
                    "Quantity": item['quantity'],
                    "Subtotal": f"${subtotal:.2f}"
                })
            
            st.dataframe(pd.DataFrame(cart_data), use_container_width=True)
            st.markdown(f"### Total: ${total:.2f}")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Clear Cart"):
                    st.session_state.cart = []
                    st.rerun()
            
            with col2:
                if st.button("Proceed to Checkout", type="primary"):
                    with st.form("checkout_form"):
                        shipping_address = st.text_area("Shipping Address")
                        payment_method = st.selectbox("Payment Method", 
                                                     ["Credit Card", "PayPal", "Cash on Delivery"])
                        
                        if st.form_submit_button("Place Order"):
                            order_data = {
                                "user_id": st.session_state.user['id'],
                                "items": [{"product_id": item['id'], "quantity": item['quantity']} 
                                         for item in st.session_state.cart],
                                "shipping_address": shipping_address,
                                "payment_method": payment_method
                            }
                            
                            response = api_request("POST", "/cart/checkout", 
                                                  data=order_data, 
                                                  token=st.session_state.token)
                            if response:
                                st.success(f"Order #{response['order_id']} placed successfully!")
                                st.session_state.cart = []
                                st.rerun()
    
    elif selection == "My Orders":
        st.header("📦 My Orders")
        
        orders = api_request("GET", f"/orders/{st.session_state.user['id']}", 
                            token=st.session_state.token)
        
        if orders:
            for order in orders:
                with st.expander(f"Order #{order['id']} - ${order['total']:.2f} - {order['status']}"):
                    st.write(f"**Date:** {order['created_at']}")
                    st.write(f"**Shipping Address:** {order['shipping_address']}")
                    st.write("**Items:**")
                    for item in order['items']:
                        st.write(f"- {item['product_name']} x{item['quantity']} = ${item['price_at_time'] * item['quantity']:.2f}")
        else:
            st.info("No orders yet.")
    
    elif selection == "Admin Panel" and st.session_state.user['role'] == 'admin':
        st.header("🔧 Admin Panel")
        
        admin_tabs = st.tabs(["Manage Products", "Add Product"])
        
        with admin_tabs[0]:
            st.subheader("Manage Existing Products")
            products = api_request("GET", "/products", token=st.session_state.token)
            
            if products:
                for product in products:
                    col1, col2, col3, col4 = st.columns([2, 3, 1, 1])
                    with col1:
                        st.image(product['image_url'], width=100)
                    with col2:
                        st.write(f"**{product['name']}**")
                        st.write(f"${product['price']:.2f} | Stock: {product['stock']}")
                    with col3:
                        if st.button(f"Delete 🗑️", key=f"del_{product['id']}"):
                            if api_request("DELETE", f"/products/{product['id']}", token=st.session_state.token):
                                st.success("Product deleted!")
                                st.rerun()
        
        with admin_tabs[1]:
            st.subheader("Add New Product")
            with st.form("new_product"):
                name = st.text_input("Product Name")
                description = st.text_area("Description")
                price = st.number_input("Price", min_value=0.01, step=0.01)
                stock = st.number_input("Stock", min_value=0, step=1)
                image_url = st.text_input("Image URL", value="https://via.placeholder.com/150")
                category = st.text_input("Category")
                
                if st.form_submit_button("Add Product"):
                    product_data = {
                        "name": name,
                        "description": description,
                        "price": price,
                        "stock": stock,
                        "image_url": image_url,
                        "category": category
                    }
                    response = api_request("POST", "/products", data=product_data, token=st.session_state.token)
                    if response:
                        st.success(f"Product '{name}' added successfully!")
                        st.rerun()