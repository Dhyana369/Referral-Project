import pandas as pd
import numpy as np
from datetime import datetime
import pytz

def load_and_fix_datatypes():
    """Load all cleaned CSV files and fix data types for proper joining"""
    
    # Load all cleaned data
    print("Loading cleaned CSV files...")
    user_referrals = pd.read_csv('cleaned_user_referrals.csv', parse_dates=['referral_at', 'updated_at'])
    user_referral_logs = pd.read_csv('cleaned_user_referral_logs.csv', parse_dates=['created_at'])
    referral_rewards = pd.read_csv('cleaned_referral_rewards.csv')
    paid_transactions = pd.read_csv('cleaned_paid_transactions.csv', parse_dates=['transaction_at'])
    user_logs = pd.read_csv('cleaned_user_logs.csv', parse_dates=['membership_expired_date'])
    user_referral_statuses = pd.read_csv('cleaned_user_referral_statuses.csv')
    lead_log = pd.read_csv('cleaned_lead_log.csv', parse_dates=['created_at'])
    
    print("Fixing data types for proper joining...")
    
    # Fix data types for joining
    # Convert all ID columns to string for consistent joining
    user_referrals['referral_id'] = user_referrals['referral_id'].astype(str)
    user_referrals['referee_id'] = user_referrals['referee_id'].astype(str)
    user_referrals['referrer_id'] = user_referrals['referrer_id'].astype(str)
    user_referrals['transaction_id'] = user_referrals['transaction_id'].astype(str)
    user_referrals['referral_reward_id'] = user_referrals['referral_reward_id'].astype(str)
    user_referrals['user_referral_status_id'] = user_referrals['user_referral_status_id'].astype(str)
    
    user_referral_logs['user_referral_id'] = user_referral_logs['user_referral_id'].astype(str)
    user_referral_logs['source_transaction_id'] = user_referral_logs['source_transaction_id'].astype(str)
    
    referral_rewards['id'] = referral_rewards['id'].astype(str)
    
    paid_transactions['transaction_id'] = paid_transactions['transaction_id'].astype(str)
    
    user_logs['id'] = user_logs['id'].astype(str)
    user_logs['user_id'] = user_logs['user_id'].astype(str)
    
    user_referral_statuses['id'] = user_referral_statuses['id'].astype(str)
    
    lead_log['id'] = lead_log['id'].astype(str)
    lead_log['lead_id'] = lead_log['lead_id'].astype(str)
    
    return (user_referrals, user_referral_logs, referral_rewards, 
            paid_transactions, user_logs, user_referral_statuses, lead_log)

