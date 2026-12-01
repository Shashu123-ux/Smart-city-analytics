# 🏙️ Smart City Analytics: Big Data Platform

An end-to-end Big Data Analytics and Prescriptive Operations Platform for monitoring, forecasting, and mitigating urban risks (traffic, air pollution, and energy stress) across 10 major Indian metropolitan areas.

Built using **Apache PySpark**, **PySpark MLlib**, **Python**, **Streamlit**, and **Plotly**.

---

## 🏗️ System Architecture & Workflow

```text
[ 1. IoT Telemetry Generation ]
          │  (50,000 temporal records with GPS coordinates)
          ▼
   data/smart_city_large.csv
          │
[ 2. Apache PySpark Distributed Processing ]
          │  • Data deduplication & cleaning
          │  • Composite Risk Index calculation (0-100)
          │  • Status categorization (Traffic, Pollution, Risk)
          │  • PySpark MLlib: RandomForestRegressor model training
          │  • Model evaluation (R² = 0.88, RMSE = 3.42)
          ▼
   output/smart_city_processed.csv & output/model_metrics.json
          │
[ 3. Streamlit & Plotly Command Center ]
          ├─► 🗺️ Geospatial Operations Map (Pan-India GPS Coordinates)
          ├─► 🚨 Smart Alerting & Emergency Incident Dispatch System
          ├─► 🤖 PySpark MLlib Predictive Analytics Hub
          ├─► 🧪 What-If Urban Policy & Intervention Simulator
          └─► 📊 Diagnostics, Diurnal Rush Hours & Correlation Explorer
```

---

## 🌟 Key Features (Gartner Analytics Maturity Model)

### 1. 🗺️ Geospatial Operations Map (Descriptive Analytics)
- Real GPS coordinates mapped across 10 Indian cities: **Bengaluru, Mumbai, Delhi, Pune, Hyderabad, Chennai, Kolkata, Ahmedabad, Jaipur, Surat**.
- Pulse markers color-coded by **Risk Category** (Red: High, Amber: Medium, Green: Low).
- Dynamic marker scaling by traffic volume, pollution AQI, or active fleet density.
- Map styles: Carto Positron, OpenStreetMap, Dark Matter.

### 2. 🚨 Smart Alerting & Emergency Incident Dispatch (Diagnostic & Operational)
- Scans live records for critical threshold breaches (AQI $> 80$, Traffic $> 85$, Risk $\ge 72$).
- Automated **Standard Operating Procedure (SOP)** cards with actionable protocols:
  - *Pollution SOP:* Construction moratoriums, water-misting cannons, heavy transit diversions.
  - *Traffic SOP:* Adaptive signal green-corridors, quick-response traffic patrol deployment.
- Interactive **"Dispatch Quick-Response Teams (QRT)"** trigger simulation.

### 3. 🤖 PySpark MLlib Predictive Hub (Predictive Analytics)
- Trained using **Apache PySpark's Distributed `RandomForestRegressor`** (30 trees).
- Extracts and visualizes **Feature Importances** across vehicle count, energy consumption, and weather indicators.
- Live **Inference Simulator**: Test custom vehicle densities and weather values to forecast instant municipal risk scores.
- Model performance metrics ($R^2$, RMSE, MAE).

### 4. 🧪 "What-If" Urban Policy Simulator (Prescriptive Analytics)
- Interactive policy sandbox for municipal decision-makers:
  - **EV Transition Rate (%):** Cuts vehicle emissions and air pollution.
  - **Odd-Even Vehicle Rationing:** Removes ~25% private cars from peak hours.
  - **Renewable Energy Grid Share (%):** Alleviates carbon emissions and grid stress.
  - **Bus Rapid Transit (BRT) Corridor (%):** Shifts private commuters to public transit.
- Displays immediate **Before vs. After Policy Impact Deltas** and an animated gauge indicator.

---

## 🚀 Quick Start Guide

### 1. Prerequisites
Ensure you have Python 3.8+ installed. Install project dependencies:
```bash
pip install -r requirements.txt
```

*(Note: PySpark requires a Java 8, 11, or 17 runtime on your system. If Java is not configured yet, the Streamlit app automatically provides an in-memory bootstrap so you can run the dashboard immediately!)*

---

### 2. Execution Steps

#### Step 1: Generate IoT Telemetry
```bash
python 1_generate_data.py
```
*Generates `data/smart_city_large.csv` containing 50,000 IoT records with real GPS coordinates.*

#### Step 2: Run Distributed PySpark Pipeline
```bash
python 2_spark_analytics.py
```
*Cleans data, computes risk scores, trains the PySpark MLlib Random Forest model, and exports `output/smart_city_processed.csv`.*

#### Step 3: Launch Streamlit Command Center
```bash
streamlit run 3_app.py
```
*Opens the interactive dashboard in your browser at `http://localhost:8501`.*

---

## 🎓 Academic Viva & Presentation Talking Points

1. **Why Apache PySpark?**
   - Handles massive scalable IoT telemetry across distributed clusters using resilient distributed datasets (RDDs) and Catalyst Optimizer for fast query execution.
2. **Why PySpark MLlib instead of scikit-learn?**
   - PySpark MLlib performs distributed model training directly across Spark partitions, eliminating the need to collect millions of rows onto a single machine.
3. **How is the Risk Score calculated?**
   $$\text{Risk Score} = 0.4 \times \text{Traffic} + 0.4 \times \text{Pollution} + 0.2 \times \left(\frac{\text{Energy}}{6.0}\right)$$
4. **What is Prescriptive Analytics?**
   - Descriptive analytics tells you *what happened*; predictive analytics tells you *what will happen*; **prescriptive analytics** (our What-If simulator) tells you *what action to take* to achieve optimal urban outcomes.
