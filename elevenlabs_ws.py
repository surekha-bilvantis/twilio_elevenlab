# # elevenlabs_ws.py
# import json
# import os
# import httpx
# import logging
# import websockets
# from typing import Optional

# logger = logging.getLogger(__name__)

# ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
# ELEVENLABS_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID")

# async def get_elevenlabs_signed_url(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Retrieves a signed WebSocket URL from ElevenLabs using a GET request.
#     This method is the documented approach for the get-signed-url endpoint.
#     """
#     url = f"https://api.elevenlabs.io/v1/convai/conversation/get_signed_url"
    
#     headers = {
#         "xi-api-key": ELEVENLABS_API_KEY
#     }
    
#     params = {
#         "agent_id": ELEVENLABS_AGENT_ID
#     }
    
#     logger.info("Attempting to get signed URL from ElevenLabs with a GET request...")
#     async with httpx.AsyncClient() as client:
#         try:
#             response = await client.get(url, headers=headers, params=params, timeout=10.0)
#             response.raise_for_status()
#             data = response.json()
#             signed_url = data.get("signed_url")
            
#             if not signed_url:
#                 raise ValueError("Signed URL not found in ElevenLabs response.")
            
#             logger.info("Successfully retrieved signed URL from ElevenLabs.")
#             return signed_url
#         except httpx.HTTPStatusError as e:
#             logger.error(f"HTTP error getting signed URL: {e.response.text}")
#             raise
#         except Exception as e:
#             logger.error(f"Error getting signed URL: {e}")
#             raise

# async def connect_to_elevenlabs(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Establishes a WebSocket connection to the ElevenLabs AI agent and sends
#     a configuration message to start the conversation.
#     """
#     signed_url = await get_elevenlabs_signed_url(caller_phone, is_inbound, prompt)
    
#     logger.info(f"Connecting to ElevenLabs WebSocket at {signed_url}")
#     try:
#         elevenlabs_ws = await websockets.connect(signed_url)
#         logger.info("ElevenLabs WebSocket connection successful.")
#     except Exception as e:
#         logger.error(f"Failed to connect to ElevenLabs WebSocket: {e}")
#         raise

#     config_msg = {
#         "type": "conversation_initiation_client_data",
#         "conversation_config_override": {
#             "agent": {
#                 # "first_message": "Hello, I am a supportive AI agent. How may I help you?",
#                 # "prompt": {"prompt": prompt}
#             }
#         },
#         "client_data": {
#             "dynamic_variables": {
#                 "caller_phone": caller_phone
#             }
#         }
#     }
    
#     logger.info("Sending initial configuration message to ElevenLabs.")
#     await elevenlabs_ws.send(json.dumps(config_msg))
    
#     return elevenlabs_ws


# #2222222
# # elevenlabs_ws.py
# import json
# import os
# import httpx
# import logging
# import websockets
# import base64
# from typing import Optional

# logger = logging.getLogger(__name__)

# ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
# ELEVENLABS_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID")


# async def get_elevenlabs_signed_url(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Retrieves a signed WebSocket URL from ElevenLabs using a GET request.
#     """
#     url = "https://api.elevenlabs.io/v1/convai/conversation/get_signed_url"
#     headers = {"xi-api-key": ELEVENLABS_API_KEY}
#     params = {"agent_id": ELEVENLABS_AGENT_ID}

#     logger.info("Attempting to get signed URL from ElevenLabs...")
#     async with httpx.AsyncClient() as client:
#         try:
#             response = await client.get(url, headers=headers, params=params, timeout=10.0)
#             response.raise_for_status()
#             data = response.json()
#             signed_url = data.get("signed_url")
#             if not signed_url:
#                 raise ValueError("Signed URL not found in ElevenLabs response.")
#             logger.info("Successfully retrieved signed URL.")
#             return signed_url
#         except httpx.HTTPStatusError as e:
#             logger.error(f"HTTP error getting signed URL: {e.response.text}")
#             raise
#         except Exception as e:
#             logger.error(f"Error getting signed URL: {e}")
#             raise


