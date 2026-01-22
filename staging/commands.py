import re
import json
import sys

def extract_juniper_commands(filename):
    """
    Extract Juniper commands from a text file with the pattern 'sumar1@CXAPER02>'
    """
    commands = ["show arp no-resolve | no-more"]  # Start with the mandatory entry
    
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
            for line in lines:
                # Look for the pattern in each line
                match = re.match(r'^sumar1@CXAPER02>\s*(.+)$', line.strip())
                if match:
                    command = match.group(1).strip()
                    # Remove any trailing control characters if present
                    command = re.sub(r'[\x00-\x1F\x7F]+$', '', command)
                    if command:  # Only add non-empty commands
                        commands.append(command)
    
    except FileNotFoundError:
        print(f"Error: Could not find file '{filename}'", file=sys.stderr)
        return []
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        return []
    
    return commands

def save_to_json(commands, output_file):
    """
    Save commands to JSON file with enumeration
    """
    result = {}
    
    for index, cmd in enumerate(commands, 1):
        result[f"command_{index}"] = cmd
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    return result

def main():
    input_file = "juniper_show_command.txt"
    output_file = "juniper_commands.json"
    
    print(f"Reading commands from '{input_file}'...")
    
    # Extract commands
    commands = extract_juniper_commands(input_file)
    
    if not commands:
        print("No commands found or error reading file.")
        return
    
    print(f"\nFound {len(commands) - 1} command(s) from the file (plus 1 mandatory entry):")
    for i, cmd in enumerate(commands):
        prefix = "* " if i == 0 else "  "
        print(f"{prefix}{i+1}. {cmd}")
    
    # Save to JSON
    json_result = save_to_json(commands, output_file)
    
    print(f"\nJSON output saved to '{output_file}':")
    print(json.dumps(json_result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()