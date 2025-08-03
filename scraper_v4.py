# scraper_v4.py
# This version saves all data into a single SQLite database.

import requests
from bs4 import BeautifulSoup
import sqlite3 # The Python module for SQLite
import urllib.parse
from datetime import date # To track when we scraped the data

DB_FILE = "career_data.db"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36"
}

def setup_database():
    """Creates the database and the 'jobs' table if they don't already exist."""
    db_connection = sqlite3.connect(DB_FILE)
    cursor = db_connection.cursor()
    
    # Create the table with columns for the job data
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY,
        search_term TEXT NOT NULL,
        job_title TEXT NOT NULL,
        company_name TEXT NOT NULL,
        scraped_date TEXT NOT NULL
    )
    """)
    
    db_connection.commit()
    db_connection.close()
    print("Database is set up and ready.")

def scrape_and_save(job_title):
    """Scrapes a job title and saves the results to the SQLite database."""
    formatted_title = urllib.parse.quote_plus(job_title)
    URL = f"https://www.linkedin.com/jobs/search?keywords={formatted_title}&location=United%20States"
    
    print(f"--- Starting scrape for: {job_title} ---")
    response = requests.get(URL, headers=HEADERS)
    
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, "html.parser")
        job_cards = soup.find_all("div", class_="base-search-card__info")
        
        # Connect to the database
        db_connection = sqlite3.connect(DB_FILE)
        cursor = db_connection.cursor()
        
        jobs_saved = 0
        for card in job_cards:
            title_element = card.find("h3", class_="base-search-card__title")
            company_element = card.find("h4", class_="base-search-card__subtitle")
            
            if title_element and company_element:
                title = title_element.text.strip()
                company = company_element.text.strip()
                today = str(date.today())
                
                # Insert the data into the 'jobs' table
                # The '?' are placeholders to prevent security issues (SQL injection)
                cursor.execute("""
                INSERT INTO jobs (search_term, job_title, company_name, scraped_date)
                VALUES (?, ?, ?, ?)
                """, (job_title, title, company, today))
                jobs_saved += 1

        db_connection.commit() # Save the changes to the database
        db_connection.close() # Close the connection
        print(f"Done! Saved {jobs_saved} new jobs for '{job_title}' to the database.\n")
    else:
        print(f"Error fetching page for {job_title}. Status Code: {response.status_code}\n")


# This is the main part of the script
if __name__ == "__main__":
    setup_database() # First, ensure the database and table exist
    
    # Now, scrape our list of jobs
    scrape_and_save("Data Analyst")
    scrape_and_save("Product Manager")
    scrape_and_save("Software Engineer") # Let's add another one for good measure
    
    print("--- All scraping tasks complete. ---")