# async def connect_to_elevenlabs(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Establishes a WebSocket connection to the ElevenLabs AI agent
#     and handles audio streaming (receive side).
#     """
#     signed_url = await get_elevenlabs_signed_url(caller_phone, is_inbound, prompt)
#     logger.info(f"Connecting to ElevenLabs WebSocket at {signed_url}")

#     try:
#         elevenlabs_ws = await websockets.connect(signed_url)
#         logger.info("WebSocket connection successful.")
#     except Exception as e:
#         logger.error(f"Failed to connect to ElevenLabs WebSocket: {e}")
#         raise

#     # Initial configuration message
#     config_msg = {
#         "type": "conversation_initiation_client_data",
#         "conversation_config_override": {},
#         "client_data": {
#             "dynamic_variables": {
#                 "caller_phone": caller_phone
#             }
#         }
#     }
#     await elevenlabs_ws.send(json.dumps(config_msg))
#     logger.info("Sent initial configuration message.")

#     # Handle messages from ElevenLabs
#     try:
#         async for message in elevenlabs_ws:
#             data = json.loads(message)

#             # Agent audio data
#             if data.get("type") == "audio":
#                 audio_b64 = data.get("audio")
#                 if audio_b64:
#                     audio_bytes = base64.b64decode(audio_b64)

#                     # TODO: send this audio_bytes to your telephony system
#                     # For example: twilio_stream.send_audio(audio_bytes)
#                     logger.info(f"Received {len(audio_bytes)} bytes of audio from ElevenLabs.")

#             # Agent textual messages
#             elif data.get("type") == "conversation_message":
#                 logger.info(f"Agent says: {data.get('text')}")

#             # Other message types
#             else:
#                 logger.debug(f"Other message type received: {data}")

#     except websockets.ConnectionClosed:
#         logger.info("WebSocket connection closed.")
#     except Exception as e:
#         logger.error(f"Error in WebSocket message loop: {e}")
#         raise





# #workable3
# # elevenlabs_ws.py
# import json
# import os
# import httpx
# import logging
# import websockets
# from typing import Optional

# logger = logging.getLogger(__name__)

# ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
# ELEVENLABS_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID")


# async def get_elevenlabs_signed_url(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Retrieves a signed WebSocket URL from ElevenLabs using a GET request.
#     """
#     url = "https://api.elevenlabs.io/v1/convai/conversation/get_signed_url"
#     headers = {"xi-api-key": ELEVENLABS_API_KEY}
#     params = {"agent_id": ELEVENLABS_AGENT_ID}

#     logger.info("Getting signed URL for ElevenLabs agent.")
#     async with httpx.AsyncClient() as client:
#         try:
#             response = await client.get(url, headers=headers, params=params, timeout=10.0)
#             response.raise_for_status()
#             data = response.json()
            
#             # Log the full response for debugging
#             logger.info(f"ElevenLabs API response: {data}")
            
#             signed_url = data.get("signed_url")
#             if not signed_url:
#                 logger.error(f"ElevenLabs signed URL not found in response. Response keys: {list(data.keys())}")
#                 raise ValueError("Signed URL not found in ElevenLabs response.")
            
#             logger.info("Successfully retrieved signed URL.")
#             return signed_url
            
#         except httpx.HTTPStatusError as e:
#             logger.error(f"HTTP error getting signed URL: {e.response.status_code} - {e.response.text}")
#             raise
#         except Exception as e:
#             logger.error(f"Error getting signed URL: {e}")
#             raise


# async def connect_to_elevenlabs(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Establishes a WebSocket connection to the ElevenLabs AI agent.
#     Returns the WebSocket connection object.
#     """
#     try:
#         signed_url = await get_elevenlabs_signed_url(caller_phone, is_inbound, prompt)
#         logger.info(f"Connecting to ElevenLabs WebSocket at {signed_url}")

#         elevenlabs_ws = await websockets.connect(signed_url)
#         logger.info("ElevenLabs WebSocket connection established successfully.")

