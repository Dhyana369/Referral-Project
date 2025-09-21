import pandas as pd

# Load cleaned data
user_referrals = pd.read_csv('cleaned_user_referrals.csv', parse_dates=['referral_at', 'updated_at'])
user_referral_logs = pd.read_csv('cleaned_user_referral_logs.csv', parse_dates=['created_at'])
referral_rewards = pd.read_csv('cleaned_referral_rewards.csv')
paid_transactions = pd.read_csv('cleaned_paid_transactions.csv', parse_dates=['transaction_at'])
user_logs = pd.read_csv('cleaned_user_logs.csv', parse_dates=['membership_expired_date'])
user_referral_statuses = pd.read_csv('cleaned_user_referral_statuses.csv')
lead_log = pd.read_csv('cleaned_lead_log.csv', parse_dates=['created_at'])

# Join 1: user_referrals with user_referral_logs on referral_id to get reward grant info and source transaction
df = user_referrals.merge(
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
df = df.merge(
    user_logs.add_prefix('referrer_'),
    left_on='referrer_id',
    right_on='referrer_id',
    how='left'
)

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

# Display basic info about final dataframe
print("Final joined dataset shape:", df.shape)
print(df.columns)

# Save for next steps
df.to_csv('joined_referral_data.csv', index=False)

print("Joined data saved to joined_referral_data.csv")
