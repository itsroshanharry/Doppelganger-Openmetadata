from metadata.generated.schema.api.lineage.addLineage import AddLineageRequest
from metadata.generated.schema.entity.data.table import Table
from metadata.generated.schema.type.entityLineage import EntitiesEdge, LineageDetails
from metadata.generated.schema.type.entityReference import EntityReference
from metadata.ingestion.ometa.ometa_api import OpenMetadata


class LineageAgent:
    """
    Draws a lineage edge in OpenMetadata from the source (PII) table
    to the target (synthetic) table.
    """

    def __init__(self, client: OpenMetadata):
        self.client = client

    def draw_lineage(self, source_fqn: str, target_fqn: str) -> None:
        """Add a lineage edge between source and target tables."""
        source_table: Table = self.client.get_by_name(
            entity=Table,
            fqn=source_fqn,
        )
        if source_table is None:
            raise ValueError(f"Source table not found in OpenMetadata: {source_fqn}")

        target_table: Table = self.client.get_by_name(
            entity=Table,
            fqn=target_fqn,
        )
        if target_table is None:
            raise ValueError(f"Target table not found in OpenMetadata: {target_fqn}")

        add_lineage = AddLineageRequest(
            edge=EntitiesEdge(
                fromEntity=EntityReference(
                    id=source_table.id,
                    type="table",
                ),
                toEntity=EntityReference(
                    id=target_table.id,
                    type="table",
                ),
                lineageDetails=LineageDetails(
                    description="Doppelgänger synthetic clone - privacy-safe data generated from PII source"
                ),
            )
        )

        self.client.add_lineage(add_lineage)
