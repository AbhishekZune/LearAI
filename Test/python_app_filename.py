# importing modules
# ---------------------------------------------------------------------
# import all the necessary modules here that will be used in the program
from flask import Flask, request, jsonify
import os
import requests


# importing local module: BTPservices: containing generic codes
# ---------------------------------------------------------------------
import BTP_Service
from BTP_Service import getDestination

# application initialization
# ---------------------------------------------------------------------
app = Flask(__name__)


# fetching port details
# ---------------------------------------------------------------------
cf_port = os.getenv("PORT")

# BTP Destination Configuration
# ---------------------------------------------------------------------
service_name_001 = "destination"  # BTP Destination Service Name
destination_name = "Warehouse-copilot-NewDestination"

# # OData Service Configuration
# # For local testing, set WAREHOUSE_ODATA_URL environment variable
# # Example: https://accenture-global-solutions-ltd--accenture-genai-demonst47fb39ef.cfapps.eu10-004.hana.ondemand.com/odata/v4/warehouse/
# warehouse_odata_url = os.getenv(
#     "WAREHOUSE_ODATA_URL",
#     "https://accenture-global-solutions-ltd--accenture-genai-demonst47fb39ef.cfapps.eu10-004.hana.ondemand.com/odata/v4/warehouse/"
# )


# fetching of records having OAuth2ClientCredentials authorization
# For OAuth2ClientCredentials, get the token from destination authTokens
# ---------------------------------------------------------------------
def get_records_01(lv_dest, lv_entity):
    lv_destination = BTP_Service.getDestination(sDestinationService=service_name_001, sDestinationName=lv_dest)
    # Extract OAuth2 token for Client Credentials flow
    lv_token = str(lv_destination['authTokens'][0]['http_header']['value'])
    lv_headers = {'Authorization': lv_token, 'Accept': 'application/json'}
    lv_base_url = lv_destination['destinationConfiguration']['URL']
    lv_url = lv_base_url + lv_entity
    
    try:
        lv_response = requests.get(lv_url, headers=lv_headers)
        lv_response.raise_for_status()
    except requests.exceptions.HTTPError as err:
        return jsonify(error=str(err))
    
    # clearing variables
    del lv_destination, lv_url, lv_token, lv_headers
    return lv_response.json()


# fetching of records having OAuth2Password/No authorizartion
# For OAuth2ClientCredentials, use the token from authTokens array
# ---------------------------------------------------------------------
def get_records_02(lv_dest, lv_entity, lv_flag):
    lv_destination = BTP_Service.getDestination(sDestinationService=service_name_001, sDestinationName=lv_dest)
    lv_base_url = lv_destination['destinationConfiguration']['URL']
    
# having authorization    
    if lv_flag == 'True':
        lv_token = str(lv_destination['authTokens'][0]['http_header']['value'])
        lv_headers = {'Authorization': lv_token, 'Accept': 'application/json'}
        lv_response = requests.get(lv_base_url + lv_entity, headers=lv_headers)
    else:
# having no authorization    
        lv_response = requests.get(lv_base_url + lv_entity) 
# clearing the value    
    del lv_destination, lv_flag
# returns the data    
    return lv_response.json()


# data fetch using the destination
# OAuth2ClientCredentials will handle authentication automatically
# For local testing, set LOCAL_DESTINATION_URL and LOCAL_AUTH_TOKEN env vars
# ---------------------------------------------------------------------
@app.route('/fetch_data_01', methods=['GET'])
def fetch_data_01():
    """Fetch StoreMaster data using OAuth2ClientCredentials"""
    try:
        lv_request = get_records_01(destination_name, 'StoreMaster')
        return jsonify(status='200', data=lv_request)
    except EnvironmentError as e:
        return jsonify(status='500', error=str(e)), 500
    except Exception as e:
        return jsonify(status='500', error=f"Error fetching data: {str(e)}"), 500


@app.route('/fetch_data_02', methods=['GET'])
def fetch_data_02():
    """Fetch WorkforceMaster data using OAuth2ClientCredentials"""
    try:
        lv_request = get_records_02(destination_name, 'WorkforceMaster', 'True')
        return jsonify(status='200', data=lv_request)
    except EnvironmentError as e:
        return jsonify(status='500', error=str(e)), 500
    except Exception as e:
        return jsonify(status='500', error=f"Error fetching data: {str(e)}"), 500 


# homepage
# ---------------------------------------------------------------------
@app.route('/', methods=['GET'])
def home():
    lv_return = {
        "result": [
            {
                'message':  'Welcome to the homepage!',
                'author':  'Kallol Chakraborty',
                'date': '11/10/2022 ',
                'description': 'The is a demo application'
            }
        ]
    }
    return jsonify(status='200', replies=lv_return)


# main
# ---------------------------------------------------------------------
if __name__ == '__main__':
# If the app is running locally
    if cf_port is None:
# Use port 5000
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
# Else use cloud foundry default port
        app.run(host='0.0.0.0', port=int(cf_port), debug=False)