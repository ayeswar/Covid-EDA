# 🌍 COVID-19 Global EDA Dashboard

An interactive, visualization-heavy exploratory data analysis of the Our World in Data (OWID) COVID-19 dataset, built with **Streamlit** and **Plotly**.

## 🚀 Features
- **Interactive Time-Series**: Smooth daily cases with a 7-day rolling average.
- **Normalized Comparisons**: Death and Vaccination rates calculated per 100,000 people for fair cross-country analysis.
- **Key Milestones**: Annotated timeline showing major pandemic events (Vaccine rollouts, Variants, etc.).
- **Local Fallback**: Robust data loading that handles network issues and caches data locally.

## 🛠️ Tech Stack
- **Python** (Pandas, Plotly)
- **Streamlit** (UI Framework)

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd covid-eda-dashboard
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**:
   ```bash
   streamlit run app.py
   ```

## 📊 Data Source
Data provided by [Our World in Data](https://github.com/owid/covid-19-data).

---
*Built with ❤️ for Data Science.*
