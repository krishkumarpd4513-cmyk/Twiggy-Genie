# 🍔 Twiggy Genie – Smart Food Ordering System

## 📌 About the Project

Twiggy Genie is a smart food ordering web application that allows users to explore restaurants, view menus, add food items to their cart, place orders, and receive personalized food recommendations.

The application uses a Python-based backend and a simple, interactive frontend.

## 🚀 Features

- Search restaurants by city.
- Explore restaurant menus.
- Add food items to cart.
- View cart and calculate total price.
- Place food orders.
- View order history.
- Cancel orders and update order status.
- Submit restaurant reviews and ratings.
- Get smart food recommendations.
- Manage user allergen preferences.
- Manage restaurant availability.

## 🛠️ Technologies Used

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite

### Frontend
- HTML
- CSS
- JavaScript

### API Testing
- Swagger UI

## 📂 Project Structure

```text
twiggy_genie_v1/
│
├── backend/
│   ├── main.py
│   ├── model.py
│   └── database.py
│
├── dataset/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── twiggy_genie.db
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone or Download the Project

Download the project and open its folder in VS Code.

### 2. Activate Virtual Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate
```

### 3. Install Dependencies

```bash
pip install fastapi uvicorn sqlalchemy
```

### 4. Start Backend Server

Run this command from the project root:

```bash
uvicorn backend.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

### 5. Open API Documentation

http://127.0.0.1:8000/docs

### 6. Start Frontend Server

Open a second terminal:

```bash
cd frontend
python -m http.server 5500
```

Frontend URL:

http://localhost:5500

## 🔗 Main API Modules

- Restaurant Management
- User Management
- Menu Management
- Cart Management
- Order Management
- Review and Rating
- Smart Recommendations
- Allergen Management
- Restaurant Availability

## 🎯 Project Objective

The main objective of Twiggy Genie is to provide a convenient food ordering platform with restaurant discovery, order management, and personalized food recommendations.

## 👨‍💻 Project Status

Backend API development, API testing, and frontend integration have been completed. The application supports the main restaurant discovery and food ordering workflows.

---

**Twiggy Genie – Good Food, Great Mood! ❤️**