# MarketIQ — AI-Powered Marketing & Business Decision Intelligence Platform

> **Final-Year College Capstone Project**  
> A full-stack, secure, machine learning-driven web application designed to turn multi-channel marketing datasets into real-time business analytics, predictive sales forecasts, automated strategic recommendations, and interactive AI chatbot intelligence.

---

## 🌟 Executive Summary

MarketIQ is not a static demonstration or mock frontend. It is a **production-ready full-stack software application** engineered with:
- **Python & Flask** backend architecture using the application factory pattern.
- **SQLite & SQLAlchemy ORM** relational database with strict per-user multi-tenant data isolation.
- **Scikit-learn** real regression forecasting with train-test data evaluation ($R^2$, MAE, RMSE).
- **Pandas & NumPy** analytics engine calculating true ROAS, CAC, CTR, Conversion Rate, and AOV.
- **Interactive Business Intelligence Chatbot** querying authenticated database records in real-time.
- **Enterprise-Grade Cybersecurity Architecture** with Werkzeug password hashing, CSRF protection, SQL injection prevention, login rate-limiting, and Role-Based Access Control (RBAC).

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | HTML5, CSS3, JavaScript (ES6+), Bootstrap 5.3, FontAwesome 6, Chart.js 4.4 |
| **Backend** | Python 3.12, Flask 3.1, Werkzeug 3.1 |
| **Database & ORM** | SQLite 3, SQLAlchemy 2.0, Flask-SQLAlchemy 3.1 |
| **Authentication & Security** | Flask-Login 0.6, Flask-WTF 1.3 (CSRF), Flask-Limiter 4.1, `itsdangerous` |
| **Data Analytics** | Pandas 2.3, NumPy 2.2, OpenPyXL 3.1 |
| **Machine Learning** | Scikit-learn 1.9 (Linear Regression, Ridge, Train-Test Split, Error Metrics) |
| **Testing** | Pytest 9.0 (30 Automated Unit, Security, & Integration Tests) |

---

## 🔒 Security Architecture & Defensive Mechanisms

1. **Password Security**: Passwords are never stored in plaintext. Hashed using Werkzeug `scrypt`/`pbkdf2` algorithms with unique per-user salts.
2. **CSRF Protection**: Every state-changing form and asynchronous AJAX/fetch request is protected by Flask-WTF CSRF tokens (`X-CSRFToken` header).
3. **SQL Injection Prevention**: 100% of queries use SQLAlchemy ORM parameterized statements. Zero raw query concatenation.
4. **XSS Protection & Output Sanitization**: Jinja2 autoescaping is enforced across all templates. User input and file metadata are sanitized.
5. **Session Security**: Session cookies are configured with `HttpOnly=True`, `SameSite=Lax`, and `Secure` flag options. Automatic session regeneration upon login prevents session fixation.
6. **Brute-Force & Rate Limiting**: Flask-Limiter throttles repeated login attempts (`15 per minute`). After 5 consecutive failed attempts, user accounts are automatically locked for 15 minutes.
7. **Secure File Upload Pipeline**:
   - Only `.csv`, `.xlsx`, and `.xls` extensions are allowed.
   - Header magic-byte inspection blocks disguised Windows PE (`MZ`) and Linux ELF binaries.
   - Maximum upload size capped at 16MB (`MAX_CONTENT_LENGTH`).
   - Server filenames sanitized with UUID prefixes preventing directory traversal attacks.
8. **Role-Based Access Control (RBAC)**:
   - Dedicated `@admin_required` and `@active_user_required` custom decorators.
   - Normal users are blocked with HTTP `403 Forbidden` if attempting to reach admin routes.
9. **Per-User Data Isolation**:
   - Every dataset, record, and chat history entry is strictly indexed and filtered by `current_user.id`.
   - Users cannot access, select, or delete datasets belonging to other users.
10. **Information Leakage Prevention**:
    - Custom error handlers for `400`, `403`, `404`, `429`, and `500` conceal stack traces, database credentials, and server internals.
    - Password recovery uses generic messaging to prevent username/email enumeration.

---

## 📊 Core Functional Modules

### 1. User Authentication System
- **Registration**: Full Name, Email, Username, Password, Confirm Password with client/server-side strong password validation.
- **Login**: Email or Username authentication, Remember Me checkbox, lockout handling, and audit logging.
- **Password Reset**: Cryptographically signed time-limited tokens with non-enumerating responses.
- **User Profile**: View profile details, update display name, and securely change passwords.

