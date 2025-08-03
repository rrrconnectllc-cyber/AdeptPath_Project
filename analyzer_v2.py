# analyzer_v2.py (Corrected Version)
import sqlite3

DB_FILE = "career_data.db"

def query_database(query, params=()):
    """Runs a SELECT query and returns the results."""
    try:
        db_connection = sqlite3.connect(DB_FILE)
        # THIS IS THE FIX: It makes the database return smart, dictionary-like rows.
        db_connection.row_factory = sqlite3.Row 
        cursor = db_connection.cursor()
        cursor.execute(query, params)
        results = cursor.fetchall()
        db_connection.close()
        return results
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return None

if __name__ == "__main__":
    print("--- AdeptPath Advanced Analyzer v2 ---")
    bridge_company_query = """
        SELECT
            company_name,
            COUNT(DISTINCT search_term) AS distinct_roles
        FROM
            jobs
        GROUP BY
            company_name
        HAVING
            distinct_roles > 1
        ORDER BY
            distinct_roles DESC;
    """
    bridge_companies_result = query_database(bridge_company_query)

    if bridge_companies_result:
        print(f"\n Analysis: Bridge Companies (Hiring for Multiple Roles)")
        for company, count in bridge_companies_result:
            print(f"   - {company} (Hiring for {count} different tracked roles)")
            
    else:
        print("\nNo bridge companies found with the current data.")