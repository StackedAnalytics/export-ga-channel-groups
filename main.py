from google.analytics.admin import AnalyticsAdminServiceClient
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
import os
import json
import argparse
import sys
import csv

SCOPES = ['https://www.googleapis.com/auth/analytics.readonly']

def get_credentials():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'client_secret.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    return creds

def print_channel_group_details(channel_group):
    """Print detailed channel group configuration"""
    print(f"\n{'='*80}")
    print(f"Channel Group: {channel_group.display_name}")
    print(f"Resource Name: {channel_group.name}")
    print(f"System Defined: {channel_group.system_defined}")
    print(f"Description: {channel_group.description if channel_group.description else 'N/A'}")
    print(f"\nGrouping Rules:")
    print(f"{'-'*80}")
    
    for i, rule in enumerate(channel_group.grouping_rule, 1):
        print(f"\n  Rule {i}: {rule.display_name}")
        
        # Print expression group (the conditions)
        if rule.expression:
            print(f"    Conditions:")
            print_expression(rule.expression, indent=6)
    
    print(f"\n{'='*80}")

def print_expression(expr, indent=0):
    """Recursively print expression logic"""
    spaces = ' ' * indent
    
    # Check which type of expression this is
    if hasattr(expr, 'or_group') and expr.or_group:
        print(f"{spaces}OR Group:")
        for sub_expr in expr.or_group.filter_expressions:
            print_expression(sub_expr, indent + 2)
    
    elif hasattr(expr, 'and_group') and expr.and_group:
        print(f"{spaces}AND Group:")
        for sub_expr in expr.and_group.filter_expressions:
            print_expression(sub_expr, indent + 2)
    
    elif hasattr(expr, 'not_expression') and expr.not_expression:
        print(f"{spaces}NOT:")
        print_expression(expr.not_expression, indent + 2)
    
    elif hasattr(expr, 'filter') and expr.filter:
        filter_expr = expr.filter
        field = filter_expr.field_name
        
        # Determine filter type and value
        if hasattr(filter_expr, 'string_filter') and filter_expr.string_filter:
            match_type = filter_expr.string_filter.match_type.name if hasattr(filter_expr.string_filter, 'match_type') else 'UNKNOWN'
            value = filter_expr.string_filter.value if hasattr(filter_expr.string_filter, 'value') else ''
            print(f"{spaces}{field} {match_type} '{value}'")
        
        elif hasattr(filter_expr, 'in_list_filter') and filter_expr.in_list_filter:
            values = filter_expr.in_list_filter.values if hasattr(filter_expr.in_list_filter, 'values') else []
            print(f"{spaces}{field} IN {list(values)}")
        
        elif hasattr(filter_expr, 'numeric_filter') and filter_expr.numeric_filter:
            operation = filter_expr.numeric_filter.operation.name if hasattr(filter_expr.numeric_filter, 'operation') else 'UNKNOWN'
            # Try different value field names
            value = 'N/A'
            if hasattr(filter_expr.numeric_filter, 'value'):
                if hasattr(filter_expr.numeric_filter.value, 'int64_value'):
                    value = filter_expr.numeric_filter.value.int64_value
                elif hasattr(filter_expr.numeric_filter.value, 'double_value'):
                    value = filter_expr.numeric_filter.value.double_value
            print(f"{spaces}{field} {operation} {value}")
        
        else:
            # Fallback: just print what we can see
            print(f"{spaces}{field} [filter type unknown]")

def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(
        description='Export GA4 marketing channel groups to CSV and JSON',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s 123456789
  %(prog)s 123456789 --output-prefix client-name
        '''
    )
    parser.add_argument(
        'property_id',
        help='GA4 Property ID (numeric only, without "properties/" prefix)'
    )
    parser.add_argument(
        '--output-prefix',
        default='channel_groups',
        help='Prefix for output files (default: channel_groups)'
    )
    
    args = parser.parse_args()
    
    # Validate property ID is numeric
    if not args.property_id.isdigit():
        print(f"Error: Property ID must be numeric. You provided: {args.property_id}")
        print("Example: python main.py 123456789")
        sys.exit(1)
    
    # Format property name
    property_name = f"properties/{args.property_id}"
    
    # Initialize client
    credentials = get_credentials()
    client = AnalyticsAdminServiceClient(credentials=credentials)
    
    # List and display all channel groups with details
    print(f"Fetching channel groups for property {args.property_id}...")
    
    try:
        channel_groups = client.list_channel_groups(parent=property_name)
        
        # Convert to list to iterate multiple times
        channel_groups_list = list(channel_groups)
        
        if not channel_groups_list:
            print(f"No channel groups found for property {args.property_id}")
            sys.exit(0)
        
        # Display in console
        for channel_group in channel_groups_list:
            print_channel_group_details(channel_group)
        
        # Export to CSV
        csv_filename = f'{args.output_prefix}.csv'
        print(f"\n\nExporting to {csv_filename}...")
        
        with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow([
                'Channel Group Name',
                'System Defined',
                'Rule #',
                'Rule Name',
                'Rule Details'
            ])
            
            # Write data
            for channel_group in channel_groups_list:
                group_name = channel_group.display_name
                system_defined = channel_group.system_defined
                
                for i, rule in enumerate(channel_group.grouping_rule, 1):
                    # Flatten the expression to a string
                    rule_details = str(rule.expression)
                    
                    writer.writerow([
                        group_name,
                        system_defined,
                        i,
                        rule.display_name,
                        rule_details
                    ])
        
        print(f"✓ Exported to {csv_filename}")
        
        # Export to JSON
        json_filename = f'{args.output_prefix}.json'
        print(f"Exporting to {json_filename}...")
        
        all_groups = []
        for channel_group in channel_groups_list:
            group_dict = {
                'display_name': channel_group.display_name,
                'name': channel_group.name,
                'system_defined': channel_group.system_defined,
                'description': channel_group.description,
                'rules': []
            }
            
            for rule in channel_group.grouping_rule:
                group_dict['rules'].append({
                    'display_name': rule.display_name,
                    'expression': str(rule.expression)
                })
            
            all_groups.append(group_dict)
        
        with open(json_filename, 'w') as f:
            json.dump(all_groups, f, indent=2)
        
        print(f"✓ Exported to {json_filename}")
        print(f"\n✅ Successfully exported {len(channel_groups_list)} channel group(s)!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()