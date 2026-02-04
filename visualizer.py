import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
from datetime import datetime
import matplotlib.patches as mpatches

# Set style for better looking plots
try:
    plt.style.use('seaborn-v0_8')
except:
    try:
        plt.style.use('seaborn')
    except:
        pass  # Use default style
sns.set_palette("husl")

class DataVisualizer:
    def __init__(self):
        self.fig_size = (12, 8)
        self.font_size = 12
        
    def plot_sentiment_distribution(self, df, save_path='sentiment_distribution.png'):
        """
        Create a comprehensive sentiment distribution visualization
        """
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Sentiment Analysis Dashboard', fontsize=16, fontweight='bold')
        
        # 1. Sentiment Category Distribution (Pie Chart)
        sentiment_counts = df['sentiment_category'].value_counts()
        colors = ['#2ecc71', '#95a5a6', '#e74c3c']  # Green, Gray, Red
        ax1.pie(sentiment_counts.values, labels=sentiment_counts.index, autopct='%1.1f%%',
                colors=colors, startangle=90)
        ax1.set_title('Sentiment Category Distribution')
        
        # 2. Compound Score Distribution (Histogram)
        ax2.hist(df['compound_score'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
        ax2.axvline(df['compound_score'].mean(), color='red', linestyle='--', 
                   label=f'Mean: {df["compound_score"].mean():.3f}')
        ax2.set_xlabel('Compound Score')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Compound Score Distribution')
        ax2.legend()
        
        # 3. Rating vs Sentiment Scatter Plot
        scatter = ax3.scatter(df['raw_rating'], df['compound_score'], 
                            c=df['compound_score'], cmap='RdYlGn', alpha=0.6)
        ax3.set_xlabel('Raw Rating (Stars)')
        ax3.set_ylabel('Compound Sentiment Score')
        ax3.set_title('Rating vs Sentiment Analysis')
        plt.colorbar(scatter, ax=ax3, label='Compound Score')
        
        # Add correlation info
        correlation = df['raw_rating'].corr(df['compound_score'])
        ax3.text(0.05, 0.95, f'Correlation: {correlation:.3f}', 
                transform=ax3.transAxes, verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        # 4. Sentiment Scores Breakdown (Stacked Bar)
        sentiment_avg = df.groupby('sentiment_category')[['pos_score', 'neu_score', 'neg_score']].mean()
        sentiment_avg.plot(kind='bar', stacked=True, ax=ax4, 
                          color=['#2ecc71', '#95a5a6', '#e74c3c'])
        ax4.set_title('Average Sentiment Score Components by Category')
        ax4.set_ylabel('Average Score')
        ax4.legend(['Positive', 'Neutral', 'Negative'])
        ax4.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def plot_rating_comparison(self, raw_rating, corrected_rating, save_path='rating_comparison.png'):
        """
        Create a side-by-side comparison of raw vs corrected ratings
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Bar chart comparison
        ratings = ['Raw Average', 'Sentiment Corrected']
        values = [raw_rating, corrected_rating]
        colors = ['#e74c3c', '#2ecc71'] if corrected_rating > raw_rating else ['#e74c3c', '#f39c12']
        
        bars = ax1.bar(ratings, values, color=colors, alpha=0.7, edgecolor='black')
        ax1.set_ylabel('Rating (Stars)')
        ax1.set_title('Rating Comparison: Raw vs Sentiment-Corrected')
        ax1.set_ylim(0, 5)
        
        # Add value labels on bars
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{value:.2f}', ha='center', va='bottom', fontweight='bold')
        
        # Add difference annotation
        difference = corrected_rating - raw_rating
        ax1.text(0.5, 0.95, f'Difference: {difference:+.2f} stars', 
                transform=ax1.transAxes, ha='center', va='top',
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.7))
        
        # Gauge visualization
        ax2.set_xlim(0, 10)
        ax2.set_ylim(0, 5)
        ax2.set_aspect('equal')
        
        # Draw gauge background
        theta = np.linspace(np.pi, 0, 100)
        x_outer = 5 + 4 * np.cos(theta)
        y_outer = 2 + 2 * np.sin(theta)
        ax2.fill(x_outer, y_outer, color='lightgray', alpha=0.3)
        
        # Draw gauge segments
        segments = 5
        for i in range(segments):
            start_angle = np.pi - (i * np.pi / segments)
            end_angle = np.pi - ((i + 1) * np.pi / segments)
            
            theta_seg = np.linspace(end_angle, start_angle, 50)
            x_seg = 5 + 3.5 * np.cos(theta_seg)
            y_seg = 2 + 1.75 * np.sin(theta_seg)
            
            color = plt.cm.RdYlGn(i / segments)
            ax2.fill(x_seg, y_seg, color=color, alpha=0.7)
        
        # Draw needle for raw rating
        raw_angle = np.pi - (raw_rating * np.pi / 5)
        ax2.plot([5, 5 + 3 * np.cos(raw_angle)], [2, 2 + 1.5 * np.sin(raw_angle)], 
                'r-', linewidth=3, label=f'Raw: {raw_rating:.2f}')
        
        # Draw needle for corrected rating
        corrected_angle = np.pi - (corrected_rating * np.pi / 5)
        ax2.plot([5, 5 + 3 * np.cos(corrected_angle)], [2, 2 + 1.5 * np.sin(corrected_angle)], 
                'g-', linewidth=3, label=f'Corrected: {corrected_rating:.2f}')
        
        # Add center point
        ax2.plot(5, 2, 'ko', markersize=8)
        
        # Add scale labels
        for i in range(segments + 1):
            angle = np.pi - (i * np.pi / segments)
            x_label = 5 + 4.2 * np.cos(angle)
            y_label = 2 + 2.1 * np.sin(angle)
            ax2.text(x_label, y_label, str(i), ha='center', va='center', fontweight='bold')
        
        ax2.set_xlim(0, 10)
        ax2.set_ylim(0, 4)
        ax2.set_title('Rating Gauge Visualization')
        ax2.axis('off')
        ax2.legend(loc='upper right')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def plot_temporal_sentiment(self, df, save_path='temporal_sentiment.png'):
        """
        Plot sentiment trends over time
        """
        # Extract date information (simplified - you might need to adapt this based on your date format)
        df['clean_date'] = pd.to_datetime(df['date'], errors='coerce')
        df = df.dropna(subset=['clean_date'])
        df_sorted = df.sort_values('clean_date')
        
        # Create rolling averages
        window_size = min(10, len(df_sorted) // 5) if len(df_sorted) > 10 else 1
        df_sorted['rolling_sentiment'] = df_sorted['compound_score'].rolling(window=window_size).mean()
        df_sorted['rolling_rating'] = df_sorted['raw_rating'].rolling(window=window_size).mean()
        
        fig, ax = plt.subplots(figsize=(14, 6))
        
        # Plot rolling averages
        ax.plot(df_sorted['clean_date'], df_sorted['rolling_sentiment'], 
               'b-', label='Rolling Sentiment Score', linewidth=2)
        ax.plot(df_sorted['clean_date'], df_sorted['rolling_rating'], 
               'r-', label='Rolling Raw Rating', linewidth=2)
        
        # Add scatter points for individual reviews
        ax.scatter(df_sorted['clean_date'], df_sorted['compound_score'], 
                  c=df_sorted['compound_score'], cmap='RdYlGn', alpha=0.3, s=20)
        
        ax.set_xlabel('Date')
        ax.set_ylabel('Score')
        ax.set_title('Sentiment and Rating Trends Over Time')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def create_summary_report(self, comparison_data, df, save_path='sentiment_report.png'):
        """
        Create a comprehensive summary report
        """
        fig, ax = plt.subplots(figsize=(12, 8))
        ax.axis('off')
        
        # Title
        fig.suptitle('Sentiment Analysis Summary Report', fontsize=18, fontweight='bold', y=0.95)
        
        # Create text content
        report_text = f"""
        ANALYSIS RESULTS
        =================
        
        Total Reviews Analyzed: {comparison_data['total_reviews']}
        
        RATINGS COMPARISON
        ------------------
        Raw Average Rating: {comparison_data['raw_average_rating']:.2f} ⭐
        Sentiment-Corrected Rating: {comparison_data['sentiment_corrected_rating']:.2f} ⭐
        Rating Difference: {comparison_data['rating_difference']:+.2f} ⭐
        
        SENTIMENT BREAKDOWN
        -------------------
        Positive Reviews: {comparison_data['positive_reviews']} ({comparison_data['positive_percentage']:.1f}%)
        Neutral Reviews: {comparison_data['neutral_reviews']}
        Negative Reviews: {comparison_data['negative_reviews']}
        
        SENTIMENT SCORE STATISTICS
        ---------------------------
        Mean Compound Score: {df['compound_score'].mean():.3f}
        Median Compound Score: {df['compound_score'].median():.3f}
        Standard Deviation: {df['compound_score'].std():.3f}
        
        RATING-SENTIMENT CORRELATION
        ---------------------------
        Correlation Coefficient: {df['raw_rating'].corr(df['compound_score']):.3f}
        
        HONEST RATING ASSESSMENT
        -------------------------
        The sentiment analysis reveals that the {'genuine' if comparison_data['rating_difference'] > 0 else 'inflated'} 
        average rating is {abs(comparison_data['rating_difference']):.2f} stars {'higher' if comparison_data['rating_difference'] > 0 else 'lower'} 
        than the raw rating, suggesting {'authentic' if comparison_data['rating_difference'] > 0 else 'potentially biased'} 
        customer feedback.
        """
        
        ax.text(0.05, 0.95, report_text, transform=ax.transAxes, fontsize=11,
                verticalalignment='top', fontfamily='monospace',
                bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()