# Olympic Data Analyzer

An interactive Streamlit dashboard for exploring 120 years of Summer Olympic history (Athens 1896 to Rio 2016), built with Python, Pandas, Plotly, Matplotlib, and Seaborn.

**Live App (Render):** `https://<your-render-service>.onrender.com` *(replace with your deployed Render URL)*

---

## Dashboard Sections

1. **Medal Tally** — Filter overall or year-by-year medal counts across participating countries.
2. **Overall Analysis** — High-level metrics (editions, host cities, sports, events, nations, athletes), growth trends over time, a sport-by-year event heatmap, and top medal-winning athletes by sport.
3. **Country-wise Analysis** — Medal progression over time, a sport-by-year performance heatmap, and the top 10 athletes for any selected country.
4. **Athlete-wise Analysis** — Age density curves across medal types and sports, height vs. weight scatter plots by sport, and male vs. female participation over the years.

---

## Dataset

The dataset comes from Kaggle: [120 years of Olympic history: athletes and results](https://www.kaggle.com/datasets/heesoo37/120-years-of-olympic-history-athletes-and-results).

Both required CSV files are included in the `data/` directory so the project runs out of the box after cloning:
- `data/athlete_events.csv` (271,116 rows, 15 columns)
- `data/noc_regions.csv` (230 rows, 3 columns)

*(If you ever need to re-download them, extract both CSVs from the Kaggle dataset above into `data/`.)*

---

## Running Locally

```bash
git clone https://github.com/jaskaransing2007-byte/olympic_data_analyzer.git
cd olympic_data_analyzer
pip install -r requirements.txt
streamlit run app.py
```

---

## Deploying on Render

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true`

---

## Authors & Credits

Built by **Harshita**, **Himesh**, and **Jaskaran Singh**:
- Jaskaran Singh — [jaskaransing2007@gmail.com](mailto:jaskaransing2007@gmail.com)
- Harshita — [harshitakheterpal272005@gmail.com](mailto:harshitakheterpal272005@gmail.com)
- Himesh — [sharmahimesh801@gmail.com](mailto:sharmahimesh801@gmail.com)

### Acknowledgments
- Dataset compiled from [Kaggle (heesoo37)](https://www.kaggle.com/datasets/heesoo37/120-years-of-olympic-history-athletes-and-results).
- Dashboard structure inspired by the classic Streamlit Olympics EDA project (CampusX / [Mohitur669](https://github.com/Mohitur669)).
