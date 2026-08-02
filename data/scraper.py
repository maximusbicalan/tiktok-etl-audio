#NOTE: This scraper requires human-assistance for TIKTOK RE-CAPTCHA
#FUTURE IMPLEMENTATIONS: Integrate https://github.com/lumina37/rotate-captcha-crack for automated captcha solver

from dotenv import load_dotenv
import os

from playwright.async_api import async_playwright
import asyncio
import csv
import time
load_dotenv()

tiktok_collection_url = os.getenv("TIKTOK_URL")
output_filename = "tiktok_collection_links.csv"

async def get_tiktok_collection_links(collection_url):
    video_links = set()
    
    async with async_playwright() as p:
        # Launch browser in headless mode (set headless=False if shows web browser)
        browser = await p.chromium.launch(headless=True)
        
        # Use a realistic User-Agent to prevent immediate blocking
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        print(f"Opening collection: {collection_url}")
        await page.goto(collection_url, wait_until="networkidle")
        
        # Give the elements a moment to firmly settle
        await page.wait_for_timeout(3000)
        
        last_height = await page.evaluate("document.body.scrollHeight")
        
        while True:
            # Extract video element anchors on the current viewport
            # TikTok video links inside lists usually contain '/video/' in their href
            anchors = await page.locator("a[href*='/video/']").all()
            for anchor in anchors:
                href = await anchor.get_attribute("href")
                if href:
                    # Clean up query parameters if they exist to get the clean URL
                    clean_url = href.split('?')[0]
                    video_links.add(clean_url)
            
            print(f"Found {len(video_links)} links")

            # Scroll down to trigger lazy loading
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
            await page.wait_for_timeout(2500)  # Wait for new content to fetch
            
            # Check if we hit the bottom of the page
            new_height = await page.evaluate("document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height

        await browser.close()
        
    return list(video_links)


links = asyncio.run(get_tiktok_collection_links(tiktok_collection_url))

#UPLOAD TO S3 or save locally
with open(output_filename, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    
    # Write column headers
    writer.writerow(["Index", "Video_URL"])
    
    # Populate data rows
    for idx, url in enumerate(links, 1):
        writer.writerow([idx, url])

