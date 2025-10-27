"""News fetching and storage module."""

import logging
import requests
from datetime import datetime
from typing import Dict, List, Optional
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from config import Config
from models import Article, create_database_engine, get_session_maker
from summarizer import summarize
from categorizer import categorize_and_analyze

logger = logging.getLogger(__name__)

# Global database session maker
_session_maker = None


def get_db_session():
    """Get database session maker, creating it if necessary."""
    global _session_maker
    
    if _session_maker is None:
        engine = create_database_engine(Config.DATABASE_URL)
        _session_maker = get_session_maker(engine)
    
    return _session_maker()


def fetch_news_from_api() -> List[Dict]:
    """
    Fetch news articles from the configured news API.
    
    Returns:
        List of article dictionaries from the API
    """
    try:
        # Prepare API request parameters
        params = {
            'apiKey': Config.NEWS_API_KEY,
            'country': Config.DEFAULT_COUNTRY,
            'pageSize': 50  # Fetch up to 50 articles
        }
        
        # Add sources if specified
        if Config.NEWS_SOURCES:
            params['sources'] = Config.NEWS_SOURCES
            # Remove country when using sources (NewsAPI constraint)
            del params['country']
        
        logger.info(f"Fetching news from {Config.NEWS_API_ENDPOINT}")
        
        # Make API request with timeout
        response = requests.get(
            Config.NEWS_API_ENDPOINT,
            params=params,
            timeout=(3, 10)  # 3s connect, 10s read timeout
        )
        
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') != 'ok':
            raise Exception(f"API returned error: {data.get('message', 'Unknown error')}")
        
        articles = data.get('articles', [])
        logger.info(f"Successfully fetched {len(articles)} articles from API")
        
        return articles
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Network error fetching news: {e}")
        raise
    except Exception as e:
        logger.error(f"Error fetching news from API: {e}")
        raise


def normalize_article_data(api_article: Dict) -> Optional[Dict]:
    """
    Normalize article data from API format to our internal format.
    
    Args:
        api_article: Raw article data from API
        
    Returns:
        Normalized article dictionary or None if invalid
    """
    try:
        # Skip articles without essential data
        if not api_article.get('title') or not api_article.get('url'):
            logger.debug("Skipping article without title or URL")
            return None
        
        # Parse published date
        published_at = None
        if api_article.get('publishedAt'):
            try:
                published_at = datetime.fromisoformat(
                    api_article['publishedAt'].replace('Z', '+00:00')
                )
            except ValueError:
                logger.warning(f"Could not parse date: {api_article['publishedAt']}")
        
        # Get content (prefer description over content for NewsAPI)
        content = api_article.get('content') or api_article.get('description') or ''
        
        # Remove common NewsAPI truncation markers
        if content.endswith('[+') or content.endswith('...'):
            content = content.rsplit('[+', 1)[0].rsplit('...', 1)[0].strip()
        
        # Get image URL if available
        image_url = api_article.get('urlToImage')
        if image_url and image_url.strip():
            image_url = image_url.strip()
        else:
            image_url = None
        
        normalized = {
            'title': api_article['title'].strip(),
            'url': api_article['url'].strip(),
            'source': api_article.get('source', {}).get('name', 'Unknown'),
            'published_at': published_at,
            'content': content.strip() if content else None,
            'image_url': image_url
        }
        
        return normalized
        
    except Exception as e:
        logger.error(f"Error normalizing article data: {e}")
        return None


