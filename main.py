#!/usr/bin/env python3
"""
Sentimental Scraper - Main Application
Extract e-commerce reviews and perform sentiment analysis to uncover honest ratings
"""

import pandas as pd
import os
from scraper import ReviewScraper
from sentiment_analyzer import SentimentAnalyzer
from visualizer import DataVisualizer

def main():
    print("Sentimental Scraper - E-commerce Review Analysis")
    print("=" * 60)
    
    # Initialize components
    scraper = ReviewScraper("https://www.amazon.com")
    analyzer = SentimentAnalyzer()
    visualizer = DataVisualizer()
    
    # Configuration
    print("\nConfiguration:")
    print("-" * 30)
    
    # Example Amazon product URL (replace with actual product URL)
    product_url = input("Enter product URL (leave empty for demo mode): ").strip()
    
    if not product_url:
        # Demo mode - create sample data
        print("Demo Mode: Using sample review data...")
        df = create_sample_data()
    else:
        # Scrape actual data
        max_pages = int(input("Enter max pages to scrape (default 5): ") or "5")
        
        print(f"\nStarting to scrape reviews from: {product_url}")
        print(f"Maximum pages: {max_pages}")
        
        try:
            if "amazon.com" in product_url.lower():
                df = scraper.scrape_amazon_reviews(product_url, max_pages)
            else:
                # Use generic scraper
                print("Using generic scraper - you may need to customize selectors")
                df = scraper.scrape_generic_ecommerce(product_url, max_pages)
            
            if df.empty:
                print("No reviews found. Please check the URL or selectors.")
                return
                
        except Exception as e:
            print(f"Error scraping data: {e}")
            print("Falling back to demo mode...")
            df = create_sample_data()
    
    print(f"\nSuccessfully collected {len(df)} reviews")
    print("\nSample of raw data:")
    print(df[['review_text', 'raw_rating']].head(3))
    
    # Perform sentiment analysis
    print("\nPerforming sentiment analysis...")
    df = analyzer.analyze_dataframe(df)
    
    # Calculate corrected ratings
    comparison = analyzer.compare_ratings(df)
    
    print("\nAnalysis Results:")
    print("-" * 30)
    print(f"Raw Average Rating: {comparison['raw_average_rating']:.2f} stars")
    print(f"Sentiment-Corrected Rating: {comparison['sentiment_corrected_rating']:.2f} stars")
    print(f"Rating Difference: {comparison['rating_difference']:+.2f} stars")
    print(f"Total Reviews: {comparison['total_reviews']}")
    print(f"Positive Reviews: {comparison['positive_reviews']} ({comparison['positive_percentage']:.1f}%)")
    print(f"Neutral Reviews: {comparison['neutral_reviews']}")
    print(f"Negative Reviews: {comparison['negative_reviews']}")
    
    # Create visualizations
    print("\nCreating visualizations...")
    
    # Create output directory
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate all visualizations
    visualizer.plot_sentiment_distribution(df, 
                                           save_path=os.path.join(output_dir, 'sentiment_distribution.png'))
    
    visualizer.plot_rating_comparison(comparison['raw_average_rating'], 
                                      comparison['sentiment_corrected_rating'],
                                      save_path=os.path.join(output_dir, 'rating_comparison.png'))
    
    if 'date' in df.columns and len(df) > 10:
        visualizer.plot_temporal_sentiment(df, 
                                          save_path=os.path.join(output_dir, 'temporal_sentiment.png'))
    
    visualizer.create_summary_report(comparison, df, 
                                   save_path=os.path.join(output_dir, 'sentiment_report.png'))
    
    # Save data to CSV
    csv_path = os.path.join(output_dir, 'reviews_with_sentiment.csv')
    df.to_csv(csv_path, index=False)
    print(f"\nData saved to: {csv_path}")
    
    # Interpret results
    print("\nInterpretation:")
    print("-" * 30)
    if comparison['rating_difference'] > 0.3:
        print("The sentiment-corrected rating is significantly higher than the raw rating,")
        print("suggesting genuine positive feedback that may be understated in star ratings.")
    elif comparison['rating_difference'] < -0.3:
        print("The sentiment-corrected rating is significantly lower than the raw rating,")
        print("indicating potential rating inflation or positive bias in star ratings.")
    else:
        print("The sentiment-corrected rating is close to the raw rating,")
        print("suggesting the star ratings accurately reflect customer sentiment.")
    
    print(f"\nAll outputs saved to '{output_dir}' directory")
    print("\nAnalysis complete!")

def create_sample_data():
    """
    Create sample review data for demonstration purposes
    """
    sample_reviews = [
        {"review_text": "This product exceeded my expectations! Amazing quality and fast shipping.", "raw_rating": 5.0, "date": "2024-01-15", "reviewer": "Happy Customer"},
        {"review_text": "Good product, but packaging was damaged. Product itself works fine.", "raw_rating": 4.0, "date": "2024-01-14", "reviewer": "Satisfied Buyer"},
        {"review_text": "Terrible experience. Product broke after one day. Waste of money.", "raw_rating": 1.0, "date": "2024-01-13", "reviewer": "Disappointed User"},
        {"review_text": "It's okay. Does what it's supposed to do, nothing special.", "raw_rating": 3.0, "date": "2024-01-12", "reviewer": "Neutral Reviewer"},
        {"review_text": "Absolutely love it! Best purchase I've made this year. Highly recommend!", "raw_rating": 5.0, "date": "2024-01-11", "reviewer": "Enthusiastic Customer"},
        {"review_text": "Product works as described, but customer service was terrible.", "raw_rating": 3.0, "date": "2024-01-10", "reviewer": "Mixed Feelings"},
        {"review_text": "Great value for money. Quality is excellent for this price point.", "raw_rating": 4.0, "date": "2024-01-09", "reviewer": "Value Shopper"},
        {"review_text": "Not worth the hype. Overpriced and underdelivers on promises.", "raw_rating": 2.0, "date": "2024-01-08", "reviewer": "Skeptical Buyer"},
        {"review_text": "Perfect! Exactly what I was looking for. Will buy again.", "raw_rating": 5.0, "date": "2024-01-07", "reviewer": "Repeat Customer"},
        {"review_text": "Average quality. You get what you pay for. Nothing more, nothing less.", "raw_rating": 3.0, "date": "2024-01-06", "reviewer": "Realistic Reviewer"},
        {"review_text": "Outstanding quality! The craftsmanship is exceptional. Worth every penny.", "raw_rating": 5.0, "date": "2024-01-05", "reviewer": "Quality Conscious"},
        {"review_text": "Does the job but feels cheap. Probably won't last long.", "raw_rating": 2.0, "date": "2024-01-04", "reviewer": "Concerned Buyer"},
        {"review_text": "Good enough for daily use. No complaints so far.", "raw_rating": 4.0, "date": "2024-01-03", "reviewer": "Practical User"},
        {"review_text": "Worst purchase ever! Completely useless and expensive.", "raw_rating": 1.0, "date": "2024-01-02", "reviewer": "Angry Customer"},
        {"review_text": "Surprisingly good! I wasn't expecting much but it works great.", "raw_rating": 4.0, "date": "2024-01-01", "reviewer": "Pleasantly Surprised"}
    ]
    
    return pd.DataFrame(sample_reviews)

if __name__ == "__main__":
    main()