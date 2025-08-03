# app_v5.py
from flask import Flask, render_template, request, redirect, url_for, jsonify # Add jsonify
from scraper_v4 import scrape_and_save
from analyzer_v2 import query_database

app = Flask(__name__)

# --- NEW: Autocomplete Route ---
@app.route('/autocomplete')
def autocomplete():
    """Provides search suggestions as JSON."""
    search = request.args.get('term') # Get the text the user typed
    # Query for unique search terms that start with the user's text
    query = "SELECT DISTINCT search_term FROM jobs WHERE search_term LIKE ? LIMIT 5"
    # The '%' is a wildcard, so 'Data%' matches 'Data Scientist', 'Data Analyst', etc.
    params = (f"{search}%",)
    
    results = query_database(query, params)
    # Extract just the text from the results
    suggestions = [row['search_term'] for row in results]
    return jsonify(suggestions) # Return the list as JSON

# --- Our Existing Routes ---
@app.route('/', methods=['GET', 'POST'])
def homepage():
    if request.method == 'POST':
        job_title_to_scrape = request.form['job_title']
        if job_title_to_scrape:
            scrape_and_save(job_title_to_scrape)
            return redirect(url_for('results_page', job_title=job_title_to_scrape))
    return render_template('index.html')

@app.route('/results/<job_title>')
def results_page(job_title):
    results_query = "SELECT job_title, company_name FROM jobs WHERE search_term = ?"
    jobs = query_database(results_query, (job_title,))
    return render_template('results.html', jobs=jobs, job_title=job_title)

@app.route('/analysis')
def analysis_page():
    bridge_company_query = """
        SELECT company_name, COUNT(DISTINCT search_term) AS distinct_roles
        FROM jobs GROUP BY company_name HAVING distinct_roles > 1 ORDER BY distinct_roles DESC;
    """
    companies = query_database(bridge_company_query)
    return render_template('analysis.html', companies=companies)

if __name__ == '__main__':
    app.run(debug=True)