#         # Send initial configuration message
#         config_msg = {
#             "type": "conversation_initiation_client_data",
#             "conversation_config_override": {},
#             "client_data": {
#                 "dynamic_variables": {
#                     "caller_phone": caller_phone,
#                     "direction": "inbound" if is_inbound else "outbound",
#                     "prompt": prompt
#                 }
#             }
#         }
        
#         await elevenlabs_ws.send(json.dumps(config_msg))
#         logger.info("Sent initial configuration message to ElevenLabs.")
        
#         # Return the WebSocket connection so it can be used by the caller
#         return elevenlabs_ws
        
#     except Exception as e:
#         logger.error(f"Failed to connect to ElevenLabs: {e}")
#         return None



###### workable code
# elevenlabs_ws.py
# import json
# import os
# import httpx
# import logging
# import websockets
# import asyncio
# from typing import Optional

# logger = logging.getLogger(__name__)

# ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
# ELEVENLABS_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID")


# async def get_elevenlabs_signed_url(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Retrieves a signed WebSocket URL from ElevenLabs using a GET request.
#     """
#     url = "https://api.elevenlabs.io/v1/convai/conversation/get_signed_url"
#     headers = {"xi-api-key": ELEVENLABS_API_KEY}
#     params = {"agent_id": ELEVENLABS_AGENT_ID}

#     logger.info("Getting signed URL for ElevenLabs agent.")
#     async with httpx.AsyncClient() as client:
#         try:
#             response = await client.get(url, headers=headers, params=params, timeout=10.0)
#             response.raise_for_status()
#             data = response.json()
            
#             # Log the full response for debugging
#             logger.info(f"ElevenLabs API response: {data}")
            
#             signed_url = data.get("signed_url")
#             if not signed_url:
#                 logger.error(f"ElevenLabs signed URL not found in response. Response keys: {list(data.keys())}")
#                 raise ValueError("Signed URL not found in ElevenLabs response.")
            
#             logger.info("Successfully retrieved signed URL.")
#             return signed_url
            
#         except httpx.HTTPStatusError as e:
#             logger.error(f"HTTP error getting signed URL: {e.response.status_code} - {e.response.text}")
#             raise
#         except Exception as e:
#             logger.error(f"Error getting signed URL: {e}")
#             raise


# async def connect_to_elevenlabs(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Establishes a WebSocket connection to the ElevenLabs AI agent.
#     Returns the WebSocket connection object.
#     """
#     try:
#         signed_url = await get_elevenlabs_signed_url(caller_phone, is_inbound, prompt)
#         logger.info(f"Connecting to ElevenLabs WebSocket at {signed_url}")

#         elevenlabs_ws = await websockets.connect(signed_url)
#         logger.info("ElevenLabs WebSocket connection established successfully.")

#         # Send initial configuration message
#         config_msg = {
#             "type": "conversation_initiation_client_data",
#             "conversation_config_override": {
#                 "agent": {
#                     "prompt": {
#                         "prompt": prompt if prompt else "Hello! How can I help you today?"
#                     }
#                 }
#             } if prompt else {},
#             "client_data": {
#                 "dynamic_variables": {
#                     "caller_phone": caller_phone,
#                     "direction": "inbound" if is_inbound else "outbound"
#                 }
#             }
#         }
        
#         await elevenlabs_ws.send(json.dumps(config_msg))
#         logger.info("Sent initial configuration message to ElevenLabs.")
        
#         # Wait a moment for the connection to stabilize
#         await asyncio.sleep(0.5)
        
#         # Send an initial message to trigger the AI to start talking
#         if prompt and not is_inbound:  # For outbound calls, use the provided prompt
#             initial_message = {
#                 "type": "conversation_initiation_message", 
#                 "message": prompt
#             }
#             await elevenlabs_ws.send(json.dumps(initial_message))
#             logger.info("Sent initial prompt message to ElevenLabs.")
        
#         return elevenlabs_ws
        
#     except Exception as e:
#         logger.error(f"Failed to connect to ElevenLabs: {e}")
#         return None









# ##########################################
# workable code
# # elevenlabs_ws.py
# import json
# import os
# import httpx
# import logging
# import websockets
# import asyncio
# from typing import Optional

