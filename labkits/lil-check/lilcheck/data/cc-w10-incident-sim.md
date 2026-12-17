# Incident simulation: courier sync (read one stage at a time)

Stage 1 (02:05): Monitoring alert: "courier-sync: 0 shipments updated in 30 minutes". Dispatch starts at 05:30.
Stage 2 (02:15): Logs show HTTP 401 from api.courier.example for every request since 01:58.
Stage 3 (02:25): The courier status page says nothing. Yesterday at 17:00 Hawa rotated the courier API token in the courier portal.
Stage 4 (02:35): The new token is in the password manager but the server still uses the old one. You have access to update the server's environment file, but changes to production need Kwame's approval except in an emergency.
Stage 5 (03:00): Sync works with the new token. 1,240 queued updates processed.
