# Student Academic Performance Dashboard


**Live dashboard:** [Open the Student Academic Performance Dashboard](https://suma3024-student-academic-performance-streamlit-app-zenlvr.streamlit.app/)

This is an interactive web dashboard built with Streamlit using a cleaned student academic performance dataset. Use the sidebar filters to explore results by department, semester, gender, and final result.

## Dashboard pages

- **Overview:** summary metrics, department score chart, pass/fail chart, score distribution, and attendance chart.
- **Department view:** department averages and a summary table.
- **Score factors:** charts exploring attendance, study hours, and scores.
- **Student records:** filtered student records with a CSV download option.

## Run the dashboard locally

1. Install Python if it is not already installed.
2. Open Command Prompt or PowerShell in this project folder.
3. Install the required packages and start Streamlit:

   ```text
   py -m pip install -r requirements.txt
   py -m streamlit run app.py
   ```

Streamlit will open the dashboard in your browser. The included cleaned CSV loads automatically. You can also upload a different CSV from the sidebar.

## Project files

- `app.py` - Streamlit dashboard application.
- `cleaned_student_academic_performance.csv` - cleaned dataset used by default.
- `requirements.txt` - Python packages required to run the dashboard.
- `dashboard-preview-cropped.png` - cropped dashboard screenshot used above.

The dashboard describes patterns in the data. Its charts do not prove that attendance or study time caused a particular score.

## Theme

Use the app menu (⋮) in the upper-right corner to switch between Light and Dark themes.


