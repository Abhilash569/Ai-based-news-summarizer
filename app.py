"""Flask application factory and main routes for SmartNews."""

import logging
import os
from flask import Flask, render_template, request, jsonify, abort
from sqlalchemy.exc import SQLAlchemyError

from config import Config
from models import create_database_engine, create_tables
from news_fetcher import get_articles, get_article_by_id, fetch_and_store
from scheduler import initialize_scheduler, stop_scheduler, get_scheduler_status, trigger_immediate_fetch

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app():
    """Application factory function."""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(Config)
    
    # Validate configuration
    try:
        Config.validate_config()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        # In development, we can continue without API key for testing
        if app.config['FLASK_ENV'] != 'development':
            raise
    
    # Initialize database
    try:
        engine = create_database_engine(app.config['DATABASE_URL'])
        create_tables(engine)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise
    
    # Initialize scheduler (only in production or when explicitly enabled)
    if app.config['FLASK_ENV'] == 'production' or os.environ.get('ENABLE_SCHEDULER', '').lower() == 'true':
        try:
            initialize_scheduler()
            logger.info("Scheduler initialized")
        except Exception as e:
            logger.error(f"Scheduler initialization failed: {e}")
    else:
        logger.info("Scheduler disabled in development mode")
    
    # Register routes
    register_routes(app)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Cleanup on app teardown
    @app.teardown_appcontext
    def cleanup(error):
        if error:
            logger.error(f"Application error: {error}")
    
    return app


def register_routes(app):
    """Register all application routes."""
    
    @app.route('/')
    def index():
        """Homepage showing list of articles with filtering."""
        try:
            # Get query parameters
            category = request.args.get('category', 'all')
            search_query = request.args.get('q', '').strip()
            
            # Get articles from database
            articles = get_articles(
                category=category if category != 'all' else None,
                search_query=search_query if search_query else None,
                limit=50
            )
            
            # Get available categories for filter dropdown
            all_articles = get_articles(limit=1000)  # Get more for category analysis
            categories = set(['all'])
            for article in all_articles:
                if article.category:
                    categories.add(article.category)
            
            categories = sorted(list(categories))
            
            return render_template(
                'index.html',
                articles=articles,
                categories=categories,
                current_category=category,
                search_query=search_query,
                total_articles=len(articles)
            )
            
        except Exception as e:
            logger.error(f"Error in index route: {e}")
            return render_template('index.html', articles=[], categories=['all'], error=str(e))
    
    @app.route('/article/<int:article_id>')
    def article_detail(article_id):
        """Detailed view of a specific article."""
        try:
            article = get_article_by_id(article_id)
            
            if not article:
                abort(404)
            
            return render_template('article.html', article=article)
            
        except Exception as e:
            logger.error(f"Error in article detail route: {e}")
            abort(500)
    
    @app.route('/api/articles')
    def api_articles():
        """JSON API endpoint for articles."""
        try:
            # Get query parameters
            category = request.args.get('category')
            limit = min(int(request.args.get('limit', 20)), 100)  # Max 100 articles
            search_query = request.args.get('q', '').strip()
            
            # Get articles
            articles = get_articles(
                category=category,
                search_query=search_query if search_query else None,
                limit=limit
            )
            
            # Convert to JSON-serializable format
            articles_data = [article.to_dict() for article in articles]
            
            return jsonify({
                'status': 'success',
                'articles': articles_data,
                'count': len(articles_data)
            })
            
        except Exception as e:
            logger.error(f"Error in API articles route: {e}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/refresh')
    def api_refresh():
        """Trigger immediate news fetch (protected by token)."""
        try:
            # Check authentication token
            token = request.args.get('token')
            if not token or token != app.config['REFRESH_TOKEN']:
                return jsonify({
                    'status': 'error',
                    'message': 'Invalid or missing token'
                }), 401
            
            # Trigger immediate fetch
            result = trigger_immediate_fetch()
            
            return jsonify({
                'status': 'success',
                'message': 'News fetch triggered successfully',
                'result': result
            })
            
        except Exception as e:
            logger.error(f"Error in API refresh route: {e}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/api/status')
    def api_status():
        """Get application and scheduler status."""
        try:
            scheduler_status = get_scheduler_status()
            
            # Get article count
            articles = get_articles(limit=1)
            total_articles = len(get_articles(limit=10000))  # Rough count
            
            return jsonify({
                'status': 'success',
                'app_status': 'running',
                'scheduler': scheduler_status,
                'total_articles': total_articles,
                'database_url': app.config['DATABASE_URL']
            })
            
        except Exception as e:
            logger.error(f"Error in API status route: {e}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500


def register_error_handlers(app):
    """Register error handlers."""
    
    @app.errorhandler(404)
    def not_found(error):
        return render_template('base.html', error="Page not found"), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return render_template('base.html', error="Internal server error"), 500


def cleanup_scheduler():
    """Cleanup function to stop scheduler on app shutdown."""
    try:
        stop_scheduler()
    except Exception as e:
        logger.error(f"Error stopping scheduler: {e}")


# Create the Flask app
app = create_app()

# Register cleanup function
import atexit
atexit.register(cleanup_scheduler)


if __name__ == '__main__':
    # Run the application
    debug_mode = app.config['FLASK_ENV'] == 'development'
    
    logger.info(f"Starting SmartNews application in {app.config['FLASK_ENV']} mode")
    
    try:
        app.run(
            host='127.0.0.1',
            port=5000,
            debug=debug_mode,
            use_reloader=False  # Disable reloader to avoid scheduler issues
        )
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
    finally:
        cleanup_scheduler()