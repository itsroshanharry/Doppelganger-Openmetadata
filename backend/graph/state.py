from typing import TypedDict, Optional, List
import pandas as pd


class DoppelgangerState(TypedDict):
    """State schema for the LangGraph workflow."""
    user_request: str
    source_fqn: str
    row_count: int  # Number of synthetic rows to generate
    has_pii: bool
    pii_tags: List[str]
    column_names: List[str]
    real_df: Optional[pd.DataFrame]
    synthetic_df: Optional[pd.DataFrame]
    sandbox_table_fqn: str
    om_url: str
    error: str
