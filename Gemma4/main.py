import random
from flask import Flask, render_template_string, redirect, url_for, request, flash

# --- 💡 CONFIGURATION & SETUP ---
app = Flask(__name__)
# Secret key required for flash messages (used for notifications)
app.secret_key = 'super_secret_ecommerce_key_for_flash'

# --- 📦 IN-MEMORY DATABASE SIMULATION ---
# Since we cannot use a real database in a single file easily,
# we store products and user carts in memory.
PRODUCTS = {
    1: {"name": "Echo Smart Speaker", "price": 79.99, "description": "Crystal clear audio and smart home integration."},
    2: {"name": "Wireless Mechanical Keyboard", "price": 129.99, "description": "Tactile typing experience with customizable keys."},
    3: {"name": "Noise-Canceling Headphones", "price": 199.99, "description": "Industry-leading noise cancellation for deep focus."},
    4: {"name": "Portable Power Bank", "price": 49.99, "description": "Keep your devices charged on the go with 20,000mAh capacity."}
}

# Simulate the User's Cart (In-Memory State)
# Format: {product_id: quantity}
cart = {}

# --- 🚀 CORE LOGIC FUNCTIONS ---

def calculate_total(cart):
    """Calculates the total cost of all items in the cart."""
    total = 0.0
    for product_id, quantity in cart.items():
        if product_id in PRODUCTS:
            total += PRODUCTS[product_id]["price"] * quantity
    return round(total, 2)

def get_cart_html():
    """Generates the HTML table content for the cart."""
    if not cart:
        return "<tr><td colspan='5' class='text-center'>Your cart is empty. Start shopping!</td></tr>"

    rows = ""
    for product_id, quantity in cart.items():
        product = PRODUCTS[product_id]
        subtotal = product["price"] * quantity
        rows += f"""
        <tr id="product-row-{product_id}">
            <td>{product['name']}</td>
            <td>${product['price']:.2f}</td>
            <td>{quantity}</td>
            <td>${subtotal:.2f}</td>
            <td><a href="/cart" class="btn btn-sm btn-danger remove-item" data-id="{product_id}">Remove</a></td>
        </tr>
        """
    return rows

# --- 🌐 FLASK ROUTES & VIEW FUNCTIONS ---

