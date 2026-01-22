import re
import json
import os
import sys
from dataclasses import asdict
from typing import Dict, Any 


def parse_show_rsvp_session_match_DN(folder_path: str) -> Dict[str, Any]:
    """Parse 'show rsvp session match DN | no-more' output"""
    print('parse_show_mpls_lsp_unidirectional_match_DN')
    try:
        file_path = f"{folder_path}/show_rsvp_session_match_DN_no-more.txt"
        with open(file_path, 'r') as f:
            text_content = f.read().strip()
        
        print(text_content)
        print("===")
        
        # Check if file is empty or contains "empty" string
        
        if not text_content or "empty" in text_content.lower():
            return {}
        
        # Create a dictionary with the text content under the key "output"
        result = {
            "output": text_content
        }
        print(result)
        return result
        
    except FileNotFoundError:
        return {"error": f"File not found: {file_path}"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}

def parse_show_mpls_lsp_unidirectional_match_DN(folder_path: str) -> Dict[str, Any]:
    """Parse 'show mpls lsp unidirectional match DN | no-more' output"""
    try:
        file_path = f"{folder_path}/show_mpls_lsp_unidirectional_match_DN_no-more.txt"
        with open(file_path, 'r') as f:
            text_content = f.read().strip()
        print(text_content)
        print("===")
        # Check if file is empty or contains "empty" string
        if not text_content or "empty" in text_content.lower():
            return {}
        
        # Create a dictionary with the text content under the key "output"
        result = {
            "output": text_content
        }
        print(result)
        return result
        
    except FileNotFoundError:
        return {"error": f"File not found: {file_path}"}
    except Exception as e:
        return {"error": f"Error reading file: {str(e)}"}


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python mx_parser.py <folder_path>")
        sys.exit(1)
 
    folder_path = sys.argv[1]
    results = {}
    results["parse_show_rsvp_session_match_DN"] = parse_show_rsvp_session_match_DN(folder_path)
