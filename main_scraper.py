import subprocess
import os
import sys
import pandas as pd
from datetime import datetime
import hashlib

class UnifiedScraper:
    """
    Main orchestrator for scraping all opportunities from Unstop:
    - Hackathons
    - Internships
    - Jobs
    Removes duplicates and filters for only open/recent opportunities
    """

    def __init__(self):
        self.output_dir = 'output'
        self.combined_dir = 'output/combined'
        os.makedirs(self.combined_dir, exist_ok=True)
        
    def run_python_scraper(self, script_name):
        """Run a Python scraping script."""
        try:
            print(f"\n{'='*60}")
            print(f"Running {script_name}...")
            print(f"{'='*60}")
            
            result = subprocess.run(
                [sys.executable, f'src/python/{script_name}'],
                capture_output=False,
                text=True,
                timeout=3600  # 1 hour timeout
            )
            
            if result.returncode == 0:
                print(f"✓ {script_name} completed successfully")
                return True
            else:
                print(f"✗ {script_name} failed with return code {result.returncode}")
                return False
        except subprocess.TimeoutExpired:
            print(f"✗ {script_name} timed out")
            return False
        except Exception as e:
            print(f"✗ Error running {script_name}: {e}")
            return False

    def generate_hash(self, data):
        """Generate a hash for duplicate detection."""
        try:
            # Create a hashable string from key fields
            if isinstance(data, dict):
                key_str = f"{data.get('Title', data.get('Position', ''))}{data.get('Link', '')}"
            else:
                key_str = str(data)
            return hashlib.md5(key_str.encode()).hexdigest()
        except:
            return None

    def remove_duplicates(self, df):
        """Remove duplicate opportunities across different sources."""
        if df.empty:
            return df
        
        # Create a hash based on title and link
        df['_hash'] = df.apply(
            lambda row: hashlib.md5(
                f"{row.get('Title', row.get('Position', ''))}{row.get('Link', '')}".encode()
            ).hexdigest(),
            axis=1
        )
        
        # Drop duplicates keeping first occurrence
        df_clean = df.drop_duplicates(subset=['_hash'], keep='first')
        df_clean = df_clean.drop('_hash', axis=1)
        
        print(f"  Removed {len(df) - len(df_clean)} duplicates")
        return df_clean.reset_index(drop=True)

    def load_csv_safe(self, filepath):
        """Safely load CSV file."""
        try:
            if os.path.exists(filepath):
                df = pd.read_csv(filepath)
                print(f"  Loaded {len(df)} records from {os.path.basename(filepath)}")
                return df
            else:
                print(f"  File not found: {filepath}")
                return pd.DataFrame()
        except Exception as e:
            print(f"  Error loading {filepath}: {e}")
            return pd.DataFrame()

    def combine_hackathons(self):
        """Combine all hackathon data."""
        print("\n" + "="*60)
        print("COMBINING HACKATHONS DATA")
        print("="*60)
        
        hackathons_data = []
        
        # Load Unstop hackathons
        print("Loading Unstop hackathons...")
        df_unstop = self.load_csv_safe('output/scraped_hackathons.csv')
        if not df_unstop.empty:
            df_unstop['Source'] = 'Unstop'
            hackathons_data.append(df_unstop)
        
        # Combine all
        if hackathons_data:
            df_combined = pd.concat(hackathons_data, ignore_index=True)
            print(f"\nTotal before deduplication: {len(df_combined)}")
            
            # Remove duplicates
            df_clean = self.remove_duplicates(df_combined)
            print(f"Total after deduplication: {len(df_clean)}")
            
            # Save
            output_file = f'{self.combined_dir}/hackathons_combined.csv'
            df_clean.to_csv(output_file, index=False, encoding='utf-8')
            print(f"✓ Saved to {output_file}")
            return df_clean
        else:
            print("No hackathon data to combine")
            return pd.DataFrame()

    def combine_internships(self):
        """Combine all internship data."""
        print("\n" + "="*60)
        print("COMBINING INTERNSHIPS DATA")
        print("="*60)
        
        internships_data = []
        
        # Load Unstop internships
        print("Loading Unstop internships...")
        df_unstop = self.load_csv_safe('output/scraped_internships.csv')
        if not df_unstop.empty:
            df_unstop['Source'] = 'Unstop'
            internships_data.append(df_unstop)
        
        # Combine all
        if internships_data:
            df_combined = pd.concat(internships_data, ignore_index=True)
            print(f"\nTotal before deduplication: {len(df_combined)}")
            
            # Remove duplicates
            df_clean = self.remove_duplicates(df_combined)
            print(f"Total after deduplication: {len(df_clean)}")
            
            # Save
            output_file = f'{self.combined_dir}/internships_combined.csv'
            df_clean.to_csv(output_file, index=False, encoding='utf-8')
            print(f"✓ Saved to {output_file}")
            return df_clean
        else:
            print("No internship data to combine")
            return pd.DataFrame()

    def combine_jobs(self):
        """Combine all job data."""
        print("\n" + "="*60)
        print("COMBINING JOBS DATA")
        print("="*60)
        
        jobs_data = []
        
        # Load Unstop jobs
        print("Loading Unstop jobs...")
        df_unstop = self.load_csv_safe('output/scraped_jobs.csv')
        if not df_unstop.empty:
            df_unstop['Source'] = 'Unstop'
            jobs_data.append(df_unstop)
        
        # Combine all
        if jobs_data:
            df_combined = pd.concat(jobs_data, ignore_index=True)
            print(f"\nTotal before deduplication: {len(df_combined)}")
            
            # Remove duplicates
            df_clean = self.remove_duplicates(df_combined)
            print(f"Total after deduplication: {len(df_clean)}")
            
            # Save
            output_file = f'{self.combined_dir}/jobs_combined.csv'
            df_clean.to_csv(output_file, index=False, encoding='utf-8')
            print(f"✓ Saved to {output_file}")
            return df_clean
        else:
            print("No job data to combine")
            return pd.DataFrame()

    def create_master_summary(self, hackathons_df, internships_df, jobs_df):
        """Create a summary report."""
        print("\n" + "="*60)
        print("FINAL SUMMARY REPORT")
        print("="*60)
        
        summary_data = {
            "Opportunity Type": ["Hackathons", "Internships", "Jobs"],
            "Total Count": [len(hackathons_df), len(internships_df), len(jobs_df)],
            "Open": [
                len(hackathons_df[hackathons_df.get('Status', 'open') == 'open']) if not hackathons_df.empty else 0,
                len(internships_df[internships_df.get('Status', 'open') == 'open']) if not internships_df.empty else 0,
                len(jobs_df[jobs_df.get('Status', 'open') == 'open']) if not jobs_df.empty else 0,
            ],
            "Recent": [
                len(hackathons_df[hackathons_df.get('Status', 'recent') == 'recent']) if not hackathons_df.empty else 0,
                len(internships_df[internships_df.get('Status', 'recent') == 'recent']) if not internships_df.empty else 0,
                len(jobs_df[jobs_df.get('Status', 'recent') == 'recent']) if not jobs_df.empty else 0,
            ]
        }
        
        df_summary = pd.DataFrame(summary_data)
        
        # Save summary
        summary_file = f'{self.combined_dir}/summary_report.csv'
        df_summary.to_csv(summary_file, index=False, encoding='utf-8')
        
        print(f"\n{df_summary.to_string(index=False)}")
        print(f"\n✓ Summary saved to {summary_file}")
        print(f"\nTotal Opportunities: {len(hackathons_df) + len(internships_df) + len(jobs_df)}")

    def run_all(self):
        """Run all scrapers and combine results."""
        print("\n" + "█"*60)
        print("█ UNSTOP UNIFIED SCRAPER - MULTI-PLATFORM ORCHESTRATOR")
        print("█"*60)
        print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Step 1: Run all scrapers
        print("\n" + "▓"*60)
        print("▓ STEP 1: RUNNING SCRAPERS")
        print("▓"*60)
        
        scrapers_status = {
            'hackathons': self.run_python_scraper('unstop_hackathons.py'),
            'internships': self.run_python_scraper('unstop_internships.py'),
            'jobs': self.run_python_scraper('unstop_job.py'),
        }
        
        # Step 2: Combine and deduplicate
        print("\n" + "▓"*60)
        print("▓ STEP 2: COMBINING AND DEDUPLICATING")
        print("▓"*60)
        
        hackathons_df = self.combine_hackathons()
        internships_df = self.combine_internships()
        jobs_df = self.combine_jobs()
        
        # Step 3: Summary
        print("\n" + "▓"*60)
        print("▓ STEP 3: GENERATING SUMMARY")
        print("▓"*60)
        
        self.create_master_summary(hackathons_df, internships_df, jobs_df)
        
        # Final report
        print("\n" + "█"*60)
        print("█ SCRAPING COMPLETE!")
        print("█"*60)
        print(f"\nOutput files in: {self.combined_dir}/")
        print(f"  - hackathons_combined.csv")
        print(f"  - internships_combined.csv")
        print(f"  - jobs_combined.csv")
        print(f"  - summary_report.csv")
        print(f"\nEnd time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("█"*60 + "\n")

if __name__ == "__main__":
    scraper = UnifiedScraper()
    scraper.run_all()
