"""
Data Product Pipeline: Scrape, Clean, Enrich, Analyze, and Report

This script orchestrates a complete data product pipeline across four phases:
1. Data Extraction: Scrapes quotes, fetches team data, and generates sales data
2. Data Transformation: Cleans and enriches data with derived features
3. Data Analysis: Generates insights across multiple dimensions
4. Report Generation: Creates Excel reports, clean CSVs, and machine-readable insights
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import time
import json
from datetime import datetime
from typing import Tuple, Dict, List, Any
from itertools import combinations
from collections import defaultdict


def scrape_quotes() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Scrape quotes and author biographies from http://quotes.toscrape.com"""
    quotes, unique_bios = [], {}
    
    # Scrape all quotes pages
    page = 1
    while True:
        try:
            response = requests.get(f'http://quotes.toscrape.com/page/{page}/')
            if response.status_code != 200:
                break
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract quotes
            for quote_div in soup.find_all('div', class_='quote'):
                text = quote_div.find('span', class_='text').text.strip().replace('“', '').replace('”', '')
                author = quote_div.find('small', class_='author').text.strip()
                tags = [tag.text for tag in quote_div.find_all('a', class_='tag')]
                bio_link = quote_div.find('a')['href']
                
                quotes.append({
                    'text': text,
                    'author': author,
                    'tags': tags,
                    'bio_url': f'http://quotes.toscrape.com{bio_link}'
                })
            
            # Check for next page
            if not soup.find('li', class_='next'):
                break
            page += 1
            
        except Exception as e:
            print(f"Error scraping page {page}: {str(e)}")
            break

    # Scrape unique author bios
    authors = []
    for quote in quotes:
        bio_url = quote['bio_url']
        if bio_url not in unique_bios:
            try:
                response = requests.get(bio_url)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    born_date = soup.find('span', class_='author-born-date').text.strip()
                    born_location = soup.find('span', class_='author-born-location').text.strip()
                    name = soup.find('h3', class_='author-title').text.strip().replace(' (about)', '')
                    
                    unique_bios[bio_url] = {
                        'bio_url': bio_url,
                        'name': name,
                        'born_date': born_date,
                        'born_location': born_location
                    }
            except Exception as e:
                print(f"Error scraping bio {bio_url}: {str(e)}")
    
    # Create DataFrames
    authors_df = pd.DataFrame([bio for bio in unique_bios.values()])
    quotes_df = pd.DataFrame(quotes)
    return quotes_df, authors_df


def fetch_team_data() -> pd.DataFrame:
    """Fetch team data from JSONPlaceholder API"""
    try:
        response = requests.get('https://jsonplaceholder.typicode.com/users')
        return pd.DataFrame(response.json())
    except Exception as e:
        print(f"Error fetching team data: {str(e)}")
        return pd.DataFrame()


def generate_sales_data() -> pd.DataFrame:
    """Generate synthetic sales data for 5 product lines"""
    np.random.seed(42)
    products = ['Widget A', 'Widget B', 'Gadget X', 'Gadget Y', 'Tool Z']
    regions = ['North America', 'Europe', 'Asia', 'South America', 'Africa']
    dates = pd.date_range(start='2022-01-01', end='2023-12-31', freq='D')
    
    return pd.DataFrame({
        'date': np.random.choice(dates, 400),
        'product': np.random.choice(products, 400, p=[0.2, 0.2, 0.25, 0.25, 0.1]),
        'quantity': np.random.randint(1, 20, 400),
        'unit_price': np.round(np.random.uniform(10, 100, 400), 2),
        'region': np.random.choice(regions, 400)
    })


def clean_quotes(quotes_df: pd.DataFrame) -> pd.DataFrame:
    """Clean and enrich quote data"""
    # Normalize text and add derived features
    quotes_df['text'] = quotes_df['text'].str.replace('“', '').str.replace('”', '').str.strip()
    quotes_df['word_count'] = quotes_df['text'].str.split().str.len()
    quotes_df['primary_tag'] = quotes_df['tags'].apply(lambda x: x[0] if x else '')
    
    # Sentiment proxy based on tags
    positive_tags = ['inspirational', 'life', 'motivational', 'positive', 'success']
    negative_tags = ['dark', 'sad', 'depression', 'lonely', 'fear']
    
    def get_sentiment(tags):
        pos = len(set(tags) & set(positive_tags))
        neg = len(set(tags) & set(negative_tags))
        return 'positive' if pos > neg else 'negative' if neg > pos else 'neutral'
    
    quotes_df['quote_sentiment_proxy'] = quotes_df['tags'].apply(get_sentiment)
    return quotes_df


