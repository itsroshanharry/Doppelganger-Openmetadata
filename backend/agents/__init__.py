import os
from dotenv import load_dotenv
from metadata.generated.schema.entity.services.connections.metadata.openMetadataConnection import (
    OpenMetadataConnection,
)
from metadata.generated.schema.security.client.openMetadataJWTClientConfig import (
    OpenMetadataJWTClientConfig,
)
from metadata.ingestion.ometa.ometa_api import OpenMetadata

load_dotenv()

def get_om_client() -> OpenMetadata:
    """
    Factory function returning a configured OpenMetadata client.
    Import this wherever you need to talk to the OM API.
    """
    server_config = OpenMetadataConnection(
        hostPort=os.getenv("OM_HOST", "http://localhost:8585/api"),
        authProvider="openmetadata",
        securityConfig=OpenMetadataJWTClientConfig(
            jwtToken=os.getenv("OM_JWT_TOKEN", "")
        ),
    )
    client = OpenMetadata(server_config)
    assert client.health_check(), "Cannot reach OpenMetadata server!"
    return client
