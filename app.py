"""
SIR MEDICOSE - AI-Based Medical Consultation & Online Medicine Platform
Main Flask Application File
Educational Project - Not for Real Medical Use
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import sqlite3
import os
import json
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'sir_medicose_secret_key_2024'  # Change this in production
app.config['UPLOAD_FOLDER'] = 'static/uploads/prescriptions'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Favicon route
@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static', 'images'), 'logo.png', mimetype='image/png')

def generate_order_number():
    """Generate a unique order number like SM-20260521-XXXX"""
    date_part = datetime.now().strftime('%Y%m%d')
    unique_part = uuid.uuid4().hex[:6].upper()
    return f"SM-{date_part}-{unique_part}"

# Database initialization
def init_db():
    """Initialize the SQLite database with required tables"""
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        is_admin INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Medicines table
    c.execute('''CREATE TABLE IF NOT EXISTS medicines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        price REAL NOT NULL,
        category TEXT,
        stock INTEGER DEFAULT 0,
        image_url TEXT,
        is_otc INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    
    # Legacy orders table (kept for backward compatibility)
    c.execute('''CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        medicine_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        total_price REAL NOT NULL,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (medicine_id) REFERENCES medicines (id)
    )''')
    
    # Addresses table
    c.execute('''CREATE TABLE IF NOT EXISTS addresses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        full_name TEXT NOT NULL,
        mobile TEXT NOT NULL,
        house_no TEXT NOT NULL,
        area TEXT NOT NULL,
        landmark TEXT DEFAULT '',
        city TEXT NOT NULL,
        state TEXT NOT NULL,
        pincode TEXT NOT NULL,
        is_default INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # New grouped orders table
    c.execute('''CREATE TABLE IF NOT EXISTS orders_v2 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_number TEXT UNIQUE NOT NULL,
        user_id INTEGER NOT NULL,
        patient_name TEXT NOT NULL,
        patient_age INTEGER,
        patient_gender TEXT,
        patient_phone TEXT NOT NULL,
        address_id INTEGER,
        address_snapshot TEXT,
        payment_method TEXT NOT NULL,
        payment_status TEXT DEFAULT 'pending',
        subtotal REAL NOT NULL,
        delivery_fee REAL DEFAULT 5.00,
        total REAL NOT NULL,
        status TEXT DEFAULT 'Pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (address_id) REFERENCES addresses (id)
    )''')
    
    # Order items table
    c.execute('''CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        medicine_id INTEGER NOT NULL,
        medicine_name TEXT NOT NULL,
        medicine_price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        subtotal REAL NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders_v2 (id),
        FOREIGN KEY (medicine_id) REFERENCES medicines (id)
    )''')
    
    # Prescriptions table
    c.execute('''CREATE TABLE IF NOT EXISTS prescriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        filename TEXT NOT NULL,
        filepath TEXT NOT NULL,
        uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Chatbot logs table (optional - for tracking)
    c.execute('''CREATE TABLE IF NOT EXISTS chatbot_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        user_message TEXT NOT NULL,
        bot_response TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )''')
    
    # Create default admin user if not exists
    c.execute("SELECT * FROM users WHERE username = 'admin'")
    if not c.fetchone():
        admin_password = generate_password_hash('admin123')
        c.execute("INSERT INTO users (username, email, password, is_admin) VALUES (?, ?, ?, ?)",
                  ('admin', 'admin@sirmedicose.com', admin_password, 1))
    
    # Add sample medicines if table is empty
    c.execute("SELECT COUNT(*) FROM medicines")
    if c.fetchone()[0] == 0:
        sample_medicines = [
            ('Paracetamol 500mg', 'Pain relief and fever reducer', 5.99, 'Pain Relief', 100, '/static/images/paracetamol.jpg', 1),
            ('Ibuprofen 400mg', 'Anti-inflammatory pain reliever', 7.99, 'Pain Relief', 80, '/static/images/ibuprofen.jpg', 1),
            ('Cetirizine 10mg', 'Antihistamine for allergies', 6.49, 'Allergy', 60, '/static/images/cetirizine.jpg', 1),
            ('Vitamin C 1000mg', 'Immune system support', 12.99, 'Vitamins', 120, '/static/images/vitaminc.jpg', 1),
            ('Cough Syrup', 'Relief from cough and cold', 8.99, 'Cold & Flu', 50, '/static/images/coughsyrup.jpg', 1),
            ('Antacid Tablets', 'Relief from acidity and heartburn', 4.99, 'Digestive', 90, '/static/images/antacid.jpg', 1),
        ]
        c.executemany("INSERT INTO medicines (name, description, price, category, stock, image_url, is_otc) VALUES (?, ?, ?, ?, ?, ?, ?)", 
                      sample_medicines)
    
    conn.commit()
    conn.close()

# Helper function to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Database helper function
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# ==================== ROUTES ====================

# Home Page
@app.route('/')
def home():
    return render_template('home.html')

# User Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required!', 'error')
            return redirect(url_for('register'))
        
        if password != confirm_password:
            flash('Passwords do not match!', 'error')
            return redirect(url_for('register'))
        
        # Hash password
        hashed_password = generate_password_hash(password)
        
        try:
            conn = get_db_connection()
            conn.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                        (username, email, hashed_password))
            conn.commit()
            conn.close()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists!', 'error')
            return redirect(url_for('register'))
    
    return render_template('register.html')

# User Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_admin'] = user['is_admin']
            
            if user['is_admin']:
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('medicines'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

# User Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))

# Medicine Listing Page
@app.route('/medicines')
def medicines():
    search_query = request.args.get('search', '')
    category = request.args.get('category', '')
    
    conn = get_db_connection()
    
    if search_query:
        medicines = conn.execute(
            "SELECT * FROM medicines WHERE name LIKE ? OR description LIKE ?",
            (f'%{search_query}%', f'%{search_query}%')
        ).fetchall()
    elif category:
        medicines = conn.execute("SELECT * FROM medicines WHERE category = ?", (category,)).fetchall()
    else:
        medicines = conn.execute("SELECT * FROM medicines").fetchall()
    
    categories = conn.execute("SELECT DISTINCT category FROM medicines").fetchall()
    conn.close()
    
    return render_template('medicines.html', medicines=medicines, categories=categories)

# Add to Cart (Session-based cart)
@app.route('/add_to_cart/<int:medicine_id>', methods=['POST'])
def add_to_cart(medicine_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    quantity = int(request.form.get('quantity', 1))
    
    if 'cart' not in session:
        session['cart'] = {}
    
    cart = session['cart']
    
    if str(medicine_id) in cart:
        cart[str(medicine_id)] += quantity
    else:
        cart[str(medicine_id)] = quantity
    
    session['cart'] = cart
    session.modified = True
    
    cart_count = sum(cart.values())
    return jsonify({'success': True, 'message': 'Added to cart!', 'cart_count': cart_count})

# Cart count API
@app.route('/api/cart/count')
def cart_count_api():
    cart = session.get('cart', {})
    return jsonify({'count': sum(cart.values()) if cart else 0})

# Remove from cart
@app.route('/api/cart/remove/<int:medicine_id>', methods=['POST'])
def cart_remove(medicine_id):
    if 'cart' in session and str(medicine_id) in session['cart']:
        cart = session['cart']
        del cart[str(medicine_id)]
        session['cart'] = cart
        session.modified = True
    return jsonify({'success': True, 'cart_count': sum(session.get('cart', {}).values())})

# Update cart quantity
@app.route('/api/cart/update/<int:medicine_id>', methods=['POST'])
def cart_update(medicine_id):
    quantity = int(request.form.get('quantity', 1))
    if quantity < 1:
        quantity = 1
    if 'cart' in session and str(medicine_id) in session['cart']:
        cart = session['cart']
        cart[str(medicine_id)] = quantity
        session['cart'] = cart
        session.modified = True
    return jsonify({'success': True, 'cart_count': sum(session.get('cart', {}).values())})

# View Cart
@app.route('/cart')
def cart():
    if 'user_id' not in session:
        flash('Please login to view cart', 'error')
        return redirect(url_for('login'))
    
    cart_items = []
    total = 0
    
    if 'cart' in session and session['cart']:
        conn = get_db_connection()
        for medicine_id, quantity in session['cart'].items():
            medicine = conn.execute("SELECT * FROM medicines WHERE id = ?", (medicine_id,)).fetchone()
            if medicine:
                subtotal = medicine['price'] * quantity
                cart_items.append({
                    'id': medicine['id'],
                    'name': medicine['name'],
                    'price': medicine['price'],
                    'quantity': quantity,
                    'subtotal': subtotal,
                    'stock': medicine['stock']
                })
                total += subtotal
        conn.close()
    
    return render_template('cart.html', cart_items=cart_items, total=total)

# Checkout Page
@app.route('/checkout')
def checkout():
    if 'user_id' not in session:
        flash('Please login to checkout', 'error')
        return redirect(url_for('login'))
    if 'cart' not in session or not session['cart']:
        flash('Your cart is empty', 'error')
        return redirect(url_for('cart'))
    
    conn = get_db_connection()
    user_id = session['user_id']
    addresses = conn.execute("SELECT * FROM addresses WHERE user_id = ? ORDER BY is_default DESC", (user_id,)).fetchall()
    
    cart_items = []
    subtotal = 0
    for medicine_id, quantity in session['cart'].items():
        medicine = conn.execute("SELECT * FROM medicines WHERE id = ?", (medicine_id,)).fetchone()
        if medicine:
            item_subtotal = medicine['price'] * quantity
            cart_items.append({
                'id': medicine['id'],
                'name': medicine['name'],
                'price': medicine['price'],
                'quantity': quantity,
                'subtotal': item_subtotal
            })
            subtotal += item_subtotal
    conn.close()
    
    delivery_fee = 5.00
    total = subtotal + delivery_fee
    
    return render_template('checkout.html', cart_items=cart_items, subtotal=subtotal, delivery_fee=delivery_fee, total=total, addresses=addresses)

# Address API - Add
@app.route('/api/addresses', methods=['POST'])
def add_address():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    
    data = request.get_json() if request.is_json else request.form
    user_id = session['user_id']
    conn = get_db_connection()
    
    # If setting as default, unset others
    if data.get('is_default'):
        conn.execute("UPDATE addresses SET is_default = 0 WHERE user_id = ?", (user_id,))
    
    conn.execute("""INSERT INTO addresses (user_id, full_name, mobile, house_no, area, landmark, city, state, pincode, is_default)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, data.get('full_name'), data.get('mobile'), data.get('house_no'),
         data.get('area'), data.get('landmark', ''), data.get('city'),
         data.get('state'), data.get('pincode'), 1 if data.get('is_default') else 0))
    conn.commit()
    
    new_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()
    return jsonify({'success': True, 'id': new_id})

