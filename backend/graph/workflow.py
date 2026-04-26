from langgraph.graph import StateGraph, END
from graph.state import DoppelgangerState
from agents.governance_agent import GovernanceAgent
from agents.synthesis_agent import SynthesisAgent
from agents.writeback_agent import WriteBackAgent
from agents.lineage_agent import LineageAgent
from agents import get_om_client
import pandas as pd
from sqlalchemy import create_engine
import os


def governance_node(state: DoppelgangerState) -> DoppelgangerState:
    """Check if table has PII tags."""
    import logging
    logger = logging.getLogger("uvicorn")
    
    logger.info(f"🔍 Governance: Analyzing {state['source_fqn']}")
    
    try:
        om_client = get_om_client()
        logger.info("   ✓ OpenMetadata client initialized")
        
        agent = GovernanceAgent(client=om_client)
        result = agent.analyze(state["source_fqn"])
        
        logger.info(f"   ✓ Analysis complete:")
        logger.info(f"      Has PII: {result.has_pii}")
        logger.info(f"      PII Tags: {result.pii_tags}")
        logger.info(f"      Columns: {len(result.column_names)} columns")
        
        state["has_pii"] = result.has_pii
        state["pii_tags"] = result.pii_tags
        state["column_names"] = result.column_names
        
    except Exception as e:
        logger.error(f"   ✗ Governance error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        state["error"] = str(e)
    
    return state


def synthesis_node(state: DoppelgangerState) -> DoppelgangerState:
    """Generate synthetic data."""
    import logging
    logger = logging.getLogger("uvicorn")
    
    row_count = state.get("row_count", 1000)
    logger.info(f"🔬 Synthesis: Generating {row_count} synthetic rows")
    
    # FIX: Use future=True for SQLAlchemy 1.4 + Pandas 2.2.3 compatibility
    engine = create_engine(os.getenv("POSTGRES_CONN"), future=True)
    
    # Extract schema.table from FQN (format: service.db.schema.table)
    fqn_parts = state['source_fqn'].split('.')
    if len(fqn_parts) >= 4:
        schema_name = fqn_parts[-2]
        table_name = fqn_parts[-1]
        query = f"SELECT * FROM {schema_name}.{table_name} LIMIT 1000"
    else:
        # Fallback to production schema
        query = f"SELECT * FROM production.users_financial_data LIMIT 1000"
    
    # FIX: For read_sql_query, still need conn.connection (raw DBAPI)
    with engine.connect() as conn:
        real_df = pd.read_sql_query(query, conn.connection)
    
    logger.info(f"   ✓ Loaded {len(real_df)} real rows")
    
    pii_columns = {
        "email": "email",
        "phone": "phone_number",
        "full_name": "name"
    }
    
    agent = SynthesisAgent(pii_columns=pii_columns)
    synthetic_df = agent.synthesize(real_df, num_rows=row_count)
    
    logger.info(f"   ✓ Generated {len(synthetic_df)} synthetic rows")
    
    state["real_df"] = real_df
    state["synthetic_df"] = synthetic_df
    return state


def writeback_node(state: DoppelgangerState) -> DoppelgangerState:
    """Write synthetic data to sandbox and register in OpenMetadata."""
    om_client = get_om_client()
    agent = WriteBackAgent(om_client=om_client)
    
    sandbox_table = agent.write(state["synthetic_df"], state["source_fqn"])
    
    # Use the correct sandbox schema FQN from environment or construct it
    sandbox_schema_fqn = os.getenv("OM_SANDBOX_SCHEMA_FQN", "doppelganger_postgres.doppel_db.sandbox")
    
    # register_in_om now returns (om_url, table_fqn)
    om_url, table_fqn = agent.register_in_om(
        df=state["synthetic_df"],
        sandbox_table_name=sandbox_table.split(".")[-1],
        sandbox_schema_fqn=sandbox_schema_fqn
    )
    
    state["sandbox_table_fqn"] = table_fqn  # Use the FQN from OpenMetadata
    state["om_url"] = om_url
    return state


def lineage_node(state: DoppelgangerState) -> DoppelgangerState:
    """Draw lineage between source and synthetic tables."""
    om_client = get_om_client()
    agent = LineageAgent(client=om_client)
    agent.draw_lineage(state["source_fqn"], state["sandbox_table_fqn"])
    return state


def should_synthesize(state: DoppelgangerState) -> str:
    """Router: decide if synthesis is needed."""
    return "synthesis" if state["has_pii"] else END


def build_doppelganger_graph() -> StateGraph:
    """Build and compile the LangGraph workflow."""
    workflow = StateGraph(DoppelgangerState)
    
    workflow.add_node("governance", governance_node)
    workflow.add_node("synthesis", synthesis_node)
    workflow.add_node("writeback", writeback_node)
    workflow.add_node("lineage", lineage_node)
    
    workflow.set_entry_point("governance")
    workflow.add_conditional_edges("governance", should_synthesize)
    workflow.add_edge("synthesis", "writeback")
    workflow.add_edge("writeback", "lineage")
    workflow.add_edge("lineage", END)
    
    return workflow.compile()
