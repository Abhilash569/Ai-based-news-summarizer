"""Text summarization module with transformers and fallback support."""

import logging
from typing import Optional
from config import Config

logger = logging.getLogger(__name__)

# Global variables for lazy loading
_summarization_pipeline = None
_pipeline_loaded = False
_use_fallback = False


def _load_summarization_pipeline():
    """Lazy load the Hugging Face summarization pipeline."""
    global _summarization_pipeline, _pipeline_loaded, _use_fallback
    
    if _pipeline_loaded:
        return _summarization_pipeline
    
    try:
        from transformers import pipeline
        
        # Choose model based on configuration
        if Config.USE_SMALL_MODEL:
            model_name = "t5-small"
            logger.info("Loading small T5 model for summarization")
        else:
            model_name = "sshleifer/distilbart-cnn-12-6"
            logger.info("Loading DistilBART model for summarization")
        
        _summarization_pipeline = pipeline(
            "summarization",
            model=model_name,
            tokenizer=model_name,
            device=-1  # Use CPU
        )
        
        logger.info(f"Successfully loaded summarization model: {model_name}")
        
    except Exception as e:
        logger.warning(f"Failed to load transformers summarization pipeline: {e}")
        logger.info("Will use fallback extractive summarizer")
        _use_fallback = True
        _summarization_pipeline = None
    
    _pipeline_loaded = True
    return _summarization_pipeline


def _extractive_summarize(text: str, max_sentences: int = 3) -> str:
    """Fallback extractive summarization using simple sentence scoring."""
    try:
        from sumy.parsers.plaintext import PlaintextParser
        from sumy.nlp.tokenizers import Tokenizer
        from sumy.summarizers.lex_rank import LexRankSummarizer
        from sumy.nlp.stemmers import Stemmer
        
        # Use sumy LexRank if available
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        stemmer = Stemmer("english")
        summarizer = LexRankSummarizer(stemmer)
        
        sentences = summarizer(parser.document, max_sentences)
        return " ".join([str(sentence) for sentence in sentences])
        
    except ImportError:
        logger.warning("sumy not available, using simple extractive summarization")
        return _simple_extractive_summarize(text, max_sentences)
    except Exception as e:
        logger.error(f"Error in sumy summarization: {e}")
        return _simple_extractive_summarize(text, max_sentences)


def _simple_extractive_summarize(text: str, max_sentences: int = 3) -> str:
    """Simple extractive summarization based on sentence length and keywords."""
    import re
    
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    if len(sentences) <= max_sentences:
        return text
    
    # Score sentences based on length and keyword presence
    important_words = ['said', 'according', 'reported', 'announced', 'revealed', 
                      'confirmed', 'stated', 'explained', 'noted', 'added']
    
    scored_sentences = []
    for sentence in sentences:
        score = len(sentence.split())  # Base score on word count
        
        # Boost score for sentences with important words
        for word in important_words:
            if word.lower() in sentence.lower():
                score += 10
        
        scored_sentences.append((score, sentence))
    
    # Sort by score and take top sentences
    scored_sentences.sort(key=lambda x: x[0], reverse=True)
    top_sentences = [sent[1] for sent in scored_sentences[:max_sentences]]
    
    return ". ".join(top_sentences) + "."


def summarize(text: str) -> str:
    """
    Summarize the given text using transformers or fallback method.
    
    Args:
        text: Input text to summarize
        
    Returns:
        Summarized text (2-3 sentences)
    """
    if not text or len(text.strip()) < 120:
        logger.debug("Text too short for summarization, returning original")
        return text.strip()
    
    # Clean the text
    text = text.strip()
    
    # Try transformers pipeline first
    if not _use_fallback:
        pipeline = _load_summarization_pipeline()
        
        if pipeline is not None:
            try:
                # Limit input length for transformers (most models have token limits)
                max_input_length = 1000  # Conservative limit
                if len(text) > max_input_length:
                    text = text[:max_input_length] + "..."
                
                # Generate summary
                result = pipeline(
                    text,
                    max_length=120,  # ~2-3 sentences
                    min_length=30,
                    do_sample=False,
                    truncation=True
                )
                
                summary = result[0]['summary_text'].strip()
                logger.debug(f"Generated summary using transformers: {len(summary)} chars")
                return summary
                
            except Exception as e:
                logger.error(f"Error in transformers summarization: {e}")
                logger.info("Falling back to extractive summarization")
    
    # Use fallback extractive summarization
    summary = _extractive_summarize(text)
    logger.debug(f"Generated summary using extractive method: {len(summary)} chars")
    return summary


def test_summarizer():
    """Test function for the summarizer."""
    test_text = """
    Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals. Leading AI textbooks define the field as the study of "intelligent agents": any device that perceives its environment and takes actions that maximize its chance of successfully achieving its goals. Colloquially, the term "artificial intelligence" is often used to describe machines that mimic "cognitive" functions that humans associate with the human mind, such as "learning" and "problem solving". As machines become increasingly capable, tasks considered to require "intelligence" are often removed from the definition of AI, a phenomenon known as the AI effect. A quip in Tesler's Theorem says "AI is whatever hasn't been done yet." For instance, optical character recognition is frequently excluded from things considered to be AI, having become a routine technology.
    """
    
    summary = summarize(test_text)
    print(f"Original length: {len(test_text)} characters")
    print(f"Summary length: {len(summary)} characters")
    print(f"Summary: {summary}")
    return summary


if __name__ == "__main__":
    # Test the summarizer
    test_summarizer()