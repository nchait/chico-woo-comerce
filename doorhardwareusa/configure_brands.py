#!/usr/bin/env python3
"""
Brand Configuration Helper
Easy way to enable/disable brands for scraping
"""

import json
import sys
from typing import List

def load_config(config_file: str = 'complete_brands_config.json') -> dict:
    """Load configuration from JSON file"""
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Configuration file {config_file} not found!")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in configuration file: {e}")
        sys.exit(1)

def save_config(config: dict, config_file: str = 'complete_brands_config.json'):
    """Save configuration to JSON file"""
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"✅ Configuration saved to {config_file}")
    except Exception as e:
        print(f"❌ Error saving configuration: {e}")
        sys.exit(1)

def list_brands(config: dict):
    """List all brands with their current status"""
    print("\n=== Available Brands ===")
    enabled_count = 0
    
    for i, (brand_name, brand_info) in enumerate(config['brands'].items(), 1):
        status = "✅ ENABLED" if brand_info.get('enabled', False) else "❌ DISABLED"
        description = brand_info.get('description', 'No description')
        
        if brand_info.get('enabled', False):
            enabled_count += 1
            
        print(f"{i:2d}. {status} {brand_name}")
        print(f"    {description}")
    
    print(f"\n📊 Summary:")
    print(f"   Total brands: {len(config['brands'])}")
    print(f"   Enabled: {enabled_count}")
    print(f"   Disabled: {len(config['brands']) - enabled_count}")

def enable_brands(config: dict, brand_names: List[str]):
    """Enable specific brands"""
    enabled = []
    not_found = []
    
    for brand_name in brand_names:
        # Try exact match first
        if brand_name in config['brands']:
            config['brands'][brand_name]['enabled'] = True
            enabled.append(brand_name)
        else:
            # Try case-insensitive partial match
            matches = []
            for existing_brand in config['brands'].keys():
                if brand_name.lower() in existing_brand.lower():
                    matches.append(existing_brand)
            
            if len(matches) == 1:
                config['brands'][matches[0]]['enabled'] = True
                enabled.append(matches[0])
            elif len(matches) > 1:
                print(f"⚠️  Multiple matches for '{brand_name}':")
                for match in matches:
                    print(f"   - {match}")
                not_found.append(brand_name)
            else:
                not_found.append(brand_name)
    
    if enabled:
        print(f"✅ Enabled {len(enabled)} brands:")
        for brand in enabled:
            print(f"   - {brand}")
    
    if not_found:
        print(f"❌ Could not find {len(not_found)} brands:")
        for brand in not_found:
            print(f"   - {brand}")

def disable_brands(config: dict, brand_names: List[str]):
    """Disable specific brands"""
    disabled = []
    not_found = []
    
    for brand_name in brand_names:
        # Try exact match first
        if brand_name in config['brands']:
            config['brands'][brand_name]['enabled'] = False
            disabled.append(brand_name)
        else:
            # Try case-insensitive partial match
            matches = []
            for existing_brand in config['brands'].keys():
                if brand_name.lower() in existing_brand.lower():
                    matches.append(existing_brand)
            
            if len(matches) == 1:
                config['brands'][matches[0]]['enabled'] = False
                disabled.append(matches[0])
            elif len(matches) > 1:
                print(f"⚠️  Multiple matches for '{brand_name}':")
                for match in matches:
                    print(f"   - {match}")
                not_found.append(brand_name)
            else:
                not_found.append(brand_name)
    
    if disabled:
        print(f"✅ Disabled {len(disabled)} brands:")
        for brand in disabled:
            print(f"   - {brand}")
    
    if not_found:
        print(f"❌ Could not find {len(not_found)} brands:")
        for brand in not_found:
            print(f"   - {brand}")

def enable_all_brands(config: dict):
    """Enable all brands"""
    for brand_info in config['brands'].values():
        brand_info['enabled'] = True
    print(f"✅ Enabled all {len(config['brands'])} brands")

def disable_all_brands(config: dict):
    """Disable all brands"""
    for brand_info in config['brands'].values():
        brand_info['enabled'] = False
    print(f"✅ Disabled all {len(config['brands'])} brands")

def interactive_mode(config: dict):
    """Interactive brand selection"""
    while True:
        print("\n=== Interactive Brand Configuration ===")
        print("1. List all brands")
        print("2. Enable specific brands")
        print("3. Disable specific brands")
        print("4. Enable all brands")
        print("5. Disable all brands")
        print("6. Save and exit")
        print("7. Exit without saving")
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == '1':
            list_brands(config)
        
        elif choice == '2':
            brands_input = input("Enter brand names to enable (comma-separated): ").strip()
            if brands_input:
                brand_names = [name.strip() for name in brands_input.split(',')]
                enable_brands(config, brand_names)
        
        elif choice == '3':
            brands_input = input("Enter brand names to disable (comma-separated): ").strip()
            if brands_input:
                brand_names = [name.strip() for name in brands_input.split(',')]
                disable_brands(config, brand_names)
        
        elif choice == '4':
            confirm = input("Are you sure you want to enable ALL brands? (y/N): ").strip().lower()
            if confirm == 'y':
                enable_all_brands(config)
        
        elif choice == '5':
            confirm = input("Are you sure you want to disable ALL brands? (y/N): ").strip().lower()
            if confirm == 'y':
                disable_all_brands(config)
        
        elif choice == '6':
            save_config(config)
            print("👋 Configuration saved. Goodbye!")
            break
        
        elif choice == '7':
            print("👋 Exiting without saving. Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please enter a number between 1-7.")

def main():
    if len(sys.argv) == 1:
        # No arguments - run interactive mode
        config = load_config()
        interactive_mode(config)
        return
    
    # Command line mode
    config = load_config()
    command = sys.argv[1].lower()
    
    if command == 'list':
        list_brands(config)
    
    elif command == 'enable':
        if len(sys.argv) < 3:
            print("❌ Usage: python configure_brands.py enable <brand1> [brand2] ...")
            sys.exit(1)
        brand_names = sys.argv[2:]
        enable_brands(config, brand_names)
        save_config(config)
    
    elif command == 'disable':
        if len(sys.argv) < 3:
            print("❌ Usage: python configure_brands.py disable <brand1> [brand2] ...")
            sys.exit(1)
        brand_names = sys.argv[2:]
        disable_brands(config, brand_names)
        save_config(config)
    
    elif command == 'enable-all':
        enable_all_brands(config)
        save_config(config)
    
    elif command == 'disable-all':
        disable_all_brands(config)
        save_config(config)
    
    else:
        print("❌ Unknown command. Available commands:")
        print("   list                    - List all brands")
        print("   enable <brands>         - Enable specific brands")
        print("   disable <brands>        - Disable specific brands")
        print("   enable-all              - Enable all brands")
        print("   disable-all             - Disable all brands")
        print("   (no arguments)          - Interactive mode")

if __name__ == "__main__":
    main()
