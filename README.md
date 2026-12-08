# Elkhalil Silver

A Streamlit dashboard for sales, revenue, profitability, product, and branch
analysis.

## Run locally

Install the packages in `requirements.txt`, then start the app:

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

If `Fact Sales.xlsx` is in the project directory, the app loads it automatically.
Otherwise, upload an `.xlsx` workbook in the app. The workbook must use the
sales columns expected by the dashboard.

## Deploy on Streamlit Community Cloud

Create an app from this repository, select the `main` branch, and set
`app.py` as the app file. After it starts, upload the sales workbook through
the app's uploader.

Sales workbooks are excluded from Git and must not be committed. Uploaded data
is processed in memory and cached for the current app session for up to one
hour; the app does not write it to the repository or a local workbook file.
