#!/usr/bin/env python3
"""
CSV Configuration Manager
Simple command-line tool to manage the brands_config.csv file
"""

import pandas as pd
import sys
import argparse

def load_config(config_file: str = 'brands_config.csv') -> pd.DataFrame:
    """Load the CSV configuration file"""
    try:
        df = pd.read_csv(config_file)
        # Ensure Enabled column is properly formatted
        df['Enabled'] = df['Enabled'].astype(str).str.upper()
        return df
    except FileNotFoundError:
        print(f"❌ Configuration file {config_file} not found!")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error loading configuration: {e}")
        sys.exit(1)

def save_config(df: pd.DataFrame, config_file: str = 'brands_config.csv'):
    """Save the CSV configuration file"""
    try:
        df.to_csv(config_file, index=False)
        print(f"✅ Configuration saved to {config_file}")
    except Exception as e:
        print(f"❌ Error saving configuration: {e}")
        sys.exit(1)

def list_brands(df: pd.DataFrame):
    """List all brands with their status"""
    print("\n=== Brand Configuration ===")
    
    enabled_count = 0
    for idx, row in df.iterrows():
        is_enabled = row['Enabled'].upper() in ['TRUE', '1', 'YES', 'Y']
        status = "✅ ENABLED" if is_enabled else "❌ DISABLED"
        
        if is_enabled:
            enabled_count += 1
            
        print(f"{idx+1:2d}. {status} {row['Brand Name']}")
        print(f"    {row['Description']}")
    
    print(f"\n📊 Summary:")
    print(f"   Total brands: {len(df)}")
    print(f"   Enabled: {enabled_count}")
    print(f"   Disabled: {len(df) - enabled_count}")

def enable_brands(df: pd.DataFrame, brand_names: list):
    """Enable specific brands"""
    enabled = []
    not_found = []
    
    for brand_name in brand_names:
        # Try exact match first
        exact_match = df[df['Brand Name'].str.lower() == brand_name.lower()]
        
        if not exact_match.empty:
            df.loc[exact_match.index, 'Enabled'] = 'TRUE'
            enabled.append(exact_match.iloc[0]['Brand Name'])
        else:
            # Try partial match
            partial_matches = df[df['Brand Name'].str.contains(brand_name, case=False, na=False)]
            
            if len(partial_matches) == 1:
                df.loc[partial_matches.index, 'Enabled'] = 'TRUE'
                enabled.append(partial_matches.iloc[0]['Brand Name'])
            elif len(partial_matches) > 1:
                print(f"⚠️  Multiple matches for '{brand_name}':")
                for _, match in partial_matches.iterrows():
                    print(f"   - {match['Brand Name']}")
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
    
    return df

def disable_brands(df: pd.DataFrame, brand_names: list):
    """Disable specific brands"""
    disabled = []
    not_found = []
    
    for brand_name in brand_names:
        # Try exact match first
        exact_match = df[df['Brand Name'].str.lower() == brand_name.lower()]
        
        if not exact_match.empty:
            df.loc[exact_match.index, 'Enabled'] = 'FALSE'
            disabled.append(exact_match.iloc[0]['Brand Name'])
        else:
            # Try partial match
            partial_matches = df[df['Brand Name'].str.contains(brand_name, case=False, na=False)]
            
            if len(partial_matches) == 1:
                df.loc[partial_matches.index, 'Enabled'] = 'FALSE'
                disabled.append(partial_matches.iloc[0]['Brand Name'])
            elif len(partial_matches) > 1:
                print(f"⚠️  Multiple matches for '{brand_name}':")
                for _, match in partial_matches.iterrows():
                    print(f"   - {match['Brand Name']}")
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
    
    return df

def enable_all_brands(df: pd.DataFrame):
    """Enable all brands"""
    df['Enabled'] = 'TRUE'
    print(f"✅ Enabled all {len(df)} brands")
    return df

def disable_all_brands(df: pd.DataFrame):
    """Disable all brands"""
    df['Enabled'] = 'FALSE'
    print(f"✅ Disabled all {len(df)} brands")
    return df

def main():
    parser = argparse.ArgumentParser(description='Manage brands_config.csv file')
    parser.add_argument('--config', default='brands_config.csv', help='CSV configuration file path')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List all brands')
    
    # Enable command
    enable_parser = subparsers.add_parser('enable', help='Enable specific brands')
    enable_parser.add_argument('brands', nargs='+', help='Brand names to enable')
    
    # Disable command
    disable_parser = subparsers.add_parser('disable', help='Disable specific brands')
    disable_parser.add_argument('brands', nargs='+', help='Brand names to disable')
    
    # Enable all command
    enable_all_parser = subparsers.add_parser('enable-all', help='Enable all brands')
    
    # Disable all command
    disable_all_parser = subparsers.add_parser('disable-all', help='Disable all brands')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Load configuration
    df = load_config(args.config)
    
    # Execute command
    if args.command == 'list':
        list_brands(df)
    
    elif args.command == 'enable':
        df = enable_brands(df, args.brands)
        save_config(df, args.config)
    
    elif args.command == 'disable':
        df = disable_brands(df, args.brands)
        save_config(df, args.config)
    
    elif args.command == 'enable-all':
        confirm = input("Are you sure you want to enable ALL brands? This will take many hours to scrape! (y/N): ")
        if confirm.lower() == 'y':
            df = enable_all_brands(df)
            save_config(df, args.config)
        else:
            print("Operation cancelled.")
    
    elif args.command == 'disable-all':
        df = disable_all_brands(df)
        save_config(df, args.config)

if __name__ == "__main__":
    main()