# logger = logging.getLogger(__name__)

# ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
# ELEVENLABS_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID")


# async def get_elevenlabs_signed_url(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Retrieves a signed WebSocket URL from ElevenLabs using a GET request.
#     """
#     logger.info("[ELEVENLABS_URL] Getting signed URL for ElevenLabs agent")
#     logger.info(f"[ELEVENLABS_URL] API Key present: {bool(ELEVENLABS_API_KEY)}")
#     logger.info(f"[ELEVENLABS_URL] Agent ID: {ELEVENLABS_AGENT_ID}")
#     logger.info(f"[ELEVENLABS_URL] Parameters - Caller: {caller_phone}, Is_inbound: {is_inbound}, Prompt: {prompt}")
    
#     url = "https://api.elevenlabs.io/v1/convai/conversation/get_signed_url"
#     headers = {"xi-api-key": ELEVENLABS_API_KEY}
#     params = {"agent_id": ELEVENLABS_AGENT_ID}

#     logger.info(f"[ELEVENLABS_URL] Making GET request to: {url}")
#     logger.info(f"[ELEVENLABS_URL] Request params: {params}")
#     logger.info(f"[ELEVENLABS_URL] Request headers: {{'xi-api-key': '***masked***'}}")

#     async with httpx.AsyncClient() as client:
#         try:
#             logger.info("[ELEVENLABS_URL] Sending HTTP request...")
#             response = await client.get(url, headers=headers, params=params, timeout=10.0)
#             logger.info(f"[ELEVENLABS_URL] HTTP response status: {response.status_code}")
            
#             response.raise_for_status()
#             data = response.json()
            
#             logger.info(f"[ELEVENLABS_URL] ElevenLabs API response: {data}")
#             logger.info(f"[ELEVENLABS_URL] Response keys: {list(data.keys())}")
            
#             signed_url = data.get("signed_url")
#             if not signed_url:
#                 logger.error(f"[ELEVENLABS_URL] ElevenLabs signed URL not found in response")
#                 logger.error(f"[ELEVENLABS_URL] Available response keys: {list(data.keys())}")
#                 raise ValueError("Signed URL not found in ElevenLabs response.")
            
#             logger.info("[ELEVENLABS_URL] Successfully retrieved signed URL")
#             logger.info(f"[ELEVENLABS_URL] Signed URL: {signed_url}")
#             return signed_url
            
#         except httpx.HTTPStatusError as e:
#             logger.error(f"[ELEVENLABS_URL] HTTP error getting signed URL: {e.response.status_code} - {e.response.text}")
#             raise
#         except Exception as e:
#             logger.error(f"[ELEVENLABS_URL] Error getting signed URL: {e}")
#             raise


# async def connect_to_elevenlabs(caller_phone: str, is_inbound: bool, prompt: str):
#     """
#     Establishes a WebSocket connection to the ElevenLabs AI agent.
#     Returns the WebSocket connection object.
#     """
#     logger.info("[ELEVENLABS_CONNECT] Starting connection to ElevenLabs")
#     logger.info(f"[ELEVENLABS_CONNECT] Connection parameters - Caller: {caller_phone}, Is_inbound: {is_inbound}, Prompt: {prompt}")
    
#     try:
#         logger.info("[ELEVENLABS_CONNECT] Step 1: Getting signed URL...")
#         signed_url = await get_elevenlabs_signed_url(caller_phone, is_inbound, prompt)
#         logger.info(f"[ELEVENLABS_CONNECT] Step 1 Complete: Signed URL obtained")

#         logger.info(f"[ELEVENLABS_CONNECT] Step 2: Connecting to WebSocket at {signed_url}")
#         elevenlabs_ws = await websockets.connect(signed_url)
#         logger.info("[ELEVENLABS_CONNECT] Step 2 Complete: ElevenLabs WebSocket connection established successfully")
#         logger.info(f"[ELEVENLABS_CONNECT] WebSocket state: {elevenlabs_ws.state}")

