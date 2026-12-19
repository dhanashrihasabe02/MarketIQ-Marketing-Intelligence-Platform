📊 MarketIQ – AI-Powered Marketing & Business Intelligence Platform

A Full-Stack Machine Learning-Based Marketing Analytics and Business Decision Support System

MarketIQ is a final-year B.Tech Computer Science project designed to help businesses understand their marketing performance through data analytics, machine learning predictions, and automated business recommendations.

The platform allows users to upload marketing datasets, monitor key performance indicators, compare campaign performance, forecast future revenue, and interact with a Business Intelligence chatbot.

---

🌟 Key Features

1. 📈 Business Intelligence Dashboard

- Interactive dashboard with business KPI cards.
- Total Revenue and Marketing Spend.
- Return on Ad Spend (ROAS).
- Customer Acquisition Cost (CAC).
- Click-Through Rate (CTR).
- Conversion Rate and Average Order Value.
- Interactive charts using Chart.js.

2. 📂 Marketing Data Management

- Upload CSV and Excel datasets.
- Automatic column mapping.
- Data cleaning and preprocessing.
- Missing value handling.
- Dataset history management.
- Downloadable sample dataset.

3. 📊 Marketing Analytics

- Marketing channel performance comparison.
- Campaign-wise performance analysis.
- ROAS, CAC, CTR and Conversion Rate calculations.
- Revenue growth analysis.
- Identification of high-performing campaigns.

4. 🤖 Machine Learning Predictions

- Revenue forecasting using Scikit-learn.
- Regression-based prediction models.
- Train-test data evaluation.
- Model evaluation using R², MAE and RMSE.
- Future revenue projections.
- Interactive marketing budget simulation.

5. 💡 AI-Based Business Recommendations

- Marketing budget optimization suggestions.
- Identification of low-performing campaigns.
- Detection of conversion problems.
- Creative performance insights.
- Identification of potential growth opportunities.

6. 💬 Business Intelligence Chatbot

- Interactive business analytics assistant.
- Answers questions about revenue and marketing expenses.
- Identifies high-performing marketing channels.
- Provides campaign performance insights.
- Supports sales prediction queries.
- Optional Gemini/OpenAI API integration through environment variables.

7. 🔐 User Authentication and Security

- User registration and login.
- Secure password hashing.
- CSRF protection.
- Login rate limiting.
- Role-Based Access Control (RBAC).
- User-specific dataset management.
- Secure file upload validation.

8. 🛡️ Admin Dashboard

- User management.
- Platform statistics.
- Account activation and deactivation.
- Administrator role management.
- Security activity logs.

---

🛠️ Technology Stack

Layer| Technologies
Frontend| HTML5, CSS3, JavaScript
UI Framework| Bootstrap 5
Data Visualization| Chart.js
Backend| Python, Flask
Database| SQLite
ORM| SQLAlchemy
Data Analysis| Pandas, NumPy
Machine Learning| Scikit-learn
Authentication| Flask-Login
Security| Flask-WTF, Flask-Limiter, Werkzeug
Testing| Pytest
Development Tools| VS Code, Git, GitHub

---

🏗️ System Architecture

The application follows a modular Flask architecture.

             USER
               |
               v
       FRONTEND INTERFACE
       HTML, CSS, JavaScript
               |
               v
         FLASK BACKEND
          /    |     \
         /     |      \
        v      v       v
   Dashboard Analytics Authentication
        |      |       |
        v      v       v
     Business Data Processing
        |
        v
    SQLite Database
        |
        v
   Pandas & NumPy
        |
        v
   Machine Learning
    (Scikit-learn)
        |
        v
 Predictions & Recommendations
        |
        v
   BI Chatbot & Reports

---

📊 Important Business Metrics

MarketIQ calculates important marketing performance indicators:

Metric| Description
ROAS| Return on Advertising Spend
CAC| Customer Acquisition Cost
CTR| Click-Through Rate
Conversion Rate| Percentage of clicks resulting in conversions
AOV| Average Order Value
Revenue| Total business income
Net Profit| Revenue after applicable costs

---

📁 Project Structure

marketing-intelligence-platform/
│
├── app/
│   ├── admin/
│   ├── analytics/
│   ├── auth/
│   ├── chatbot/
│   ├── dashboard/
│   ├── datasets/
│   ├── predictions/
│   ├── recommendations/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── templates/
│   ├── utils/
│   ├── __init__.py
│   ├── extensions.py
│   └── models.py
│
├── sample_data/
├── tests/
├── uploads/
├── config.py
├── requirements.txt
├── run.py
├── sample_data.csv
├── .env.example
├── .gitignore
└── README.md

---

💻 Installation & Setup

Follow these steps to run MarketIQ locally.

Step 1: Clone the Repository

git clone https://github.com/dhanashrihasabe02/MarketIQ-Marketing-Intelligence-Platform.git

Step 2: Open Project Folder

cd MarketIQ-Marketing-Intelligence-Platform

Step 3: Create a Virtual Environment

python -m venv venv

Activate it on Windows:

venv\Scripts\activate

Step 4: Install Dependencies

python -m pip install -r requirements.txt

Step 5: Configure Environment Variables

Create a ".env" file in the project root directory.

Configure the required environment variables using ".env.example" as a reference.

Use your own secure secret key and local database configuration. Never commit actual passwords, API keys, or secret values to GitHub.

Step 6: Initialize the Database

python run.py init-db

Step 7: Start the Application

python run.py

Step 8: Open in Browser

http://127.0.0.1:5000

Register a new account to access the application.

---

🧪 Running Tests

The project includes a Pytest test suite for checking application functionality.

Run tests using:

python -m pytest tests/ -v

The test suite covers areas such as:

- User authentication.
- Password validation.
- Access control.
- Data upload.
- Dataset isolation.
- Marketing metric calculations.
- Machine learning predictions.
- Chatbot functionality.

---

🔒 Security Considerations

The application incorporates several security mechanisms:

- Password hashing using Werkzeug.
- CSRF protection for form submissions.
- SQLAlchemy ORM-based database operations.
- Input validation and sanitization.
- Login rate limiting.
- Secure file upload validation.
- Role-based authorization.
- User-specific data access controls.
- Custom error handling.

This project is intended for academic and demonstration purposes. Additional security review and deployment configuration are necessary before production use.

---

🎯 Project Objectives

- Simplify marketing campaign performance analysis.
- Convert raw marketing data into meaningful business insights.
- Apply machine learning to revenue forecasting.
- Help businesses identify underperforming campaigns.
- Support data-driven marketing decisions.
- Demonstrate practical applications of Full Stack Development, Data Analytics, and Machine Learning.

---

🚀 Future Enhancements

- Cloud deployment.
- Advanced machine learning models.
- Real-time marketing platform integrations.
- Automated PDF reports.
- Advanced chatbot capabilities.
- Additional interactive visualizations.

---

👩‍💻 Developed By

Dhanashri Hasabe

B.Tech – Computer Science and Engineering
2027 Batch

GitHub: https://github.com/dhanashrihasabe02

---

⭐ If you find this project interesting, feel free to explore the repository!