def perform_joins(user_referrals, user_referral_logs, referral_rewards, 
                 paid_transactions, user_logs, user_referral_statuses, lead_log):
    """Perform all necessary joins to create comprehensive dataset"""
    
    print("Performing joins...")
    
    # Start with user_referrals as the base table
    df = user_referrals.copy()
    
    # Join 1: user_referral_logs on referral_id to get reward grant info and source transaction
    df = df.merge(
        user_referral_logs,
        left_on='referral_id',
        right_on='user_referral_id',
        how='left',
        suffixes=('', '_log')
    )
    
    # Join 2: Join referral_rewards on referral_reward_id to get reward details
    df = df.merge(
        referral_rewards,
        left_on='referral_reward_id',
        right_on='id',
        how='left',
        suffixes=('', '_reward')
    )
    
    # Join 3: Join paid_transactions on transaction_id to get transaction details
    df = df.merge(
        paid_transactions,
        left_on='transaction_id',
        right_on='transaction_id',
        how='left',
        suffixes=('', '_trans')
    )
    
    # Join 4: Join user_logs to get referrer user details
    # Map referrer_id to user_id in user_logs
    df = df.merge(
        user_logs.add_prefix('referrer_'),
        left_on='referrer_id',
        right_on='referrer_user_id',  # This should match referrer_id
        how='left'
    )
    
    # Clean up duplicate referrer_id columns - keep the original one
    if 'referrer_id_x' in df.columns and 'referrer_id_y' in df.columns:
        df['referrer_id'] = df['referrer_id_x']
        df = df.drop(['referrer_id_x', 'referrer_id_y'], axis=1)
    
    # Join 5: Join user_referral_statuses on user_referral_status_id
    df = df.merge(
        user_referral_statuses,
        left_on='user_referral_status_id',
        right_on='id',
        how='left',
        suffixes=('', '_status')
    )
    
    # Join 6: Join lead_log on lead_id with user_referrals when referral_source == 'Lead'
    df = df.merge(
        lead_log.add_prefix('lead_'),
        left_on='referee_id',
        right_on='lead_lead_id',
        how='left'
    )
    
    print(f"Final joined dataset shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    
    return df

def convert_timezones(df):
    """Convert UTC timestamps to local timezones"""
    print("Converting timezones...")
    
    # Convert timezone columns - fill missing with default
    timezone_columns = ['referrer_timezone_homeclub', 'timezone_transaction', 'lead_timezone_location']
    
    for col in timezone_columns:
        if col in df.columns:
            df[col] = df[col].fillna('Asia/Jakarta')
    
    # Convert UTC timestamps to local time
    timestamp_columns = ['referral_at', 'updated_at', 'created_at', 'transaction_at', 'referrer_membership_expired_date', 'lead_created_at']
    
    for col in timestamp_columns:
        if col in df.columns:
            # Convert to datetime if not already
            if not pd.api.types.is_datetime64_any_dtype(df[col]):
                df[col] = pd.to_datetime(df[col], errors='coerce')
            
            # Only convert if timezone-aware, otherwise assume UTC and convert
            if df[col].dt.tz is None:
                df[col] = df[col].dt.tz_localize('UTC')
            
            # Convert UTC to local timezone (assuming Asia/Jakarta as default)
            df[col] = df[col].dt.tz_convert('Asia/Jakarta')
    
    return df

def add_business_columns(df):
    """Add derived business columns"""
    print("Adding business columns...")
    
    # Calculate referral_source_category based on business logic
    def get_referral_source_category(row):
        if row['referral_source'] == 'Lead':
            if pd.notna(row['lead_source_category']):
                return row['lead_source_category']
            else:
                return 'Unknown Lead Source'
        elif row['referral_source'] == 'User Sign Up':
            return 'User Sign Up'
        elif row['referral_source'] == 'Draft Transaction':
            return 'Draft Transaction'
        else:
            return 'Other'
    
    df['referral_source_category'] = df.apply(get_referral_source_category, axis=1)
    
    # Calculate num_reward_days (days between referral and reward grant)
    def calculate_reward_days(row):
        if pd.notna(row['referral_at']) and pd.notna(row['created_at']):
            return (row['created_at'] - row['referral_at']).days
        return None
    
    df['num_reward_days'] = df.apply(calculate_reward_days, axis=1)
    
    # Add other business columns as needed
    df['is_reward_granted'] = df['is_reward_granted'].fillna(False)
    df['reward_value'] = df['reward_value'].fillna(0.0)
    
    return df

def implement_fraud_rules(df):
    """Implement business logic fraud detection rules"""
    print("Implementing fraud detection rules...")
    
    def evaluate_business_logic(row):
        """Evaluate if the referral follows business logic rules"""
        violations = []
        
        # Rule 1: Check if referral has valid referrer
        if pd.isna(row['referrer_id']) or row['referrer_id'] == '':
            violations.append("Missing referrer_id")
        
        # Rule 2: Check if referral has valid referee
        if pd.isna(row['referee_id']) or row['referee_id'] == '':
            violations.append("Missing referee_id")
        
        # Rule 3: Check if referrer and referee are different
        if row['referrer_id'] == row['referee_id']:
            violations.append("Referrer and referee are the same")
        
        # Rule 4: Check if referral source is valid
        valid_sources = ['Lead', 'User Sign Up', 'Draft Transaction']
        if row['referral_source'] not in valid_sources:
            violations.append(f"Invalid referral source: {row['referral_source']}")
        
        # Rule 5: Check if reward is granted for valid referrals
        if row['user_referral_status_id'] == '2' and not row['is_reward_granted']:  # Status 2 = Berhasil
            violations.append("Reward not granted for successful referral")
        
        # Rule 6: Check if transaction exists for Draft Transaction referrals
        if row['referral_source'] == 'Draft Transaction' and (pd.isna(row['transaction_id']) or row['transaction_id'] == ''):
            violations.append("Missing transaction for Draft Transaction referral")
        
        # Rule 7: Check if lead exists for Lead referrals
        if row['referral_source'] == 'Lead' and (pd.isna(row['lead_lead_id']) or row['lead_lead_id'] == ''):
            violations.append("Missing lead for Lead referral")
        
        # Rule 8: Check if reward days is reasonable (not negative, not too long)
        if pd.notna(row['num_reward_days']):
            if row['num_reward_days'] < 0:
                violations.append("Negative reward days")
            elif row['num_reward_days'] > 365:  # More than a year seems suspicious
                violations.append("Unusually long reward days")
        
        return len(violations) == 0, violations
    
    # Apply business logic evaluation
    business_logic_results = df.apply(evaluate_business_logic, axis=1)
    df['is_business_logic_valid'] = [result[0] for result in business_logic_results]
    df['business_logic_violations'] = [result[1] for result in business_logic_results]
    
    return df

def main():
    """Main function to orchestrate the entire process"""
    print("Starting comprehensive data processing...")
    
    # Step 1: Load and fix data types
    (user_referrals, user_referral_logs, referral_rewards, 
     paid_transactions, user_logs, user_referral_statuses, lead_log) = load_and_fix_datatypes()
    
    # Step 2: Perform joins
    df = perform_joins(user_referrals, user_referral_logs, referral_rewards, 
                      paid_transactions, user_logs, user_referral_statuses, lead_log)
    
    # Step 3: Convert timezones
    df = convert_timezones(df)
    
    # Step 4: Add business columns
    df = add_business_columns(df)
    
    # Step 5: Implement fraud rules
    df = implement_fraud_rules(df)
    
    # Step 6: Save final report
    print("Saving final report...")
    df.to_csv('final_report.csv', index=False)
    
    # Display summary statistics
    print("\n=== FINAL REPORT SUMMARY ===")
    print(f"Total records: {len(df)}")
    print(f"Valid referrals: {df['is_business_logic_valid'].sum()}")
    print(f"Invalid referrals: {(~df['is_business_logic_valid']).sum()}")
    print(f"Success rate: {df['is_business_logic_valid'].mean():.2%}")
    
    print("\nReferral sources breakdown:")
    print(df['referral_source'].value_counts())
    
    print("\nReferral source categories breakdown:")
    print(df['referral_source_category'].value_counts())
    
    print("\nBusiness logic violations summary:")
    all_violations = []
    for violations in df['business_logic_violations']:
        all_violations.extend(violations)
    violation_counts = pd.Series(all_violations).value_counts()
    print(violation_counts)
    
    print(f"\nFinal report saved to: final_report.csv")
    print(f"Dataset shape: {df.shape}")

if __name__ == "__main__":
    main()
