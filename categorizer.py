"""Text categorization and sentiment analysis module."""

import logging
from typing import Tuple

logger = logging.getLogger(__name__)

# Category keywords mapping
CATEGORY_KEYWORDS = {
    'tech': [
        'ai', 'artificial intelligence', 'machine learning', 'startup', 'software', 
        'apple', 'google', 'microsoft', 'facebook', 'meta', 'amazon', 'tesla',
        'cryptocurrency', 'bitcoin', 'blockchain', 'programming', 'developer',
        'app', 'mobile', 'internet', 'cloud', 'data', 'cybersecurity'
    ],
    'business': [
        'market', 'stock', 'economy', 'company', 'investment', 'earnings',
        'revenue', 'profit', 'finance', 'banking', 'trade', 'commerce',
        'business', 'corporate', 'merger', 'acquisition', 'ipo', 'nasdaq',
        'dow jones', 'wall street', 'economic', 'financial'
    ],
    'politics': [
        'election', 'president', 'government', 'senate', 'policy', 'congress',
        'republican', 'democrat', 'political', 'vote', 'campaign', 'politician',
        'white house', 'supreme court', 'legislation', 'bill', 'law',
        'governor', 'mayor', 'parliament', 'minister'
    ],
    'sports': [
        'football', 'soccer', 'nba', 'cricket', 'tournament', 'score',
        'basketball', 'baseball', 'tennis', 'golf', 'olympics', 'championship',
        'league', 'team', 'player', 'coach', 'game', 'match', 'season',
        'nfl', 'mlb', 'nhl', 'fifa', 'world cup'
    ],
    'health': [
        'health', 'medical', 'doctor', 'hospital', 'disease', 'vaccine',
        'medicine', 'treatment', 'patient', 'covid', 'pandemic', 'virus',
        'healthcare', 'pharmaceutical', 'drug', 'clinical', 'research'
    ],
    'science': [
        'science', 'research', 'study', 'university', 'discovery', 'experiment',
        'scientist', 'climate', 'environment', 'space', 'nasa', 'physics',
        'chemistry', 'biology', 'astronomy', 'geology'
    ],
    'entertainment': [
        'movie', 'film', 'actor', 'actress', 'hollywood', 'music', 'singer',
        'album', 'concert', 'tv', 'television', 'show', 'celebrity', 'award',
        'oscar', 'grammy', 'netflix', 'disney', 'streaming'
    ]
}


def categorize(text: str) -> str:
    """
    Categorize text based on keyword matching.
    
    Args:
        text: Input text to categorize
        
    Returns:
        Category name (e.g., 'tech', 'business', 'politics', 'sports', 'general')
    """
    if not text:
        return 'general'
    
    text_lower = text.lower()
    category_scores = {}
    
    # Score each category based on keyword matches
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            # Count occurrences of each keyword
            count = text_lower.count(keyword.lower())
            if count > 0:
                # Weight longer keywords more heavily
                weight = len(keyword.split())
                score += count * weight
        
        if score > 0:
            category_scores[category] = score
    
    # Return the category with the highest score
    if category_scores:
        best_category = max(category_scores, key=category_scores.get)
        logger.debug(f"Categorized as '{best_category}' with score {category_scores[best_category]}")
        return best_category
    
    return 'general'


def analyze_sentiment(text: str) -> float:
    """
    Analyze sentiment of text using TextBlob or transformers.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Sentiment score from -1.0 (negative) to 1.0 (positive)
    """
    if not text:
        return 0.0
    
    try:
        # Try using transformers sentiment pipeline first
        return _analyze_sentiment_transformers(text)
    except Exception as e:
        logger.debug(f"Transformers sentiment analysis failed: {e}")
        try:
            # Fallback to TextBlob
            return _analyze_sentiment_textblob(text)
        except Exception as e:
            logger.warning(f"TextBlob sentiment analysis failed: {e}")
            return 0.0


def _analyze_sentiment_transformers(text: str) -> float:
    """Analyze sentiment using Hugging Face transformers."""
    from transformers import pipeline
    
    # Use a lightweight sentiment model
    sentiment_pipeline = pipeline(
        "sentiment-analysis",
        model="cardiffnlp/twitter-roberta-base-sentiment-latest",
        device=-1  # Use CPU
    )
    
    # Truncate text if too long
    max_length = 500
    if len(text) > max_length:
        text = text[:max_length]
    
    result = sentiment_pipeline(text)[0]
    
    # Convert to -1 to 1 scale
    if result['label'] == 'LABEL_0':  # Negative
        return -result['score']
    elif result['label'] == 'LABEL_1':  # Neutral
        return 0.0
    else:  # Positive (LABEL_2)
        return result['score']


def _analyze_sentiment_textblob(text: str) -> float:
    """Analyze sentiment using TextBlob."""
    from textblob import TextBlob
    
    blob = TextBlob(text)
    # TextBlob returns polarity from -1 to 1, which is exactly what we want
    return blob.sentiment.polarity


def categorize_and_analyze(text: str) -> Tuple[str, float]:
    """
    Categorize text and analyze sentiment in one call.
    
    Args:
        text: Input text to process
        
    Returns:
        Tuple of (category, sentiment_score)
    """
    category = categorize(text)
    sentiment = analyze_sentiment(text)
    
    logger.debug(f"Text categorized as '{category}' with sentiment {sentiment:.2f}")
    return category, sentiment


def test_categorizer():
    """Test function for the categorizer."""
    test_cases = [
        ("Apple announces new iPhone with advanced AI features", "tech"),
        ("Stock market reaches new highs as investors celebrate earnings", "business"),
        ("President signs new healthcare legislation", "politics"),
        ("Lakers win championship in thrilling final game", "sports"),
        ("Scientists discover new treatment for cancer", "health"),
        ("New study reveals climate change impacts", "science"),
        ("Hollywood actor wins Oscar for best performance", "entertainment"),
        ("Local community organizes charity event", "general")
    ]
    
    print("Testing categorizer:")
    for text, expected in test_cases:
        category = categorize(text)
        sentiment = analyze_sentiment(text)
        print(f"Text: {text}")
        print(f"Expected: {expected}, Got: {category}")
        print(f"Sentiment: {sentiment:.2f}")
        print("-" * 50)


if __name__ == "__main__":
    test_categorizer()