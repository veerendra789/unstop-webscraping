import mainScrapping from './mainScraping.js';
import fs from 'fs';
import path from 'path';

export class CombinedOrchestrator {
    constructor() {
        this.outputDir = 'output/combined';
        if (!fs.existsSync(this.outputDir)) {
            fs.mkdirSync(this.outputDir, { recursive: true });
        }
    }

    /**
     * Remove duplicate opportunities based on title and link
     */
    removeDuplicates(items) {
        const seen = new Set();
        const unique = [];

        for (const item of items) {
            const key = `${item.title || item.Position}|${item.redirectURL || item.Link}`;
            if (!seen.has(key)) {
                seen.has(key) || unique.push(item);
                seen.add(key);
            }
        }

        return unique;
    }

    /**
     * Filter out expired opportunities
     */
    filterActive(items) {
        return items.filter(item => {
            const status = item.Status || item.status;
            // Only keep open and recent items
            return status === 'open' || status === 'recent';
        });
    }

    /**
     * Save combined data to CSV
     */
    saveToCSV(data, filename) {
        if (data.length === 0) {
            console.log(`  No data to save for ${filename}`);
            return;
        }

        // Get headers from first item
        const headers = Object.keys(data[0]);
        const csvContent = [
            headers.join(','),
            ...data.map(item =>
                headers.map(header => {
                    const value = item[header];
                    if (value === null || value === undefined) return '';
                    if (typeof value === 'string' && value.includes(',')) {
                        return `"${value.replace(/"/g, '""')}"`;
                    }
                    return value;
                }).join(',')
            )
        ].join('\n');

        const filepath = path.join(this.outputDir, filename);
        fs.writeFileSync(filepath, csvContent, 'utf-8');
        console.log(`  ✓ Saved ${data.length} records to ${filename}`);
    }

    /**
     * Generate summary statistics
     */
    generateSummary(hackathons, internships, jobs) {
        const summary = {
            'Opportunity Type': ['Hackathons', 'Internships', 'Jobs'],
            'Total Count': [hackathons.length, internships.length, jobs.length],
            'Open': [
                hackathons.filter(h => h.Status === 'open').length,
                internships.filter(i => i.Status === 'open').length,
                jobs.filter(j => j.Status === 'open').length
            ],
            'Recent': [
                hackathons.filter(h => h.Status === 'recent').length,
                internships.filter(i => i.Status === 'recent').length,
                jobs.filter(j => j.Status === 'recent').length
            ]
        };

        return summary;
    }

    /**
     * Print colored console output
     */
    printSection(title) {
        console.log('\n' + '='.repeat(60));
        console.log(`${title}`);
        console.log('='.repeat(60));
    }

    async run() {
        this.printSection('🚀 COMBINED MULTI-PLATFORM SCRAPER');

        try {
            // Scrape all platforms
            this.printSection('Step 1: SCRAPING DATA FROM ALL PLATFORMS');
            console.log('Running multi-platform scraper...\n');

            const allEvents = await mainScrapping.scrapeHackathons();

            // Separate by type
            const hackathons = allEvents.filter(e => e.type === 'hackathons' || e.Opportunity === 'hackathons');
            const internships = allEvents.filter(e => e.type === 'internships' || e.Opportunity === 'internships');
            const jobs = allEvents.filter(e => e.type === 'jobs' || e.Opportunity === 'jobs');

            // Remove duplicates and filter
            this.printSection('Step 2: DEDUPLICATING AND FILTERING');

            console.log('Processing Hackathons...');
            let cleanHackathons = this.removeDuplicates(hackathons);
            cleanHackathons = this.filterActive(cleanHackathons);
            console.log(`  Before: ${hackathons.length}, After: ${cleanHackathons.length}`);

            console.log('\nProcessing Internships...');
            let cleanInternships = this.removeDuplicates(internships);
            cleanInternships = this.filterActive(cleanInternships);
            console.log(`  Before: ${internships.length}, After: ${cleanInternships.length}`);

            console.log('\nProcessing Jobs...');
            let cleanJobs = this.removeDuplicates(jobs);
            cleanJobs = this.filterActive(cleanJobs);
            console.log(`  Before: ${jobs.length}, After: ${cleanJobs.length}`);

            // Save combined files
            this.printSection('Step 3: SAVING COMBINED DATA');

            this.saveToCSV(cleanHackathons, 'hackathons_js.csv');
            this.saveToCSV(cleanInternships, 'internships_js.csv');
            this.saveToCSV(cleanJobs, 'jobs_js.csv');

            // Generate summary
            this.printSection('📊 FINAL SUMMARY');
            const summary = this.generateSummary(cleanHackathons, cleanInternships, cleanJobs);
            
            console.log('\nSummary Statistics:');
            console.log(`  Hackathons: ${cleanHackathons.length} (Open: ${summary.Open[0]}, Recent: ${summary.Recent[0]})`);
            console.log(`  Internships: ${cleanInternships.length} (Open: ${summary.Open[1]}, Recent: ${summary.Recent[1]})`);
            console.log(`  Jobs: ${cleanJobs.length} (Open: ${summary.Open[2]}, Recent: ${summary.Recent[2]})`);
            console.log(`\nTotal Opportunities: ${cleanHackathons.length + cleanInternships.length + cleanJobs.length}`);

            console.log('\n' + '█'.repeat(60));
            console.log('✓ SCRAPING COMPLETED SUCCESSFULLY!');
            console.log('█'.repeat(60));
            console.log(`\nOutput files saved to: ${this.outputDir}/`);

        } catch (error) {
            console.error('\n❌ Error during scraping:', error.message);
            process.exit(1);
        }
    }
}

const orchestrator = new CombinedOrchestrator();
orchestrator.run();