### 2. Main Business Intelligence Dashboard
- Real calculated KPI cards: **Total Revenue**, **Marketing Spend**, **ROAS**, **Conversion Rate**, **CAC**, **Total Orders**, **Acquired Customers**, and **Net Profit**.
- Interactive Chart.js graphs:
  - Daily/Monthly revenue vs marketing expenses.
  - Channel spend vs revenue breakdown.
  - Top marketing campaigns by revenue volume.
- Contextual empty state with 1-click sample data loading when no dataset is present.

### 3. Business Data Upload & Preprocessing
- Upload CSV or Excel spreadsheets.
- Intelligent column alias mapping (supports varying column names like `Ad_Spend`, `Cost`, `Orders`, etc.).
- Missing value imputation, currency symbol cleaning (`$`, `€`, `,`), and duplicate aggregation.
- Dataset history management: view uploaded files, switch active dataset, or delete datasets.
- Downloadable sample CSV template generator (`sample_data.csv`).

### 4. Deep Marketing Analytics
- Granular performance matrix for all channels (Google Ads, Facebook Ads, LinkedIn, Email, Organic, TikTok).
- Sortable campaign comparison table with ROAS, CAC, CTR, and Conversion Rate.
- Period-over-period revenue growth trajectory calculation.

### 5. Scikit-learn Machine Learning Predictions
- Real regression models trained on the user's historical time series.
- True model evaluation metrics: **$R^2$ Score**, **Mean Absolute Error (MAE)**, and **Root Mean Squared Error (RMSE)**.
- 14-day future revenue projection with confidence trend lines.
- **Interactive "What-If" Marketing Budget Simulator**: enter any simulated daily ad budget to project expected revenue, conversions, ROAS, and net return.

### 6. AI Business Recommendation Engine
- Automatically surfaces actionable suggestions across 5 categories:
  - **Budget Reallocation**: shifts budget from lowest ROAS channels to champion channels.
  - **Unprofitable Ad Spend**: flags campaigns operating at a loss (ROAS < 1.0x).
  - **Funnel Friction**: identifies ads with high clicks but poor conversion rates.
  - **Creative Optimization**: detects high-impression campaigns suffering from creative fatigue (low CTR).
  - **Scale Opportunities**: highlights high-ROAS channels primed for budget expansion.
- Each item details: *Identified Issue*, *Supporting Data*, *Suggested Action*, and *Expected Business Benefit*.

### 7. Business Intelligence AI Assistant Chatbot
- Python-powered analytics conversational agent connected to the user's active database.
- Answering questions accurately with zero fabricated metrics:
  - *"What is my total revenue?"*
  - *"Which marketing channel performs best?"*
  - *"What is my total marketing expenditure?"*
  - *"Which campaign has the lowest ROAS?"*
  - *"What is my conversion rate?"*
  - *"Predict my future sales."*
  - *"How can I improve my marketing performance?"*
  - *"Which campaign should receive more budget?"*
  - *"Why are my sales declining?"*
  - *"Give me a summary of my business performance."*
- Full offline fallback + optional Gemini/OpenAI API integration via backend environment variables.
- Persistent conversation history stored per user in SQLite.

### 8. Platform Administration Panel
- Available only to accounts with administrative privileges (`is_admin=True`).
- View platform-wide statistics (Total Users, Datasets, Records, System Activity).
- Manage user accounts: activate or deactivate users, promote or demote administrators.
- Comprehensive security audit log viewer recording logins, uploads, role updates, and password changes.

---

## 💻 Installation & Quickstart Guide (Windows & VS Code)

### Step 1: Open the Project in VS Code
Open VS Code, press `Ctrl+O` (or `File -> Open Folder...`), and select the project directory:
```
c:\Users\Admin\Downloads\MarketIQ_Complete_Project\marketing-intelligence-platform
```

### Step 2: Open PowerShell Terminal in VS Code
Open a new integrated terminal (`Ctrl + \`` or `Terminal -> New Terminal`).

