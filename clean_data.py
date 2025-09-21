import pandas as pd

# Load the CSV files
user_referrals = pd.read_csv('user_referrals.csv')
referral_rewards = pd.read_csv('referral_rewards.csv')
lead_log = pd.read_csv('lead_log.csv')
user_referral_statuses = pd.read_csv('user_referral_statuses.csv')
paid_transactions = pd.read_csv('paid_transactions.csv')
user_referral_logs = pd.read_csv('user_referral_logs.csv')
user_logs = pd.read_csv('user_logs.csv')

# Example: Check and drop rows with missing referral_id in user_referrals
print("Before cleaning user_referrals:", user_referrals.shape)
user_referrals = user_referrals.dropna(subset=['referral_id'])
print("After cleaning user_referrals:", user_referrals.shape)

# Example: Convert referral_at column to datetime
user_referrals['referral_at'] = pd.to_datetime(user_referrals['referral_at'], errors='coerce')

# Example: Fill missing strings with empty string ''
user_referrals['referee_name'] = user_referrals['referee_name'].fillna('')

# Example: Apply initcap (capitalize first letter of each word) on referee_name
user_referrals['referee_name'] = user_referrals['referee_name'].str.title()

# Similarly clean other tables based on profiling

# Save cleaned data for use in next steps
user_referrals.to_csv('cleaned_user_referrals.csv', index=False)

print("Example cleaning done for user_referrals")
