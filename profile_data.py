import pandas as pd

csv_files = [
    'user_referrals.csv',
    'referral_rewards.csv',
    'lead_log.csv',
    'user_referral_statuses.csv',
    'paid_transactions.csv',
    'user_referral_logs.csv',
    'user_logs.csv'
]

results = []

for file in csv_files:
    try:
        df = pd.read_csv(file)
        for col in df.columns:
            results.append({
                'file': file,
                'column': col,
                'null_count': df[col].isnull().sum(),
                'unique_count': df[col].nunique(),
                'dtype': str(df[col].dtype)
            })
    except Exception as e:
        print(f"Could not process {file}: {e}")

profile = pd.DataFrame(results)
profile.to_csv('profiling_summary.csv', index=False)
print("Done! Open profiling_summary.csv to see the results.")
