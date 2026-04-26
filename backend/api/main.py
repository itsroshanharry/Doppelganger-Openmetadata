from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from graph.workflow import build_doppelganger_graph
from graph.state import DoppelgangerState
import uvicorn
import asyncio
import os


app = FastAPI(title="Project Doppelgänger API", version="1.0.0")

# CORS for Angular frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],  # Angular dev server
    allow_methods=["*"],
    allow_headers=["*"],
)

# Compile graph once at startup (expensive operation)
doppelganger_graph = build_doppelganger_graph()


class CloneRequest(BaseModel):
    table_fqn: str           # e.g. "doppelganger_postgres.doppel_db.production.users_financial_data"
    user_email: str          # For audit logging
    row_count: int = 1000    # Number of synthetic rows to generate (default 1000)


class SynthesisRequest(BaseModel):
    table_fqn: str
    user_request: str = "Generate synthetic clone"


class CloneResponse(BaseModel):
    status: str
    om_url: str
    sandbox_table_fqn: str
    has_pii: bool
    pii_tags: list[str]
    error: str


@app.get("/")
def root():
    return {"message": "Project Doppelgänger - Autonomous Synthetic Data Broker"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/api/clone", response_model=CloneResponse)
async def clone_table(request: CloneRequest):
    """
    Main endpoint: receives a table FQN, runs the full Doppelgänger workflow,
    returns the OpenMetadata URL to the synthetic clone.
    
    Flow:
    1. Governance Agent checks for PII tags
    2. If PII detected → Synthesis Agent generates synthetic data
    3. Writeback Agent writes to sandbox + registers in OpenMetadata
    4. Lineage Agent draws lineage edge
    5. Returns OpenMetadata URL to the synthetic table
    """
    import logging
    logger = logging.getLogger("uvicorn")
    
    logger.info(f"🎯 Clone request received: {request.table_fqn} from {request.user_email}")
    
    initial_state: DoppelgangerState = {
        "user_request": f"{request.user_email} requested {request.table_fqn}",
        "source_fqn": request.table_fqn,
        "row_count": request.row_count,
        "has_pii": False,
        "pii_tags": [],
        "column_names": [],
        "real_df": None,
        "synthetic_df": None,
        "sandbox_table_fqn": "",
        "om_url": "",
        "error": "",
    }

    try:
        logger.info("🚀 Starting workflow execution...")
        # Run graph (synchronously in thread to not block event loop)
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, doppelganger_graph.invoke, initial_state
        )
        
        logger.info(f"✅ Workflow completed")
        logger.info(f"   Has PII: {result.get('has_pii')}")
        logger.info(f"   PII Tags: {result.get('pii_tags')}")
        logger.info(f"   Sandbox Table: {result.get('sandbox_table_fqn')}")
        logger.info(f"   OM URL: {result.get('om_url')}")
        logger.info(f"   Error: {result.get('error')}")

        if result.get("error"):
            logger.error(f"❌ Workflow error: {result['error']}")
            raise HTTPException(status_code=500, detail=result["error"])

        return CloneResponse(
            status="success",
            om_url=result.get("om_url", ""),
            sandbox_table_fqn=result.get("sandbox_table_fqn", ""),
            has_pii=result.get("has_pii", False),
            pii_tags=result.get("pii_tags", []),
            error="",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"❌ Unexpected error in workflow")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tables")
async def list_tables():
    """
    List all tables from OpenMetadata with PII indicators.
    Returns tables from production schema only.
    """
    import logging
    logger = logging.getLogger("uvicorn")
    
    try:
        from agents import get_om_client
        from metadata.generated.schema.entity.data.table import Table
        from metadata.utils.elasticsearch import get_entity_from_es_result
        
        client = get_om_client()
        
        # Search for tables in production schema
        tables_list = []
        
        # Get all tables (you might want to filter by service/database)
        tables = client.list_entities(entity=Table, fields=["tags", "columns"])
        
        for table in tables.entities:
            # Only include production tables
            fqn = str(table.fullyQualifiedName.root if hasattr(table.fullyQualifiedName, 'root') else table.fullyQualifiedName)
            
            if '.production.' not in fqn:
                continue
            
            # Check for PII tags
            def get_value(obj):
                if obj is None:
                    return ""
                if hasattr(obj, 'root'):
                    return str(obj.root)
                if hasattr(obj, '__root__'):
                    return str(obj.__root__)
                return str(obj)
            
            tags = [get_value(t.tagFQN) for t in (table.tags or [])]
            for col in (table.columns or []):
                col_tags = [get_value(t.tagFQN) for t in (col.tags or [])]
                tags.extend(col_tags)
            
            has_pii = any('PII' in tag or 'Sensitive' in tag for tag in tags)
            pii_count = sum(1 for tag in tags if 'PII' in tag or 'Sensitive' in tag)
            
            tables_list.append({
                "fqn": fqn,
                "name": fqn.split('.')[-1],
                "schema": fqn.split('.')[-2] if len(fqn.split('.')) > 2 else "",
                "has_pii": has_pii,
                "pii_count": pii_count,
                "column_count": len(table.columns or [])
            })
        
        logger.info(f"Found {len(tables_list)} production tables")
        return {"tables": tables_list}
        
    except Exception as e:
        logger.exception("Error listing tables")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sample-data/{table_type}")
async def get_sample_data(table_type: str, table_fqn: str):
    """
    Get sample data from a table (real or synthetic).
    
    Args:
        table_type: 'real' or 'synthetic'
        table_fqn: Full table FQN
    """
    import logging
    import pandas as pd
    from sqlalchemy import create_engine, text
    
    logger = logging.getLogger("uvicorn")
    
    try:
        engine = create_engine(os.getenv("POSTGRES_CONN"), future=True)
        
        # Parse FQN to get schema and table
        fqn_parts = table_fqn.split('.')
        if len(fqn_parts) >= 4:
            schema_name = fqn_parts[-2]
            table_name = fqn_parts[-1]
        else:
            raise ValueError("Invalid FQN format")
        
        # For synthetic, look in sandbox schema
        if table_type == 'synthetic':
            schema_name = 'sandbox'
            table_name = f"{table_name}_synthetic"
        
        query = f"SELECT * FROM {schema_name}.{table_name} LIMIT 10"
        
        with engine.connect() as conn:
            df = pd.read_sql_query(query, conn.connection)
        
        # Convert to JSON-serializable format
        data = df.to_dict(orient='records')
        columns = df.columns.tolist()
        
        return {
            "columns": columns,
            "data": data,
            "row_count": len(data)
        }
        
    except Exception as e:
        logger.exception(f"Error fetching sample data for {table_fqn}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/synthesize", response_model=CloneResponse)
async def synthesize_table(request: SynthesisRequest):
    """
    Legacy endpoint for backward compatibility.
    Redirects to /api/clone
    """
    clone_req = CloneRequest(
        table_fqn=request.table_fqn,
        user_email="legacy-api-user"
    )
    return await clone_table(clone_req)


if __name__ == "__main__":
    import os
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=int(os.getenv("BACKEND_PORT", 8000)),
        reload=True
    )
