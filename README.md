# Student Academic Performance Dashboard

This is a small interactive web dashboard based on the cleaned student CSV. It follows the sidebar-and-cards style shown in the internship model record and includes filters for department, semester, gender, and final result.

## Start the dashboard

1. Install Python if it is not already installed.
2. Open Command Prompt in this folder.
3. Run:

   ```text
   py -m pip install -r requirements.txt
   py -m streamlit run app.py
   ```

Streamlit will open the dashboard in your browser. The included cleaned CSV loads automatically. You can also upload a different CSV from the sidebar.

## Dashboard pages

- **Overview:** KPI cards, department score chart, Pass/Fail chart, score distribution, and attendance chart.
- **Department view:** department averages and a small summary table.
- **Score factors:** attendance and study-hour scatter charts.
- **Student records:** filtered records with a CSV download button.

The app describes patterns in these records. The charts do not prove that attendance or study time caused a score.


## Theme

Use the app menu (⋮) in the upper-right corner to choose Light or Dark. Both themes use coordinated colors for the cards, filters, and charts.

