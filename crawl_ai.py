#!/usr/bin/env python3
"""
Complete Crawl4AI Tutorial - All Examples in One File
This script demonstrates all major features of Crawl4AI for LLM-powered web crawling.
"""

import os
import sys
import json
import asyncio
import requests
from typing import List
from xml.etree import ElementTree
from datetime import datetime

# Crawl4AI imports
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy


# Optional: For LLM extraction (uncomment if you want to use it)
# from crawl4ai.extraction_strategy import LLMExtractionStrategy
# from pydantic import BaseModel, Field

# ============================================
# PART 1: BASIC SINGLE PAGE CRAWL
# ============================================

async def basic_single_page_crawl():
    """Example 1: Crawl a single webpage and convert to markdown"""
    print("\n" + "=" * 60)
    print("EXAMPLE 1: Basic Single Page Crawl")
    print("=" * 60)

    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://ai.pydantic.dev/",
        )

        if result.success:
            print(f"✅ Successfully crawled: https://ai.pydantic.dev/")
            print(f"📄 Markdown length: {len(result.markdown)} characters")
            print(f"📝 First 500 characters of markdown:\n{'-' * 40}")
            print(result.markdown[:500])
            print("-" * 40)
        else:
            print(f"❌ Failed: {result.error_message}")

        return result


# ============================================
# PART 2: GET SITEMAP URLS
# ============================================

def get_sitemap_urls(sitemap_url: str) -> List[str]:
    """Extract all URLs from a sitemap"""
    print(f"\n📡 Fetching sitemap from: {sitemap_url}")
    try:
        response = requests.get(sitemap_url, timeout=10)
        response.raise_for_status()

        # Parse the XML
        root = ElementTree.fromstring(response.content)

        # Extract all URLs from the sitemap
        namespace = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls = [loc.text for loc in root.findall('.//ns:loc', namespace)]

        print(f"✅ Found {len(urls)} URLs in sitemap")
        return urls
    except Exception as e:
        print(f"❌ Error fetching sitemap: {e}")
        return []


# ============================================
# PART 3: SEQUENTIAL CRAWLING WITH SESSION REUSE
# ============================================