#         # Send initial configuration message
#         logger.info("[ELEVENLABS_CONNECT] Step 3: Preparing initial configuration message...")
#         config_msg = {
#             "type": "conversation_initiation_client_data",
#             "conversation_config_override": {
#                 "agent": {
#                     "prompt": {
#                         "prompt": prompt if prompt else "Hello! How can I help you today?"
#                     }
#                 }
#             } if prompt else {},
#             "client_data": {
#                 "dynamic_variables": {
#                     "caller_phone": caller_phone,
#                     "direction": "inbound" if is_inbound else "outbound"
#                 }
#             }
#         }
        
#         logger.info(f"[ELEVENLABS_CONNECT] Configuration message to send: {config_msg}")
#         logger.info("[ELEVENLABS_CONNECT] Sending initial configuration message to ElevenLabs...")
#         await elevenlabs_ws.send(json.dumps(config_msg))
#         logger.info("[ELEVENLABS_CONNECT] Step 3 Complete: Initial configuration message sent successfully")
        
#         # Wait a moment for the connection to stabilize
#         logger.info("[ELEVENLABS_CONNECT] Step 4: Waiting 0.5 seconds for connection to stabilize...")
#         await asyncio.sleep(0.5)
#         logger.info("[ELEVENLABS_CONNECT] Step 4 Complete: Stabilization wait finished")
        
#         # Send an initial message to trigger the AI to start talking
#         if prompt and not is_inbound:  # For outbound calls, use the provided prompt
#             logger.info("[ELEVENLABS_CONNECT] Step 5: This is an outbound call with prompt, sending initial message...")
#             initial_message = {
#                 "type": "conversation_initiation_message", 
#                 "message": prompt
#             }
#             logger.info(f"[ELEVENLABS_CONNECT] Initial message to send: {initial_message}")
#             await elevenlabs_ws.send(json.dumps(initial_message))
#             logger.info("[ELEVENLABS_CONNECT] Step 5 Complete: Initial prompt message sent to ElevenLabs")
#         else:
#             logger.info(f"[ELEVENLABS_CONNECT] Step 5 Skipped: Not sending initial message (is_inbound: {is_inbound}, has_prompt: {bool(prompt)})")
        
#         logger.info("[ELEVENLABS_CONNECT] Connection process complete, returning WebSocket")
#         return elevenlabs_ws
        
#     except Exception as e:
#         logger.error(f"[ELEVENLABS_CONNECT] Failed to connect to ElevenLabs: {e}", exc_info=True)
#         return None
    
#     ##########################################






import json
import os
import httpx
import logging
import websockets
import asyncio
import base64
from typing import Optional

logger = logging.getLogger(__name__)

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID")

# Will store reference to Twilio WS connection
active_twilio_ws: Optional[websockets.WebSocketClientProtocol] = None


