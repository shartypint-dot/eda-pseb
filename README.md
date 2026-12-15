# 🚢 Titanic Passenger Data: EDA & Streamlit Dashboard

Exploratory data analysis of the Titanic passenger dataset, plus an interactive Streamlit dashboard built on the cleaned data.

**Live app:** _add your Streamlit Cloud link here_

## Dataset
Titanic passenger list (891 rows, 15 columns) from the open [`seaborn-data`](https://github.com/mwaskom/seaborn-data) repository.

- `data/titanic_raw.csv`: original data
- `data/titanic_clean.csv`: cleaned data used by the dashboard

## EDA steps (`eda.ipynb`)
1. **Explore:** shape, data types, summary statistics, value counts
2. **Missing values:** `age` filled with the sex/class median, `embarked` filled with the most common port, `deck` (~75% empty) dropped
3. **Duplicates:** exact duplicate rows removed (checked before imputation)
4. **Invalid values:** range checks on every column; zero fares treated as missing and filled with the class median
5. **Outliers (IQR):** `age` and `fare` capped at Q1 − 1.5·IQR and Q3 + 1.5·IQR rather than deleted
6. **Feature engineering:** `age_group`, `family_size`, `survived_label`

## Visualizations
| Histogram | Count plot |
|---|---|
| ![](images/histogram_age.png) | ![](images/countplot_class_survival.png) |
| **Box plot** | **Scatter plot** |
| ![](images/boxplot_fare_class.png) | ![](images/scatter_age_fare.png) |

**Correlation heatmap**

![](images/correlation_heatmap.png)

## Key insights
- **Sex was the strongest factor:** women survived at about 74%, men at about 22%.
- **Class mattered:** first-class passengers survived far more often than third-class passengers.
- **Fare follows class:** higher fares go with higher survival, mainly because fare reflects class.
- **Children** survived more often than adults ("women and children first").

## Streamlit dashboard (`app.py`)
- **Sidebar filters:** sex, passenger class, port of embarkation, age range
- **Key metrics:** passengers, survival rate, median age, median fare
- **Charts:** survival by class, sex and age group; age distribution; family size; fare by class; age vs fare
- **Data tab:** filtered table with a CSV download

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tech stack
Python · pandas · NumPy · Matplotlib · Seaborn · Plotly · Streamlit
