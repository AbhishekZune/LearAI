import requests
from requests.auth import HTTPBasicAuth
from lxml import etree
from dotenv import load_dotenv
import os
load_dotenv()

SAP_HOST = os.getenv("SAP_HOST")
SAP_CATALOG_ROOT = "/sap/opu/odata/IWFND/CATALOGSERVICE;v=2"

ODATA_USER = os.getenv("ODATA_USER")
ODATA_PASSWORD = os.getenv("ODATA_PASSWORD")

# ======================================================
# INTERNAL SAP CALL
# ======================================================

def _call_sap(url: str, params=None, expect_json=True):
    headers = {"Accept": "application/json"} if expect_json else {}

    response = requests.get(
        url,
        params=params,
        auth=HTTPBasicAuth(ODATA_USER, ODATA_PASSWORD),
        headers=headers,
        timeout=20
    )
    response.raise_for_status()

    return response.json()["d"] if expect_json else response.text

# ======================================================
# LEVEL 1: SERVICE CATALOG
# ======================================================

def build_service_catalog(top: int = 1000):
    """
    Read SAP Gateway CATALOGSERVICE
    """
    url = f"{SAP_HOST}{SAP_CATALOG_ROOT}/ServiceCollection"
    data = _call_sap(url, params={"$top": top})

    services = {}
    for s in data["results"]:
        services[s["TechnicalServiceName"]] = {
            "technicalServiceName": s["TechnicalServiceName"],
            "title": s["Title"],
            "description": s["Description"],
            "serviceUrl": s["ServiceUrl"],
            "metadataUrl": s["MetadataUrl"]
        }

    return services

# ======================================================
# LEVEL 2: ENTITY SETS PER SERVICE
# ======================================================

def get_entity_sets(technical_service_name: str):
    """
    Read $metadata of a SAP OData service
    and extract EntitySets
    """
    metadata_url = (
        f"{SAP_HOST}/sap/opu/odata/sap/"
        f"{technical_service_name}/$metadata"
    )

    xml = _call_sap(metadata_url, expect_json=False)

    ns = {
        "edmx": "http://schemas.microsoft.com/ado/2007/06/edmx",
        "edm": "http://schemas.microsoft.com/ado/2008/09/edm"
    }

    root = etree.fromstring(xml.encode())

    entity_sets = []
    for es in root.xpath(
        "//edm:Schema/edm:EntityContainer/edm:EntitySet",
        namespaces=ns
    ):
        entity_sets.append(es.attrib["Name"])

    return {
        "service": technical_service_name,
        "entitySets": sorted(entity_sets)
    }

# ======================================================
# LOCAL TEST
# ======================================================

if __name__ == "__main__":
    services = build_service_catalog()
    print("SERVICES:")
    for s, v in services.items():
        print(f"{s} -> {v['description']}")

