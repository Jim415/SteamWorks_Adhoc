#!/usr/bin/env python3
"""
Steamworks Traffic Data Extractor

This script extracts traffic data from Steamworks "Store Traffic Stats" HTML pages
and converts them to tidy CSV tables for analysis.

Usage:
    python steam_traffic_extract.py --input "path/to/html/file.html"
    python steam_traffic_extract.py --input "path/to/html/file.html" --output-dir "custom/output/path"
    python steam_traffic_extract.py --input "path/to/html/file.html" --format json
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import pandas as pd


class SteamTrafficExtractor:
    """Extracts traffic data from Steamworks HTML pages."""
    
    def __init__(self):
        self.data_views = []
        self.data_impressions = []
        self.series_labels_views = []
        self.series_labels_impressions = []
        
    def extract_data_arrays(self, html_content: str) -> bool:
        """
        Extract data arrays from HTML content.
        
        Args:
            html_content: Raw HTML content as string
            
        Returns:
            bool: True if extraction was successful
        """
        try:
            # Extract dataViews array
            views_match = re.search(r'var\s+dataViews\s*=\s*\[(.*?)\];', html_content, re.DOTALL)
            if not views_match:
                print("Warning: Could not find dataViews array")
                return False
                
            # Extract dataImpressions array
            impressions_match = re.search(r'var\s+dataImpressions\s*=\s*\[(.*?)\];', html_content, re.DOTALL)
            if not impressions_match:
                print("Warning: Could not find dataImpressions array")
                return False
            
            # Parse the arrays
            self.data_views = self._parse_data_array(views_match.group(1))
            self.data_impressions = self._parse_data_array(impressions_match.group(1))
            
            if not self.data_views or not self.data_impressions:
                print("Warning: Failed to parse data arrays")
                return False
                
            return True
            
        except Exception as e:
            print(f"Error extracting data arrays: {e}")
            return False
    
    def extract_series_labels(self, html_content: str) -> bool:
        """
        Extract series labels from HTML content.
        
        Args:
            html_content: Raw HTML content as string
            
        Returns:
            bool: True if extraction was successful
        """
        try:
            # Find all occurrences of options['series']
            series_matches = re.findall(r"options\['series'\]\s*=\s*\[(.*?)\];", html_content, re.DOTALL)
            
            if len(series_matches) < 2:
                print("Warning: Expected 2 series blocks, found", len(series_matches))
                return False
            
            # Parse the first block (visits)
            self.series_labels_views = self._parse_series_labels(series_matches[0])
            
            # Parse the second block (impressions)
            self.series_labels_impressions = self._parse_series_labels(series_matches[1])
            
            if not self.series_labels_views or not self.series_labels_impressions:
                print("Warning: Failed to parse series labels")
                return False
                
            return True
            
        except Exception as e:
            print(f"Error extracting series labels: {e}")
            return False
    
    def _parse_data_array(self, array_content: str) -> List[List[Tuple[str, int]]]:
        """
        Parse a data array string into structured data.
        
        Args:
            array_content: String representation of the array
            
        Returns:
            List of series, each containing [date, value] tuples
        """
        try:
            # Clean up the content
            content = array_content.strip()
            
            # Split into individual series
            series_list = []
            current_series = []
            bracket_count = 0
            current_item = ""
            
            for char in content:
                if char == '[':
                    bracket_count += 1
                    if bracket_count == 1:
                        current_item = ""
                    else:
                        current_item += char
                elif char == ']':
                    bracket_count -= 1
                    if bracket_count == 0:
                        # End of series
                        if current_item.strip():
                            series = self._parse_series(current_item.strip())
                            if series:
                                series_list.append(series)
                        current_item = ""
                    else:
                        current_item += char
                else:
                    current_item += char
            
            return series_list
            
        except Exception as e:
            print(f"Error parsing data array: {e}")
            return []
    
    def _parse_series(self, series_content: str) -> List[Tuple[str, int]]:
        """
        Parse a single series string into [date, value] tuples.
        
        Args:
            series_content: String representation of a series
            
        Returns:
            List of [date, value] tuples
        """
        try:
            # Find all [date, value] pairs
            pairs = re.findall(r'\[\s*[\'"]([^\'"]+)[\'"]\s*,\s*(\d+)\s*\]', series_content)
            
            series_data = []
            for date_str, value_str in pairs:
                try:
                    # Validate date format (YYYY-MM-DD)
                    if re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
                        value = int(value_str)
                        series_data.append((date_str, value))
                except ValueError:
                    continue
            
            return series_data
            
        except Exception as e:
            print(f"Error parsing series: {e}")
            return []
    
    def _parse_series_labels(self, labels_content: str) -> List[str]:
        """
        Parse series labels from the options['series'] content.
        
        Args:
            labels_content: String representation of series labels
            
        Returns:
            List of label strings
        """
        try:
            # Extract label values
            labels = re.findall(r'label:\s*[\'"]([^\'"]+)[\'"]', labels_content)
            
            if not labels:
                # Fallback: try to extract from the full content
                # This handles cases where the format might be different
                fallback_labels = re.findall(r'[\'"]([^\'"]+)[\'"]', labels_content)
                if fallback_labels:
                    # Filter out common non-label strings
                    filtered = [label for label in fallback_labels 
                              if label not in ['series', 'options', 'label'] and len(label) > 2]
                    if filtered:
                        return filtered
            
            return labels
            
        except Exception as e:
            print(f"Error parsing series labels: {e}")
            return []
    
    def create_dataframes(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Create pandas DataFrames from extracted data.
        
        Returns:
            Tuple of (visits_df, impressions_df)
        """
        try:
            # Create visits DataFrame
            visits_df = self._create_dataframe(self.data_views, self.series_labels_views, "visits")
            
            # Create impressions DataFrame
            impressions_df = self._create_dataframe(self.data_impressions, self.series_labels_impressions, "impressions")
            
            return visits_df, impressions_df
            
        except Exception as e:
            print(f"Error creating DataFrames: {e}")
            return pd.DataFrame(), pd.DataFrame()
    
    def _create_dataframe(self, data: List[List[Tuple[str, int]]], labels: List[str], data_type: str) -> pd.DataFrame:
        """
        Create a DataFrame from series data.
        
        Args:
            data: List of series data
            labels: List of series labels
            data_type: Type of data for error messages
            
        Returns:
            pandas DataFrame
        """
        try:
            if not data or not labels:
                print(f"Warning: No {data_type} data or labels available")
                return pd.DataFrame()
            
            # Ensure we have the same number of series and labels
            if len(data) != len(labels):
                print(f"Warning: Mismatch between {data_type} data ({len(data)} series) and labels ({len(labels)})")
                # Use available data
                min_length = min(len(data), len(labels))
                data = data[:min_length]
                labels = labels[:min_length]
            
            # Collect all unique dates
            all_dates = set()
            for series in data:
                for date, _ in series:
                    all_dates.add(date)
            
            # Sort dates
            sorted_dates = sorted(list(all_dates))
            
            # Create DataFrame
            df_data = {'date': sorted_dates}
            
            # Add each series as a column
            for i, (series, label) in enumerate(zip(data, labels)):
                # Create a lookup for this series
                series_dict = dict(series)
                
                # Add values for each date
                column_values = []
                for date in sorted_dates:
                    column_values.append(series_dict.get(date, 0))
                
                df_data[label] = column_values
            
            df = pd.DataFrame(df_data)
            
            # Ensure date column is first
            cols = ['date'] + [col for col in df.columns if col != 'date']
            df = df[cols]
            
            return df
            
        except Exception as e:
            print(f"Error creating {data_type} DataFrame: {e}")
            return pd.DataFrame()
    
    def save_output(self, visits_df: pd.DataFrame, impressions_df: pd.DataFrame, 
                   output_dir: str, format_type: str = 'csv') -> bool:
        """
        Save DataFrames to output files.
        
        Args:
            visits_df: Visits DataFrame
            impressions_df: Impressions DataFrame
            output_dir: Output directory path
            format_type: Output format (csv, json, xlsx, parquet)
            
        Returns:
            bool: True if save was successful
        """
        try:
            # Create output directory if it doesn't exist
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            # Generate timestamp for unique filenames
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_type == 'csv':
                # Save as CSV
                visits_file = os.path.join(output_dir, f"visits_over_time_{timestamp}.csv")
                impressions_file = os.path.join(output_dir, f"impressions_over_time_{timestamp}.csv")
                
                visits_df.to_csv(visits_file, index=False)
                impressions_df.to_csv(impressions_file, index=False)
                
                print(f"Visits data saved to: {visits_file}")
                print(f"Impressions data saved to: {impressions_file}")
                
            elif format_type == 'json':
                # Save as JSON
                visits_file = os.path.join(output_dir, f"visits_over_time_{timestamp}.json")
                impressions_file = os.path.join(output_dir, f"impressions_over_time_{timestamp}.json")
                
                visits_df.to_json(visits_file, orient='records', indent=2)
                impressions_df.to_json(impressions_file, orient='records', indent=2)
                
                print(f"Visits data saved to: {visits_file}")
                print(f"Impressions data saved to: {impressions_file}")
                
            elif format_type == 'xlsx':
                # Save as Excel
                output_file = os.path.join(output_dir, f"steam_traffic_data_{timestamp}.xlsx")
                
                with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                    visits_df.to_excel(writer, sheet_name='Visits', index=False)
                    impressions_df.to_excel(writer, sheet_name='Impressions', index=False)
                
                print(f"Data saved to Excel file: {output_file}")
                
            elif format_type == 'parquet':
                # Save as Parquet
                visits_file = os.path.join(output_dir, f"visits_over_time_{timestamp}.parquet")
                impressions_file = os.path.join(output_dir, f"impressions_over_time_{timestamp}.parquet")
                
                visits_df.to_parquet(visits_file, index=False)
                impressions_df.to_parquet(impressions_file, index=False)
                
                print(f"Visits data saved to: {visits_file}")
                print(f"Impressions data saved to: {impressions_file}")
            
            return True
            
        except Exception as e:
            print(f"Error saving output: {e}")
            return False
    
    def process_html_file(self, html_file_path: str, output_dir: str, format_type: str = 'csv') -> bool:
        """
        Process an HTML file and extract traffic data.
        
        Args:
            html_file_path: Path to HTML file
            output_dir: Output directory for results
            format_type: Output format
            
        Returns:
            bool: True if processing was successful
        """
        try:
            print(f"Processing HTML file: {html_file_path}")
            
            # Read HTML file
            with open(html_file_path, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            print("Extracting data arrays...")
            if not self.extract_data_arrays(html_content):
                return False
            
            print("Extracting series labels...")
            if not self.extract_series_labels(html_content):
                return False
            
            print("Creating DataFrames...")
            visits_df, impressions_df = self.create_dataframes()
            
            if visits_df.empty and impressions_df.empty:
                print("Error: No data could be extracted")
                return False
            
            # Print summary
            if not visits_df.empty:
                print(f"Visits data: {len(visits_df)} rows, {len(visits_df.columns)-1} series")
            if not impressions_df.empty:
                print(f"Impressions data: {len(impressions_df)} rows, {len(impressions_df.columns)-1} series")
            
            print("Saving output...")
            if not self.save_output(visits_df, impressions_df, output_dir, format_type):
                return False
            
            print("Processing completed successfully!")
            return True
            
        except Exception as e:
            print(f"Error processing HTML file: {e}")
            return False


def main():
    """Main function to handle command line arguments and run the extractor."""
    parser = argparse.ArgumentParser(
        description="Extract Steamworks traffic data from HTML files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html"
  python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html" --format xlsx
  python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html" --output-dir "custom/output"
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        required=True,
        help='Path to the HTML file to process'
    )
    
    parser.add_argument(
        '--output-dir', '-o',
        default='Output',
        help='Output directory for results (default: Output)'
    )
    
    parser.add_argument(
        '--format', '-f',
        choices=['csv', 'json', 'xlsx', 'parquet'],
        default='csv',
        help='Output format (default: csv)'
    )
    
    parser.add_argument(
        '--table', '-t',
        choices=['visits', 'impressions', 'both'],
        default='both',
        help='Which tables to output (default: both)'
    )
    
    args = parser.parse_args()
    
    # Validate input file
    if not os.path.exists(args.input):
        print(f"Error: Input file not found: {args.input}")
        sys.exit(1)
    
    if not args.input.lower().endswith('.html'):
        print(f"Warning: Input file doesn't have .html extension: {args.input}")
    
    # Create extractor and process file
    extractor = SteamTrafficExtractor()
    
    if extractor.process_html_file(args.input, args.output_dir, args.format):
        print(f"\nData extraction completed successfully!")
        print(f"Output saved to: {os.path.abspath(args.output_dir)}")
        sys.exit(0)
    else:
        print("\nData extraction failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
