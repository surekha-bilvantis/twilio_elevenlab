# # twilio_utils.py
# import httpx
# import logging
# # from config import Config

# from dotenv import load_dotenv
# import os

# load_dotenv()

# TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
# TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
# TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# async def create_twilio_call(to_number: str, prompt: str, host: str):
#     url = f"https://api.twilio.com/2010-04-01/Accounts/{TWILIO_ACCOUNT_SID}/Calls.json"
#     call_url = f"https://{host}/outbound-call-twiml?prompt={prompt}&number={to_number}"
#     data = {"To": to_number, "From": TWILIO_PHONE_NUMBER, "Url": call_url}

#     logging.info(f"[Twilio] Initiating call to {to_number}")
#     async with httpx.AsyncClient() as client:
#         response = await client.post(url, data=data, auth=(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN))

#     if response.status_code != 201:
#         logging.error(f"[Twilio] Call failed: {response.text}")
#         return None
#     return response.json()



########################



# twilio_utils.py
import httpx
import logging
from twilio_elevenlab.config import Config

logger = logging.getLogger(__name__)

# async def create_twilio_call(to_number: str, prompt: str, host: str):
#     """Initiates an outbound call using the Twilio REST API."""
#     logger.info(f"Preparing to initiate an outbound call to {to_number}.")
#     url = f"https://api.twilio.com/2010-04-01/Accounts/{Config.TWILIO_ACCOUNT_SID}/Calls.json"
    
#     call_url = f"https://{host}/outbound-call-twiml?prompt={prompt}&number={to_number}"
#     logger.debug(f"Twilio will be redirected to TwiML URL: {call_url}")
    
#     data = {
#         "To": to_number,
#         "From": Config.TWILIO_PHONE_NUMBER,
#         "Url": call_url
#     }
#     logger.debug(f"Twilio API request data: {data}")

#     try:
#         async with httpx.AsyncClient() as client:
#             response = await client.post(
#                 url, 
#                 data=data, 
#                 auth=(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
#             )
        
#         if response.status_code == 201:
#             logger.info(f"Outbound call initiated successfully to {to_number}. Twilio SID: {response.json().get('sid')}")
#             return response.json()
#         else:
#             logger.error(f"Twilio API call failed with status {response.status_code}. Response: {response.text}")
#             return None
#     except Exception as e:
#         logger.error(f"An unexpected error occurred during Twilio API call: {e}")
#         return None




import httpx
import logging
import os
import asyncio
from twilio.rest import Client
from typing import Dict, Optional
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)

# Assuming these are set correctly from .env
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

async def create_twilio_call(to_number: str, prompt: str, host: str) -> Optional[Dict]:
    """Initiates an outbound call via the Twilio REST API."""
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # Ensure the prompt is properly URL-encoded
        encoded_prompt = quote_plus(prompt)
        
        # Build the URL with encoded parameters
        call_url = f"https://{host}/outbound-call-twiml?prompt={encoded_prompt}&number={to_number}"
        
        logger.info(f"[Twilio] Initiating call to {to_number} with TwiML URL: {call_url}")
        
        call = await asyncio.to_thread(
            client.calls.create,
            to=to_number,
            from_=TWILIO_PHONE_NUMBER,
            url=call_url
        )
        return {"sid": call.sid}
    except Exception as e:
        logger.error(f"[Twilio] Call failed: {e}", exc_info=True)
        return None