# Steamworks Traffic Data Extractor

A Python CLI tool that extracts traffic data from Steamworks "Store Traffic Stats" HTML pages and converts them to tidy CSV tables for analysis.

## Features

- **Extracts both visits and impressions data** from Steamworks HTML pages
- **Multiple output formats**: CSV (default), JSON, Excel (XLSX), and Parquet
- **Robust parsing** that handles various HTML formatting edge cases
- **Automatic series labeling** from the chart legends
- **Timestamped output files** to prevent overwrites
- **Comprehensive error handling** with clear warnings

## Setup

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Folder Structure

The script uses three main folders:

- **`HTML file to parse/`** - Place your Steamworks HTML files here for processing
- **`Proceeded/`** - Move processed HTML files here after extraction
- **`Output/`** - Generated CSV/JSON/Excel files are saved here

## Usage

### Basic Usage

```bash
# Extract data from an HTML file (outputs to Output/ folder)
python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html"
```

### Advanced Usage

```bash
# Specify custom output directory
python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html" --output-dir "custom/output"

# Output in different formats
python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html" --format xlsx
python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html" --format json
python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html" --format parquet

# Choose which tables to output
python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html" --table visits
python steam_traffic_extract.py --input "HTML file to parse/traffic_stats.html" --table impressions
```

### Command Line Options

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--input` | `-i` | Path to HTML file to process | Required |
| `--output-dir` | `-o` | Output directory for results | `Output` |
| `--format` | `-f` | Output format (csv, json, xlsx, parquet) | `csv` |
| `--table` | `-t` | Which tables to output (visits, impressions, both) | `both` |

## Workflow

### 1. Download HTML from Steamworks

1. Go to your Steamworks traffic stats page
2. Press `Ctrl+S` or right-click → "Save Page As"
3. **Important**: Rename the file to use simple characters (e.g., `traffic_stats.html`, `game_data_2025.html`)
4. Save the renamed HTML file to the `HTML file to parse/` folder

### 2. Run the Script

**Option A: Using the Batch Script (Windows - Recommended)**
```bash
extract_traffic_data.bat
```

**Option B: Using Python Directly**
```bash
python steam_traffic_extract.py --input "HTML file to parse/your_traffic_stats.html"
```

### 3. Check Results

- CSV files will be created in the `Output/` folder
- Each file is timestamped to prevent overwrites
- The processed HTML file is automatically moved to `Proceeded/` folder (when using batch script)

### 4. Repeat

Place a new HTML file in `HTML file to parse/` and run the script again.

## Important Notes

### Filename Requirements
- **Always rename your HTML files** to use simple characters only
- ✅ Good: `traffic_stats.html`, `game_data_aug2025.html`, `terminull_stats.html`
- ❌ Avoid: Files with special characters like `™`, `(`, `)`, `&`, etc.
- This prevents path issues and ensures the script works reliably

## Output Format

### Visits Data
- **Date column**: YYYY-MM-DD format
- **Series columns**: One column per traffic source (e.g., "Total", "Direct Navigation", "Discovery Queue")

### Impressions Data
- **Date column**: YYYY-MM-DD format  
- **Series columns**: One column per impression source (e.g., "Total", "Home Page", "Free to Play Hub")

## Testing

Test the extractor with the included sample HTML file:

```bash
python test_extractor.py
```

This will process the sample file and generate test output in the `Output/` folder.

## Troubleshooting

### Common Issues

1. **"Could not find dataViews array"**
   - Ensure the HTML file is a complete Steamworks traffic stats page
   - Check that the file wasn't corrupted during download

2. **"Failed to parse data arrays"**
   - The HTML structure might have changed
   - Try downloading a fresh copy of the page

3. **"Expected 2 series blocks, found X"**
   - Steamworks may have updated their page structure
   - Check if the page layout has changed

### Error Handling

The script includes comprehensive error handling:
- Clear error messages for common issues
- Graceful fallbacks for missing data
- Detailed logging of the extraction process

## Technical Details

### Data Extraction

The script extracts data from these JavaScript variables in the HTML:
- `var dataViews = [...]` - Contains visit data for each series
- `var dataImpressions = [...]` - Contains impression data for each series
- `options['series']` - Contains the legend labels for each chart

### Parsing Strategy

1. **Regex-based extraction** of JavaScript arrays and series labels
2. **Robust bracket counting** to handle nested array structures
3. **Date validation** to ensure data integrity
4. **Fallback parsing** for edge cases in HTML formatting

## Requirements

- Python 3.7+
- pandas >= 1.5.0
- openpyxl >= 3.0.0 (for Excel output)
- pyarrow >= 10.0.0 (for Parquet output)

## License

This tool is provided as-is for educational and personal use. Please ensure you comply with Steamworks terms of service when using this tool.