### Step 3: Install Required Dependencies
All required dependencies are listed in `requirements.txt`:
```powershell
python -m pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
A `.env` file is pre-configured for local development. You can review `.env.example` for reference:
```ini
SECRET_KEY=9f8c6e2b1a5d4f3e7c8b0a9d8e7f6a5b4c3d2e1f0a9b8c7d6e5f4a3b2c1d0e9f
FLASK_ENV=development
FLASK_DEBUG=True
DATABASE_URL=sqlite:///instance/market_iq.db
```

### Step 5: Initialize the Database
Run the CLI command to initialize SQLite database tables:
```powershell
python run.py init-db
```
*Expected output:* `[OK] Database tables created successfully.`

### Step 6: Create the Platform Administrator Account
Run the secure CLI command:
```powershell
python run.py create-admin --username admin --email admin@marketiq.local --full-name "Platform Administrator" --password "AdminMaster2024!"
```
*Expected output:* `[OK] Administrator account 'admin' successfully created!`

### Step 7: Pre-seed Sample Marketing Data (Optional)
Load the realistic 90-day multi-channel sample dataset into the admin account:
```powershell
python run.py seed-sample --username admin
```
*Expected output:* `[OK] Sample data successfully seeded for user 'admin' (127 records).`

### Step 8: Start the Web Application
Start the development server:
```powershell
python run.py
```
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🔑 Default Credentials for Evaluation

| Role | Username / Identifier | Password | Access Level |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` *(or `admin@marketiq.local`)* | `AdminMaster2024!` | Full Platform + Admin Dashboard |
| **New Users** | Use `/auth/register` to create standard user accounts | Chosen at registration | Standard User Workspace |

---

## 🧪 Running Automated Tests

A comprehensive test suite of **30 automated tests** verifies all authentication, security, authorization, upload, analytics, regression modeling, and chatbot functions:

Run the entire test suite:
```powershell
python -m pytest tests/ -v
```

### Verified Test Categories:
1. `tests/test_auth.py`:
   - Valid user registration
   - Duplicate email & username prevention
   - Strong password validation rules
   - Password hashing verification
   - Login authentication & session creation
   - Lockout after 5 consecutive failed attempts
   - Anti-enumeration forgot password workflow
   - Time-limited token reset flow
