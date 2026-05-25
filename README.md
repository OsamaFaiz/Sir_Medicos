# SIR MEDICOSE - AI-Based Medical Consultation & Online Medicine Platform

## 📋 Project Overview
**Project Title:** SIR MEDICOSE  
**Tagline:** "Care. Cure. Comfort."  
**Type:** Educational college-level project (NOT a real medical service)

## 🎨 Brand Colors
- **Primary:** Teal #0FB9B1
- **Secondary:** Green #2ECC71
- **Accent:** Yellow-Orange #F5B041
- **Background:** #F9FAFB
- **Text:** #2C3E50

## 🚀 How to Run the Project

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Installation Steps

1. **Navigate to the project directory:**
   ```bash
   cd sir_medicose
   ```

2. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Flask application:**
   ```bash
   python app.py
   ```

4. **Open your browser and visit:**
   ```
   http://localhost:5000
   ```

### Default Admin Credentials
For testing the admin panel:
- **Username:** `admin`
- **Password:** `admin123`

## 📁 Project Structure

```
sir_medicose/
│
├── app.py                 # Main Flask application
├── database.db            # SQLite database (auto-created)
├── requirements.txt       # Python dependencies
│
├── static/
│   ├── css/
│   │   └── style.css     # Global styles with animations
│   ├── js/               # JavaScript files (if needed)
│   ├── images/           # Image assets
│   └── uploads/
│       └── prescriptions/ # Uploaded prescription files
│
└── templates/
    ├── home.html          # Landing page with animations
    ├── login.html         # User/Admin login
    ├── register.html      # User registration
    ├── medicines.html     # Medicine listing & search
    ├── cart.html          # Shopping cart
    ├── prescription.html  # Prescription upload
    ├── chatbot.html       # AI chatbot interface
    ├── admin.html         # Admin dashboard
    ├── admin_medicines.html    # Medicine management
    └── admin_prescriptions.html # Prescription viewer
```

## ✨ Features Implemented

### User Features
- ✅ User registration and login with password hashing
- ✅ Browse medicines with search and category filters
- ✅ Add medicines to cart with quantity selection
- ✅ Place orders
- ✅ Upload prescriptions (image/PDF)
- ✅ AI chatbot for symptom consultation

### Admin Features
- ✅ Admin login (separate credentials)
- ✅ Dashboard with statistics
- ✅ Add/delete medicines
- ✅ View all orders
- ✅ View uploaded prescriptions

### AI Chatbot
- ✅ Rule-based symptom matching
- ✅ Suggests OTC medicines only
- ✅ Provides home remedies
- ✅ Shows warnings and disclaimers
- ✅ Handles common symptoms: fever, headache, cold, stomach issues, allergies, body pain
- ✅ Emergency detection with immediate action alerts

### Animations
- ✅ Floating pills (up-down loop)
- ✅ Pulsing medical "+" icons
- ✅ Drifting background circles
- ✅ Smooth fade-in animations
- ✅ Hover effects on cards and buttons

## 🗄️ Database Schema

### Users Table
- id, username, email, password (hashed), is_admin, created_at

### Medicines Table
- id, name, description, price, category, stock, image_url, is_otc, created_at

### Orders Table
- id, user_id, medicine_id, quantity, total_price, status, created_at

### Prescriptions Table
- id, user_id, filename, filepath, uploaded_at

### Chatbot Logs Table (Optional)
- id, user_id, user_message, bot_response, created_at

## 🎯 Key Technologies

- **Backend:** Python Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript (Vanilla)
- **Animations:** CSS Keyframes + SVG
- **Security:** Werkzeug password hashing
- **File Upload:** Pillow for image handling

## ⚠️ Important Disclaimers

1. **Educational Purpose Only:** This project is for educational demonstration and should NOT be used for real medical consultations or medicine sales.

2. **AI Chatbot Limitations:** The chatbot uses simple rule-based logic and does NOT provide actual medical diagnosis. It only suggests common OTC medicines for educational purposes.

3. **No Real Payments:** This project does not include payment gateway integration.

4. **Security Note:** In a production environment, additional security measures would be required (HTTPS, CSRF protection, input sanitization, etc.).

## 📝 Code Comments

All code files include:
- Clear function/section comments
- Explanation of logic
- College-friendly documentation

## 🎓 Educational Value

This project demonstrates:
- Full-stack web development
- Database design and management
- User authentication and authorization
- File upload handling
- AJAX and asynchronous JavaScript
- Responsive design
- CSS animations
- Rule-based AI logic
- Session management
- Form validation

## 🔒 Safety Features

- Password hashing (not plain text)
- File type validation for uploads
- SQL injection prevention (parameterized queries)
- Session-based authentication
- Input validation on forms
- Medical disclaimers on all relevant pages

## 📞 Support

For college project demonstration purposes, this README provides all necessary information to:
- Set up and run the project
- Understand the codebase
- Explain functionality to evaluators
- Demonstrate features

---

**Remember:** This is an educational project. Always consult qualified healthcare professionals for real medical advice.

**Project Created:** 2024  
**Technology Stack:** Python Flask + SQLite + HTML/CSS/JavaScript
