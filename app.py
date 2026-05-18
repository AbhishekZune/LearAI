import requests
import json
 
url = "https://mcp-server-weather-silly-duiker-cj.cfapps.eu10-004.hana.ondemand.com/mcp"
 
payload = {
    "tool": "weather",
    "arguments": {
        "city": "Bangalore"
    }
}
 
res = requests.post(url, json=payload)
print(res)