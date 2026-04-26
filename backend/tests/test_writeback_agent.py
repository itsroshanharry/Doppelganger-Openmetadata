import pytest
import pandas as pd
from unittest.mock import MagicMock, patch
from agents.writeback_agent import WriteBackAgent


@pytest.fixture
def synthetic_df():
    return pd.DataFrame({
        "user_id": [101, 102, 103],
        "age": [29, 41, 35],
        "account_balance": [2000.0, 4500.0, 750.0],
    })


def test_writes_to_correct_schema(synthetic_df):
    """WriteBackAgent must write to sandbox schema, not production."""
    with patch("agents.writeback_agent.create_engine") as mock_engine:
        mock_conn = MagicMock()
        mock_engine.return_value.connect.return_value.__enter__.return_value = mock_conn
        
        agent = WriteBackAgent(conn_string="postgresql+psycopg2://user:pass@localhost/db")
        table_name = agent.write(
            df=synthetic_df,
            source_table_fqn="production.public.users_financial_data",
        )

        assert table_name.startswith("sandbox.")
        assert "synthetic" in table_name


def test_returns_fully_qualified_sandbox_table_name(synthetic_df):
    """WriteBackAgent must return the full sandbox table name for OM registration."""
    with patch("pandas.DataFrame.to_sql") as mock_to_sql:
        agent = WriteBackAgent(conn_string="postgresql+psycopg2://user:pass@localhost/db")
        result = agent.write(
            df=synthetic_df,
            source_table_fqn="production.public.users_financial_data",
        )
        assert result == "sandbox.users_financial_data_synthetic"
