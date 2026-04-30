#!/usr/bin/env python3

import sys
import json
from pathlib import Path
import click
from deepdiff import DeepDiff
import gemmi

def normalize_string(value):
    """Normalize string values by removing quote variations."""
    if isinstance(value, str):
        # Remove both single and double quotes if they wrap the entire string
        if (value.startswith('\'') and value.endswith('\'')) or (value.startswith('"') and value.endswith('"')):
            return value[1:-1]
    return value

def normalize_dict(d):
    """Recursively normalize all string values in a dictionary."""
    if isinstance(d, dict):
        return {k: normalize_dict(v) for k, v in d.items()}
    elif isinstance(d, list):
        return [normalize_dict(x) for x in x]
    else:
        return normalize_string(d)

def parse_mmcif(filepath):
    """Parse an mmCIF file into a dictionary using gemmi."""
    try:
        # Read the CIF file
        doc = gemmi.cif.read(str(filepath))
        if not doc:
            raise ValueError(f"Could not parse {filepath}")
        
        # Get the first block which contains the structure
        block = doc.sole_block()
        
        # Convert to dictionary
        cif_dict = {}
        
        # Process all items in the block
        for item in block:
            if item.loop is None:
                # Single value
                cif_dict[item.pair[0]] = normalize_string(item.pair[1])
            else:
                # Get the tags for this loop
                tags = item.loop.tags
                
                # Get values for each tag
                for tag in tags:
                    values = block.find_values(tag)
                    if values:
                        cif_dict[tag] = [normalize_string(v) for v in values]
        
        return cif_dict
    
    except Exception as e:
        print(f"Error parsing {filepath}: {str(e)}")
        sys.exit(1)

@click.command()
@click.argument('file1', type=click.Path(exists=True))
@click.argument('file2', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='Output file for the diff (JSON format)')
@click.option('--verbose', '-v', is_flag=True, help='Show detailed differences')
def main(file1, file2, output, verbose):
    """Compare two mmCIF files and show their differences."""
    # Parse both files
    dict1 = parse_mmcif(file1)
    dict2 = parse_mmcif(file2)
    
    # Calculate differences
    diff = DeepDiff(dict1, dict2, ignore_order=True)
    
    if not diff:
        click.echo("No differences found between the files.")
        return
    
    # Format output
    if verbose:
        result = json.dumps(diff, indent=2)
    else:
        # Create a summary of changes
        changes = diff.get('values_changed', {})
        summary = {}
        
        # Group changes by category
        for path, change in changes.items():
            # Extract the category from the path (e.g., '_atom_site.Cartn_x')
            if '[' in path and ']' in path:
                category = path.split('[')[1].split(']')[0].strip('\'"')
                if category not in summary:
                    summary[category] = {
                        'count': 0,
                        'examples': []
                    }
                summary[category]['count'] += 1
                if len(summary[category]['examples']) < 3:  # Show up to 3 examples
                    summary[category]['examples'].append({
                        'old_value': change['old_value'],
                        'new_value': change['new_value']
                    })
        
        # Format the summary
        result_lines = ['Differences between the files:']
        for category, info in sorted(summary.items()):
            result_lines.append(f"\n{category}:")
            result_lines.append(f"  Total differences: {info['count']}")
            if info['examples']:
                result_lines.append("  Example changes (old → new):")
                for i, example in enumerate(info['examples'], 1):
                    result_lines.append(f"    {i}. {example['old_value']} → {example['new_value']}")
        
        # Add information about added/removed items
        added = list(diff.get('dictionary_item_added', set()))
        removed = list(diff.get('dictionary_item_removed', set()))
        if added:
            result_lines.append("\nItems added:")
            for item in added:
                result_lines.append(f"  {item}")
        if removed:
            result_lines.append("\nItems removed:")
            for item in removed:
                result_lines.append(f"  {item}")
        
        result = '\n'.join(result_lines)
    
    if output:
        Path(output).write_text(result)
        click.echo(f"Differences written to {output}")
    else:
        click.echo(result)

if __name__ == '__main__':
    main()