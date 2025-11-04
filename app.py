from flask import Flask, render_template, request, jsonify
from webscraper import find_usage_paragraphs

app = Flask(__name__)

@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    """Handle search requests."""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        source = data.get('source', 'wikipedia').strip().lower()
        
        if not keyword:
            return jsonify({
                'success': False,
                'error': 'Please enter a keyword to search.'
            }), 400
        
        # Validate source
        if source not in ['wikipedia', 'docs']:
            source = 'wikipedia'
        
        # Search for paragraphs
        paragraphs = find_usage_paragraphs(keyword, source)
        
        if paragraphs:
            return jsonify({
                'success': True,
                'keyword': keyword,
                'source': source,
                'paragraphs': paragraphs,
                'count': len(paragraphs)
            })
        else:
            return jsonify({
                'success': False,
                'error': f'No paragraphs found for "{keyword}". Try a different keyword or source.'
            }), 404
            
    except Exception as e:
            return jsonify({
                'success': False,
                'error': f'An error occurred: {str(e)}'
            }), 500

@app.route('/alternatives', methods=['POST'])
def alternatives():
    """Handle alternative meanings search."""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        source = data.get('source', 'wikipedia').strip().lower()
        
        if not keyword:
            return jsonify({
                'success': False,
                'error': 'Please provide a keyword.'
            }), 400
        
        # Generate variations to search
        variations = [
            f"{keyword} (software)",
            f"{keyword.capitalize()} (software)",
            f"{keyword} (library)",
            f"{keyword} (HTTP library)",
            f"{keyword} (Python library)",
            f"{keyword} (Python)",
            f"Python {keyword} library",
            f"{keyword} package",
            f"{keyword} module"
        ]
        
        alternatives = []
        for variation in variations:
            try:
                paragraphs = find_usage_paragraphs(variation, source)
                if paragraphs and len(paragraphs) > 0:
                    # Check if this is different from the original
                    if variation.lower() != keyword.lower():
                        alternatives.append({
                            'keyword': variation,
                            'paragraphs': paragraphs,
                            'preview': paragraphs[0][:200] + '...' if len(paragraphs[0]) > 200 else paragraphs[0]
                        })
            except:
                continue
        
        # If no alternatives found through variations, try Wikipedia search API
        if len(alternatives) == 0 and source == 'wikipedia':
            try:
                # Use Wikipedia search to find related pages
                import requests
                from urllib.parse import quote
                
                search_url = "https://en.wikipedia.org/w/api.php"
                params = {
                    'action': 'query',
                    'list': 'search',
                    'srsearch': keyword,
                    'format': 'json',
                    'srlimit': 8
                }
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                response = requests.get(search_url, params=params, headers=headers, timeout=10)
                data = response.json()
                
                if 'query' in data and 'search' in data['query']:
                    results = data['query']['search'][:5]  # Limit to 5 results
                    for result in results:
                        title = result['title']
                        # Skip if it's the same as keyword or disambiguation
                        if title.lower() != keyword.lower() and 'disambiguation' not in title.lower():
                            # Try to get paragraphs for this title
                            try:
                                paragraphs = find_usage_paragraphs(title, source)
                                if paragraphs and len(paragraphs) > 0:
                                    alternatives.append({
                                        'keyword': title,
                                        'paragraphs': paragraphs,
                                        'preview': paragraphs[0][:200] + '...' if len(paragraphs[0]) > 200 else paragraphs[0]
                                    })
                            except:
                                continue
            except:
                pass
        
        if alternatives:
            return jsonify({
                'success': True,
                'alternatives': alternatives
            })
        else:
            return jsonify({
                'success': False,
                'error': 'No alternative meanings found. Try a different keyword.'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'An error occurred: {str(e)}'
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

