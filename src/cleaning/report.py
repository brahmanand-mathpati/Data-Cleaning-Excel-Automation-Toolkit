"""Turn the cleaning run's stats into a human-readable report table."""

import pandas as pd


def build_report(stats: dict) -> pd.DataFrame:
    """stats is an ordered dict of {metric_label: value} collected during cleaning."""
    return pd.DataFrame(
        {"Metric": list(stats.keys()), "Value": list(stats.values())}
    )
