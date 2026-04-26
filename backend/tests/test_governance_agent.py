import pytest
from unittest.mock import MagicMock
from agents.governance_agent import GovernanceAgent, GovernanceResult


@pytest.fixture
def mock_om_client():
    """Returns a mock OpenMetadata client."""
    return MagicMock()


@pytest.fixture
def sample_table_response():
    """Simulates the OM API response for a PII-tagged table."""
    table = MagicMock()
    table.fullyQualifiedName.__root__ = "prod_service.production.public.users_financial_data"
    table.id.__root__ = "550e8400-e29b-41d4-a716-446655440000"
    tag1 = MagicMock()
    tag1.tagFQN.__root__ = "PII.Sensitive"
    table.tags = [tag1]
    table.columns = [
        MagicMock(name="user_id", dataType="INTEGER"),
        MagicMock(name="email", dataType="VARCHAR"),
        MagicMock(name="account_balance", dataType="FLOAT"),
    ]
    return table


def test_detects_pii_tags(mock_om_client, sample_table_response):
    """GovernanceAgent must return has_pii=True when PII.Sensitive tag is present."""
    mock_om_client.get_by_name.return_value = sample_table_response

    agent = GovernanceAgent(client=mock_om_client)
    result: GovernanceResult = agent.analyze("production.public.users_financial_data")

    assert result.has_pii is True
    assert "PII.Sensitive" in result.pii_tags


def test_no_pii_when_tags_absent(mock_om_client):
    """GovernanceAgent must return has_pii=False for a table with no PII tags."""
    clean_table = MagicMock()
    clean_table.tags = []
    clean_table.fullyQualifiedName.__root__ = "prod_service.production.public.product_catalog"
    mock_om_client.get_by_name.return_value = clean_table

    agent = GovernanceAgent(client=mock_om_client)
    result = agent.analyze("production.public.product_catalog")

    assert result.has_pii is False
    assert result.pii_tags == []


def test_raises_on_table_not_found(mock_om_client):
    """GovernanceAgent must raise ValueError when the table FQN doesn't exist."""
    mock_om_client.get_by_name.return_value = None

    agent = GovernanceAgent(client=mock_om_client)
    with pytest.raises(ValueError, match="Table not found"):
        agent.analyze("nonexistent.table")


def test_extracts_column_schema(mock_om_client, sample_table_response):
    """GovernanceAgent must return a list of column names from the table schema."""
    mock_om_client.get_by_name.return_value = sample_table_response

    agent = GovernanceAgent(client=mock_om_client)
    result = agent.analyze("production.public.users_financial_data")

    assert "email" in result.column_names
    assert "user_id" in result.column_names
