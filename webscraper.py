import requests
import re
from bs4 import BeautifulSoup
from urllib.parse import quote


def clean_text(text):
    """Remove Wikipedia citation markers like [1], [10], [1][10], [ 1 ], etc."""
    # Remove citation markers like [1], [10], [1][10], [ 1 ], etc.
    # Handles both [1] and [ 1 ] formats (with or without spaces inside brackets)
    text = re.sub(r'\[\s*\d+\s*\]', '', text)
    # Clean up multiple spaces that might result from removal
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def scrape_wikipedia(keyword):
    """Scrape Wikipedia for keyword and return paragraphs."""
    url = f"https://en.wikipedia.org/wiki/{quote(keyword)}"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the main content area
        content = soup.find('div', {'id': 'mw-content-text'})
        if not content:
            return []
        
        # Check if this is a disambiguation page
        # Disambiguation pages have very few paragraphs and many links
        all_paragraphs = content.find_all('p', limit=5)
        is_disambiguation = False
        
        # Check for disambiguation indicators
        if len(all_paragraphs) <= 3:
            links = content.find_all('a', limit=30)
            if len(links) > 10:
                # Check if first paragraph suggests disambiguation
                first_p_text = all_paragraphs[0].get_text(separator=' ', strip=True).lower() if all_paragraphs else ""
                if any(phrase in first_p_text for phrase in ['may refer to', 'disambiguation', 'can refer to', 'may also refer']):
                    is_disambiguation = True
        
        if is_disambiguation:
            # First try searching for common variations using Wikipedia search
            # This is more reliable than parsing links
            variations = [
                f"{keyword} (software)",
                f"{keyword.capitalize()} (software)",
                f"{keyword} (HTTP library)",
                f"{keyword} (Python library)",
                f"Python {keyword} library"
            ]
            for variation in variations:
                paragraphs = scrape_wikipedia_search(variation)
                if paragraphs:
                    return paragraphs
            
            # Also try to find the Python/library related link on disambiguation page
            links = content.find_all('a', limit=50)
            for link in links:
                link_text = link.get_text().lower()
                href = link.get('href', '')
                # Look for Python, library, software, http-related, or package-related links
                if any(term in link_text for term in ['python', 'library', 'http', 'software', 'package']):
                    if href.startswith('/wiki/') and not href.startswith('/wiki/Wikipedia:'):
                        new_url = f"https://en.wikipedia.org{href}"
                        paragraphs = scrape_wikipedia_url(new_url)
                        if paragraphs:
                            return paragraphs
            
            # If still no results, return empty
            return []
        
        # Extract paragraphs - look in main content div
        # Skip tables, navigation boxes, etc.
        paragraphs = []
        for p in content.find_all('p', recursive=False):
            text = p.get_text(separator=' ', strip=True)
            text = clean_text(text)
            if len(text) > 50 and not text.startswith('Jump to') and not text.startswith('Coordinates:'):
                paragraphs.append(text)
        
        # If we don't have enough paragraphs from top level, look deeper
        if len(paragraphs) < 3:
            all_p = content.find_all('p', limit=15)
            for p in all_p:
                # Skip paragraphs inside navigation boxes, infoboxes, etc.
                parent = p.find_parent(['div'], class_=lambda x: x and any(
                    cls in str(x).lower() for cls in ['navbox', 'infobox', 'sidebar', 'thumb']))
                if not parent:
                    text = p.get_text(separator=' ', strip=True)
                    text = clean_text(text)
                    if len(text) > 50 and not text.startswith('Jump to'):
                        if text not in paragraphs:  # Avoid duplicates
                            paragraphs.append(text)
        
        return paragraphs[:5]  # Return top 5 relevant paragraphs
    
    except requests.RequestException as e:
        print(f"Error fetching Wikipedia: {e}")
        return []


def scrape_wikipedia_search(keyword):
    """Search Wikipedia and try to find the right page."""
    try:
        # Use Wikipedia search API
        search_url = f"https://en.wikipedia.org/w/api.php"
        params = {
            'action': 'query',
            'list': 'search',
            'srsearch': keyword,
            'format': 'json',
            'srlimit': 10
        }
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if 'query' in data and 'search' in data['query']:
            results = data['query']['search']
            # Prioritize results with (software), (library), (Python), etc.
            for result in results:
                title = result['title'].lower()
                # Skip disambiguation pages and Wikipedia meta pages
                if 'disambiguation' in title or 'wikipedia:' in title.lower():
                    continue
                # Prefer software/library related results
                if any(term in title for term in ['software', 'library', 'python', 'http']):
                    page_url = f"https://en.wikipedia.org/wiki/{quote(result['title'])}"
                    paragraphs = scrape_wikipedia_url(page_url)
                    if paragraphs:
                        return paragraphs
            # If no prioritized results, try all results
            for result in results:
                title = result['title'].lower()
                if 'disambiguation' not in title and 'wikipedia:' not in title.lower():
                    page_url = f"https://en.wikipedia.org/wiki/{quote(result['title'])}"
                    paragraphs = scrape_wikipedia_url(page_url)
                    if paragraphs:
                        return paragraphs
    except Exception:
        pass
    return []


