document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('searchForm');
    const keywordInput = document.getElementById('keyword');
    const sourceSelect = document.getElementById('source');
    const searchBtn = document.getElementById('searchBtn');
    const btnText = document.getElementById('btnText');
    const btnLoader = document.getElementById('btnLoader');
    const errorMessage = document.getElementById('errorMessage');
    const results = document.getElementById('results');
    const resultsTitle = document.getElementById('resultsTitle');
    const resultsCount = document.getElementById('resultsCount');
    const paragraphsContainer = document.getElementById('paragraphsContainer');
    const alternativesSection = document.querySelector('.alternatives-section');
    const alternativesBtn = document.getElementById('alternativesBtn');
    const altBtnText = document.getElementById('altBtnText');
    const altBtnLoader = document.getElementById('altBtnLoader');
    const alternativesResults = document.getElementById('alternativesResults');
    const alternativesContainer = document.getElementById('alternativesContainer');
    let currentKeyword = '';

    form.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const keyword = keywordInput.value.trim();
        const source = sourceSelect.value;

        if (!keyword) {
            showError('Please enter a keyword to search.');
            return;
        }

        // Hide previous results and errors
        hideError();
        hideResults();

        // Show loading state
        setLoading(true);

        try {
            const response = await fetch('/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    keyword: keyword,
                    source: source
                })
            });

            const data = await response.json();

            if (data.success) {
                displayResults(data);
                // Show alternatives button after successful search
                currentKeyword = keyword;
                alternativesSection.style.display = 'block';
            } else {
                showError(data.error || 'An error occurred while searching.');
                alternativesSection.style.display = 'none';
            }
        } catch (error) {
            showError('Network error: ' + error.message);
        } finally {
            setLoading(false);
        }
    });

    function setLoading(loading) {
        searchBtn.disabled = loading;
        if (loading) {
            btnText.style.display = 'none';
            btnLoader.style.display = 'block';
        } else {
            btnText.style.display = 'inline';
            btnLoader.style.display = 'none';
        }
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.style.display = 'block';
        results.style.display = 'none';
    }

    function hideError() {
        errorMessage.style.display = 'none';
    }

    function hideResults() {
        results.style.display = 'none';
    }

    function displayResults(data) {
        resultsTitle.textContent = `Results for "${data.keyword}"`;
        resultsCount.textContent = `Found ${data.count} paragraph${data.count !== 1 ? 's' : ''} from ${data.source === 'wikipedia' ? 'Wikipedia' : 'Documentation Sites'}`;
        
        paragraphsContainer.innerHTML = '';
        
        data.paragraphs.forEach((paragraph, index) => {
            const paraDiv = document.createElement('div');
            paraDiv.className = 'paragraph';
            
            const paraNumber = document.createElement('div');
            paraNumber.className = 'paragraph-number';
            paraNumber.textContent = `Paragraph ${index + 1}`;
            
            const paraText = document.createElement('div');
            paraText.className = 'paragraph-text';
            paraText.textContent = paragraph;
            
            paraDiv.appendChild(paraNumber);
            paraDiv.appendChild(paraText);
            paragraphsContainer.appendChild(paraDiv);
        });
        
        results.style.display = 'block';
        
        // Scroll to results
        results.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    // Alternatives button handler
    alternativesBtn.addEventListener('click', async function() {
        if (!currentKeyword) return;

        setAlternativesLoading(true);
        hideAlternatives();
        hideError();

        try {
            const response = await fetch('/alternatives', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    keyword: currentKeyword,
                    source: sourceSelect.value
                })
            });

            const data = await response.json();

            if (data.success && data.alternatives.length > 0) {
                displayAlternatives(data.alternatives);
            } else {
                showError(data.error || 'No alternative meanings found.');
            }
        } catch (error) {
            showError('Network error: ' + error.message);
        } finally {
            setAlternativesLoading(false);
        }
    });

    function setAlternativesLoading(loading) {
        alternativesBtn.disabled = loading;
        if (loading) {
            altBtnText.style.display = 'none';
            altBtnLoader.style.display = 'block';
        } else {
            altBtnText.style.display = 'inline';
            altBtnLoader.style.display = 'none';
        }
    }

    function hideAlternatives() {
        alternativesResults.style.display = 'none';
    }

    function displayAlternatives(alternatives) {
        alternativesContainer.innerHTML = '';
        
        alternatives.forEach((alt, index) => {
            const altDiv = document.createElement('div');
            altDiv.className = 'alternative-option';
            altDiv.dataset.keyword = alt.keyword;
            
            const title = document.createElement('div');
            title.className = 'alternative-title';
            title.textContent = alt.keyword;
            
            const preview = document.createElement('div');
            preview.className = 'alternative-preview';
            preview.textContent = alt.preview || alt.paragraphs[0] || 'Click to view details...';
            
            altDiv.appendChild(title);
            altDiv.appendChild(preview);
            
            // Click handler to load full results
            altDiv.addEventListener('click', async function() {
                altDiv.classList.add('loading');
                try {
                    const response = await fetch('/search', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            keyword: alt.keyword,
                            source: sourceSelect.value
                        })
                    });
                    
                    const data = await response.json();
                    if (data.success) {
                        displayResults(data);
                        alternativesResults.style.display = 'none';
                        keywordInput.value = alt.keyword;
                        currentKeyword = alt.keyword;
                    }
                } catch (error) {
                    showError('Error loading alternative: ' + error.message);
                } finally {
                    altDiv.classList.remove('loading');
                }
            });
            
            alternativesContainer.appendChild(altDiv);
        });
        
        alternativesResults.style.display = 'block';
        alternativesResults.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    // Hide alternatives when new search is performed
    form.addEventListener('submit', function() {
        alternativesSection.style.display = 'none';
        hideAlternatives();
    });
});

