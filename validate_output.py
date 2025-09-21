#!/usr/bin/env python3
"""
Validation script for the final referral report.
This script performs basic validation checks on the final_report.csv file.
"""

import pandas as pd
import sys

def validate_final_report():
    """Validate the final report for data quality and completeness"""
    
    print("=== FINAL REPORT VALIDATION ===")
    
    try:
        # Load the final report
        df = pd.read_csv('final_report.csv')
        print(f"✓ Successfully loaded final_report.csv")
        print(f"✓ Dataset shape: {df.shape}")
        
        # Check required columns
        required_columns = [
            'referral_id', 'referrer_id', 'referee_id', 'referral_source',
            'is_business_logic_valid', 'referral_source_category'
        ]
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            print(f"✗ Missing required columns: {missing_columns}")
            return False
        else:
            print(f"✓ All required columns present")
        
        # Check data types
        print(f"✓ Data types check:")
        print(f"  - referral_id: {df['referral_id'].dtype}")
        print(f"  - is_business_logic_valid: {df['is_business_logic_valid'].dtype}")
        print(f"  - referral_source_category: {df['referral_source_category'].dtype}")
        
        # Check for null values in key fields
        key_fields = ['referral_id', 'referrer_id', 'referee_id', 'referral_source']
        for field in key_fields:
            null_count = df[field].isnull().sum()
            if null_count > 0:
                print(f"⚠ Warning: {null_count} null values in {field}")
            else:
                print(f"✓ No null values in {field}")
        
        # Check business logic validation
        valid_count = df['is_business_logic_valid'].sum()
        total_count = len(df)
        invalid_count = total_count - valid_count
        
        print(f"✓ Business logic validation:")
        print(f"  - Valid referrals: {valid_count} ({valid_count/total_count:.1%})")
        print(f"  - Invalid referrals: {invalid_count} ({invalid_count/total_count:.1%})")
        
        # Check referral sources
        print(f"✓ Referral sources distribution:")
        source_counts = df['referral_source'].value_counts()
        for source, count in source_counts.items():
            print(f"  - {source}: {count} ({count/total_count:.1%})")
        
        # Check referral source categories
        print(f"✓ Referral source categories distribution:")
        category_counts = df['referral_source_category'].value_counts()
        for category, count in category_counts.items():
            print(f"  - {category}: {count} ({count/total_count:.1%})")
        
        # Check for duplicate referral IDs
        duplicate_ids = df['referral_id'].duplicated().sum()
        if duplicate_ids > 0:
            print(f"⚠ Warning: {duplicate_ids} duplicate referral IDs found")
        else:
            print(f"✓ No duplicate referral IDs")
        
        # Check timezone conversion
        timezone_columns = ['referral_at', 'updated_at', 'created_at', 'transaction_at']
        for col in timezone_columns:
            if col in df.columns:
                # Check if timestamps contain timezone info
                sample_value = df[col].dropna().iloc[0] if not df[col].dropna().empty else None
                if sample_value and '+07:00' in str(sample_value):
                    print(f"✓ {col} appears to be timezone-converted")
                else:
                    print(f"⚠ Warning: {col} may not be timezone-converted")
        
        print(f"\n=== VALIDATION COMPLETE ===")
        print(f"✓ Final report validation passed successfully!")
        return True
        
    except FileNotFoundError:
        print(f"✗ Error: final_report.csv not found")
        print(f"  Please run complete_join_and_processing.py first")
        return False
    except Exception as e:
        print(f"✗ Error during validation: {str(e)}")
        return False

if __name__ == "__main__":
    success = validate_final_report()
    sys.exit(0 if success else 1)