async def crawl_sequential(urls: List[str], max_urls: int = 5):
    """Example 2: Crawl multiple pages sequentially with session reuse"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Sequential Crawling with Session Reuse")
    print("=" * 60)

    # Limit URLs for demonstration
    urls = urls[:max_urls]
    print(f"📋 Will crawl {len(urls)} URLs sequentially")

    browser_config = BrowserConfig(
        headless=True,
        extra_args=["--disable-gpu", "--disable-dev-shm-usage", "--no-sandbox"],
    )

    crawl_config = CrawlerRunConfig(
        markdown_generator=DefaultMarkdownGenerator()
    )

    async with AsyncWebCrawler(config=browser_config) as crawler:
        session_id = "sequential_session"
        results = []

        for i, url in enumerate(urls, 1):
            print(f"\n🔄 Crawling [{i}/{len(urls)}]: {url}")
            result = await crawler.arun(
                url=url,
                config=crawl_config,
                session_id=session_id
            )

            if result.success:
                print(f"   ✅ Success - Markdown length: {len(result.markdown.raw_markdown)} chars")
                results.append({"url": url, "success": True, "length": len(result.markdown.raw_markdown)})
            else:
                print(f"   ❌ Failed - Error: {result.error_message}")
                results.append({"url": url, "success": False, "error": result.error_message})

        # Summary
        print(f"\n📊 Summary:")
        successful = sum(1 for r in results if r.get("success"))
        print(f"   ✅ Successful: {successful}")
        print(f"   ❌ Failed: {len(results) - successful}")

        return results


# ============================================
# PART 4: PARALLEL CRAWLING (FASTER)
# ============================================

async def crawl_parallel(urls: List[str], max_concurrent: int = 3, max_urls: int = 10):
    """Example 3: Crawl multiple pages in parallel for better performance"""
    print("\n" + "=" * 60)
    print(f"EXAMPLE 3: Parallel Crawling (max_concurrent={max_concurrent})")
    print("=" * 60)

    # Limit URLs for demonstration
    urls = urls[:max_urls]
    print(f"📋 Will crawl {len(urls)} URLs in parallel batches")

    browser_config = BrowserConfig(
        headless=True,
        verbose=False,
        extra_args=["--disable-gpu", "--disable-dev-shm-usage", "--no-sandbox"],
    )

    crawl_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS)

    async with AsyncWebCrawler(config=browser_config) as crawler:
        success_count = 0
        fail_count = 0
        all_results = []

        # Process URLs in batches
        for i in range(0, len(urls), max_concurrent):
            batch = urls[i:i + max_concurrent]
            print(f"\n📦 Processing batch {i // max_concurrent + 1}/{(len(urls) - 1) // max_concurrent + 1}")

            tasks = []
            for j, url in enumerate(batch):
                session_id = f"parallel_session_{i + j}"
                task = crawler.arun(url=url, config=crawl_config, session_id=session_id)
                tasks.append(task)

            # Execute batch in parallel
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Process results
            for url, result in zip(batch, results):
                if isinstance(result, Exception):
                    print(f"   ❌ Error crawling {url}: {result}")
                    fail_count += 1
                    all_results.append({"url": url, "success": False, "error": str(result)})
                elif result.success:
                    print(f"   ✅ Success: {url} ({len(result.markdown)} chars)")
                    success_count += 1
                    all_results.append({"url": url, "success": True, "length": len(result.markdown)})
                else:
                    print(f"   ❌ Failed: {url} - {result.error_message}")
                    fail_count += 1
                    all_results.append({"url": url, "success": False, "error": result.error_message})

        print(f"\n📊 Final Summary:")
        print(f"   ✅ Successfully crawled: {success_count}")
        print(f"   ❌ Failed: {fail_count}")
        print(f"   📈 Success rate: {success_count / (success_count + fail_count) * 100:.1f}%")

        return all_results


# ============================================
# PART 5: CSS-BASED STRUCTURED DATA EXTRACTION
# ============================================

async def extract_structured_data_css():
    """Example 4: Extract structured data using CSS selectors (free, fast)"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: CSS-Based Structured Data Extraction")
    print("=" * 60)

    # Schema for extracting article information
    schema = {
        "name": "Article Extractor",
        "baseSelector": "body",  # Main container
        "fields": [
            {"name": "title", "selector": "h1", "type": "text", "default": "No title found"},
            {"name": "description", "selector": "meta[name='description']", "type": "attribute", "attribute": "content",
             "default": "No description"},
            {"name": "headings", "selector": "h2, h3", "type": "list", "fields": [{"name": "text", "type": "text"}]},
        ]
    }

    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(
            url="https://ai.pydantic.dev/",
            config=CrawlerRunConfig(
                extraction_strategy=JsonCssExtractionStrategy(schema, verbose=True)
            )
        )

        if result.success and result.extracted_content:
            data = json.loads(result.extracted_content)
            print(f"✅ Successfully extracted structured data:")
            print(json.dumps(data, indent=2)[:500])  # Print first 500 chars
            return data
        else:
            print(f"❌ Extraction failed")
            return None


# ============================================
# PART 6: HANDLE DYNAMIC CONTENT
# ============================================

