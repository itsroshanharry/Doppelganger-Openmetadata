import pytest
import pandas as pd
from agents.synthesis_agent import SynthesisAgent


@pytest.fixture
def sample_real_data():
    """Minimal realistic DataFrame to feed into SDV."""
    return pd.DataFrame({
        "user_id": [1, 2, 3, 4, 5],
        "age": [25, 32, 45, 28, 52],
        "account_balance": [1500.50, 3200.00, 850.75, 12000.25, 550.00],
        "country": ["IN", "US", "GB", "IN", "DE"],
        "email": ["a@b.com", "c@d.com", "e@f.com", "g@h.com", "i@j.com"],
    })


def test_synthesizer_output_shape(sample_real_data):
    """Synthesized output must have same columns as input and requested row count."""
    agent = SynthesisAgent()
    synthetic_df = agent.synthesize(real_df=sample_real_data, num_rows=100)

    assert list(synthetic_df.columns) == list(sample_real_data.columns)
    assert len(synthetic_df) == 100


def test_synthesizer_no_real_emails(sample_real_data):
    """Synthesized email column must not contain any original email values."""
    agent = SynthesisAgent(pii_columns={"email": "email"})
    synthetic_df = agent.synthesize(real_df=sample_real_data, num_rows=50)

    real_emails = set(sample_real_data["email"].tolist())
    synthetic_emails = set(synthetic_df["email"].tolist())
    assert len(real_emails.intersection(synthetic_emails)) == 0


def test_synthesizer_numeric_range(sample_real_data):
    """Synthesized numeric values must stay within a reasonable range of real data."""
    agent = SynthesisAgent()
    synthetic_df = agent.synthesize(real_df=sample_real_data, num_rows=200)

    real_min = sample_real_data["account_balance"].min()
    real_max = sample_real_data["account_balance"].max()
    assert synthetic_df["account_balance"].min() >= real_min * 0.8
    assert synthetic_df["account_balance"].max() <= real_max * 1.2


def test_raises_on_empty_dataframe():
    """SynthesisAgent must raise ValueError when passed an empty DataFrame."""
    agent = SynthesisAgent()
    with pytest.raises(ValueError, match="Cannot synthesize from empty dataset"):
        agent.synthesize(real_df=pd.DataFrame(), num_rows=100)