def process_and_store_article(article_data: Dict, session) -> bool:
    """
    Process article data (summarize, categorize) and store in database.
    
    Args:
        article_data: Normalized article data
        session: Database session
        
    Returns:
        True if article was stored, False if skipped
    """
    try:
        # Check if article already exists
        existing = session.query(Article).filter_by(url=article_data['url']).first()
        if existing:
            logger.debug(f"Article already exists: {article_data['title'][:50]}...")
            return False
        
        # Prepare text for processing (title + content)
        text_for_processing = article_data['title']
        if article_data.get('content'):
            text_for_processing += '. ' + article_data['content']
        
        # Generate summary and analyze content
        summary = None
        category = 'general'
        sentiment = 0.0
        
        if len(text_for_processing.strip()) > 50:  # Only process if we have enough text
            try:
                summary = summarize(text_for_processing)
                category, sentiment = categorize_and_analyze(text_for_processing)
            except Exception as e:
                logger.warning(f"Error processing article content: {e}")
        
        # Create article object
        article = Article(
            title=article_data['title'],
            url=article_data['url'],
            source=article_data['source'],
            published_at=article_data['published_at'],
            content=article_data.get('content'),
            summary=summary,
            category=category,
            sentiment=sentiment,
            image_url=article_data.get('image_url'),
            fetched_at=datetime.utcnow()
        )
        
        session.add(article)
        session.commit()
        
        logger.info(f"Stored article: {article.title[:50]}... (Category: {category})")
        return True
        
    except IntegrityError:
        session.rollback()
        logger.debug(f"Article URL already exists (integrity error): {article_data['url']}")
        return False
    except Exception as e:
        session.rollback()
        logger.error(f"Error storing article: {e}")
        return False


def fetch_and_store() -> Dict[str, int]:
    """
    Main function to fetch news from API and store in database.
    
    Returns:
        Dictionary with counts: {fetched: n, saved: m, skipped: k}
    """
    logger.info("Starting news fetch and store process")
    
    session = None
    try:
        # Fetch articles from API
        api_articles = fetch_news_from_api()
        
        if not api_articles:
            logger.warning("No articles returned from API")
            return {'fetched': 0, 'saved': 0, 'skipped': 0}
        
        # Get database session
        session = get_db_session()
        
        saved_count = 0
        skipped_count = 0
        
        # Process each article
        for api_article in api_articles:
            # Normalize article data
            normalized_article = normalize_article_data(api_article)
            
            if not normalized_article:
                skipped_count += 1
                continue
            
            # Process and store article
            if process_and_store_article(normalized_article, session):
                saved_count += 1
            else:
                skipped_count += 1
        
        result = {
            'fetched': len(api_articles),
            'saved': saved_count,
            'skipped': skipped_count
        }
        
        logger.info(f"Fetch complete: {result}")
        return result
        
    except Exception as e:
        logger.error(f"Error in fetch_and_store: {e}")
        if session:
            session.rollback()
        raise
    finally:
        if session:
            session.close()


def get_articles(category: Optional[str] = None, 
                search_query: Optional[str] = None,
                limit: int = 50) -> List[Article]:
    """
    Retrieve articles from database with optional filtering.
    
    Args:
        category: Filter by category
        search_query: Search in title and content
        limit: Maximum number of articles to return
        
    Returns:
        List of Article objects
    """
    session = get_db_session()
    
    try:
        query = session.query(Article).order_by(Article.fetched_at.desc())
        
        # Apply category filter
        if category and category != 'all':
            query = query.filter(Article.category == category)
        
        # Apply search filter
        if search_query:
            search_term = f"%{search_query}%"
            query = query.filter(
                Article.title.ilike(search_term) | 
                Article.content.ilike(search_term)
            )
        
        # Apply limit
        articles = query.limit(limit).all()
        
        return articles
        
    finally:
        session.close()


def get_article_by_id(article_id: int) -> Optional[Article]:
    """
    Get a specific article by ID.
    
    Args:
        article_id: Article ID
        
    Returns:
        Article object or None if not found
    """
    session = get_db_session()
    
    try:
        article = session.query(Article).filter_by(id=article_id).first()
        return article
    finally:
        session.close()


if __name__ == "__main__":
    # Test the news fetcher
    logging.basicConfig(level=logging.INFO)
    
    try:
        result = fetch_and_store()
        print(f"Fetch result: {result}")
    except Exception as e:
        print(f"Error: {e}")