# Business KRI Dashboard

A Streamlit + Plotly dashboard for monitoring **Key Risk Indicators (KRIs)**:

- 💰 Risk Exposure KRI
- 🚨 Compliance Breach KRI
- 📉 Operational Loss Trend
- 📈 Monthly Trends (all KRIs combined)
- 🔎 Interactive filters (Department, Region, Date range, Risk threshold)

---

## 📁 Project Structure

```
kri_dashboard/
│
├── app.py                  # Main Streamlit app (run this)
├── requirements.txt        # Python dependencies
├── README.md                # This file
└── data/
    ├── __init__.py
    ├── generate_data.py     # Generates synthetic KRI dataset
    └── kri_data.csv         # Auto-generated on first run
```

---

## ▶️ Steps to Run in VS Code

### 1. Open the project folder
Unzip the project and open the `kri_dashboard` folder in VS Code:
`File → Open Folder → kri_dashboard`

### 2. Create a virtual environment (recommended)
Open the VS Code terminal (`` Ctrl+` ``) and run:

```bash
python -m venv venv
```

Activate it:
- **Windows (PowerShell):** `venv\Scripts\Activate.ps1`
- **Windows (cmd):** `venv\Scripts\activate.bat`
- **macOS/Linux:** `source venv/bin/activate`

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. (Optional) Generate the dataset manually
The app auto-generates data on first run, but you can also do it yourself:

```bash
python data/generate_data.py
```

### 5. Run the Streamlit app

```bash
streamlit run app.py
```

### 6. View the dashboard
Streamlit will print a local URL in the terminal, e.g.:

```
Local URL: http://localhost:8501
```

It should also open automatically in your default browser. If not, copy the
URL into your browser manually.

### 7. Stop the app
Press `Ctrl+C` in the terminal.

---

## 🛠️ Customization

- **Change risk threshold**: use the sidebar slider to adjust the Risk
  Exposure alert line shown on the chart.
- **Use your own data**: replace `data/kri_data.csv` with your real KRI data,
  keeping the same column names:
  `Date, Department, Region, Risk_Exposure_KRI, Compliance_Breach_KRI, Operational_Loss_KRI`
- **Add more KRIs**: extend `generate_data.py` and add matching charts/tabs in
  `app.py`.

---

## 📦 Requirements

```
streamlit>=1.32.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.18.0
```

Tested with Python 3.10+.
