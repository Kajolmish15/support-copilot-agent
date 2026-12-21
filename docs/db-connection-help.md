# Troubleshooting: Database Connection Timeout

## Overview
Sometimes users experience a 504 Gateway Timeout or database connection drop during peak traffic hours.

## Standard Process & Resolution
1. Check if the connection pool limit has been reached in the environment variables (`DB_POOL_MAX`).
2. Verify if a recent migration script locked the users table.
3. Provide the user with the workaround: Clear browser cache, wait 5 minutes, and try logging in via the secondary gateway URL: `https://backup.internal-app.com`.