2. `tests/test_security.py`:
   - Unauthorized dashboard redirection
   - Role-based access control (non-admin blocked with 403)
   - Admin access permitted
   - Security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Content-Security-Policy`)
   - CSRF token enforcement on POST requests
   - Directory traversal filename sanitization
3. `tests/test_data_upload.py`:
   - Disallowed extension validation
   - Valid CSV parsing and database record insertion
   - Missing required column detection & error reporting
   - Multi-tenant dataset isolation (User B cannot access User A's data)
   - One-click sample data loading
4. `tests/test_analytics.py`:
   - Accurate formula calculations (ROAS, CAC, CTR, Conversion Rate, AOV)
   - Zero-division safety guards
   - Channel aggregations & insights
5. `tests/test_predictions.py`:
   - Scikit-learn regression model training
   - Evaluation metrics generation ($R^2$, MAE, RMSE)
   - 14-day projection output
   - Interactive budget what-if simulation
   - Graceful handling of datasets with < 10 records
6. `tests/test_chatbot.py`:
   - Answering revenue, spend, ROAS, channel, and prediction queries
   - Empty state guidance when no dataset is present
   - User data isolation in chat queries
   - Clearing conversation history

---

## 📂 Project Directory Structure

```
marketing-intelligence-platform/
│
├── app/
│   ├── __init__.py               # Application factory, security headers, error handlers
│   ├── models.py                 # SQLAlchemy models (User, Dataset, BusinessRecord, ChatHistory, ActivityLog)
│   ├── extensions.py             # Extension singletons (db, login_manager, csrf, limiter)
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── decorators.py         # @admin_required, @active_user_required
│   │   ├── security.py           # Tokens, password rules, filename sanitization, header checks
│   │   └── data_processor.py     # CSV/Excel parsing, column mapping, duplicate resolution
│   │
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── routes.py             # Login, register, logout, forgot-password, reset-password, profile
│   │   └── forms.py              # Flask-WTF validation forms
│   │
│   ├── dashboard/
│   │   ├── __init__.py
│   │   └── routes.py             # Main KPI dashboard and chart API
│   │
│   ├── datasets/
│   │   ├── __init__.py
│   │   ├── routes.py             # Upload CSV/XLSX, select active dataset, delete, download sample
│   │   └── forms.py              # UploadDatasetForm
│   │
│   ├── analytics/
│   │   ├── __init__.py
│   │   ├── routes.py             # In-depth analytics matrices
│   │   └── services.py           # Deep metric computations, ROAS, CAC, CTR, AOV
│   │
│   ├── predictions/
│   │   ├── __init__.py
│   │   ├── routes.py             # Forecast charts and what-if simulation endpoint
│   │   └── service.py            # Scikit-learn regression models and evaluation
│   │
│   ├── recommendations/
│   │   ├── __init__.py
│   │   ├── routes.py             # Recommendations dashboard
│   │   └── service.py            # Strategic rule engine (budget reallocation, funnel friction)
│   │
│   ├── chatbot/
│   │   ├── __init__.py
│   │   ├── routes.py             # Chat view, message API, clear history API
│   │   └── service.py            # BI Assistant NLP processor, fallback engine, optional LLM
│   │
│   ├── admin/
│   │   ├── __init__.py
│   │   └── routes.py             # Admin dashboard, user management, audit logs
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css         # Modern SaaS theme (blue & white, cards, chat UI)
│   │   └── js/
│   │       ├── main.js           # Global CSRF setup for fetch, auto-dismiss alerts
│   │       ├── dashboard.js      # Main dashboard Chart.js trends
│   │       ├── analytics.js      # Channel share & monthly growth charts
│   │       ├── predictions.js    # ML forecast timeline & interactive what-if simulator
│   │       └── chatbot.js        # Chatbot streaming UI, typing indicator, prompt pills
│   │
│   └── templates/
│       ├── base.html             # Master layout with sidebar, navbar, flash messages
│       ├── landing.html          # Public SaaS product landing page
│       ├── errors/
│       │   ├── 400.html          # Bad Request
│       │   ├── 403.html          # Forbidden Access
│       │   ├── 404.html          # Not Found
│       │   ├── 429.html          # Rate Limit Exceeded
│       │   └── 500.html          # Internal Server Error
│       ├── auth/
│       │   ├── login.html
│       │   ├── register.html
│       │   ├── forgot_password.html
│       │   ├── reset_password.html
│       │   └── profile.html
│       ├── dashboard/index.html
│       ├── datasets/index.html
│       ├── analytics/index.html
│       ├── predictions/index.html
│       ├── recommendations/index.html
│       ├── chatbot/index.html
│       └── admin/
│           ├── index.html
│           ├── users.html
│           └── logs.html
│
├── instance/
│   └── market_iq.db              # SQLite relational database
├── uploads/                      # Secure file upload storage
├── sample_data/
│   └── sample_marketing_data.csv # Comprehensive multi-channel marketing sample data
├── tests/                        # 30 Automated Pytest verification tests
├── config.py                     # Configuration settings (Development, Testing, Production)
├── run.py                        # Entrypoint & CLI management (init-db, create-admin, seed-sample)
├── requirements.txt              # Production dependency specifications
├── sample_data.csv               # Downloadable sample CSV dataset
├── .env.example                  # Environment configuration template
├── .env                          # Local environment variables
└── README.md                     # Comprehensive project documentation
```

---

## 🎓 Academic Defense & Viva Highlights

When presenting this project for your college evaluation, you can highlight:
1. **Full-Stack Architectural Integrity**: Clean separation of concerns between presentation (Jinja2/Bootstrap/Chart.js), application logic (Flask Blueprints), analytical processing (Pandas), and database persistence (SQLAlchemy ORM).
2. **Defensive Cybersecurity Implementation**: Robust protection against OWASP Top 10 vulnerabilities (SQLi, XSS, CSRF, Broken Access Control, Security Misconfiguration, and Brute Force Login).
3. **Real Machine Learning Application**: Demonstrates practical data science with Scikit-learn regression, out-of-sample test evaluation ($R^2$ score), and mathematical trend modeling rather than hardcoded mock figures.
4. **Data Isolation & Multi-Tenancy**: How relational foreign keys and database filtering prevent unauthorized data sharing between different registered users.
5. **Practical Business Utility**: Real marketing managers can directly upload their Google Ads, Meta Ads, or TikTok campaign CSVs to immediately identify wasted ad spend and project future return on investment.

---

**Developed for Academic Capstone Excellence & Production Readiness.**
