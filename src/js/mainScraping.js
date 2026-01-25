import unstopScrapper from './unstopScrapper.js';
import devfolioScraper from './devfolioScraper.js';
import devPostScrapper from './devPostScrapper.js';

export class mainScrapping {
    constructor() {
        this.unstopScrapper = unstopScrapper;
        this.devfolioScraper = devfolioScraper; 
        this.devPostScrapper = devPostScrapper;
    }

    async scrapeHackathons() {
        const allEvents = [];

        try {
            console.log('Starting multi-platform hackathon scraping...\n');

            console.log('1. Scraping Devfolio...');
            const devfolioEvents = await this.devfolioScraper.scrapeDevfolio();
            allEvents.push(...devfolioEvents);
            console.log(`   Found ${devfolioEvents.length} events on Devfolio\n`);

            console.log('2. Scraping Unstop...');
            const unstopEvents = await this.unstopScrapper.scrapeUnstop();
            allEvents.push(...unstopEvents);
            console.log(`   Found ${unstopEvents.length} events on Unstop\n`);
            
            console.log('3. Scraping DevPost...');
            const devPostEvent = await this.devPostScrapper.scrapeDevpost();
            allEvents.push(...devPostEvent);
            console.log(`   Found ${devPostEvent.length} events on DevPost\n`);
            
            console.log(`Total events scraped: ${allEvents.length}`);
            return allEvents;

        } catch (error) {
            console.error('Error in multi-platform scraping:', error);
            return allEvents;
        }
    }
}

export default new mainScrapping();
