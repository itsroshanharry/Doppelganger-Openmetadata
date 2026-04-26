from dataclasses import dataclass
from typing import List
from metadata.generated.schema.entity.data.table import Table
from metadata.ingestion.ometa.ometa_api import OpenMetadata


@dataclass
class GovernanceResult:
    fqn: str
    table_id: str
    has_pii: bool
    pii_tags: List[str]
    column_names: List[str]


class GovernanceAgent:
    """
    Reads a table from OpenMetadata, inspects its governance tags,
    and determines whether synthesis is required.
    """
    PII_TAG_PREFIXES = ("PII.", "Sensitive", "GDPR", "HIPAA")

    def __init__(self, client: OpenMetadata):
        self.client = client

    def analyze(self, table_fqn: str) -> GovernanceResult:
        """
        Fetch a table by its Fully Qualified Name and inspect tags.

        REST equivalent:
            GET /api/v1/tables/name/{fqn}?fields=tags,columns
        
        Args:
            table_fqn: e.g. "prod_service.production.public.users_financial_data"
        """
        table: Table = self.client.get_by_name(
            entity=Table,
            fqn=table_fqn,
            fields=["tags", "columns"],
        )

        if table is None:
            raise ValueError(f"Table not found in OpenMetadata: {table_fqn}")

        # Handle both Pydantic v1 (__root__) and v2 (root attribute) for compatibility
        def get_value(obj):
            """Extract value from Pydantic model (v1 or v2 compatible)"""
            if obj is None:
                return ""
            # Try v2 first (root attribute)
            if hasattr(obj, 'root'):
                return str(obj.root)
            # Try v1 (__root__)
            if hasattr(obj, '__root__'):
                return str(obj.__root__)
            # Fallback to string conversion
            return str(obj)
        
        # Check table-level tags
        tags = [get_value(t.tagFQN) for t in (table.tags or [])]
        
        # Also check column-level tags
        for col in (table.columns or []):
            col_tags = [get_value(t.tagFQN) for t in (col.tags or [])]
            tags.extend(col_tags)
        
        # Find PII tags
        pii_tags = [
            t for t in tags
            if any(t.startswith(prefix) for prefix in self.PII_TAG_PREFIXES)
        ]

        column_names = [get_value(col.name) for col in (table.columns or [])]

        return GovernanceResult(
            fqn=get_value(table.fullyQualifiedName),
            table_id=str(get_value(table.id)),
            has_pii=len(pii_tags) > 0,
            pii_tags=pii_tags,
            column_names=column_names,
        )
