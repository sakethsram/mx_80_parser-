import json
from typing import Dict, Any
from toatal_parser import save_all_to_json
import sys

def parse_show_bgp_summary(folder_path: str) -> Dict[str, Any]:
    """Parse 'show bgp summary | no-more' output"""
    try:
        with open(f"{folder_path}/show_bgp_summary_no-more.txt", 'r') as f:
            text_content = f.read()
        
        # Create a dictionary with the text content under the key "output"
        result = {
            "output": text_content
        }
        
        return result
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_bgp_summary_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}

def parse_show_bgp_neighbor(folder_path: str) -> Dict[str, Any]:
    """Parse 'show bgp neighbor | no-more' output"""
    try:
        with open(f"{folder_path}/show_bgp_neighbor_no-more.txt", 'r') as f:
            text_content = f.read()
        
        # Create a dictionary with the text content under the key "output"
        result = {
            "output": text_content
        }
        
        return result
        
    except FileNotFoundError:
        return {"error": f"File not found: {folder_path}/show_bgp_neighbor_no-more.txt"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python mx_parser.py <folder_path>")
        sys.exit(1)

    folder_path = sys.argv[1]
    print(f"\nStarting parsing from folder: {folder_path}\n")
    
    # Define results dictionary BEFORE using it
    results = {}
    
    # Now you can assign values to results
    results["parse_show_bgp_summary"] = parse_show_bgp_summary(folder_path)
    results["parse_show_bgp_neighbor"] = parse_show_bgp_neighbor(folder_path)
    
    print(results)