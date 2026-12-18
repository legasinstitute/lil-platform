# DuckDB questions (S1 datasets)

1. Number of events per Event ID in lagos-dc.jsonl, top 10.
2. Distinct source IPs with more than 100 failed logons (any source), with counts.
3. All successful authentications (any source) from IPs in indicators.csv, with source, user, first time.
4. Users who authenticated successfully on more than 3 distinct hosts on 2027-05-11.
5. CloudTrail: every eventName from iam.amazonaws.com with its count and number of errors.
6. Per hour on 2027-05-11, failed and successful Windows logons (two columns).
7. Source IPs where a failure is followed by a success within 5 minutes for the same user (window function).
8. The earliest event (any source) involving 198.51.100.23 or 203.0.113.77, with its source and description.
