# CIFDiff

A Python tool for intelligently comparing two mmCIF (macromolecular Crystallographic Information File) files. The tool handles files where categories and items may be in different orders, making it ideal for structural comparisons.

## Requirements

- Python 3.6+
- Required packages (install via `pip install -r requirements.txt`):
  - deepdiff>=6.3.0
  - gemmi>=0.6.3
  - click>=8.1.0

## Installation

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Make the script executable:
   ```bash
   chmod +x cifdiff.py
   ```

## Usage

Basic comparison with summary:
```bash
./cifdiff.py file1.cif file2.cif
```

Detailed comparison (verbose mode):
```bash
./cifdiff.py file1.cif file2.cif -v
```

Save differences to a file:
```bash
./cifdiff.py file1.cif file2.cif -o diff.json
```

## Output Format

The tool provides a summary of differences by category, including:
- Number of differences per category
- Example changes (old → new values, up to 3 examples per category)
- Any added or removed items

In verbose mode, it shows the complete difference tree from deepdiff.

## Features

- Parses all categories from mmCIF files using the gemmi library
- Handles both single values and loop structures
- Compares structures regardless of item order
- Supports all mmCIF categories, including:
  - Entry information and database codes
  - Experimental details and methods
  - Structure information (cell parameters, space group)
  - Atomic coordinates and B-factors
  - Author and citation information
  - Software and processing details
  - And many more
- Provides both summary and detailed comparison modes
- Intelligent grouping of differences by category
- Clear, readable output format with examples
