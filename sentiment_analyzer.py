import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import re

# Download NLTK data (run once)
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    nltk.download('vader_lexicon')

class SentimentAnalyzer:
    def __init__(self):
        self.sia = SentimentIntensityAnalyzer()
    
    def analyze_sentiment(self, text):
        """
        Analyze sentiment of a given text using VADER
        Returns: dict with neg, neu, pos, compound scores
        """
        # Clean the text
        cleaned_text = self._clean_text(text)
        
        # Get sentiment scores
        sentiment_scores = self.sia.polarity_scores(cleaned_text)
        
        return sentiment_scores
    
    def _clean_text(self, text):
        """
        Clean text for better sentiment analysis
        """
        # Remove URLs
        text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
        
        # Remove extra whitespace and normalize
        text = ' '.join(text.split())
        
        return text
    
    def analyze_dataframe(self, df, text_column='review_text'):
        """
        Add sentiment analysis to a dataframe of reviews
        """
        df['sentiment_scores'] = df[text_column].apply(self.analyze_sentiment)
        
        # Extract individual scores
        df['neg_score'] = df['sentiment_scores'].apply(lambda x: x['neg'])
        df['neu_score'] = df['sentiment_scores'].apply(lambda x: x['neu'])
        df['pos_score'] = df['sentiment_scores'].apply(lambda x: x['pos'])
        df['compound_score'] = df['sentiment_scores'].apply(lambda x: x['compound'])
        
        # Categorize sentiment based on compound score
        df['sentiment_category'] = df['compound_score'].apply(self._categorize_sentiment)
        
        return df
    
    def _categorize_sentiment(self, compound_score):
        """
        Categorize sentiment based on VADER compound score
        """
        if compound_score >= 0.05:
            return 'Positive'
        elif compound_score <= -0.05:
            return 'Negative'
        else:
            return 'Neutral'
    
    def calculate_corrected_rating(self, df):
        """
        Calculate corrected rating based on positive sentiment reviews only
        """
        # Filter reviews with positive sentiment
        positive_reviews = df[df['sentiment_category'] == 'Positive']
        
        if len(positive_reviews) == 0:
            return 0.0
        
        # Calculate average rating from positive sentiment reviews
        corrected_rating = positive_reviews['raw_rating'].mean()
        
        return corrected_rating
    
    def compare_ratings(self, df):
        """
        Compare raw vs sentiment-corrected ratings
        """
        raw_avg = df['raw_rating'].mean()
        corrected_avg = self.calculate_corrected_rating(df)
        
        # Count sentiment categories
        sentiment_counts = df['sentiment_category'].value_counts()
        
        comparison = {
            'raw_average_rating': raw_avg,
            'sentiment_corrected_rating': corrected_avg,
            'rating_difference': corrected_avg - raw_avg,
            'total_reviews': len(df),
            'positive_reviews': sentiment_counts.get('Positive', 0),
            'neutral_reviews': sentiment_counts.get('Neutral', 0),
            'negative_reviews': sentiment_counts.get('Negative', 0),
            'positive_percentage': (sentiment_counts.get('Positive', 0) / len(df)) * 100
        }
        
        return comparison