@app.route('/')
def home():
    """Renders the main product listing page."""
    product_list = PRODUCTS

    # --- TEMPLATE DEFINITION (The main structure of the site) ---
    # We use render_template_string to keep everything in one file
    html = f"""
    <!doctype html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>TechShop - Electronics Store</title>
        <!-- Bootstrap CSS CDN for quick styling -->
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body {{ background-color: #f8f9fa; }}
            .header-nav {{ background-color: #343a40; }}
            .card-hover:hover {{ transform: translateY(-5px); box-shadow: 0 10px 20px rgba(0,0,0,0.1); }}
            .container-section {{ padding: 40px 0; }}
        </style>
    </head>
    <body>

    <!-- Navigation Bar (Header) -->
    <nav class="navbar navbar-expand-lg navbar-dark header-nav">
        <div class="container">
            <a class="navbar-brand" href="/">💻 TechShop</a>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link active" aria-current="page" href="/">Shop</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/cart">🛒 Cart (0)</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>

    <!-- Flash Messages (for success/error notifications) -->
    <div class="container mt-3">
    {{% for message in get_flashed_messages() %}}
        <div class="alert alert-success">{{{{ message }}}}</div>
    {{% endfor %}}

    <!-- Hero/Banner Section -->
    <div class="container-section bg-light text-center mb-5 rounded shadow-sm">
        <h1>The Future of Tech, Delivered.</h1>
        <p class="lead">Explore our curated collection of cutting-edge electronics.</p>
        <a href="#products" class="btn btn-primary btn-lg mt-3">Start Shopping</a>
    </div>

    <!-- Product Listing Section -->
    <div class="container-section" id="products">
        <h2 class="mb-4 text-center">Featured Products</h2>
        <div class="row row-cols-1 row-cols-md-3 g-4">
        """

    # Product Card Generation Loop
    for product_id, product in product_list.items():
        # Ensure the ID is used in the URL parameters
        product_url = f"/product/{product_id}"
        html += f"""
        <div class="col">
            <div class="card h-100 border-0 shadow-sm card-hover" style="transition: all 0.3s;">
                <div class="card-body text-center p-4">
                    <h5 class="card-title text-primary">{product['name']}</h5>
                    <p class="card-text text-muted">{product['description']}</p>
                    <h3 class="text-danger mt-2">${product['price']:.2f}</h3>
                    <a href="{product_url}" class="btn btn-primary w-100 mt-3">View Details</a>
                    <button class="btn btn-outline-success w-100 mt-2 add-to-cart" data-id="{product_id}">Add to Cart</button>
                </div>
            </div>
        </div>
        """

    html += "</div></div>" # Close div.row and container-section

    # Add basic JavaScript for AJAX-like add-to-cart functionality (no page reload needed)
    js_script = f"""
    <script>
        document.addEventListener('DOMContentLoaded', function() {{
            const cartButtons = document.querySelectorAll('.add-to-cart');
            const cartCounter = document.querySelector('.navbar-nav a:last-child');

            cartButtons.forEach(button => {{
                button.addEventListener('click', function() {{
                    const productId = this.getAttribute('data-id');
                    // Simulate adding to cart via a quick AJAX call or redirect (here, we just reload/flash)
                    alert('Product ID ' + productId + ' added to cart (Simulated!). Please check your cart.');

                    // Re-triggering the cart count logic manually for the demo
                    window.location.reload();
                }});
            }});
        }});
    </script>
    """

    return html + js_script

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Displays detailed information for a single product."""
    product = PRODUCTS.get(product_id)

    if not product:
        return render_template_string("""
        <!doctype html><html><head><title>404</title><link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet"></head><body>
        <div class="container mt-5">
            <div class="alert alert-danger"><h1>404 Product Not Found</h1>
            <p>The product you are looking for does not exist.</p>
            <p><a href="/">Go back to the shop</a></p></div>
        </body></html>
        """)

    # --- Template Generation for Product Detail ---
    html = f"""
    <!doctype html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{product['name']} - TechShop</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            .product-container {{ padding: 40px 0; }}
        </style>
    </head>
    <body>

    <!-- Navigation Bar (Header) -->
    <nav class="navbar navbar-expand-lg navbar-dark header-nav">
        <div class="container">
            <a class="navbar-brand" href="/">💻 TechShop</a>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link active" aria-current="page" href="/">Shop</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/cart">🛒 Cart (0)</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>

    <!-- Main Product Content -->
    <div class="container product-container">
        <div class="row">
            <!-- Image Placeholder -->
            <div class="col-md-6 mb-4">
                <div class="bg-light rounded p-5 text-center">
                    <h1 class="display-4">📸 Product Image Placeholder</h1>
                    <p class="text-muted">High-resolution image of the {product['name']} goes here.</p>
                </div>
            </div>

            <!-- Details and Actions -->
            <div class="col-md-6">
                <h1 class="display-3">{product['name']}</h1>
                <p class="lead text-muted">Experience the pinnacle of modern technology.</p>
                <p class="mb-4"><strong>Price:</strong> <span class="text-danger fs-2">${product['price']:.2f}</span></p>

                <h4 class="mt-4">Description</h4>
                <p>{product['description']}</p>

                <div class="mt-5">
                    <div class="input-group mb-3">
                        <label class="input-group-text" for="quantity">Quantity:</label>
                        <input type="number" class="form-control" id="quantity" value="1" min="1" max="10">
                    </div>
                    <button class="btn btn-primary btn-lg w-100" data-product-id="{product_id}" onclick="addToCart({product_id}, document.getElementById('quantity').value)">
                        Add to Cart
                    </button>
                </div>

                <p class="mt-3"><a href="/" class="btn btn-outline-secondary">← Continue Shopping</a></p>
            </div>
        </div>
    </div>

    <script>
        function addToCart(productId, quantity) {{
            // Simulating the cart update logic
            alert('Successfully added ' + quantity + ' units of ID ' + productId + ' to your cart (Simulated).');
            window.location.reload();
        }}
    </script>

    </body>
    </html>
    """
    return render_template_string(html)

@app.route('/cart')
def cart_page():
    """Displays the items currently in the shopping cart."""
    global cart

    # 1. Simulate adding an item when user accesses the cart (if not already added)
    # In a real app, this would be fetched from the user session/DB
    if not cart:
        # Pre-populate a sample cart for demonstration purposes
        cart = {1: 1, 3: 2}

    cart_total = calculate_total(cart)
    cart_items_html = get_cart_html()
    cart_items_count = sum(cart.values()) if cart else 0

    # --- TEMPLATE DEFINITION for Cart ---
    html = f"""
    <!doctype html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Your Shopping Cart - TechShop</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            .header-nav {{ background-color: #343a40; }}
            .cart-container {{ padding: 40px 0; }}
        </style>
    </head>
    <body>

    <!-- Navigation Bar (Header) -->
    <nav class="navbar navbar-expand-lg navbar-dark header-nav">
        <div class="container">
            <a class="navbar-brand" href="/">💻 TechShop</a>
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link" href="/">Shop</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link active" aria-current="page" href="/cart">🛒 Cart ({cart_items_count})</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>

    <!-- Main Cart Content -->
    <div class="container cart-container">
        <h2>🛒 Your Shopping Cart</h2>
        <p class="lead text-muted">Review your items before checkout.</p>

        <div class="row mt-4">
            <!-- Product Table Area -->
            <div class="col-lg-8">
                <div class="card shadow p-3">
                    <table class="table table-striped">
                        <thead>
                            <tr>
                                <th>Product</th>
                                <th>Price</th>
                                <th>Qty</th>
                                <th>Subtotal</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody>
                            {cart_items_html}
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Order Summary -->
            <div class="col-lg-4">
                <div class="card shadow-sm">
                    <div class="card-body">
                        <h3 class="card-title">Order Summary</h3>
                        <hr>
                        <p class="lead">Total Items: <strong>{cart_items_count}</strong></p>
                        <p class="lead">Total: <strong>${cart_total:.2f}</strong></p>
                        <button class="btn btn-primary btn-lg w-100 mt-4" onclick="checkout()">Proceed to Checkout</button>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        function removeFromCart(itemId) {{
            alert("Item ID " + itemId + " removed. (Functionality simulated)");
            window.location.reload();
        }}
        function checkout() {{
            alert("Proceeding to secure checkout! (Functionality simulated)");
        }}
    </script>
    </body>
    </html>
    """
    return render_template_string(html)

# --- Simulation Setup ---

# Mocking the Cart Data Structure
mock_cart = {
    "items": [
        {"id": 101, "name": "Premium Coffee Blend", "price": 19.99, "quantity": 2},
        {"id": 202, "name": "Ceramic Mug Set", "price": 45.00, "quantity": 1},
        {"id": 303, "name": "Coffee Grinder", "price": 79.99, "quantity": 1}
    ]
}

# Helper function to generate table rows
def generate_cart_rows(items):
    """Generate HTML table rows for cart items."""
    rows = ""
    for item in items:
        rows += f"""
                                <tr class="table-hover">
                                    <td>{item['name']}</td>
                                    <td>${item['price']:.2f}</td>
                                </tr>
                                """
    return rows

# Calculate totals
total_items = sum(item['quantity'] for item in mock_cart['items'])
total_price = sum(item['price'] * item['quantity'] for item in mock_cart['items'])
cart_rows_html = generate_cart_rows(mock_cart['items'])

# Generate the simulated output
simulated_html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Shopping Cart - ECommerce</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <div class="container my-5">
        <h1 class="mb-4">🛒 Your Shopping Cart</h1>
        <div class="row">
            <div class="col-lg-8">
                <div class="card shadow-sm mb-4">
                    <div class="card-body">
                        <h2 class="mb-3">Items in Cart</h2>
                        <table class="table table-hover">
                            <thead>
                                <tr class="table-secondary">
                                    <th>Product Name</th>
                                    <th>Price</th>
                                </tr>
                            </thead>
                            <tbody>
{cart_rows_html}
                            </tbody>
                        </table>
                    </div>
                </div>
                <div class="card shadow-sm mb-4">
                    <div class="card-body">
                        <h2 class="mb-3">Order Summary</h2>
                        <div class="text-right p-4 border rounded shadow-sm">
                            <h3 class="mb-3">Summary</h3>
                            <div class="row">
                                <div class="col-md-6">
                                    <p class="lead">Total Items: <strong>{total_items}</strong></p>
                                </div>
                                <div class="col-md-4">
                                    <p class="lead">Subtotal: <strong>${total_price:.2f}</strong></p>
                                </div>
                                <div class="col-md-2">
                                    <p class="lead">Total: <strong>${total_price:.2f}</strong></p>
                                </div>
                            </div>
                            <button class="btn btn-primary btn-lg mt-4" onclick="checkout()">Proceed to Checkout</button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <script>
        function checkout() {{
            alert("Proceeding to secure checkout! (Functionality simulated)");
        }}
        function removeFromCart(itemId) {{
            alert("Item ID " + itemId + " removed. (Functionality simulated)");
        }}
    </script>
</body>
</html>
"""

# Final execution to start the Flask server
if __name__ == "__main__":
    app.run(debug=True)