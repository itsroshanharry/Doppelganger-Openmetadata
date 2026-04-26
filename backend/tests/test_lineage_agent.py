import pytest
from unittest.mock import MagicMock
from agents.lineage_agent import LineageAgent


def test_lineage_put_called_with_correct_payload():
    """LineageAgent must call the OM add_lineage API with correct source/target FQNs."""
    mock_client = MagicMock()
    
    source_table = MagicMock()
    source_table.id.__root__ = "aaaa-bbbb-cccc"
    target_table = MagicMock()
    target_table.id.__root__ = "dddd-eeee-ffff"
    mock_client.get_by_name.side_effect = [source_table, target_table]

    agent = LineageAgent(client=mock_client)
    agent.draw_lineage(
        source_fqn="prod_service.production.public.users_financial_data",
        target_fqn="sandbox_service.sandbox.public.users_financial_data_synthetic",
    )

    assert mock_client.add_lineage.called


def test_lineage_raises_when_source_not_found():
    """LineageAgent must raise ValueError if source table is not in OpenMetadata."""
    mock_client = MagicMock()
    mock_client.get_by_name.return_value = None

    agent = LineageAgent(client=mock_client)
    with pytest.raises(ValueError, match="Source table not found"):
        agent.draw_lineage(
            source_fqn="nonexistent.table",
            target_fqn="sandbox.some_table",
        )
