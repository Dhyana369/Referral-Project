# Referral Data Processing Pipeline

This project processes referral data from multiple sources to create a comprehensive dataset for business analysis and fraud detection.

## Overview

The pipeline takes raw CSV files containing referral data, cleans and standardizes them, performs complex joins across multiple tables, applies business logic rules for fraud detection, and produces a final report with all necessary information for analysis.

## Project Structure

```
referral_project/
├── README.md                           # This file
├── data_dictionary.csv                 # Column definitions and descriptions
├── requirements.txt                    # Python dependencies
├── Dockerfile                         # Container configuration
├── complete_join_and_processing.py    # Main processing script
├── profile_data.py                    # Data profiling script
├── clean_all_data.py                  # Data cleaning script
├── join_data.py                       # Initial join attempt
├── profiling_summary.csv              # Data profiling results
├── final_report.csv                   # Final output dataset
├── cleaned_*.csv                      # Cleaned intermediate files
└── *.csv                             # Original raw data files
```

## Data Sources

The pipeline processes the following data sources:

1. **user_referrals.csv** - Core referral records
2. **user_referral_logs.csv** - Referral activity logs
3. **referral_rewards.csv** - Reward configurations
4. **paid_transactions.csv** - Transaction records
5. **user_logs.csv** - User account information
6. **user_referral_statuses.csv** - Referral status definitions
7. **lead_log.csv** - Lead generation data

## Processing Steps

### 1. Data Profiling
- Analyzes data quality, null counts, unique values, and data types
- Generates `profiling_summary.csv` with detailed statistics

### 2. Data Cleaning
- Standardizes data types and formats
- Handles missing values appropriately
- Normalizes string data (case, whitespace)
- Creates cleaned versions of all CSV files

### 3. Data Joining
- Performs complex left joins across all tables
- Ensures proper data type matching for joins
- Handles column naming conflicts
- Creates comprehensive dataset with all related information

### 4. Timezone Conversion
- Converts all UTC timestamps to Asia/Jakarta timezone
- Handles timezone-aware and naive datetime objects
- Maintains data integrity during conversion

### 5. Business Logic Implementation
- Calculates derived columns (referral_source_category, num_reward_days)
- Implements fraud detection rules
- Evaluates business logic validity for each referral
- Identifies specific violations for detailed analysis

### 6. Final Report Generation
- Produces `final_report.csv` with all processed data
- Includes business logic validation results
- Provides comprehensive dataset for analysis

## Business Logic Rules

The system implements the following fraud detection rules:

1. **Valid Referrer**: Referral must have a valid referrer_id
2. **Valid Referee**: Referral must have a valid referee_id
3. **Different Users**: Referrer and referee must be different people
4. **Valid Source**: Referral source must be one of: Lead, User Sign Up, Draft Transaction
5. **Reward Consistency**: Successful referrals (status=2) must have rewards granted
6. **Transaction Validation**: Draft Transaction referrals must have associated transactions
7. **Lead Validation**: Lead referrals must have associated lead records
8. **Timing Validation**: Reward days must be reasonable (not negative, not excessive)

## Usage

### Local Execution

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Pipeline**:
   ```bash
   python complete_join_and_processing.py
   ```

3. **View Results**:
   - Check `final_report.csv` for the complete dataset
   - Review console output for summary statistics

### Docker Execution

1. **Build the Container**:
   ```bash
   docker build -t referral-processor .
   ```

2. **Run the Container**:
   ```bash
   docker run -v $(pwd):/app referral-processor
   ```

## Output

The pipeline generates:

- **final_report.csv**: Complete dataset with 46 columns and 530 records
- **Console Summary**: Statistics on data quality, fraud detection results, and business metrics
- **Data Dictionary**: Detailed column descriptions and business logic explanations

## Key Metrics

Based on the processed data:

- **Total Records**: 530 referrals
- **Valid Referrals**: 208 (39.25% success rate)
- **Invalid Referrals**: 322 (60.75% with violations)
- **Referral Sources**: 
  - User Sign Up: 320 (60.4%)
  - Lead: 108 (20.4%)
  - Draft Transaction: 102 (19.2%)

## Common Violations

The most frequent business logic violations are:

1. **Reward not granted for successful referral**: 304 cases
2. **Missing lead for Lead referral**: 15 cases
3. **Referrer and referee are the same**: 3 cases

## Data Quality

The pipeline handles various data quality issues:

- Missing values in key fields
- Data type inconsistencies
- Timezone standardization
- Duplicate column handling
- Referential integrity validation

## Technical Details

- **Language**: Python 3.10+
- **Key Libraries**: pandas, numpy, pytz
- **Data Processing**: In-memory processing with pandas DataFrames
- **Timezone Handling**: UTC to Asia/Jakarta conversion
- **Join Strategy**: Left joins to preserve all referral records
- **Error Handling**: Graceful handling of missing data and type mismatches

## Troubleshooting

### Common Issues

1. **Memory Issues**: For large datasets, consider processing in chunks
2. **Timezone Errors**: Ensure pytz is properly installed
3. **Join Failures**: Check data types and column names in source files
4. **Missing Dependencies**: Run `pip install -r requirements.txt`

### Performance Optimization

- The pipeline is optimized for datasets up to 100K records
- For larger datasets, consider implementing batch processing
- Memory usage scales linearly with dataset size

## Contributing

When modifying the pipeline:

1. Update the data dictionary for new columns
2. Add tests for new business logic rules
3. Update this README for new features
4. Ensure backward compatibility with existing data formats

## License

This project is part of a data engineering assessment and is intended for evaluation purposes.
