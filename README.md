# Digital Peer Support System

A web application for peer support with bilingual support (English/Bahasa Melayu).

## Setup Instructions

### 1. Create Virtual Environment (if not already created)
```bash
python3 -m venv venv
```

### 2. Activate Virtual Environment

**On macOS/Linux:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

### 5. Access the Application
Open your browser and go to:
- Homepage: `http://127.0.0.1:5000/`
- Login Page: `http://127.0.0.1:5000/login`
- Register Page: `http://127.0.0.1:5000/register`
- Dashboard: `http://127.0.0.1:5000/dashboard` (requires login)

## Required Images
Make sure you have these images in the `static/images/` folder:
- `logo.jpg` - Logo for the homepage header
- `icon.png` - Icon for the homepage
- `wallpaper.jpg` - Background wallpaper
- `logo2.png` - (Optional, not currently used)

## Features
- Bilingual support (English/Bahasa Melayu)
- Responsive design for web and mobile
- Homepage with information sections
- User authentication (Login/Register)
- CSV file-based database for user storage
- Password hashing for security
- Session management

## Database
The application uses a CSV file (`users.csv`) to store user information:
- Username (unique)
- Password (hashed using Werkzeug)
- Registration timestamp
- User ID

The CSV file is automatically created when you first run the application. No database setup required!

## Routes
- `/` - Homepage
- `/login` - Login page
- `/register` - Registration page
- `/dashboard` - User dashboard (requires login)
- `/logout` - Logout and clear session


