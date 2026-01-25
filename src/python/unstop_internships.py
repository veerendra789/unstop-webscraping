import requests
import time
import pandas as pd
from datetime import datetime
import os

# Define headers for the request
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.6613.138 Safari/537.36",
    "Accept-Language": "en-GB,en;q=0.8",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
}

def days_in_month(date_str):
    """Helper function to get the number of days in the month of the given date."""
    try:
        date_obj = datetime.fromisoformat(date_str)
    except ValueError:
        print(f"Date format error: {date_str}")
        return "N/A"
    
    if date_obj.month == 2:
        is_leap = date_obj.year % 4 == 0 and (date_obj.year % 100 != 0 or date_obj.year % 400 == 0)
        return 29 if is_leap else 28
    
    days_in_months = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return days_in_months[date_obj.month - 1]


def calculate_deadline(durations, text, start_date):
    """Calculate the actual number of days left for the application deadline."""
    try:
        durations = int(durations)
    except (ValueError, TypeError):
        print(f"Invalid duration value: {durations}")
        return "N/A"

    if "day" in text.lower():
        return durations
    elif "month" in text.lower():
        days_in_this_month = days_in_month(start_date)
        if isinstance(days_in_this_month, int):
            return durations * days_in_this_month
    return "N/A"


def extract_page(url, params):
    """Fetches data from the given URL with specified parameters."""
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None

def scrape_internships():
    """Scrapes internship listings from Unstop."""
    base_url = "https://unstop.com/api/public/opportunity/search-result"
    oppstatuses = ["open", "recent"]  # Only active opportunities
    max_internships_per_status = 10000
    internships_per_page = 30

    all_internships = []

    for status in oppstatuses:
        print(f"\nScraping internships with oppstatus='{status}'")
        search_params = {
            "opportunity": "internships",
            "oppstatus": status,
            "page": 1,
            "size": internships_per_page
        }
        
        headers["Referer"] = f"https://unstop.com/api/public/opportunity/search-result?opportunity=internships&oppstatus={status}"
        internships_scraped = 0

        while internships_scraped < max_internships_per_status:
            print(f"Scraping page {search_params['page']} for status='{status}'...")
            data = extract_page(base_url, search_params)
            
            if data and "data" in data and "data" in data["data"]:
                internships = data["data"]["data"]
                if not internships:
                    print(f"No more internships found for status='{status}'.")
                    break
                
                for internship in internships:
                    locations = internship.get("internshipDetail", {}).get("locations", [])
                    location_str = ", ".join(locations) if isinstance(locations, list) else "N/A"

                    applied = internship.get("registerCount", "N/A")
                    impressions = internship.get("viewsCount", "N/A")

                    filters = internship.get("filters", [])
                    eligibility_list = [filter_item.get("name", "N/A") for filter_item in filters]
                    eligibility = ", ".join(eligibility_list) if eligibility_list else "N/A"

                    regn_requirements = internship.get("regnRequirements", {})
                    remaining_days_array = regn_requirements.get("remainingDaysArray", {})
                    duration = remaining_days_array.get("durations", 0)
                    text = remaining_days_array.get("text", "")
                    start_date = internship.get("start_date", "N/A")

                    if start_date != "N/A":
                        application_deadline = calculate_deadline(duration, text, start_date)
                    else:
                        application_deadline = "N/A"

                    internship_entry = {
                        "Position": internship.get("title", "N/A"),
                        "Company": internship.get("organisation", {}).get("name", "N/A"),
                        "Location": location_str,
                        "Link": f"https://unstop.com/{internship.get('public_url', '')}",
                        "Uploaded On": start_date,
                        "Opportunity Type": internship.get("type", "N/A"),
                        "Status": status,
                        "Applied": applied,
                        "Application Deadline": application_deadline,
                        "Impressions": impressions,
                        "Eligibility": eligibility
                    }

                    all_internships.append(internship_entry)
                    internships_scraped += 1

                    if internships_scraped >= max_internships_per_status:
                        break
            
                print(f"Scraped {len(internships)} internships. Total: {internships_scraped}")
                search_params["page"] += 1
                time.sleep(1)
            else:
                print("Invalid response structure.")
                break

        print(f"Completed scraping {internships_scraped} internships for status='{status}'.")

    print(f"\nTotal internships scraped: {len(all_internships)}")

    df = pd.DataFrame(all_internships)
    csv_filename = 'output/scraped_internships.csv'
    os.makedirs('output', exist_ok=True)
    df.to_csv(csv_filename, index=False, encoding='utf-8')
    print(f"Data saved to '{csv_filename}'")

    return df

if __name__ == "__main__":
    scrape_internships()
