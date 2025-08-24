#!/usr/bin/env python3
"""
Simple test script for the SteamTrafficExtractor.
This script tests the extractor with a sample HTML file.
"""

import os
import sys
from steam_traffic_extract import SteamTrafficExtractor

def test_extractor():
    """Test the extractor with a sample HTML file."""
    
    # Check if sample HTML file exists
    sample_file = "Sample html- Store Traffic Stats_ Terminull Brigade™ (3104410).html"
    
    if not os.path.exists(sample_file):
        print(f"Sample HTML file not found: {sample_file}")
        print("Please ensure the sample HTML file is in the current directory.")
        return False
    
    print("Testing SteamTrafficExtractor...")
    print(f"Using sample file: {sample_file}")
    
    # Create extractor
    extractor = SteamTrafficExtractor()
    
    # Process the sample file
    if extractor.process_html_file(sample_file, "Output", "csv"):
        print("\n✅ Test completed successfully!")
        print("Check the Output folder for generated CSV files.")
        return True
    else:
        print("\n❌ Test failed!")
        return False

if __name__ == "__main__":
    success = test_extractor()
    sys.exit(0 if success else 1)
