"""Unit tests for the summarizer module."""

import pytest
import sys
import os

# Add the parent directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from summarizer import summarize


class TestSummarizer:
    """Test cases for the summarizer module."""
    
    def test_summarize_long_text(self):
        """Test summarization of a long text."""
        long_text = """
        Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals. Leading AI textbooks define the field as the study of "intelligent agents": any device that perceives its environment and takes actions that maximize its chance of successfully achieving its goals. Colloquially, the term "artificial intelligence" is often used to describe machines that mimic "cognitive" functions that humans associate with the human mind, such as "learning" and "problem solving".

        As machines become increasingly capable, tasks considered to require "intelligence" are often removed from the definition of AI, a phenomenon known as the AI effect. A quip in Tesler's Theorem says "AI is whatever hasn't been done yet." For instance, optical character recognition is frequently excluded from things considered to be AI, having become a routine technology.

        Modern machine learning techniques are a core part of AI. Machine learning algorithms build a model based on sample data, known as training data, in order to make predictions or decisions without being explicitly programmed to do so. Machine learning algorithms are used in a wide variety of applications, such as in medicine, email filtering, speech recognition, and computer vision, where it is difficult or unfeasible to develop conventional algorithms to perform the needed tasks.

        A subset of machine learning is deep learning, which uses artificial neural networks with multiple layers (hence "deep") to model and understand complex patterns in data. Deep learning has been particularly successful in areas such as image recognition, natural language processing, and game playing.
        """
        
        summary = summarize(long_text)
        
        # Assert that summary is not empty
        assert summary is not None
        assert len(summary.strip()) > 0
        
        # Assert that summary is shorter than original
        assert len(summary) < len(long_text)
        
        # Assert that summary contains key concepts
        summary_lower = summary.lower()
        assert any(keyword in summary_lower for keyword in ['ai', 'artificial intelligence', 'machine', 'learning'])
        
        print(f"Original text length: {len(long_text)} characters")
        print(f"Summary length: {len(summary)} characters")
        print(f"Compression ratio: {len(summary)/len(long_text):.2%}")
        print(f"Summary: {summary}")
    
    def test_summarize_short_text(self):
        """Test that short text is returned as-is or with minimal changes."""
        short_text = "This is a very short text that should not be summarized."
        
        summary = summarize(short_text)
        
        # Short text should be returned as-is or very similar
        assert summary is not None
        assert len(summary.strip()) > 0
        
        # For very short text, the summary might be the same as original
        # or slightly modified, but should not be much longer
        assert len(summary) <= len(short_text) + 50  # Allow some flexibility
        
        print(f"Short text: {short_text}")
        print(f"Summary: {summary}")
    
    def test_summarize_empty_text(self):
        """Test handling of empty or None text."""
        # Test empty string
        summary = summarize("")
        assert summary == ""
        
        # Test None
        summary = summarize(None)
        assert summary is None or summary == ""
        
        # Test whitespace only
        summary = summarize("   \n\t   ")
        assert summary.strip() == ""
    
    def test_summarize_medium_text(self):
        """Test summarization of medium-length text."""
        medium_text = """
        Python is a high-level, interpreted programming language with dynamic semantics. Its high-level built-in data structures, combined with dynamic typing and dynamic binding, make it very attractive for Rapid Application Development, as well as for use as a scripting or glue language to connect existing components together. Python's simple, easy to learn syntax emphasizes readability and therefore reduces the cost of program maintenance. Python supports modules and packages, which encourages program modularity and code reuse. The Python interpreter and the extensive standard library are available in source or binary form without charge for all major platforms, and can be freely distributed.
        """
        
        summary = summarize(medium_text)
        
        assert summary is not None
        assert len(summary.strip()) > 0
        assert len(summary) < len(medium_text)
        
        # Should contain key Python-related terms
        summary_lower = summary.lower()
        assert 'python' in summary_lower
        
        print(f"Medium text length: {len(medium_text)} characters")
        print(f"Summary length: {len(summary)} characters")
        print(f"Summary: {summary}")
    
    def test_summarize_news_article_format(self):
        """Test summarization with typical news article content."""
        news_text = """
        WASHINGTON - The Federal Reserve announced today that it will raise interest rates by 0.25 percentage points, marking the third rate hike this year. The decision comes as policymakers continue to combat persistent inflation that has remained above the central bank's 2% target for over a year.

        Fed Chair Jerome Powell said in a statement that the committee remains committed to bringing inflation back to its target level. "We will continue to take the necessary steps to ensure price stability while supporting maximum employment," Powell said during a press conference following the announcement.

        The rate increase brings the federal funds rate to a range of 5.25% to 5.5%, the highest level in over 15 years. Financial markets had largely anticipated the move, with most economists predicting the quarter-point increase.

        The decision was not unanimous, with two committee members dissenting and preferring to keep rates unchanged. They cited concerns about the potential impact on economic growth and employment.

        Looking ahead, Powell indicated that future rate decisions will depend on incoming economic data, particularly inflation readings and labor market conditions. The next Federal Open Market Committee meeting is scheduled for September.
        """
        
        summary = summarize(news_text)
        
        assert summary is not None
        assert len(summary.strip()) > 0
        assert len(summary) < len(news_text)
        
        # Should contain key financial terms
        summary_lower = summary.lower()
        key_terms = ['fed', 'federal reserve', 'interest rate', 'inflation', 'powell']
        assert any(term in summary_lower for term in key_terms)
        
        print(f"News article length: {len(news_text)} characters")
        print(f"Summary length: {len(summary)} characters")
        print(f"Summary: {summary}")


def test_summarizer_performance():
    """Test that summarizer completes within reasonable time."""
    import time
    
    text = "This is a test text. " * 100  # Create a moderately long text
    
    start_time = time.time()
    summary = summarize(text)
    end_time = time.time()
    
    # Should complete within 30 seconds (generous limit for model loading)
    assert end_time - start_time < 30
    assert summary is not None
    
    print(f"Summarization took {end_time - start_time:.2f} seconds")


if __name__ == "__main__":
    # Run tests directly
    test_instance = TestSummarizer()
    
    print("Running summarizer tests...")
    print("=" * 50)
    
    try:
        test_instance.test_summarize_long_text()
        print("✓ Long text summarization test passed")
        
        test_instance.test_summarize_short_text()
        print("✓ Short text handling test passed")
        
        test_instance.test_summarize_empty_text()
        print("✓ Empty text handling test passed")
        
        test_instance.test_summarize_medium_text()
        print("✓ Medium text summarization test passed")
        
        test_instance.test_summarize_news_article_format()
        print("✓ News article summarization test passed")
        
        test_summarizer_performance()
        print("✓ Performance test passed")
        
        print("=" * 50)
        print("All tests passed! ✓")
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        raise