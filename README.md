# Web Scraper - Usage Information Finder

A Python web scraper that uses BeautifulSoup to find paragraphs describing the usage of a given keyword. Available as both a command-line tool and a modern web application.

## Features

- Takes a keyword as input
- Searches Wikipedia or documentation sites
- Returns relevant paragraphs describing usage
- Easy to use command-line interface
- Beautiful web interface with modern UI

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

### Web Application (Recommended)

1. Start the Flask server:
```bash
python app.py
```

2. Open your browser and navigate to:
```
http://localhost:5000
```

3. Enter a keyword and select a source (Wikipedia or Documentation Sites)
4. Click "Search" to get results

The web interface provides:
- Modern, responsive design
- Real-time search
- Clean result display
- Error handling

### Command Line Interface

Run the scraper interactively:
```bash
python webscraper.py
```

You'll be prompted to:
1. Enter a keyword to search
2. Choose a source (wikipedia/docs)

### As a Python Module

You can also import and use the scraper in your own code:

```python
from webscraper import find_usage_paragraphs

# Search Wikipedia
paragraphs = find_usage_paragraphs("BeautifulSoup", source='wikipedia')

# Search documentation sites
paragraphs = find_usage_paragraphs("requests", source='docs')

# Print results
for para in paragraphs:
    print(para)
```

## Example

### Web Application
1. Start the server: `python app.py`
2. Open `http://localhost:5000` in your browser
3. Enter "requests" and select "Wikipedia"
4. Click "Search" to see results

### Command Line
```bash
$ python webscraper.py
Enter a keyword to search: Python
Search source (wikipedia/docs, default: wikipedia): wikipedia

Found 5 paragraph(s) about 'Python':
[Paragraph 1]: Python is a high-level, general-purpose programming language...
```

## Project Structure

```
webscraper/
├── app.py                 # Flask web application
├── webscraper.py          # Core scraper functionality
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Web interface template
├── static/
│   ├── style.css          # Styling
│   └── script.js          # Frontend JavaScript
└── README.md             # This file
```

## Requirements

- Python 3.6+
- beautifulsoup4
- requests
- lxml (for faster HTML parsing)
- flask (for web application)

