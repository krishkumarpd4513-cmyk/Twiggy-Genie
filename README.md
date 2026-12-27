# 🍔 Twiggy Genie – AI Food Ordering Assistant

Twiggy Genie is a food ordering platform that allows users to explore restaurants, view menus, manage carts, place orders, and interact with food-ordering functionality through an MCP server.

## 🚀 Features

### 1. Commerce Backend
- Restaurant search by city.
- Restaurant menu browsing.
- Add dishes to cart.
- View cart and order details.
- Place and cancel orders.
- Track order status.
- Restaurant reviews and ratings.

### 2. MCP Server

Built using FastMCP.

The project provides 8 MCP tools:

1. `search_restaurants` – Search restaurants by city.
2. `get_menu` – Get restaurant menus.
3. `add_to_cart` – Add dishes to cart.
4. `view_cart` – View cart items.
5. `preview_order` – Preview cart before ordering.
6. `place_order` – Place an order with confirmation.
7. `track_order` – Track order details.
8. `cancel_order` – Cancel an order.

### 3. Genie Web Assistant

A browser-based rule-driven assistant that connects with the backend API.

Supported operations:
- Search restaurants.
- Show restaurant menus.
- Add dishes to cart.
- Preview cart.

### 4. Additional Features
- User preferences.
- Allergen management.
- Smart food recommendations.
- Restaurant ratings and reviews.
- Diet-related filtering.

## 🛠️ Technologies Used

- Python
- FastAPI
- SQLAlchemy
- SQLite
- HTML
- CSS
- JavaScript
- FastMCP
- Pytest

## 📁 Project Structure

```text
Twiggy-Genie/
│
├── backend/
│   ├── main.py
│   ├── model.py
│   ├── database.py
│   ├── create_tables.py
│   ├── import_data.py
│   └── verify_data.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── genie.html
│
├── tests/
│   └── test_api.py
│
├── dataset/
├── mcp_server.py
├── test_mcp.py
├── README.md
└── .gitignore
```

## ⚙️ Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/krishkumarpd4513-cmyk/Twiggy-Genie.git
```

```bash
cd Twiggy-Genie
```

### Step 2: Create Virtual Environment

```bash
python -m venv .venv
```

Activate:

Windows PowerShell:

```powershell
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install fastapi uvicorn sqlalchemy pandas fastmcp requests pytest httpx
```

### Step 4: Start Backend

```bash
uvicorn backend.main:app --reload
```

Backend:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

### Step 5: Start MCP Server

Open another terminal:

```bash
.venv\Scripts\activate
```

```bash
python mcp_server.py
```

MCP Server:

http://127.0.0.1:8001/mcp

### Step 6: Start Frontend

Open another terminal:

```bash
cd frontend
```

```bash
python -m http.server 5500
```

Main Website:

http://localhost:5500

Genie Assistant:

http://localhost:5500/genie.html

## 🧪 Testing

Run API evaluation tests:

```bash
python -m pytest tests/test_api.py -v
```

Result:

**25 API test scenarios passed.**

MCP tools can be tested using:

```bash
python test_mcp.py
```

## 🔮 Future Improvements

- Integrate an LLM-powered conversational agent.
- Connect the Genie Web Assistant directly with MCP tools.
- Expand end-to-end evaluation coverage.
- Improve authentication and payment integration.
- Add real-time order notifications.

## 👨‍💻 Developer

**Krish Kumar**

B.Tech Computer Science and Engineering

GitHub: https://github.com/krishkumarpd4513-cmyk

## 📄 License

This project is developed for educational and demonstration purposes.