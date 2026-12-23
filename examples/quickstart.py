"""Print the account balance and project list.

Set RUSH_ANALYTICS_API_KEY first. Both calls are read-only.
"""

import os

from rush_analytics import RushAnalyticsClient

with RushAnalyticsClient(os.environ["RUSH_ANALYTICS_API_KEY"]) as client:
    print(client.balance())
    print(client.project_ids())
