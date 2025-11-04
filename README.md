🚀 Integrated Cost Intelligence System

This project is a complete, end-to-end prototype of a Cost Intelligence System. Its goal is to find cost-reduction opportunities by integrating and analyzing data from separate Engineering, Purchasing, and Manufacturing "silos."

It demonstrates a full workflow:

Extracting messy, complex data from different sources.

Transforming and cleaning that data into a single, unified database.

Loading that data into a core database.

Presenting the data in an interactive web app with a Machine Learning model to flag cost-saving opportunities in real-time.

This project was built to solve the core business problem of finding cost anomalies hidden in disconnected data.

(Suggestion: Replace the link above with a screenshot of your running Streamlit app!)

Core Features

Cost Evaluation Dashboard: Select any Part_ID and get an instant, full cost breakdown (Material, Machine, Scrap) shown in an interactive pie chart.

ML Anomaly Detector: A one-click button that uses an Isolation Forest model to find "anomalous" parts. These are the top opportunities for cost reduction, such as parts with unusually high scrap rates or machine times compared to their peers.

Integrated Data View: A filterable table showing the final, clean, integrated data from all three silos.

Tech Stack

Python: The core language for the entire project.

Pandas: Used for all data extraction, cleaning, and transformation (ETL).

Streamlit: Used to build the interactive web application with only Python.

Scikit-learn: Used for the Isolation Forest machine learning model.

SQLite: Used as the file-based database for both the raw manufacturing data and the final "core" database.

SQLAlchemy: Used by Pandas to connect to the SQLite databases.

How to Run This Project

Follow these steps to set up and run the project locally.

1. Prerequisites

You must have Python 3.8+ installed.

This project is run from a terminal (like the one built into VS Code).

2. Setup & Installation

A. Create a requirements.txt file:
Before you can install, you need to tell pip what to install.
Run this command in your terminal to create the file:

# For Windows
pip freeze > requirements.txt

# For Mac/Linux
pip3 freeze > requirements.txt


B. Set up the virtual environment:
From your project's root folder:

# Create the virtual environment
python -m venv venv

# Activate the environment
# On Windows:
.\venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate


C. Install dependencies:
With your virtual environment active, run:

pip install -r requirements.txt


3. Run the Full Pipeline

You must run the scripts in order.

Step 1: Create the data silos
This script simulates the messy, raw data.

python 1_create_silos.py


This will create bill_of_materials.csv, supplier_prices.json, and machine_logs.db.

Step 2: Run the ETL Pipeline
This script reads the raw files, cleans them, and creates the core database.

python 2_etl_pipeline.py


This will create the core_cost_db.db file.

Step 3: Launch the Web App
This command starts the Streamlit web server.

streamlit run 3_app.py


Your browser will automatically open to the app.

Project Structure

1_create_silos.py: Script to generate the three raw, messy data sources.

2_etl_pipeline.py: The main ETL (Extract, Transform, Load) script. Reads the three silos, cleans and merges the data, and loads it into core_cost_db.db.

3_app.py: The Streamlit web application. It reads only from core_cost_db.db to display the dashboard and run the ML model.

bill_of_materials.csv: (Silo 1) Engineering data with inconsistent material specs.

supplier_prices.json: (Silo 2) Purchasing data with clean material names.

machine_logs.db: (Silo 3) Manufacturing data with raw, transactional logs.

core_cost_db.db: (Final Database) The clean, integrated database created by the ETL pipeline.

README.md: This file.