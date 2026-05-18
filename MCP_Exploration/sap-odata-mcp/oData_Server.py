from mcp.server.fastmcp import FastMCP
from metadata import (
    build_service_catalog,
    get_entity_sets
)

mcp = FastMCP("SAP-OData-MCP")

# ======================================================
# HELPER: SEMANTIC SERVICE RESOLUTION
# ======================================================

def resolve_service_from_text(user_text: str):
    text = user_text.lower()
    catalog = build_service_catalog()

    for service, meta in catalog.items():
        if service.lower() in text:
            return service
        if meta["title"] and meta["title"].lower() in text:
            return service
        if meta["description"] and meta["description"].lower() in text:
            return service

    for service, meta in catalog.items():
        if meta["description"]:
            for word in meta["description"].lower().split():
                if len(word) > 4 and word in text:
                    return service

    return None

# ======================================================
# MCP RESOURCE: SERVICE CATALOG
# ======================================================

@mcp.resource("sap://catalog/services")
def sap_services():
    return build_service_catalog()

# ======================================================
# MCP RESOURCE: ENTITY SETS
# ======================================================

@mcp.resource("sap://catalog/services/{service}/entities")
def sap_service_entities(service: str):
    return get_entity_sets(service)

# ======================================================
# MCP TOOL: RESOLVE SERVICE FROM NL
# ======================================================

@mcp.tool()
def resolve_service(user_query: str):
    """
    Resolve SAP OData service from natural language input.
    """
    service = resolve_service_from_text(user_query)

    if not service:
        return {
            "query": user_query,
            "error": "No matching SAP service found"
        }

    catalog = build_service_catalog()
    return {
        "query": user_query,
        "resolvedService": service,
        "serviceMetadata": catalog[service]
    }

# ======================================================
# ENTRY POINT
# ======================================================

if __name__ == "__main__":
    mcp.run()
