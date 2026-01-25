#!/usr/bin/env python3
"""
Quick Start Script for Unstop Web Scraper
Run this script to start scraping all opportunities
"""

import subprocess
import sys
import os

def main():
    print("\n" + "█"*70)
    print("█" + " "*68 + "█")
    print("█" + " UNSTOP UNIFIED WEB SCRAPER - QUICK START".center(68) + "█")
    print("█" + " Scrape Hackathons, Internships, and Jobs".center(68) + "█")
    print("█" + " "*68 + "█")
    print("█"*70)
    
    print("\n📋 AVAILABLE OPTIONS:\n")
    print("  1. Run ALL scrapers (Recommended)")
    print("     ► python main_scraper.py")
    print()
    print("  2. Run Individual Scrapers:")
    print("     ► python src/python/unstop_hackathons.py")
    print("     ► python src/python/unstop_internships.py")
    print("     ► python src/python/unstop_job.py")
    print()
    print("  3. JavaScript Scraper:")
    print("     ► npm run scrape:combined:js")
    print()
    
    print("\n" + "="*70)
    print("🚀 STARTING MAIN SCRAPER...")
    print("="*70 + "\n")
    
    try:
        # Run the main scraper
        result = subprocess.run([sys.executable, 'main_scraper.py'])
        
        if result.returncode == 0:
            print("\n" + "█"*70)
            print("✓ SCRAPING COMPLETED SUCCESSFULLY!")
            print("█"*70)
            print("\n📁 Output Files:")
            print("   Location: output/combined/")
            print("   - hackathons_combined.csv")
            print("   - internships_combined.csv")
            print("   - jobs_combined.csv")
            print("   - summary_report.csv")
            print("\n" + "█"*70 + "\n")
        else:
            print("\n✗ Scraper encountered an error")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraper interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
