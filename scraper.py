import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
from typing import List, Dict

class UnstopScraper:
    """Web scraper for Unstop events, hackathons, and internships"""
    
    def __init__(self):
        self.base_url = "https://unstop.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.events = []
        self.hackathons = []
        self.internships = []
    
    def scrape_events(self) -> List[Dict]:
        """Scrape events from Unstop"""
        try:
            print("Scraping events...")
            url = f"{self.base_url}/events"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            # Update selectors based on actual website structure
            event_cards = soup.find_all('div', class_='event-card')
            
            for card in event_cards:
                try:
                    title = card.find('h2', class_='event-title')
                    date = card.find('span', class_='event-date')
                    location = card.find('span', class_='event-location')
                    
                    if title:
                        self.events.append({
                            'title': title.text.strip(),
                            'date': date.text.strip() if date else 'N/A',
                            'location': location.text.strip() if location else 'N/A',
                            'url': card.find('a')['href'] if card.find('a') else 'N/A'
                        })
                except Exception as e:
                    print(f"Error parsing event: {e}")
            
            print(f"Found {len(self.events)} events")
            return self.events
        except Exception as e:
            print(f"Error scraping events: {e}")
            return []
    
    def scrape_hackathons(self) -> List[Dict]:
        """Scrape hackathons from Unstop"""
        try:
            print("Scraping hackathons...")
            url = f"{self.base_url}/hackathons"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            # Update selectors based on actual website structure
            hackathon_cards = soup.find_all('div', class_='hackathon-card')
            
            for card in hackathon_cards:
                try:
                    title = card.find('h2', class_='hackathon-title')
                    prize = card.find('span', class_='prize-pool')
                    deadline = card.find('span', class_='registration-deadline')
                    
                    if title:
                        self.hackathons.append({
                            'title': title.text.strip(),
                            'prize_pool': prize.text.strip() if prize else 'N/A',
                            'deadline': deadline.text.strip() if deadline else 'N/A',
                            'url': card.find('a')['href'] if card.find('a') else 'N/A'
                        })
                except Exception as e:
                    print(f"Error parsing hackathon: {e}")
            
            print(f"Found {len(self.hackathons)} hackathons")
            return self.hackathons
        except Exception as e:
            print(f"Error scraping hackathons: {e}")
            return []
    
    def scrape_internships(self) -> List[Dict]:
        """Scrape internships from Unstop"""
        try:
            print("Scraping internships...")
            url = f"{self.base_url}/internships"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            # Update selectors based on actual website structure
            internship_cards = soup.find_all('div', class_='internship-card')
            
            for card in internship_cards:
                try:
                    title = card.find('h2', class_='internship-title')
                    company = card.find('span', class_='company-name')
                    stipend = card.find('span', class_='stipend')
                    
                    if title:
                        self.internships.append({
                            'title': title.text.strip(),
                            'company': company.text.strip() if company else 'N/A',
                            'stipend': stipend.text.strip() if stipend else 'N/A',
                            'url': card.find('a')['href'] if card.find('a') else 'N/A'
                        })
                except Exception as e:
                    print(f"Error parsing internship: {e}")
            
            print(f"Found {len(self.internships)} internships")
            return self.internships
        except Exception as e:
            print(f"Error scraping internships: {e}")
            return []
    
    def save_to_csv(self):
        """Save scraped data to CSV files"""
        if self.events:
            df_events = pd.DataFrame(self.events)
            df_events.to_csv('events.csv', index=False)
            print("Events saved to events.csv")
        
        if self.hackathons:
            df_hackathons = pd.DataFrame(self.hackathons)
            df_hackathons.to_csv('hackathons.csv', index=False)
            print("Hackathons saved to hackathons.csv")
        
        if self.internships:
            df_internships = pd.DataFrame(self.internships)
            df_internships.to_csv('internships.csv', index=False)
            print("Internships saved to internships.csv")
    
    def run(self):
        """Run the scraper"""
        print("Starting Unstop scraper...\n")
        self.scrape_events()
        time.sleep(2)  # Be respectful to the server
        self.scrape_hackathons()
        time.sleep(2)
        self.scrape_internships()
        self.save_to_csv()
        print("\nScraping completed!")

if __name__ == "__main__":
    scraper = UnstopScraper()
    scraper.run()
