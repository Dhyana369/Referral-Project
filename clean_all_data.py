import pandas as pd

# Load all files
user_referrals = pd.read_csv('user_referrals.csv')
referral_rewards = pd.read_csv('referral_rewards.csv')
lead_log = pd.read_csv('lead_log.csv')
user_referral_statuses = pd.read_csv('user_referral_statuses.csv')
paid_transactions = pd.read_csv('paid_transactions.csv')
user_referral_logs = pd.read_csv('user_referral_logs.csv')
user_logs = pd.read_csv('user_logs.csv')

# Clean user_referrals
user_referrals = user_referrals.dropna(subset=['referral_id'])
user_referrals['referral_at'] = pd.to_datetime(user_referrals['referral_at'], errors='coerce')
user_referrals['referee_name'] = user_referrals['referee_name'].fillna('').str.title()
user_referrals['referee_phone'] = user_referrals['referee_phone'].fillna('')
user_referrals['referral_source'] = user_referrals['referral_source'].fillna('').str.title()

# Clean referral_rewards
referral_rewards = referral_rewards.dropna(subset=['id'])
referral_rewards['reward_value'] = pd.to_numeric(referral_rewards['reward_value'], errors='coerce').fillna(0)

# Clean lead_log
lead_log['source_category'] = lead_log['source_category'].fillna('').str.title()
lead_log['preferred_location'] = lead_log['preferred_location'].fillna('')
lead_log['timezone_location'] = lead_log['timezone_location'].fillna('')
lead_log['created_at'] = pd.to_datetime(lead_log['created_at'], errors='coerce')

# Clean user_referral_statuses
user_referral_statuses['description'] = user_referral_statuses['description'].fillna('').str.title()

# Clean paid_transactions
paid_transactions = paid_transactions.dropna(subset=['transaction_id'])
paid_transactions['transaction_status'] = paid_transactions['transaction_status'].fillna('').str.upper()
paid_transactions['transaction_at'] = pd.to_datetime(paid_transactions['transaction_at'], errors='coerce')
paid_transactions['transaction_location'] = paid_transactions['transaction_location'].fillna('')
paid_transactions['timezone_transaction'] = paid_transactions['timezone_transaction'].fillna('')
paid_transactions['transaction_type'] = paid_transactions['transaction_type'].fillna('').str.upper()

# Clean user_referral_logs
user_referral_logs['created_at'] = pd.to_datetime(user_referral_logs['created_at'], errors='coerce')
user_referral_logs['is_reward_granted'] = user_referral_logs['is_reward_granted'].fillna(False)

# Clean user_logs
user_logs = user_logs.dropna(subset=['id'])
user_logs['name'] = user_logs['name'].fillna('').str.title()
user_logs['phone_number'] = user_logs['phone_number'].fillna('')
user_logs['homeclub'] = user_logs['homeclub'].fillna('')
user_logs['timezone_homeclub'] = user_logs['timezone_homeclub'].fillna('')
user_logs['membership_expired_date'] = pd.to_datetime(user_logs['membership_expired_date'], errors='coerce')
user_logs['is_deleted'] = user_logs['is_deleted'].fillna(False).astype(bool)

# Save cleaned files
user_referrals.to_csv('cleaned_user_referrals.csv', index=False)
referral_rewards.to_csv('cleaned_referral_rewards.csv', index=False)
lead_log.to_csv('cleaned_lead_log.csv', index=False)
user_referral_statuses.to_csv('cleaned_user_referral_statuses.csv', index=False)
paid_transactions.to_csv('cleaned_paid_transactions.csv', index=False)
user_referral_logs.to_csv('cleaned_user_referral_logs.csv', index=False)
user_logs.to_csv('cleaned_user_logs.csv', index=False)

print("All files cleaned and saved as cleaned_*.csv")