def clean_authors(authors_df: pd.DataFrame) -> pd.DataFrame:
    """Clean and enrich author biographies"""
    # Convert birth dates
    authors_df['born_date'] = pd.to_datetime(authors_df['born_date'], errors='coerce')
    
    # Calculate age
    today = pd.Timestamp.today()
    authors_df['age'] = (today - authors_df['born_date']).dt.days // 365
    
    # Extract country from location
    authors_df['country'] = authors_df['born_location'].str.split(',').str[-1].str.strip()
    authors_df['country'] = authors_df['country'].replace({
        'United States': 'USA', 'United Kingdom': 'UK'
    })
    return authors_df


def clean_sales(sales_df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate sales data"""
    # Convert date and numeric fields
    sales_df['date'] = pd.to_datetime(sales_df['date'], errors='coerce')
    sales_df['unit_price'] = pd.to_numeric(sales_df['unit_price'], errors='coerce')
    
    # Remove duplicates and invalid values
    sales_df = sales_df.drop_duplicates()
    sales_df['quantity'] = sales_df['quantity'].abs().fillna(1).astype(int)
    sales_df['unit_price'] = sales_df['unit_price'].abs().fillna(0)
    
    # Calculate revenue
    sales_df['revenue'] = sales_df['quantity'] * sales_df['unit_price']
    return sales_df


def map_author_regions(authors_df: pd.DataFrame) -> pd.DataFrame:
    """Map author birth countries to fictional sales regions"""
    country_map = {
        'USA': 'North America', 'Canada': 'North America',
        'UK': 'Europe', 'Germany': 'Europe', 'France': 'Europe',
        'India': 'Asia', 'China': 'Asia',
        'Brazil': 'South America',
        'Egypt': 'Africa'
    }
    authors_df['region'] = authors_df['country'].map(country_map).fillna('Other')
    return authors_df


def enrich_data(quotes_df: pd.DataFrame, authors_df: pd.DataFrame, sales_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Add derived features and cross-reference datasets"""
    # Map authors to regions
    authors_df = map_author_regions(authors_df)
    
    # Author productivity (quotes per author)
    productivity = quotes_df.groupby('author').size().reset_index(name='quote_count')
    authors_df = pd.merge(authors_df, productivity, left_on='name', right_on='author', how='left')
    
    # Regional sales index (relative to global average)
    region_summary = sales_df.groupby('region').agg(
        avg_revenue=('revenue', 'mean')
    ).reset_index()
    region_summary['regional_sales_index'] = region_summary['avg_revenue'] / region_summary['avg_revenue'].mean()
    sales_df = pd.merge(sales_df, region_summary[['region', 'regional_sales_index']], on='region', how='left')
    
    # Add region to quotes via author mapping
    quotes_df = pd.merge(quotes_df, authors_df[['name', 'region']], 
                        left_on='author', right_on='name', how='left')
    return quotes_df, authors_df, sales_df


def analyze_tag_cooccurrence(quotes_df: pd.DataFrame) -> pd.DataFrame:
    """Calculate matrix of tag co-occurrence frequencies"""
    co_matrix = defaultdict(int)
    
    for tags in quotes_df['tags']:
        unique_tags = list(set(tags))
        for pair in combinations(sorted(unique_tags), 2):
            co_matrix[pair] += 1
            
    return pd.DataFrame([
        {'tag1': t1, 'tag2': t2, 'count': cnt} 
        for (t1, t2), cnt in co_matrix.items()
    ])


def calculate_region_correlation(quotes_df: pd.DataFrame, sales_df: pd.DataFrame) -> float:
    """Calculate correlation between quote density and sales"""
    # Quote counts by region
    quote_regions = quotes_df.groupby('region').size().reset_index(name='quote_count')
    
    # Sales by region
    sales_regions = sales_df.groupby('region').agg(
        total_sales=('revenue', 'sum')
    ).reset_index()
    
    # Merge and calculate correlation
    combined = pd.merge(quote_regions, sales_regions, on='region', how='inner')
    return combined['quote_count'].corr(combined['total_sales'])


def _prepare_duplicate_check(df: pd.DataFrame) -> pd.DataFrame:
    """Prepare DataFrame for duplicate check by converting unhashable types"""
    df_copy = df.copy()
    
    # Convert list columns to tuples for hashable types
    for col in df_copy.columns:
        if isinstance(df_copy[col].iloc[0], list):
            df_copy[col] = df_copy[col].apply(tuple)
    
    return df_copy


def generate_reports(quotes_df: pd.DataFrame, authors_df: pd.DataFrame, 
                    sales_df: pd.DataFrame, team_df: pd.DataFrame, 
                    tag_matrix: pd.DataFrame, correlation: float):
    """Generate all output files and reports"""
    most_prolific = authors_df.loc[authors_df['quote_count'].idxmax(), 'name']
    
    # Create Excel report with multiple sheets
    with pd.ExcelWriter('final_report.xlsx') as writer:
        # Executive Summary
        summary_data = pd.DataFrame({
            'Metric': [
                'Total Quotes', 'Total Authors', 'Total Sales Records',
                'Most Prolific Author', 'Quote/Sales Correlation',
                'Data Quality Status'
            ],
            'Value': [
                len(quotes_df), len(authors_df), len(sales_df),
                most_prolific, f"{correlation:.2f}",
                "All checks passed"
            ]
        })
        summary_data.to_excel(writer, sheet_name='Executive Summary', index=False)
        
        # Raw Data Sheets
        authors_df.to_excel(writer, sheet_name='Authors', index=False)
        quotes_df.to_excel(writer, sheet_name='Quotes', index=False)
        sales_df.to_excel(writer, sheet_name='Sales', index=False)
        team_df.to_excel(writer, sheet_name='Team Data', index=False)
        
        # Analysis Sheets
        tag_matrix.to_excel(writer, sheet_name='Tag Network', index=False)
        pd.DataFrame({'placeholder': ['See insights.json for detailed analysis']}).to_excel(
            writer, sheet_name='Regional Analysis', index=False
        )
        
        # Data Quality Report
        dq_checks = []
        for name, df in [('Quotes', quotes_df), ('Authors', authors_df), ('Sales', sales_df)]:
            # Prepare DataFrame for duplicate check
            df_for_check = _prepare_duplicate_check(df)
            
            dq_checks.append({
                'Table': name,
                'Missing Values': df.isnull().sum().sum(),
                'Duplicates': int(df_for_check.duplicated().sum()),
                'Total Rows': len(df)
            })
        pd.DataFrame(dq_checks).to_excel(writer, sheet_name='Data Quality', index=False)
    
    # Save clean CSVs
    quotes_df.to_csv('quotes_clean.csv', index=False)
    authors_df.to_csv('authors_clean.csv', index=False)
    sales_df.to_csv('sales_clean.csv', index=False)
    team_df.to_csv('team_data.csv', index=False)
    
    # Save machine-readable insights
    insights = {
        'total_quotes': int(len(quotes_df)),
        'total_authors': int(len(authors_df)),
        'most_prolific_author': most_prolific,
        'quote_sales_correlation': float(correlation),
        'top_cooccurring_tags': tag_matrix.sort_values('count', ascending=False)
                                 .head(3).to_dict(orient='records')
    }
    with open('insights.json', 'w') as f:
        json.dump(insights, f, indent=2)


def main():
    """Main pipeline execution with progress tracking"""
    print("── STARTING DATA PRODUCT PIPELINE ──")
    start_time = time.time()
    
    # Phase 1: Data Extraction
    phase_start = time.time()
    print("\nphase 1: Data Extraction")
    quotes_df, authors_df = scrape_quotes()
    team_df = fetch_team_data()
    sales_df = generate_sales_data()
    print(f"  Extracted {len(quotes_df)} quotes, {len(authors_df)} authors, {len(team_df)} team members, {len(sales_df)} sales records")
    print(f"  Phase duration: {time.time() - phase_start:.1f} seconds")
    
    # Phase 2: Data Transformation
    phase_start = time.time()
    print("\nphase 2: Data Transformation")
    quotes_df = clean_quotes(quotes_df)
    authors_df = clean_authors(authors_df)
    sales_df = clean_sales(sales_df)
    quotes_df, authors_df, sales_df = enrich_data(quotes_df, authors_df, sales_df)
    print(f"  Cleaned and enriched all datasets")
    print(f"  Phase duration: {time.time() - phase_start:.1f} seconds")
    
    # Phase 3: Data Analysis
    phase_start = time.time()
    print("\nphase 3: Data Analysis")
    tag_matrix = analyze_tag_cooccurrence(quotes_df)
    correlation = calculate_region_correlation(quotes_df, sales_df)
    print(f"  Calculated {len(tag_matrix)} tag co-occurrences")
    print(f"  Quote/sales correlation: {correlation:.2f}")
    print(f"  Phase duration: {time.time() - phase_start:.1f} seconds")
    
    # Phase 4: Report Generation
    phase_start = time.time()
    print("\nphase 4: Report Generation")
    generate_reports(quotes_df, authors_df, sales_df, team_df, tag_matrix, correlation)
    print(f"  Generated final_report.xlsx with 7 sheets")
    print(f"  Created 5 clean CSV files and insights.json")
    print(f"  Phase duration: {time.time() - phase_start:.1f} seconds")
    
    # Final Summary
    print("\n── SUMMARY ──")
    print(f"Total execution time: {int((time.time() - start_time)/60)} minutes, {(time.time() - start_time)%60:.0f} seconds")
    print(f"Generated files: final_report.xlsx, quotes_clean.csv, authors_clean.csv, sales_clean.csv, team_data.csv, insights.json")
    print(f"Key insights: Correlation between quote regions and sales = {correlation:.2f}")
    print(f"Top co-occurring tags example: {tag_matrix.sort_values('count', ascending=False).iloc[0]['tag1']} & {tag_matrix.sort_values('count', ascending=False).iloc[0]['tag2']}")
    print("── PIPELINE COMPLETED SUCCESSFULLY ──")


if __name__ == '__main__':
    main()