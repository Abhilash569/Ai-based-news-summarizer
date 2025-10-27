# SmartNews - AI-Powered News Aggregator

SmartNews is a Flask-based web application that fetches news articles from NewsAPI, summarizes them using AI, categorizes them by topic, and presents them in a clean, responsive web interface.

## Features

- **Automated News Fetching**: Periodically fetches latest news from NewsAPI
- **AI-Powered Summarization**: Uses Hugging Face transformers or fallback extractive summarization
- **Smart Categorization**: Automatically categorizes articles (tech, business, politics, sports, etc.)
- **Sentiment Analysis**: Analyzes article sentiment (positive, negative, neutral)
- **Responsive Web UI**: Clean Bootstrap-based interface with search and filtering
- **REST API**: JSON endpoints for programmatic access
- **Background Scheduling**: Automatic periodic news updates using APScheduler

## Quick Start

### 1. Setup Environment

```bash
# Clone or create the project directory
mkdir smartnews && cd smartnews

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env file and add your NewsAPI key
# Get a free API key from: https://newsapi.org/register
```

Required environment variables in `.env`:

```
NEWS_API_KEY=your_actual_newsapi_key_here
REFRESH_TOKEN=your_secret_refresh_token
```

### 3. Run the Application

```bash
# Option 1: Using Flask development server
flask run

# Option 2: Using Python directly
python app.py

# Option 3: Using Gunicorn (production)
gunicorn -w 4 -b 127.0.0.1:5000 app:app
```

### 4. Access the Application

- **Web Interface**: http://127.0.0.1:5000
- **API Status**: http://127.0.0.1:5000/api/status
- **Articles API**: http://127.0.0.1:5000/api/articles

## API Endpoints

### Web Routes

- `GET /` - Homepage with article list and filtering
- `GET /article/<id>` - Detailed article view

### API Routes

- `GET /api/articles` - JSON list of articles
  - Query params: `category`, `q` (search), `limit`
- `GET /api/refresh?token=<REFRESH_TOKEN>` - Trigger immediate news fetch
- `GET /api/status` - Application and scheduler status

## Configuration Options

### Environment Variables

| Variable                 | Default                  | Description                     |
| ------------------------ | ------------------------ | ------------------------------- |
| `NEWS_API_KEY`           | Required                 | Your NewsAPI.org API key        |
| `NEWS_API_ENDPOINT`      | NewsAPI top headlines    | API endpoint URL                |
| `DEFAULT_COUNTRY`        | `us`                     | Country code for news           |
| `FETCH_INTERVAL_MINUTES` | `30`                     | How often to fetch news         |
| `REFRESH_TOKEN`          | `changeme`               | Secret token for manual refresh |
| `DATABASE_URL`           | `sqlite:///smartnews.db` | Database connection string      |
| `USE_SMALL_MODEL`        | `true`                   | Use lightweight AI models       |
| `FLASK_ENV`              | `development`            | Flask environment               |

### AI Model Configuration

The application supports two summarization approaches:

1. **Transformers (Primary)**: Uses Hugging Face models

   - Small model: `t5-small` (when `USE_SMALL_MODEL=true`)
   - Full model: `sshleifer/distilbart-cnn-12-6`

2. **Fallback**: Extractive summarization using `sumy` or simple heuristics

**Note**: Transformer models are large (100MB-500MB). For faster startup and lower memory usage, keep `USE_SMALL_MODEL=true` or the system will automatically fall back to extractive summarization if model loading fails.

## Manual Operations

### Trigger News Fetch

```bash
# Via API (replace with your token)
curl "http://127.0.0.1:5000/api/refresh?token=your_refresh_token"

# Via Python
python -c "from news_fetcher import fetch_and_store; print(fetch_and_store())"
```

### Run Tests

```bash
# Run summarizer tests
python tests/test_summarizer.py

# Run with pytest
pytest tests/
```

### Database Operations

```bash
# The database is created automatically on first run
# To reset the database, simply delete the SQLite file:
rm smartnews.db
```

## Project Structure

```
smartnews/
├── app.py                 # Flask application and routes
├── config.py             # Configuration management
├── models.py             # SQLAlchemy database models
├── news_fetcher.py       # News API integration
├── summarizer.py         # AI summarization logic
├── categorizer.py        # Text categorization and sentiment
├── scheduler.py          # Background job scheduling
├── requirements.txt      # Python dependencies
├── .env.example         # Environment template
├── README.md            # This file
├── templates/           # Jinja2 HTML templates
│   ├── base.html
│   ├── index.html
│   └── article.html
├── static/              # CSS and static assets
│   └── styles.css
└── tests/               # Unit tests
    └── test_summarizer.py
```

## Troubleshooting

### Common Issues

**1. "NEWS_API_KEY environment variable is required"**

- Copy `.env.example` to `.env`
- Add your actual NewsAPI key from https://newsapi.org

**2. "Failed to load transformers summarization pipeline"**

- This is normal! The app will use fallback summarization
- To use AI models, ensure you have enough RAM and set `USE_SMALL_MODEL=true`

**3. "No articles found"**

- Click "Refresh News" button or visit `/api/refresh?token=your_token`
- Check that your NewsAPI key is valid and has remaining quota

**4. Scheduler not running**

- In development mode, scheduler is disabled by default
- Set `ENABLE_SCHEDULER=true` environment variable to enable it

**5. Database errors**

- Delete `smartnews.db` file to reset the database
- Check that the application has write permissions in the directory

### Performance Tips

- Keep `USE_SMALL_MODEL=true` for faster startup
- Increase `FETCH_INTERVAL_MINUTES` to reduce API calls
- Use `gunicorn` with multiple workers for production
- Consider using PostgreSQL instead of SQLite for production

### Development Mode

```bash
# Enable scheduler in development
export ENABLE_SCHEDULER=true

# Enable debug logging
export FLASK_ENV=development

# Run with auto-reload disabled (recommended with scheduler)
python app.py
```

## Production Deployment

For production deployment:

1. Set `FLASK_ENV=production`
2. Use a proper database (PostgreSQL recommended)
3. Use `gunicorn` or similar WSGI server
4. Set up proper logging and monitoring
5. Use environment variables for all secrets
6. Consider using Redis for job queuing in high-traffic scenarios

## License

This project is open source. Feel free to modify and distribute according to your needs.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For issues and questions:

- Check the troubleshooting section above
- Review the application logs
- Test individual components using the provided test files