async def crawl_dynamic_content():
    """Example 5: Handle JavaScript-heavy websites"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Dynamic Content Crawling")
    print("=" * 60)

    async with AsyncWebCrawler() as crawler:
        # Example: Wait for specific content to load
        result = await crawler.arun(
            url="https://ai.pydantic.dev/",
            wait_for="css:.prose",  # Wait for prose class to load
            cache_mode=CacheMode.BYPASS
        )

        if result.success:
            print(f"✅ Successfully crawled dynamic page")
            print(f"📄 Markdown length: {len(result.markdown)} characters")

            # Check if we have the expected content
            if "PydanticAI" in result.markdown:
                print("🎯 Target content found!")
            else:
                print("⚠️ Target content not found")
        else:
            print(f"❌ Failed: {result.error_message}")


# ============================================
# PART 7: SAVE RESULTS TO FILE
# ============================================

def save_results_to_file(results: List[dict], filename: str = "crawl_results.json"):
    """Save crawl results to a JSON file"""
    output = {
        "timestamp": datetime.now().isoformat(),
        "total_urls": len(results),
        "successful": sum(1 for r in results if r.get("success")),
        "results": results
    }

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n💾 Results saved to: {filename}")
    return filename


# ============================================
# MAIN FUNCTION - RUN ALL EXAMPLES
# ============================================

async def main():
    """Run all Crawl4AI examples"""
    print("\n" + "🚀" * 30)
    print("CRAWL4AI COMPLETE TUTORIAL")
    print("Web Crawling for LLMs - All Examples")
    print("🚀" * 30)

    # Check installation
    print("\n🔧 Checking environment...")
    print(f"Python version: {sys.version}")

    # Example 1: Basic single page crawl
    await basic_single_page_crawl()

    # Get sitemap URLs for Pydantic AI docs
    sitemap_url = "https://ai.pydantic.dev/sitemap.xml"
    urls = get_sitemap_urls(sitemap_url)

    if urls:
        # Example 2: Sequential crawling
        sequential_results = await crawl_sequential(urls, max_urls=3)
        save_results_to_file(sequential_results, "sequential_results.json")

        # Example 3: Parallel crawling (faster)
        parallel_results = await crawl_parallel(urls, max_concurrent=3, max_urls=6)
        save_results_to_file(parallel_results, "parallel_results.json")
    else:
        print("\n⚠️ Could not fetch sitemap, skipping multi-page examples")
        print("Using fallback URLs for demonstration...")
        fallback_urls = [
            "https://ai.pydantic.dev/",
            "https://ai.pydantic.dev/api/",
            "https://ai.pydantic.dev/models/"
        ]
        parallel_results = await crawl_parallel(fallback_urls, max_concurrent=2)
        save_results_to_file(parallel_results, "parallel_results.json")

    # Example 4: CSS structured data extraction
    await extract_structured_data_css()

    # Example 5: Dynamic content
    await crawl_dynamic_content()

    # Final summary
    print("\n" + "=" * 60)
    print("🎉 TUTORIAL COMPLETE!")
    print("=" * 60)
    print("\n📚 What you learned:")
    print("   1. ✅ Basic single page crawling")
    print("   2. ✅ Extracting URLs from sitemaps")
    print("   3. ✅ Sequential crawling with session reuse")
    print("   4. ✅ Parallel crawling for better performance")
    print("   5. ✅ CSS-based structured data extraction")
    print("   6. ✅ Handling dynamic JavaScript content")
    print("\n💡 Next steps:")
    print("   - Check robots.txt before crawling any website")
    print("   - Use CSS extraction when possible (free & fast)")
    print("   - Reserve LLM extraction for complex cases")
    print("   - Monitor memory usage for large parallel crawls")
    print("\n🔗 Resources:")
    print("   - GitHub: https://github.com/unclecode/crawl4ai")
    print("   - Documentation: https://crawl4ai.com")
    print("   - Discord Community: https://discord.gg/crawl4ai")


# ============================================
# ENTRY POINT
# ============================================

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️ Crawling interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Troubleshooting tips:")
        print("   1. Make sure Crawl4AI is installed: pip install -U crawl4ai")
        print("   2. Run setup: crawl4ai-setup")
        print("   3. Check browser installation: python -m playwright install chromium")
        print("   4. For LLM features, install: pip install ollama openai")