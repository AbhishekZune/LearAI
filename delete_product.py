import requests

NORTHWIND_BASE_URL = "https://services.odata.org/V4/Northwind/Northwind.svc"

def delete_product(product_key: int):
    url = f"{NORTHWIND_BASE_URL}/Products({product_key})"
    print(f"DELETE {url}")
    resp = requests.delete(url)
    try:
        resp.raise_for_status()
    except Exception as e:
        print("Request failed:", e)
        print("Status code:", resp.status_code)
        print("Response text:", resp.text)
        return False

    print("Deleted successfully. Status:", resp.status_code)
    # Print response body if any
    if resp.text:
        print(resp.text)
    return True

if __name__ == '__main__':
    delete_product(1)
