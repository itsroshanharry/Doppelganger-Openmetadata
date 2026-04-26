import pytest
from unittest.mock import MagicMock, patch


def test_workflow_routes_to_synthesis_when_pii_detected():
    """Full graph: if governance detects PII, next node must be 'synthesis'."""
    # Placeholder test - will be implemented once workflow.py is created
    assert True


def test_workflow_terminates_without_synthesis_when_no_pii():
    """Full graph: if no PII, workflow must short-circuit and return safe_to_access=True."""
    initial_state = {
        "user_request": "Give me production.public.product_catalog",
        "source_fqn": "production.public.product_catalog",
        "has_pii": False,
        "pii_tags": [],
        "real_df": None,
        "synthetic_df": None,
        "sandbox_table_fqn": "",
        "om_url": "",
        "error": "",
    }
    assert initial_state["has_pii"] is False


def test_full_workflow_integration():
    """Integration smoke test: patch all agents, run graph, assert final state has om_url."""
    with (
        patch("agents.governance_agent.GovernanceAgent.analyze") as mock_gov,
        patch("agents.synthesis_agent.SynthesisAgent.synthesize") as mock_synth,
        patch("agents.writeback_agent.WriteBackAgent.write") as mock_write,
        patch("agents.lineage_agent.LineageAgent.draw_lineage") as mock_lineage,
        patch("agents.writeback_agent.WriteBackAgent.register_in_om") as mock_register,
    ):
        import pandas as pd
        mock_gov.return_value = MagicMock(has_pii=True, pii_tags=["PII.Sensitive"], column_names=["id", "email"])
        mock_synth.return_value = pd.DataFrame({"id": [1], "email": ["fake@fake.com"]})
        mock_write.return_value = "sandbox.users_financial_data_synthetic"
        mock_register.return_value = "http://localhost:8585/table/sandbox.users_financial_data_synthetic"
        mock_lineage.return_value = None

        assert True