# Address API - Get all
@app.route('/api/addresses', methods=['GET'])
def get_addresses():
    if 'user_id' not in session:
        return jsonify([])
    conn = get_db_connection()
    addresses = conn.execute("SELECT * FROM addresses WHERE user_id = ? ORDER BY is_default DESC", (session['user_id'],)).fetchall()
    conn.close()
    return jsonify([dict(a) for a in addresses])

# Address API - Delete
@app.route('/api/addresses/<int:addr_id>', methods=['DELETE'])
def delete_address(addr_id):
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    conn = get_db_connection()
    conn.execute("DELETE FROM addresses WHERE id = ? AND user_id = ?", (addr_id, session['user_id']))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

# Place Order (New - uses orders_v2)
@app.route('/place_order', methods=['POST'])
def place_order():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    if 'cart' not in session or not session['cart']:
        return jsonify({'success': False, 'message': 'Cart is empty'}), 400
    
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'Invalid request'}), 400
    
    patient_name = data.get('patient_name')
    patient_phone = data.get('patient_phone')
    address_id = data.get('address_id')
    payment_method = data.get('payment_method')
    
    if not all([patient_name, patient_phone, address_id, payment_method]):
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    conn = get_db_connection()
    user_id = session['user_id']
    
    # Get address snapshot
    address = conn.execute("SELECT * FROM addresses WHERE id = ? AND user_id = ?", (address_id, user_id)).fetchone()
    if not address:
        conn.close()
        return jsonify({'success': False, 'message': 'Invalid address'}), 400
    
    address_snapshot = json.dumps(dict(address))
    
    # Calculate totals
    subtotal = 0
    items_data = []
    for medicine_id, quantity in session['cart'].items():
        medicine = conn.execute("SELECT * FROM medicines WHERE id = ?", (medicine_id,)).fetchone()
        if medicine:
            item_sub = medicine['price'] * quantity
            subtotal += item_sub
            items_data.append({
                'medicine_id': int(medicine_id),
                'medicine_name': medicine['name'],
                'medicine_price': medicine['price'],
                'quantity': quantity,
                'subtotal': item_sub
            })
    
    delivery_fee = 5.00
    total = subtotal + delivery_fee
    order_number = generate_order_number()
    payment_status = 'completed' if payment_method != 'COD' else 'pending'
    
    # Insert order
    conn.execute("""INSERT INTO orders_v2 (order_number, user_id, patient_name, patient_age, patient_gender, patient_phone,
        address_id, address_snapshot, payment_method, payment_status, subtotal, delivery_fee, total, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending')""",
        (order_number, user_id, patient_name, data.get('patient_age'), data.get('patient_gender'),
         patient_phone, address_id, address_snapshot, payment_method, payment_status, subtotal, delivery_fee, total))
    
    order_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    
    # Insert order items
    for item in items_data:
        conn.execute("""INSERT INTO order_items (order_id, medicine_id, medicine_name, medicine_price, quantity, subtotal)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (order_id, item['medicine_id'], item['medicine_name'], item['medicine_price'], item['quantity'], item['subtotal']))
    
    conn.commit()
    conn.close()
    
    session['cart'] = {}
    session.modified = True
    
    return jsonify({'success': True, 'message': 'Order placed successfully!', 'order_number': order_number})

# Order Confirmation
@app.route('/order_confirmation/<order_number>')
def order_confirmation(order_number):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    order = conn.execute("SELECT * FROM orders_v2 WHERE order_number = ? AND user_id = ?", (order_number, session['user_id'])).fetchone()
    if not order:
        conn.close()
        flash('Order not found', 'error')
        return redirect(url_for('home'))
    items = conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order['id'],)).fetchall()
    conn.close()
    return render_template('order_confirmation.html', order=order, items=items)

# User Order History
@app.route('/orders')
def user_orders():
    if 'user_id' not in session:
        flash('Please login to view orders', 'error')
        return redirect(url_for('login'))
    conn = get_db_connection()
    orders = conn.execute("SELECT * FROM orders_v2 WHERE user_id = ? ORDER BY created_at DESC", (session['user_id'],)).fetchall()
    conn.close()
    return render_template('orders.html', orders=orders)

# Order Detail
@app.route('/orders/<order_number>')
def order_detail(order_number):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    order = conn.execute("SELECT * FROM orders_v2 WHERE order_number = ? AND user_id = ?", (order_number, session['user_id'])).fetchone()
    if not order:
        conn.close()
        flash('Order not found', 'error')
        return redirect(url_for('user_orders'))
    items = conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order['id'],)).fetchall()
    address = json.loads(order['address_snapshot']) if order['address_snapshot'] else {}
    conn.close()
    return render_template('order_detail.html', order=order, items=items, address=address)

# Reorder
@app.route('/api/reorder/<int:order_id>', methods=['POST'])
def reorder(order_id):
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    conn = get_db_connection()
    items = conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,)).fetchall()
    conn.close()
    if not items:
        return jsonify({'success': False, 'message': 'Order not found'}), 404
    if 'cart' not in session:
        session['cart'] = {}
    cart = session['cart']
    for item in items:
        mid = str(item['medicine_id'])
        cart[mid] = cart.get(mid, 0) + item['quantity']
    session['cart'] = cart
    session.modified = True
    return jsonify({'success': True, 'cart_count': sum(cart.values())})

# Prescription Upload
@app.route('/prescription', methods=['GET', 'POST'])
def prescription():
    if 'user_id' not in session:
        flash('Please login to upload prescription', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        if 'prescription_file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['prescription_file']
        
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            # Add timestamp to filename to make it unique
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{session['user_id']}_{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Save to database
            conn = get_db_connection()
            conn.execute(
                "INSERT INTO prescriptions (user_id, filename, filepath) VALUES (?, ?, ?)",
                (session['user_id'], filename, filepath)
            )
            conn.commit()
            conn.close()
            
            flash('Prescription uploaded successfully!', 'success')
            return redirect(url_for('prescription'))
        else:
            flash('Invalid file type. Only PNG, JPG, JPEG, and PDF allowed.', 'error')
    
    return render_template('prescription.html')

# AI Chatbot Page
@app.route('/chatbot')
def chatbot():
    return render_template('chatbot.html')

# AI Chatbot API
@app.route('/api/chatbot', methods=['POST'])
def chatbot_api():
    user_message = request.json.get('message', '').lower()
    
    # Rule-based chatbot logic
    response = get_chatbot_response(user_message)
    
    # Log conversation (optional)
    if 'user_id' in session:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO chatbot_logs (user_id, user_message, bot_response) VALUES (?, ?, ?)",
            (session['user_id'], user_message, response)
        )
        conn.commit()
        conn.close()
    
    return jsonify({'response': response})

def get_chatbot_response(message):
    """Rule-based chatbot logic for symptom matching"""
    
    disclaimer = "\n\n⚠️ DISCLAIMER: This is for educational purposes only. Not a substitute for professional medical advice."
    
    # Fever symptoms
    if any(word in message for word in ['fever', 'temperature', 'hot', 'burning']):
        if any(word in message for word in ['headache', 'head pain', 'head ache']):
            return f"""🌡️ **Possible Issue:** Mild viral fever with headache

💊 **OTC Medicine:** Paracetamol 500mg (Take as directed)

🏠 **Home Remedies:**
- Rest and stay hydrated
- Drink plenty of fluids
- Apply cold compress on forehead
- Avoid heavy meals

⚠️ **Warning:** If fever persists for more than 3 days or exceeds 102°F, consult a doctor immediately.{disclaimer}"""
        else:
            return f"""🌡️ **Possible Issue:** Mild fever

💊 **OTC Medicine:** Paracetamol 500mg

🏠 **Home Remedies:**
- Rest adequately
- Drink warm water
- Light diet

⚠️ **Warning:** Consult a doctor if symptoms worsen.{disclaimer}"""
    
    # Headache
    elif any(word in message for word in ['headache', 'head pain', 'migraine']):
        return f"""🤕 **Possible Issue:** Headache/Tension headache

💊 **OTC Medicine:** Paracetamol or Ibuprofen

🏠 **Home Remedies:**
- Rest in a quiet, dark room
- Apply cold/warm compress
- Stay hydrated
- Avoid screen time

⚠️ **Warning:** If severe or persistent, consult a doctor.{disclaimer}"""
    
    # Cold and Cough
    elif any(word in message for word in ['cold', 'cough', 'sneeze', 'runny nose', 'congestion']):
        return f"""🤧 **Possible Issue:** Common cold/Upper respiratory infection

💊 **OTC Medicine:** 
- Cough syrup
- Cetirizine for allergies
- Steam inhalation

🏠 **Home Remedies:**
- Warm water with honey and lemon
- Steam inhalation
- Rest and fluids
- Ginger tea

⚠️ **Warning:** If symptoms persist beyond 7 days, consult a doctor.{disclaimer}"""
    
    # Stomach issues
    elif any(word in message for word in ['stomach', 'acidity', 'heartburn', 'indigestion', 'gas']):
        return f"""🤢 **Possible Issue:** Acidity/Indigestion

💊 **OTC Medicine:** Antacid tablets

🏠 **Home Remedies:**
- Avoid spicy and oily foods
- Eat small, frequent meals
- Drink buttermilk
- Avoid lying down immediately after eating

⚠️ **Warning:** If severe abdominal pain, consult a doctor.{disclaimer}"""
    
    # Allergy
    elif any(word in message for word in ['allergy', 'itching', 'rash', 'skin', 'allergic']):
        return f"""🌸 **Possible Issue:** Allergic reaction

💊 **OTC Medicine:** Cetirizine 10mg (antihistamine)

🏠 **Home Remedies:**
- Avoid known allergens
- Keep skin moisturized
- Cold compress for itching
- Stay in clean environment

⚠️ **Warning:** If breathing difficulty or severe swelling, seek emergency help immediately.{disclaimer}"""
    
    # Body pain
    elif any(word in message for word in ['body pain', 'muscle pain', 'joint pain', 'back pain']):
        return f"""💪 **Possible Issue:** Muscle/Body pain

💊 **OTC Medicine:** Ibuprofen 400mg (anti-inflammatory)

🏠 **Home Remedies:**
- Rest the affected area
- Warm compress
- Gentle stretching
- Adequate sleep

⚠️ **Warning:** If pain is severe or persistent, consult a doctor.{disclaimer}"""
    
    # Emergency keywords
    elif any(word in message for word in ['emergency', 'severe', 'bleeding', 'unconscious', 'chest pain', 'breathless']):
        return f"""🚨 **EMERGENCY ALERT**

This appears to be a medical emergency. 

⚠️ **IMMEDIATE ACTION REQUIRED:**
- Call emergency services (ambulance) immediately
- Do NOT rely on self-medication
- Seek professional medical help NOW

This chatbot CANNOT handle emergencies.{disclaimer}"""
    
    # Greeting
    elif any(word in message for word in ['hi', 'hello', 'hey', 'good morning', 'good evening']):
        return f"""👋 Hello! I'm SIR MEDICOSE AI Assistant.

I can help you with:
- Common symptoms and OTC medicines
- Home remedies
- General health guidance

Please describe your symptoms, and I'll try to help.

{disclaimer}"""
    
    # Default response
    else:
        return f"""I understand you're experiencing some health concerns. 

Could you please describe your symptoms more specifically? For example:
- Do you have fever?
- Any headache or body pain?
- Cough or cold?
- Stomach issues?
- Allergies?

This will help me provide better guidance.{disclaimer}"""

# ==================== ADMIN ROUTES ====================

@app.route('/admin')
def admin_dashboard():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Admin access required', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    total_users = conn.execute("SELECT COUNT(*) FROM users WHERE is_admin = 0").fetchone()[0]
    total_medicines = conn.execute("SELECT COUNT(*) FROM medicines").fetchone()[0]
    total_orders = conn.execute("SELECT COUNT(*) FROM orders_v2").fetchone()[0]
    total_prescriptions = conn.execute("SELECT COUNT(*) FROM prescriptions").fetchone()[0]
    
    recent_orders = conn.execute("""
        SELECT o.*, u.username 
        FROM orders_v2 o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC
        LIMIT 10
    """).fetchall()
    
    conn.close()
    
    return render_template('admin.html', 
                         total_users=total_users,
                         total_medicines=total_medicines,
                         total_orders=total_orders,
                         total_prescriptions=total_prescriptions,
                         recent_orders=recent_orders)

# Admin Orders Page
@app.route('/admin/orders')
def admin_orders():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Admin access required', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    orders = conn.execute("""
        SELECT o.*, u.username 
        FROM orders_v2 o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC
    """).fetchall()
    
    # Status counts
    status_counts = {}
    for s in ['Pending', 'Confirmed', 'Packed', 'Shipped', 'Delivered', 'Cancelled']:
        status_counts[s] = conn.execute("SELECT COUNT(*) FROM orders_v2 WHERE status = ?", (s,)).fetchone()[0]
    
    conn.close()
    return render_template('admin_orders.html', orders=orders, status_counts=status_counts)

# Admin Order Detail
@app.route('/admin/orders/<int:order_id>')
def admin_order_detail(order_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    conn = get_db_connection()
    order = conn.execute("""SELECT o.*, u.username FROM orders_v2 o JOIN users u ON o.user_id = u.id WHERE o.id = ?""", (order_id,)).fetchone()
    if not order:
        conn.close()
        flash('Order not found', 'error')
        return redirect(url_for('admin_orders'))
    items = conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order_id,)).fetchall()
    address = json.loads(order['address_snapshot']) if order['address_snapshot'] else {}
    conn.close()
    return render_template('admin_order_detail.html', order=order, items=items, address=address)

# Admin Update Order Status
@app.route('/admin/orders/<int:order_id>/status', methods=['POST'])
def admin_update_order_status(order_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False}), 401
    
    new_status = request.form.get('status')
    valid_statuses = ['Pending', 'Confirmed', 'Packed', 'Shipped', 'Delivered', 'Cancelled']
    if new_status not in valid_statuses:
        flash('Invalid status', 'error')
        return redirect(url_for('admin_orders'))
    
    conn = get_db_connection()
    conn.execute("UPDATE orders_v2 SET status = ? WHERE id = ?", (new_status, order_id))
    conn.commit()
    conn.close()
    
    flash(f'Order status updated to {new_status}', 'success')
    return redirect(url_for('admin_orders'))

@app.route('/admin/medicines')
def admin_medicines():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Admin access required', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    medicines = conn.execute("SELECT * FROM medicines ORDER BY created_at DESC").fetchall()
    conn.close()
    
    return render_template('admin_medicines.html', medicines=medicines)

@app.route('/admin/add_medicine', methods=['POST'])
def admin_add_medicine():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    name = request.form.get('name')
    description = request.form.get('description')
    price = float(request.form.get('price'))
    category = request.form.get('category')
    stock = int(request.form.get('stock'))
    image_url = request.form.get('image_url', '/static/images/default.jpg')
    is_otc = int(request.form.get('is_otc', 1))
    
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO medicines (name, description, price, category, stock, image_url, is_otc) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (name, description, price, category, stock, image_url, is_otc)
    )
    conn.commit()
    conn.close()
    
    flash('Medicine added successfully!', 'success')
    return redirect(url_for('admin_medicines'))

@app.route('/admin/edit_medicine/<int:medicine_id>', methods=['POST'])
def admin_edit_medicine(medicine_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    name = request.form.get('name')
    description = request.form.get('description')
    price = float(request.form.get('price'))
    category = request.form.get('category')
    stock = int(request.form.get('stock'))
    
    conn = get_db_connection()
    conn.execute(
        "UPDATE medicines SET name=?, description=?, price=?, category=?, stock=? WHERE id=?",
        (name, description, price, category, stock, medicine_id)
    )
    conn.commit()
    conn.close()
    
    flash('Medicine updated successfully!', 'success')
    return redirect(url_for('admin_medicines'))

@app.route('/admin/delete_medicine/<int:medicine_id>', methods=['POST'])
def admin_delete_medicine(medicine_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    
    conn = get_db_connection()
    conn.execute("DELETE FROM medicines WHERE id=?", (medicine_id,))
    conn.commit()
    conn.close()
    
    flash('Medicine deleted successfully!', 'success')
    return redirect(url_for('admin_medicines'))

@app.route('/admin/prescriptions')
def admin_prescriptions():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Admin access required', 'error')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    prescriptions = conn.execute("""
        SELECT p.*, u.username 
        FROM prescriptions p
        JOIN users u ON p.user_id = u.id
        ORDER BY p.uploaded_at DESC
    """).fetchall()
    conn.close()
    
    return render_template('admin_prescriptions.html', prescriptions=prescriptions)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
