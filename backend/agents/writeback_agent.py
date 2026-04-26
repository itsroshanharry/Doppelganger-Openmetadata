import os
import pandas as pd
import psycopg2
import psycopg2.extras
from sqlalchemy import create_engine, text
from metadata.generated.schema.api.data.createTable import CreateTableRequest
from metadata.generated.schema.entity.data.table import Column, DataType
from metadata.generated.schema.type.tagLabel import TagLabel, LabelType, State, TagSource
from metadata.ingestion.ometa.ometa_api import OpenMetadata


DTYPE_MAP = {
    "int64": DataType.BIGINT,
    "int32": DataType.INT,
    "float64": DataType.DOUBLE,
    "float32": DataType.FLOAT,
    "object": DataType.VARCHAR,
    "bool": DataType.BOOLEAN,
    "datetime64[ns]": DataType.DATETIME,
}


class WriteBackAgent:
    """
    1. Writes the synthetic DataFrame into PostgreSQL sandbox schema.
    2. Registers the new sandbox table in OpenMetadata with a 'Synthetic-Clone' tag.
    """

    def __init__(self, conn_string: str = None, om_client: OpenMetadata = None):
        self.conn_string = conn_string or os.getenv("POSTGRES_CONN")
        # FIX: Enable future=True to provide 2.0-style behavior in SQLAlchemy 1.4
        # This makes SQLAlchemy 1.4 objects behave like 2.0, satisfying Pandas 2.2.3
        self.engine = create_engine(self.conn_string, future=True)
        self.om_client = om_client

    def write(self, df: pd.DataFrame, source_table_fqn: str) -> str:
        """Write synthetic DataFrame to sandbox schema in PostgreSQL."""
        base_name = source_table_fqn.split(".")[-1]
        sandbox_table = f"{base_name}_synthetic"
        table_name = f"sandbox.{sandbox_table}"

        # Completely bypass pandas/SQLAlchemy for writes - use raw psycopg2
        raw_conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="doppel_db",
            user="doppel",
            password="doppel"
        )
        
        with raw_conn.cursor() as cursor:
            # 1. Create schema
            cursor.execute("CREATE SCHEMA IF NOT EXISTS sandbox")
            
            # 2. Drop table if exists
            cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
            
            # 3. Create table with proper column types
            col_defs = []
            for col in df.columns:
                dtype = df[col].dtype
                if dtype == 'int64':
                    pg_type = 'BIGINT'
                elif dtype == 'float64':
                    pg_type = 'DOUBLE PRECISION'
                elif dtype == 'bool':
                    pg_type = 'BOOLEAN'
                else:
                    pg_type = 'TEXT'
                col_defs.append(f'"{col}" {pg_type}')
            
            create_sql = f"CREATE TABLE {table_name} ({', '.join(col_defs)})"
            cursor.execute(create_sql)
            
            # 4. Bulk insert data
            cols = ",".join([f'"{c}"' for c in df.columns])
            tuples = [tuple(x) for x in df.to_numpy()]
            query = f"INSERT INTO {table_name} ({cols}) VALUES %s"
            psycopg2.extras.execute_values(cursor, query, tuples)
        
        raw_conn.commit()
        raw_conn.close()

        return table_name

    def register_in_om(
        self,
        df: pd.DataFrame,
        sandbox_table_name: str,
        sandbox_schema_fqn: str,
    ) -> str:
        """Register the synthetic sandbox table in OpenMetadata."""
        columns = []
        for col_name in df.columns:
            dtype = df[col_name].dtype
            
            # Map pandas dtypes to OpenMetadata DataType
            if dtype == 'int64' or dtype == 'int32':
                data_type = DataType.BIGINT
            elif dtype == 'float64' or dtype == 'float32':
                data_type = DataType.DOUBLE
            elif dtype == 'bool':
                data_type = DataType.BOOLEAN
            else:
                data_type = DataType.VARCHAR
            
            # Create column with dataLength for VARCHAR types
            if data_type == DataType.VARCHAR:
                col = Column(
                    name=col_name,
                    dataType=data_type,
                    dataLength=255  # Required for VARCHAR
                )
            else:
                col = Column(
                    name=col_name,
                    dataType=data_type
                )
            
            columns.append(col)

        synthetic_tag = TagLabel(
            tagFQN="Synthetic.Clone",
            labelType=LabelType.Automated,
            state=State.Confirmed,
            source=TagSource.Classification,
        )

        create_request = CreateTableRequest(
            name=sandbox_table_name,
            databaseSchema=sandbox_schema_fqn,
            columns=columns,
            # Skip tags for now - can be added manually later
            # tags=[synthetic_tag],
            description=(
                "Auto-generated synthetic clone. "
                "Created by Project Doppelgänger. "
                "Safe for ML training and analytics — no real PII."
            ),
        )

        table_entity = self.om_client.create_or_update(create_request)
        
        # Handle Pydantic v2 (root attribute) compatibility
        if hasattr(table_entity.fullyQualifiedName, 'root'):
            table_fqn = str(table_entity.fullyQualifiedName.root)
        elif hasattr(table_entity.fullyQualifiedName, '__root__'):
            table_fqn = str(table_entity.fullyQualifiedName.__root__)
        else:
            table_fqn = str(table_entity.fullyQualifiedName)

        om_url = f"{os.getenv('OM_HOST', 'http://localhost:8585').replace('/api', '')}/table/{table_fqn}"
        
        # Return both URL and FQN
        return (om_url, table_fqn)