async def get_elevenlabs_signed_url(caller_phone: str, is_inbound: bool, prompt: str):
    """
#     Retrieves a signed WebSocket URL from ElevenLabs using a GET request.
#     """
    logger.info("[ELEVENLABS_URL] Getting signed URL for ElevenLabs agent")
    logger.info(f"[ELEVENLABS_URL] API Key present: {bool(ELEVENLABS_API_KEY)}")
    logger.info(f"[ELEVENLABS_URL] Agent ID: {ELEVENLABS_AGENT_ID}")
    logger.info(f"[ELEVENLABS_URL] Parameters - Caller: {caller_phone}, Is_inbound: {is_inbound}, Prompt: {prompt}")
    
    url = "https://api.elevenlabs.io/v1/convai/conversation/get_signed_url"
    headers = {"xi-api-key": ELEVENLABS_API_KEY}
    params = {"agent_id": ELEVENLABS_AGENT_ID}

    logger.info(f"[ELEVENLABS_URL] Making GET request to: {url}")
    logger.info(f"[ELEVENLABS_URL] Request params: {params}")
    logger.info(f"[ELEVENLABS_URL] Request headers: {{'xi-api-key': '***masked***'}}")

    async with httpx.AsyncClient() as client:
        try:
            logger.info("[ELEVENLABS_URL] Sending HTTP request...")
            response = await client.get(url, headers=headers, params=params, timeout=10.0)
            logger.info(f"[ELEVENLABS_URL] HTTP response status: {response.status_code}")
            
            response.raise_for_status()
            data = response.json()
            
            logger.info(f"[ELEVENLABS_URL] ElevenLabs API response: {data}")
            logger.info(f"[ELEVENLABS_URL] Response keys: {list(data.keys())}")
            
            signed_url = data.get("signed_url")
            if not signed_url:
                logger.error(f"[ELEVENLABS_URL] ElevenLabs signed URL not found in response")
                logger.error(f"[ELEVENLABS_URL] Available response keys: {list(data.keys())}")
                raise ValueError("Signed URL not found in ElevenLabs response.")
            
            logger.info("[ELEVENLABS_URL] Successfully retrieved signed URL")
            logger.info(f"[ELEVENLABS_URL] Signed URL: {signed_url}")
            return signed_url
            
        except httpx.HTTPStatusError as e:
            logger.error(f"[ELEVENLABS_URL] HTTP error getting signed URL: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"[ELEVENLABS_URL] Error getting signed URL: {e}")
            raise



async def connect_to_elevenlabs(caller_phone: str, is_inbound: bool, prompt: str, twilio_ws):
    """
    Connect to ElevenLabs and start listening for audio to send back to Twilio.
    """
    global active_twilio_ws
    active_twilio_ws = twilio_ws

    try:
        signed_url = await get_elevenlabs_signed_url(caller_phone, is_inbound, prompt)
        elevenlabs_ws = await websockets.connect(signed_url)

        # Send config message (same as before)
        config_msg = {
            "type": "conversation_initiation_client_data",
            "conversation_config_override": {
                "agent": {
                    "prompt": {
                        "prompt": prompt if prompt else "Hello! How can I help you today?"
                    }
                }
            } if prompt else {},
            "client_data": {
                "dynamic_variables": {
                    "caller_phone": caller_phone,
                    "direction": "inbound" if is_inbound else "outbound"
                }
            }
        }
        await elevenlabs_ws.send(json.dumps(config_msg))
        await asyncio.sleep(0.5)

        # Outbound: send initial prompt message
        if prompt and not is_inbound:
            initial_message = {
                "type": "conversation_initiation_message", 
                "message": prompt
            }
            await elevenlabs_ws.send(json.dumps(initial_message))

        # Start listening for ElevenLabs responses
        asyncio.create_task(listen_to_elevenlabs(elevenlabs_ws))

        return elevenlabs_ws

    except Exception as e:
        logger.error(f"Failed to connect to ElevenLabs: {e}", exc_info=True)
        return None


async def listen_to_elevenlabs(elevenlabs_ws):
    """
    Listen for messages from ElevenLabs and send audio chunks to Twilio.
    """
    global active_twilio_ws
    async for message in elevenlabs_ws:
        try:
            data = json.loads(message)

            # if data.get("type") == "audio":
            #     audio_chunk = base64.b64decode(data["audio"])
            #     if active_twilio_ws:
            #         await active_twilio_ws.send(audio_chunk)
            #         logger.info(f"Sent {len(audio_chunk)} bytes of audio back to Twilio.")
            if data.get("type") == "audio":
                audio_data = data.get("audio") or data.get("audio_base_64")
                if audio_data:
                    audio_chunk = base64.b64decode(audio_data)
                    if active_twilio_ws:
                        await active_twilio_ws.send(audio_chunk)
                        logger.info(f"Sent {len(audio_chunk)} bytes of audio back to Twilio.")
                else:
                    logger.warning("Audio message received without 'audio' or 'audio_base_64' key.")


            elif data.get("type") == "status":
                logger.info(f"ElevenLabs status: {data}")

            elif data.get("type") == "ping":
                # Keep-alive
                pass

            else:
                logger.debug(f"Unhandled ElevenLabs message: {data}")

        except Exception as e:
            logger.error(f"Error processing ElevenLabs message: {e}", exc_info=True)