def scrape_wikipedia_url(url):
    """Scrape a specific Wikipedia URL."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        content = soup.find('div', {'id': 'mw-content-text'})
        if not content:
            return []
        
        paragraphs = []
        for p in content.find_all('p', recursive=False):
            text = p.get_text(separator=' ', strip=True)
            text = clean_text(text)
            if len(text) > 50 and not text.startswith('Jump to'):
                paragraphs.append(text)
        
        if len(paragraphs) < 3:
            all_p = content.find_all('p', limit=15)
            for p in all_p:
                parent = p.find_parent(['div'], class_=lambda x: x and any(
                    cls in str(x).lower() for cls in ['navbox', 'infobox', 'sidebar', 'thumb']))
                if not parent:
                    text = p.get_text(separator=' ', strip=True)
                    text = clean_text(text)
                    if len(text) > 50 and not text.startswith('Jump to'):
                        if text not in paragraphs:
                            paragraphs.append(text)
        
        return paragraphs[:5]
    except requests.RequestException:
        return []


def scrape_documentation_site(keyword):
    """Search Python documentation or other docs sites."""
    # Try Python official docs search
    search_url = f"https://docs.python.org/3/search.html?q={quote(keyword)}&check_keywords=yes&area=default"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(search_url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Try to find first search result link
        first_result = soup.find('a', {'class': 'reference'})
        if first_result and first_result.get('href'):
            doc_url = f"https://docs.python.org/3/{first_result['href']}"
            return scrape_url(doc_url)
        
    except requests.RequestException as e:
        print(f"Error fetching documentation: {e}")
    
    return []


def scrape_url(url):
    """Scrape paragraphs from a specific URL."""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract paragraphs
        paragraphs = soup.find_all('p', limit=10)
        text_paragraphs = []
        
        for p in paragraphs:
            text = p.get_text(separator=' ', strip=True)
            text = clean_text(text)
            if len(text) > 50:
                text_paragraphs.append(text)
        
        return text_paragraphs[:5]
    
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}")
        return []


def find_usage_paragraphs(keyword, source='wikipedia'):
    """
    Main function to find paragraphs describing usage of a keyword.
    
    Args:
        keyword: The keyword to search for
        source: 'wikipedia' (default) or 'docs' for documentation sites
    
    Returns:
        List of paragraphs describing the keyword usage
    """
    print(f"Searching for information about '{keyword}'...")
    
    if source.lower() == 'wikipedia':
        paragraphs = scrape_wikipedia(keyword)
    elif source.lower() == 'docs':
        paragraphs = scrape_documentation_site(keyword)
    else:
        # Try to scrape directly if it's a URL
        if keyword.startswith('http'):
            paragraphs = scrape_url(keyword)
        else:
            paragraphs = scrape_wikipedia(keyword)
    
    if not paragraphs:
        print(f"No paragraphs found for '{keyword}'. Trying alternative sources...")
        # Try docs if wikipedia didn't work
        if source.lower() == 'wikipedia':
            paragraphs = scrape_documentation_site(keyword)
    
    return paragraphs


def main():
    """Interactive main function."""
    print("=== Web Scraper - Find Usage Information ===\n")
    
    keyword = input("Enter a keyword to search: ").strip()
    
    if not keyword:
        print("No keyword provided. Exiting.")
        return
    
    source = input("Search source (wikipedia/docs, default: wikipedia): ").strip() or 'wikipedia'
    
    paragraphs = find_usage_paragraphs(keyword, source)
    
    if paragraphs:
        print(f"\n{'='*60}")
        print(f"Found {len(paragraphs)} paragraph(s) about '{keyword}':\n")
        for i, para in enumerate(paragraphs, 1):
            print(f"[Paragraph {i}]:")
            print(para)
            print(f"\n{'-'*60}\n")
    else:
        print(f"\nSorry, no paragraphs found for '{keyword}'.")


if __name__ == "__main__":
    main()

