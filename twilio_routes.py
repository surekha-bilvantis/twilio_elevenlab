# # # twilio_routes.py
# # import json
# # import logging
# # # 
# # from fastapi import APIRouter,Request, HTTPException, WebSocket, WebSocketDisconnect
# # from fastapi.responses import Response
# # from typing import Dict
# # from urllib.parse import unquote
# # from models import ConversationData
# # # from config import Config
# # from twilio_utils import create_twilio_call
# # from elevenlabs_ws import connect_to_elevenlabs
# # import asyncio
# # import os

# # TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
# # TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")


# # router = APIRouter()
# # conversations: Dict[str, ConversationData] = {}

# # def check_user_exists(phone: str) -> Dict:
# #     logging.info(f"[Mock] Checking user {phone}")
# #     return {"first_name": "John", "last_name": "Doe", "phone": phone}

# # @router.post("/incoming-call")
# # async def incoming_call(request: Request):
# #     form = await request.form()
# #     caller = form.get("From")
# #     logging.info(f"[Twilio] Incoming from {caller}")
# #     user = check_user_exists(caller)
# #     if not user:
# #         twiml = "<Response><Say>Sorry, you are not authorized.</Say><Hangup/></Response>"
# #         return Response(content=twiml, media_type="application/xml")
    
# #     params = {"caller_phone": caller, "user_data": json.dumps(user), "direction": "inbound"}
# #     twiml = f"<Response><Connect><Stream url=\"wss://{request.url.hostname}/media-stream\">" + "".join(
# #         f"<Parameter name=\"{k}\" value=\"{unquote(v)}\" />" for k, v in params.items()
# #     ) + "</Stream></Connect></Response>"
# #     return Response(content=twiml, media_type="application/xml")

# # @router.post("/outbound-call")
# # async def outbound_call(body: Dict, request: Request):
# #     number = body.get("number")
# #     prompt = body.get("prompt", "")
# #     if not number:
# #         raise HTTPException(status_code=400, detail="Phone number required")
    
# #     result = await create_twilio_call(number, prompt, request.headers.get("host", ""))
# #     if not result:
# #         raise HTTPException(status_code=500, detail="Call failed")
    
# #     return {"success": True, "message": "Call initiated", "callSid": result.get("sid")}

# # @router.get("/outbound-call-twiml")
# # async def outbound_call_twiml(prompt: str, number: str, request: Request):
# #     twiml = f"<Response><Connect><Stream url=\"wss://{request.url.hostname}/media-stream\">" + \
# #             f"<Parameter name=\"caller_phone\" value=\"{number}\" />" + \
# #             f"<Parameter name=\"prompt\" value=\"{unquote(prompt)}\" />" + \
# #             "<Parameter name=\"direction\" value=\"outbound\" />" + \
# #             "</Stream></Connect></Response>"
# #     return Response(content=twiml, media_type="application/xml")

# # @router.websocket("/media-stream")
# # async def media_stream(ws: WebSocket):
# #     await ws.accept()
# #     convo: ConversationData = None
# #     try:
# #         while True:
# #             msg = await ws.receive_json()
# #             event = msg.get("event")
# #             if event == "start":
# #                 sid = msg["start"]["streamSid"]
# #                 caller = msg["start"]["customParameters"]["caller_phone"]
# #                 direction = msg["start"]["customParameters"]["direction"]
# #                 user_data = json.loads(unquote(msg["start"]["customParameters"].get("user_data", "{}")))
# #                 convo = ConversationData(sid, msg["start"]["callSid"], caller, direction, user_data)
# #                 conversations[sid] = convo
# #                 logging.info(f"Stream started: {sid}, {caller}")
# #                 ai_ws = await connect_to_elevenlabs(user_data, caller, direction == "inbound")
# #                 asyncio.create_task(handle_ai(ai_ws, ws, convo))
# #             elif event == "media" and convo:
# #                 if "media" in msg and "payload" in msg["media"]:
# #                     await ai_ws.send(json.dumps({"user_audio_chunk": msg["media"]["payload"]}))
# #             elif event == "stop":
# #                 await ai_ws.send(json.dumps({"type":"end_conversation"}))
# #                 await ai_ws.close()
# #                 break
# #     except WebSocketDisconnect:
# #         logging.info("Caller disconnected")
# #     finally:
# #         if convo and convo.stream_sid in conversations:
# #             del conversations[convo.stream_sid]

# # async def handle_ai(ai_ws, caller_ws, convo: ConversationData):
# #     try:
# #         async for raw in ai_ws:
# #             data = json.loads(raw)
# #             t = data.get("type")
# #             if t == "conversation_initiation_metadata":
# #                 convo.conversation_id = data["conversation_initiation_metadata_event"].get("conversation_id", "")
# #                 logging.info(f"Conversation ID: {convo.conversation_id}")
# #             elif t == "audio":
# #                 audio = data.get("audio_event", {}).get("audio_base_64") or data.get("audio", {}).get("chunk")
# #                 if audio:
# #                     msg = {"event": "media", "streamSid": convo.stream_sid, "media": {"payload": audio}}
# #                     await caller_ws.send_json(msg)
# #             elif t == "interruption":
# #                 await caller_ws.send_json({"event": "clear", "streamSid": convo.stream_sid})
# #             elif t == "end_of_conversation":
# #                 await caller_ws.send_json({"event": "mark_done", "streamSid": convo.stream_sid})
# #                 await caller_ws.send_json({"event": "clear", "streamSid": convo.stream_sid})
# #                 await caller_ws.send_json({"event": "twiml", "streamSid": convo.stream_sid, "twiml": "<Response><Hangup/></Response>"})
# #                 await asyncio.sleep(1)
# #                 await caller_ws.close()
# #                 break
# #     except Exception as e:
# #         logging.error(f"AI handling error: {e}")
# #         await caller_ws.close()





# ###############################


# # twilio_routes.py
# import json
# import logging
# import asyncio
# from fastapi import APIRouter, Request, HTTPException, WebSocket, WebSocketDisconnect
# from fastapi.responses import Response
# from typing import Dict
# from urllib.parse import unquote
# from twilio.twiml.voice_response import VoiceResponse, Stream
# from models import ConversationData
# from twilio_utils import create_twilio_call
# from elevenlabs_ws import connect_to_elevenlabs

# router = APIRouter()
# logger = logging.getLogger(__name__)

# conversations: Dict[str, ConversationData] = {}

# @router.post("/incoming-call")
# async def incoming_call(request: Request):
#     """Handles an inbound call from Twilio and returns TwiML to start the WebSocket stream."""
#     logger.info("Received POST request on /incoming-call.")
#     form = await request.form()
#     caller = form.get("From")
#     logger.info(f"Incoming call from {caller}.")
    
#     domain = request.headers.get("host")
#     if not domain:
#         logger.error("Host header is missing.")
#         raise HTTPException(status_code=500, detail="Host header is missing")
    
#     response = VoiceResponse()
#     connect = response.connect()
#     ws_url = f"wss://{domain}/media-stream"
#     stream = connect.stream(url=ws_url)
#     stream.parameter(name="caller_phone", value=caller)
#     stream.parameter(name="direction", value="inbound")
    
#     twiml_response = str(response)
#     logger.debug(f"TwiML response generated for inbound call: {twiml_response}")
    
#     return Response(twiml_response, media_type="application/xml")

# @router.post("/outbound-call")
# async def outbound_call(body: Dict):
#     """API endpoint to initiate an outbound call."""
#     logger.info("Received POST request on /outbound-call to initiate a new call.")
#     number = body.get("number")
#     prompt = body.get("prompt", "")
#     host = body.get("host") # <-- CHANGE IS HERE: GET THE HOST FROM THE REQUEST BODY
    
#     if not number or not host:
#         logger.warning("Outbound call request failed: 'number' and 'host' are required fields.")
#         raise HTTPException(status_code=400, detail="Phone number and host are required")
    
#     logger.info(f"Attempting to create an outbound call to {number} with prompt: {prompt}")
#     result = await create_twilio_call(number, prompt, host)
    
#     if not result:
#         logger.error("Failed to create outbound call via Twilio API.")
#         raise HTTPException(status_code=500, detail="Call failed")
    
#     call_sid = result.get("sid")
#     logger.info(f"Outbound call successfully initiated. Call SID: {call_sid}")
#     return {"success": True, "message": "Call initiated", "callSid": call_sid}

# @router.post("/outbound-call-twiml")
# async def outbound_call_twiml(request: Request):
#     """TwiML endpoint for outbound calls, triggered by the Twilio REST API."""
#     logger.info("Received POST request on /outbound-call-twiml from Twilio.")
#     caller = request.query_params.get("number")
#     prompt = request.query_params.get("prompt")
    
#     logger.debug(f"Received parameters: number={caller}, prompt={prompt}")
    
#     domain = request.headers.get("host")
#     if not domain:
#         logger.error("Host header is missing for outbound TwiML.")
#         raise HTTPException(status_code=500, detail="Host header is missing")
        
#     response = VoiceResponse()
#     connect = response.connect()
#     ws_url = f"wss://{domain}/media-stream"
#     stream = connect.stream(url=ws_url)
#     stream.parameter(name="caller_phone", value=caller)
#     stream.parameter(name="direction", value="outbound")
#     stream.parameter(name="prompt", value=prompt)
    
#     twiml_response = str(response)
#     logger.debug(f"TwiML response generated for outbound call: {twiml_response}")
    
#     return Response(twiml_response, media_type="application/xml")




# @router.websocket("/media-stream")
# async def media_stream(ws: WebSocket):
#     """WebSocket endpoint to relay audio between Twilio and ElevenLabs."""
#     logger.info("Twilio WebSocket endpoint hit. Accepting connection.")
#     await ws.accept()
    
#     convo: ConversationData = None
#     elevenlabs_ws = None
    
#     try:
#         logger.info("Starting WebSocket message loop.")
#         while True:
#             msg = await ws.receive_json()
#             event = msg.get("event")
            
#             if event == "start":
#                 sid = msg["start"]["streamSid"]
#                 call_sid = msg["start"]["callSid"]
#                 params = msg["start"]["customParameters"]
                
#                 caller = unquote(params["caller_phone"])
#                 direction = unquote(params["direction"])
#                 prompt = unquote(params.get("prompt", ""))
                
#                 logger.info(f"Start event received. New conversation: SID={sid}, CallSID={call_sid}, Caller={caller}, Direction={direction}")
#                 convo = ConversationData(sid, call_sid, caller, direction, prompt)
#                 conversations[sid] = convo
                
#                 elevenlabs_ws = await connect_to_elevenlabs(
#                     caller_phone=caller,
#                     is_inbound=(direction == "inbound"),
#                     prompt=prompt
#                 )
#                 asyncio.create_task(handle_ai_stream(elevenlabs_ws, ws, convo))

#             elif event == "media":
#                 # --- This block is crucial. Ensure this is exactly as shown. ---
#                 if "media" in msg and "payload" in msg["media"] and elevenlabs_ws:
#                     logger.debug(f"Received media chunk from Twilio. Sending to ElevenLabs for SID: {convo.stream_sid}")
                    
#                     # The Twilio payload is in a specific format, so it needs to be packaged
#                     # in the ElevenLabs-specific JSON structure.
#                     await elevenlabs_ws.send(json.dumps({"user_audio_chunk": msg["media"]["payload"]}))

#             elif event == "stop":
#                 logger.info(f"Stop event received from Twilio for SID: {convo.stream_sid}. Ending conversation.")
#                 if elevenlabs_ws:
#                     # Cleanly end the conversation with ElevenLabs
#                     await elevenlabs_ws.send(json.dumps({"type": "end_conversation"}))
#                 break
#     except WebSocketDisconnect:
#         logger.info(f"Twilio WebSocket disconnected for SID: {convo.stream_sid if convo else 'N/A'}.")
#     except Exception as e:
#         logger.error(f"An error occurred in the main WebSocket loop: {e}", exc_info=True)
#     finally:
#         if elevenlabs_ws:
#             logger.info(f"Closing ElevenLabs WebSocket for SID: {convo.stream_sid if convo else 'N/A'}.")
#             await elevenlabs_ws.close()
#         if convo and convo.stream_sid in conversations:
#             logger.info(f"Removing conversation from active list for SID: {convo.stream_sid}.")
#             del conversations[convo.stream_sid]



# from websockets.exceptions import ConnectionClosedError, WebSocketException
# async def handle_ai_stream(ai_ws, caller_ws, convo):
#     """
#     Handles the stream of audio coming from the AI agent (ElevenLabs)
#     and sends it back to the caller via Twilio's WebSocket.
#     """
#     logger.info(f"Starting AI stream handler for SID: {convo.stream_sid}")
#     try:
#         # Loop to receive messages from ElevenLabs
#         async for raw_msg in ai_ws:
#             data = json.loads(raw_msg)
#             msg_type = data.get("type")

#             if msg_type == "conversation_start":
#                 # Wait for the conversation_start message to get the ID.
#                 convo_id = data.get("conversation_id")
#                 if convo_id:
#                     logger.info(f"ElevenLabs conversation started. Conversation ID: {convo_id} for SID: {convo.stream_sid}")
#                 else:
#                     logger.warning("Received conversation_start but no conversation_id.")

#             elif msg_type == "audio":
#                 audio_payload = data.get("audio_event", {}).get("audio_base_64")
#                 if audio_payload:
#                     msg = {
#                         "event": "media", 
#                         "streamSid": convo.stream_sid, 
#                         "media": {"payload": audio_payload}
#                     }
#                     await caller_ws.send_json(msg)
            
#             elif msg_type == "agent_response_end":
#                 # End of a response from the agent.
#                 pass
            
#             # This handles unexpected messages, including the initial session_init message.
#             elif msg_type:
#                 logger.debug(f"Received message of type '{msg_type}' from ElevenLabs.")

#     except (ConnectionClosedError, WebSocketException) as e:
#         logger.error(f"An error occurred in the AI stream handler for SID {convo.stream_sid}: {e}")
#     except Exception as e:
#         logger.error(f"An unexpected error occurred in AI stream handler for SID {convo.stream_sid}: {e}", exc_info=True)
#     finally:
#         logger.info(f"AI stream handler for SID {convo.stream_sid} is closing. Closing caller WebSocket.")
#         await caller_ws.close()



#############
#33333333333333333


# # twilio_routes.py
# import json
# import logging
# import asyncio
# from fastapi import APIRouter, Request, HTTPException, WebSocket, WebSocketDisconnect
# from fastapi.responses import Response
# from typing import Dict
# from urllib.parse import unquote
# from websockets.exceptions import ConnectionClosedError, WebSocketException
# from twilio.twiml.voice_response import VoiceResponse
# from models import ConversationData
# from twilio_utils import create_twilio_call
# from elevenlabs_ws import connect_to_elevenlabs

# router = APIRouter()
# logger = logging.getLogger(__name__)

# conversations: Dict[str, ConversationData] = {}

# # --- WebSocket Stream Handler for AI ---
# # This function is responsible for listening to ElevenLabs and sending audio back to Twilio.
# # async def handle_ai_stream(ai_ws: WebSocket, caller_ws: WebSocket, convo: ConversationData):
# #     """
# #     Handles the stream of audio coming from the AI agent (ElevenLabs)
# #     and sends it back to the caller via Twilio's WebSocket.
# #     """
# #     logger.info(f"Starting AI stream handler for SID: {convo.stream_sid}")
# #     try:
# #         # Loop to receive messages from ElevenLabs
# #         async for raw_msg in ai_ws:
# #             data = json.loads(raw_msg)
# #             msg_type = data.get("type")

# #             if msg_type == "conversation_start":
# #                 # Wait for the conversation_start message to get the ID.
# #                 convo_id = data.get("conversation_id")
# #                 if convo_id:
# #                     logger.info(f"ElevenLabs conversation started. Conversation ID: {convo_id} for SID: {convo.stream_sid}")
# #                 else:
# #                     logger.warning("Received conversation_start but no conversation_id.")

# #             elif msg_type == "audio":
# #                 # The ElevenLabs API now sends audio directly under the "audio_base_64" key in the "audio" event.
# #                 audio_payload = data.get("audio_base_64")
# #                 if audio_payload:
# #                     msg = {
# #                         "event": "media",
# #                         "streamSid": convo.stream_sid,
# #                         "media": {"payload": audio_payload}
# #                     }
# #                     await caller_ws.send_json(msg)

# #             elif msg_type == "agent_response_end":
# #                 # End of a response from the agent.
# #                 pass

# #             # This handles unexpected messages, including the initial session_init message.
# #             elif msg_type:
# #                 logger.debug(f"Received message of type '{msg_type}' from ElevenLabs.")

# #     except (ConnectionClosedError, WebSocketException) as e:
# #         logger.error(f"An error occurred in the AI stream handler for SID {convo.stream_sid}: {e}")
# #     except Exception as e:
# #         logger.error(f"An unexpected error occurred in AI stream handler for SID {convo.stream_sid}: {e}", exc_info=True)
# #     finally:
# #         logger.info(f"AI stream handler for SID {convo.stream_sid} is closing. Closing caller WebSocket.")
# #         await caller_ws.close()




# # new
# async def handle_ai_stream(ai_ws, caller_ws: WebSocket, convo: ConversationData):
#     """
#     Handles the stream of audio coming from the AI agent (ElevenLabs)
#     and sends it back to the caller via Twilio's WebSocket.
#     """
#     logger.info(f"Starting AI stream handler for SID: {convo.stream_sid}")
#     try:
#         # Loop to receive messages from ElevenLabs
#         async for raw_msg in ai_ws:
#             try:
#                 data = json.loads(raw_msg)
#                 msg_type = data.get("type")
                
#                 logger.debug(f"Received message from ElevenLabs: type='{msg_type}' for SID: {convo.stream_sid}")

#                 if msg_type == "conversation_initiation_metadata":
#                     # Initial conversation setup
#                     conversation_id = data.get("conversation_id")
#                     if conversation_id:
#                         logger.info(f"ElevenLabs conversation initiated. ID: {conversation_id} for SID: {convo.stream_sid}")

#                 elif msg_type == "audio":
#                     # Audio from ElevenLabs - send to Twilio
#                     audio_b64 = data.get("audio_base_64") or data.get("audio")
#                     if audio_b64:
#                         logger.debug(f"Forwarding audio from ElevenLabs to Twilio for SID: {convo.stream_sid}")
#                         msg = {
#                             "event": "media",
#                             "streamSid": convo.stream_sid,
#                             "media": {"payload": audio_b64}
#                         }
#                         await caller_ws.send_json(msg)

#                 elif msg_type == "agent_response":
#                     # Text response from agent
#                     text = data.get("agent_response", {}).get("text", "")
#                     if text:
#                         logger.info(f"Agent response: {text} for SID: {convo.stream_sid}")

#                 elif msg_type == "agent_response_end":
#                     # End of agent response
#                     logger.debug(f"Agent response ended for SID: {convo.stream_sid}")

#                 elif msg_type == "conversation_message":
#                     # Alternative message format
#                     text = data.get("text", "")
#                     if text:
#                         logger.info(f"Agent says: {text} for SID: {convo.stream_sid}")

#                 else:
#                     # Log unknown message types for debugging
#                     logger.debug(f"Unknown message type '{msg_type}' from ElevenLabs: {data}")

#             except json.JSONDecodeError as e:
#                 logger.error(f"Failed to parse ElevenLabs message: {e}")
#                 continue

#     except Exception as e:
#         logger.error(f"Error in AI stream handler for SID {convo.stream_sid}: {e}", exc_info=True)
#     finally:
#         logger.info(f"AI stream handler for SID {convo.stream_sid} is closing.")
# # --- Twilio API Endpoints ---
# @router.post("/incoming-call")
# async def incoming_call(request: Request):
#     """Handles an inbound call from Twilio and returns TwiML to start the WebSocket stream."""
#     logger.info("Received POST request on /incoming-call.")
#     form = await request.form()
#     caller = form.get("From")
#     logger.info(f"Incoming call from {caller}.")

#     domain = request.headers.get("host")
#     if not domain:
#         logger.error("Host header is missing.")
#         raise HTTPException(status_code=500, detail="Host header is missing")

#     response = VoiceResponse()
#     connect = response.connect()
#     ws_url = f"wss://{domain}/media-stream"
#     stream = connect.stream(url=ws_url)
#     stream.parameter(name="caller_phone", value=caller)
#     stream.parameter(name="direction", value="inbound")

#     twiml_response = str(response)
#     logger.debug(f"TwiML response generated for inbound call: {twiml_response}")

#     return Response(twiml_response, media_type="application/xml")

# @router.post("/outbound-call")
# async def outbound_call(body: Dict):
#     """API endpoint to initiate an outbound call."""
#     logger.info("Received POST request on /outbound-call to initiate a new call.")
#     number = body.get("number")
#     prompt = body.get("prompt", "")
#     host = body.get("host")

#     if not number or not host:
#         logger.warning("Outbound call request failed: 'number' and 'host' are required fields.")
#         raise HTTPException(status_code=400, detail="Phone number and host are required")

#     logger.info(f"Attempting to create an outbound call to {number} with prompt: {prompt}")
#     result = await create_twilio_call(number, prompt, host)

#     if not result:
#         logger.error("Failed to create outbound call via Twilio API.")
#         raise HTTPException(status_code=500, detail="Call failed")

#     call_sid = result.get("sid")
#     logger.info(f"Outbound call successfully initiated. Call SID: {call_sid}")
#     return {"success": True, "message": "Call initiated", "callSid": call_sid}

# @router.post("/outbound-call-twiml")
# async def outbound_call_twiml(request: Request):
#     """TwiML endpoint for outbound calls, triggered by the Twilio REST API."""
#     logger.info("Received POST request on /outbound-call-twiml from Twilio.")
#     caller = request.query_params.get("number")
#     prompt = request.query_params.get("prompt")

#     logger.debug(f"Received parameters: number={caller}, prompt={prompt}")

#     domain = request.headers.get("host")
#     if not domain:
#         logger.error("Host header is missing for outbound TwiML.")
#         raise HTTPException(status_code=500, detail="Host header is missing")

#     response = VoiceResponse()
#     connect = response.connect()
#     ws_url = f"wss://{domain}/media-stream"
#     stream = connect.stream(url=ws_url)
#     stream.parameter(name="caller_phone", value=caller)
#     stream.parameter(name="direction", value="outbound")
#     stream.parameter(name="prompt", value=prompt)

#     twiml_response = str(response)
#     logger.debug(f"TwiML response generated for outbound call: {twiml_response}")

#     return Response(twiml_response, media_type="application/xml")

# # --- Main WebSocket Endpoint ---
# @router.websocket("/media-stream")
# async def media_stream(ws: WebSocket):
#     """WebSocket endpoint to relay audio between Twilio and ElevenLabs."""
#     logger.info("Twilio WebSocket endpoint hit. Accepting connection.")
#     await ws.accept()

#     convo: ConversationData = None
#     elevenlabs_ws = None

#     try:
#         logger.info("Starting WebSocket message loop.")
#         while True:
#             msg = await ws.receive_json()
#             event = msg.get("event")

#             if event == "start":
#                 sid = msg["start"]["streamSid"]
#                 call_sid = msg["start"]["callSid"]
#                 params = msg["start"]["customParameters"]

#                 caller = unquote(params["caller_phone"])
#                 direction = unquote(params["direction"])
#                 prompt = unquote(params.get("prompt", ""))

#                 logger.info(f"Start event received. New conversation: SID={sid}, CallSID={call_sid}, Caller={caller}, Direction={direction}")
#                 convo = ConversationData(sid, call_sid, caller, direction, prompt)
#                 conversations[sid] = convo

#                 # Connect to ElevenLabs using the function from the other file
#                 elevenlabs_ws = await connect_to_elevenlabs(
#                     caller_phone=caller,
#                     is_inbound=(direction == "inbound"),
#                     prompt=prompt
#                 )

#                 # The `connect_to_elevenlabs` function will raise an exception if it fails to connect.
#                 # So, if we reach this point, the connection is considered open.
#                 ################
#                 # if elevenlabs_ws:
#                 #     asyncio.create_task(handle_ai_stream(elevenlabs_ws, ws, convo))
#                 # else:
#                 #     logger.error("ElevenLabs WebSocket connection failed or returned None.")
#                 #     # Gracefully end the stream if the connection fails
#                 #     await ws.send_json({"event": "stop", "streamSid": sid})

#                 if elevenlabs_ws:
#                     logger.info(f"ElevenLabs WebSocket state: {elevenlabs_ws.state}")  # <-- ADD THIS LINE
#                     asyncio.create_task(handle_ai_stream(elevenlabs_ws, ws, convo))
#                 else:
#                     logger.error("ElevenLabs WebSocket connection failed or returned None.")
#                     # Gracefully end the stream if the connection fails
#                     await ws.send_json({"event": "stop", "streamSid": sid})


#             # elif event == "media":
#             #     if "media" in msg and "payload" in msg["media"] and elevenlabs_ws:
#             #         logger.debug(f"Received media chunk from Twilio. Sending to ElevenLabs for SID: {convo.stream_sid}")

#             #         # The Twilio payload is in a specific format, so it needs to be packaged
#             #         # in the ElevenLabs-specific JSON structure.
#             #         await elevenlabs_ws.send(json.dumps({"user_audio_chunk": msg["media"]["payload"]}))
#             elif event == "media":
#                 if "media" in msg and "payload" in msg["media"] and elevenlabs_ws:
#                     payload_length = len(msg["media"]["payload"])
#                     logger.debug(f"Received {payload_length} bytes of audio from Twilio for SID: {convo.stream_sid}")

#                     # Send audio to ElevenLabs in the correct format
#                     audio_message = {
#                         "user_audio_chunk": msg["media"]["payload"]
#                     }
#                     await elevenlabs_ws.send(json.dumps(audio_message))

#             elif event == "stop":
#                 logger.info(f"Stop event received from Twilio for SID: {convo.stream_sid}. Ending conversation.")
#                 if elevenlabs_ws:
#                     # Cleanly end the conversation with ElevenLabs
#                     await elevenlabs_ws.send(json.dumps({"type": "end_conversation"}))
#                 break
#     except WebSocketDisconnect:
#         logger.info(f"Twilio WebSocket disconnected for SID: {convo.stream_sid if convo else 'N/A'}.")
#     except Exception as e:
#         logger.error(f"An error occurred in the main WebSocket loop: {e}", exc_info=True)
#     finally:
#         if elevenlabs_ws:
#             logger.info(f"Closing ElevenLabs WebSocket for SID: {convo.stream_sid if convo else 'N/A'}.")
#             await elevenlabs_ws.close()
#         if convo and convo.stream_sid in conversations:
#             logger.info(f"Removing conversation from active list for SID: {convo.stream_sid}.")
#             del conversations[convo.stream_sid]

#above workable code 








##########333below also wrkable



# ######
# # twilio_routes.py
# import json
# import logging
# import asyncio
# from fastapi import APIRouter, Request, HTTPException, WebSocket, WebSocketDisconnect
# from fastapi.responses import Response
# from typing import Dict
# from urllib.parse import unquote
# from websockets.exceptions import ConnectionClosedError, WebSocketException
# from twilio.twiml.voice_response import VoiceResponse
# from models import ConversationData
# from twilio_utils import create_twilio_call
# from elevenlabs_ws import connect_to_elevenlabs

# router = APIRouter()
# logger = logging.getLogger(__name__)

# conversations: Dict[str, ConversationData] = {}

# async def handle_ai_stream(ai_ws, caller_ws: WebSocket, convo: ConversationData):
#     """
#     Handles the stream of audio coming from the AI agent (ElevenLabs)
#     and sends it back to the caller via Twilio's WebSocket.
#     """
#     logger.info(f"[AI_STREAM] Starting AI stream handler for SID: {convo.stream_sid}")
#     logger.info(f"[AI_STREAM] WebSocket connection status: {ai_ws.state if hasattr(ai_ws, 'state') else 'unknown'}")
    
#     try:
#         logger.info(f"[AI_STREAM] About to start listening for messages from ElevenLabs...")
#         message_count = 0
        
#         # Loop to receive messages from ElevenLabs
#         async for raw_msg in ai_ws:
#             message_count += 1
#             logger.info(f"[AI_STREAM] Message #{message_count} received from ElevenLabs")
#             logger.info(f"[AI_STREAM] Raw message: {raw_msg}")
            
#             try:
#                 data = json.loads(raw_msg)
#                 msg_type = data.get("type")
                
#                 logger.info(f"[AI_STREAM] Parsed message type: '{msg_type}' for SID: {convo.stream_sid}")
#                 logger.info(f"[AI_STREAM] Full parsed data: {data}")

#                 if msg_type == "conversation_initiation_metadata":
#                     logger.info(f"[AI_STREAM] Processing conversation initiation metadata")
#                     conversation_id = data.get("conversation_id")
#                     if conversation_id:
#                         logger.info(f"[AI_STREAM] ElevenLabs conversation initiated. ID: {conversation_id} for SID: {convo.stream_sid}")
#                     else:
#                         logger.warning(f"[AI_STREAM] No conversation_id found in initiation metadata")

#                 elif msg_type == "audio":
#                     logger.info(f"[AI_STREAM] Audio message received from ElevenLabs")
#                     audio_b64 = data.get("audio_base_64") or data.get("audio")
#                     if audio_b64:
#                         audio_length = len(audio_b64)
#                         logger.info(f"[AI_STREAM] Audio data found, base64 length: {audio_length} characters")
#                         logger.info(f"[AI_STREAM] Sending audio to Twilio for SID: {convo.stream_sid}")
                        
#                         msg = {
#                             "event": "media",
#                             "streamSid": convo.stream_sid,
#                             "media": {"payload": audio_b64}
#                         }
#                         await caller_ws.send_json(msg)
#                         logger.info(f"[AI_STREAM] Successfully sent audio to Twilio")
#                     else:
#                         logger.warning(f"[AI_STREAM] Audio message received but no audio data found")

#                 elif msg_type == "agent_response":
#                     logger.info(f"[AI_STREAM] Agent response message received")
#                     text = data.get("agent_response", {}).get("text", "")
#                     if text:
#                         logger.info(f"[AI_STREAM] Agent response text: {text} for SID: {convo.stream_sid}")
#                     else:
#                         logger.info(f"[AI_STREAM] Agent response received but no text found")

#                 elif msg_type == "agent_response_end":
#                     logger.info(f"[AI_STREAM] Agent response ended for SID: {convo.stream_sid}")

#                 elif msg_type == "conversation_message":
#                     logger.info(f"[AI_STREAM] Conversation message received")
#                     text = data.get("text", "")
#                     if text:
#                         logger.info(f"[AI_STREAM] Agent says: {text} for SID: {convo.stream_sid}")
#                     else:
#                         logger.info(f"[AI_STREAM] Conversation message received but no text found")

#                 elif msg_type == "user_message":
#                     logger.info(f"[AI_STREAM] User message received: {data}")

#                 elif msg_type == "ping":
#                     logger.info(f"[AI_STREAM] Ping received from ElevenLabs")

#                 else:
#                     logger.info(f"[AI_STREAM] Unknown message type '{msg_type}' from ElevenLabs")
#                     logger.info(f"[AI_STREAM] Unknown message data: {data}")

#             except json.JSONDecodeError as e:
#                 logger.error(f"[AI_STREAM] Failed to parse ElevenLabs message: {e}")
#                 logger.error(f"[AI_STREAM] Raw message that failed parsing: {raw_msg}")
#                 continue

#     except ConnectionClosedError as e:
#         logger.error(f"[AI_STREAM] ElevenLabs WebSocket connection closed: {e}")
#     except WebSocketException as e:
#         logger.error(f"[AI_STREAM] WebSocket exception: {e}")
#     except Exception as e:
#         logger.error(f"[AI_STREAM] Unexpected error in AI stream handler for SID {convo.stream_sid}: {e}", exc_info=True)
#     finally:
#         logger.info(f"[AI_STREAM] AI stream handler for SID {convo.stream_sid} is closing")
#         logger.info(f"[AI_STREAM] Total messages received from ElevenLabs: {message_count}")

# # --- Twilio API Endpoints ---
# @router.post("/incoming-call")
# async def incoming_call(request: Request):
#     """Handles an inbound call from Twilio and returns TwiML to start the WebSocket stream."""
#     logger.info("[INCOMING] Received POST request on /incoming-call")
#     form = await request.form()
#     caller = form.get("From")
#     logger.info(f"[INCOMING] Incoming call from {caller}")

#     domain = request.headers.get("host")
#     if not domain:
#         logger.error("[INCOMING] Host header is missing")
#         raise HTTPException(status_code=500, detail="Host header is missing")

#     response = VoiceResponse()
#     connect = response.connect()
#     ws_url = f"wss://{domain}/media-stream"
#     stream = connect.stream(url=ws_url)
#     stream.parameter(name="caller_phone", value=caller)
#     stream.parameter(name="direction", value="inbound")

#     twiml_response = str(response)
#     logger.info(f"[INCOMING] TwiML response generated: {twiml_response}")

#     return Response(twiml_response, media_type="application/xml")

# @router.post("/outbound-call")
# async def outbound_call(body: Dict):
#     """API endpoint to initiate an outbound call."""
#     logger.info("[OUTBOUND] Received POST request on /outbound-call to initiate a new call")
#     number = body.get("number")
#     prompt = body.get("prompt", "")
#     host = body.get("host")

#     logger.info(f"[OUTBOUND] Call parameters - Number: {number}, Prompt: {prompt}, Host: {host}")

#     if not number or not host:
#         logger.warning("[OUTBOUND] Outbound call request failed: 'number' and 'host' are required fields")
#         raise HTTPException(status_code=400, detail="Phone number and host are required")

#     logger.info(f"[OUTBOUND] Attempting to create an outbound call to {number} with prompt: {prompt}")
#     result = await create_twilio_call(number, prompt, host)

#     if not result:
#         logger.error("[OUTBOUND] Failed to create outbound call via Twilio API")
#         raise HTTPException(status_code=500, detail="Call failed")

#     call_sid = result.get("sid")
#     logger.info(f"[OUTBOUND] Outbound call successfully initiated. Call SID: {call_sid}")
#     return {"success": True, "message": "Call initiated", "callSid": call_sid}

# @router.post("/outbound-call-twiml")
# async def outbound_call_twiml(request: Request):
#     """TwiML endpoint for outbound calls, triggered by the Twilio REST API."""
#     logger.info("[OUTBOUND_TWIML] Received POST request on /outbound-call-twiml from Twilio")
#     caller = request.query_params.get("number")
#     prompt = request.query_params.get("prompt")

#     logger.info(f"[OUTBOUND_TWIML] Received parameters: number={caller}, prompt={prompt}")

#     domain = request.headers.get("host")
#     if not domain:
#         logger.error("[OUTBOUND_TWIML] Host header is missing for outbound TwiML")
#         raise HTTPException(status_code=500, detail="Host header is missing")

#     response = VoiceResponse()
#     connect = response.connect()
#     ws_url = f"wss://{domain}/media-stream"
#     stream = connect.stream(url=ws_url)
#     stream.parameter(name="caller_phone", value=caller)
#     stream.parameter(name="direction", value="outbound")
#     stream.parameter(name="prompt", value=prompt)

#     twiml_response = str(response)
#     logger.info(f"[OUTBOUND_TWIML] TwiML response generated: {twiml_response}")

#     return Response(twiml_response, media_type="application/xml")

# # --- Main WebSocket Endpoint ---
# @router.websocket("/media-stream")
# async def media_stream(ws: WebSocket):
#     """WebSocket endpoint to relay audio between Twilio and ElevenLabs."""
#     logger.info("[WEBSOCKET] Twilio WebSocket endpoint hit. Accepting connection")
#     await ws.accept()
#     logger.info("[WEBSOCKET] WebSocket connection accepted")

#     convo: ConversationData = None
#     elevenlabs_ws = None

#     try:
#         logger.info("[WEBSOCKET] Starting WebSocket message loop")
#         message_count = 0
        
#         while True:
#             logger.info(f"[WEBSOCKET] Waiting for message from Twilio...")
#             msg = await ws.receive_json()
#             message_count += 1
#             event = msg.get("event")
            
#             logger.info(f"[WEBSOCKET] Message #{message_count} received from Twilio, event: {event}")
#             logger.info(f"[WEBSOCKET] Full message: {msg}")

#             if event == "start":
#                 logger.info("[WEBSOCKET] Processing START event")
#                 sid = msg["start"]["streamSid"]
#                 call_sid = msg["start"]["callSid"]
#                 params = msg["start"]["customParameters"]

#                 caller = unquote(params["caller_phone"])
#                 direction = unquote(params["direction"])
#                 prompt = unquote(params.get("prompt", ""))

#                 logger.info(f"[WEBSOCKET] Start event received - SID: {sid}, CallSID: {call_sid}, Caller: {caller}, Direction: {direction}, Prompt: {prompt}")
#                 convo = ConversationData(sid, call_sid, caller, direction, prompt)
#                 conversations[sid] = convo
#                 logger.info(f"[WEBSOCKET] Created conversation object and stored in conversations dict")

#                 logger.info(f"[WEBSOCKET] About to connect to ElevenLabs...")
#                 # elevenlabs_ws = await connect_to_elevenlabs(
#                 #     caller_phone=caller,
#                 #     is_inbound=(direction == "inbound"),
#                 #     prompt=prompt
#                 # )
#                 elevenlabs_ws = await connect_to_elevenlabs(
#                 caller_phone=caller,
#                 is_inbound=(direction == "inbound"),
#                 prompt=prompt,
#                 twilio_ws=ws   # <-- add this argument
#                 )


#                 if elevenlabs_ws:
#                     logger.info(f"[WEBSOCKET] ElevenLabs WebSocket connection successful")
#                     logger.info(f"[WEBSOCKET] ElevenLabs WebSocket state: {elevenlabs_ws.state}")
#                     logger.info(f"[WEBSOCKET] Starting AI stream handler task...")
#                     asyncio.create_task(handle_ai_stream(elevenlabs_ws, ws, convo))
#                     logger.info(f"[WEBSOCKET] AI stream handler task started")
#                 else:
#                     logger.error("[WEBSOCKET] ElevenLabs WebSocket connection failed or returned None")
#                     await ws.send_json({"event": "stop", "streamSid": sid})

#             elif event == "media":
#                 if "media" in msg and "payload" in msg["media"] and elevenlabs_ws and convo:
#                     payload_length = len(msg["media"]["payload"])
#                     logger.info(f"[WEBSOCKET] MEDIA event - Received {payload_length} bytes of audio from Twilio for SID: {convo.stream_sid}")

#                     audio_message = {
#                         "user_audio_chunk": msg["media"]["payload"]
#                     }
#                     logger.info(f"[WEBSOCKET] Sending audio to ElevenLabs...")
#                     await elevenlabs_ws.send(json.dumps(audio_message))
#                     logger.info(f"[WEBSOCKET] Audio sent to ElevenLabs successfully")
#                 else:
#                     if not elevenlabs_ws:
#                         logger.warning("[WEBSOCKET] MEDIA event received but ElevenLabs WebSocket is None")
#                     if not convo:
#                         logger.warning("[WEBSOCKET] MEDIA event received but conversation object is None")
#                     if "media" not in msg or "payload" not in msg["media"]:
#                         logger.warning("[WEBSOCKET] MEDIA event received but no payload found")

#             elif event == "stop":
#                 logger.info(f"[WEBSOCKET] STOP event received from Twilio for SID: {convo.stream_sid if convo else 'N/A'}")
#                 if elevenlabs_ws:
#                     logger.info("[WEBSOCKET] Sending end conversation message to ElevenLabs")
#                     await elevenlabs_ws.send(json.dumps({"type": "end_conversation"}))
#                 break

#             else:
#                 logger.info(f"[WEBSOCKET] Unknown event received: {event}")

#     except WebSocketDisconnect:
#         logger.info(f"[WEBSOCKET] Twilio WebSocket disconnected for SID: {convo.stream_sid if convo else 'N/A'}")
#     except Exception as e:
#         logger.error(f"[WEBSOCKET] An error occurred in the main WebSocket loop: {e}", exc_info=True)
#     finally:
#         if elevenlabs_ws:
#             logger.info(f"[WEBSOCKET] Closing ElevenLabs WebSocket for SID: {convo.stream_sid if convo else 'N/A'}")
#             await elevenlabs_ws.close()
#         if convo and convo.stream_sid in conversations:
#             logger.info(f"[WEBSOCKET] Removing conversation from active list for SID: {convo.stream_sid}")
#             del conversations[convo.stream_sid]
#         logger.info(f"[WEBSOCKET] WebSocket cleanup completed. Total Twilio messages processed: {message_count}")


  
######
# workable 
# twilio_routes.py
# import json
# import logging
# import asyncio
# import base64
# from fastapi import APIRouter, Request, HTTPException, WebSocket, WebSocketDisconnect
# from fastapi.responses import Response
# from typing import Dict
# from urllib.parse import unquote
# from websockets.exceptions import ConnectionClosedError, WebSocketException
# from twilio.twiml.voice_response import VoiceResponse
# from models import ConversationData
# from twilio_utils import create_twilio_call
# from elevenlabs_ws import connect_to_elevenlabs

# router = APIRouter()
# logger = logging.getLogger(__name__)

# conversations: Dict[str, ConversationData] = {}

# async def handle_ai_stream(ai_ws, caller_ws: WebSocket, convo: ConversationData):
#     logger.info(f"[AI_STREAM] Starting AI stream handler for SID: {convo.stream_sid}")
#     logger.info(f"[AI_STREAM] WebSocket connection status: {ai_ws.state if hasattr(ai_ws, 'state') else 'unknown'}")
    
#     try:
#         logger.info(f"[AI_STREAM] About to start listening for messages from ElevenLabs...")
#         message_count = 0
        
#         async for raw_msg in ai_ws:
#             message_count += 1
#             logger.info(f"[AI_STREAM] Message #{message_count} received from ElevenLabs")
#             logger.info(f"[AI_STREAM] Raw message: {raw_msg}")
            
#             try:
#                 data = json.loads(raw_msg)
#                 msg_type = data.get("type")
                
#                 logger.info(f"[AI_STREAM] Parsed message type: '{msg_type}' for SID: {convo.stream_sid}")
#                 logger.info(f"[AI_STREAM] Full parsed data: {data}")

#                 if msg_type == "conversation_initiation_metadata":
#                     logger.info(f"[AI_STREAM] Processing conversation initiation metadata")
#                     conversation_id = data.get("conversation_id")
#                     if conversation_id:
#                         logger.info(f"[AI_STREAM] ElevenLabs conversation initiated. ID: {conversation_id} for SID: {convo.stream_sid}")
#                     else:
#                         logger.warning(f"[AI_STREAM] No conversation_id found in initiation metadata")

#                 elif msg_type == "audio":
#                     logger.info(f"[AI_STREAM] Audio message received from ElevenLabs")
#                     audio_b64 = data.get("audio_base_64") or data.get("audio")
#                     if audio_b64:
#                         audio_length = len(audio_b64)
#                         logger.info(f"[AI_STREAM] Audio data found, base64 length: {audio_length} characters")
#                         logger.info(f"[AI_STREAM] Sending audio to Twilio for SID: {convo.stream_sid}")
                        
#                         msg = {
#                             "event": "media",
#                             "streamSid": convo.stream_sid,
#                             "media": {"payload": audio_b64}
#                         }
#                         await caller_ws.send_json(msg)
#                         logger.info(f"[AI_STREAM] Successfully sent audio to Twilio")
#                     else:
#                         logger.warning(f"[AI_STREAM] Audio message received but no audio data found")

#                 elif msg_type == "agent_response":
#                     logger.info(f"[AI_STREAM] Agent response message received")
#                     text = data.get("agent_response", {}).get("text", "")
#                     if text:
#                         logger.info(f"[AI_STREAM] Agent response text: {text} for SID: {convo.stream_sid}")
#                     else:
#                         logger.info(f"[AI_STREAM] Agent response received but no text found")

#                 elif msg_type == "agent_response_end":
#                     logger.info(f"[AI_STREAM] Agent response ended for SID: {convo.stream_sid}")

#                 elif msg_type == "conversation_message":
#                     logger.info(f"[AI_STREAM] Conversation message received")
#                     text = data.get("text", "")
#                     if text:
#                         logger.info(f"[AI_STREAM] Agent says: {text} for SID: {convo.stream_sid}")
#                     else:
#                         logger.info(f"[AI_STREAM] Conversation message received but no text found")

#                 elif msg_type == "user_message":
#                     logger.info(f"[AI_STREAM] User message received: {data}")

#                 elif msg_type == "ping":
#                     logger.info(f"[AI_STREAM] Ping received from ElevenLabs")

#                 else:
#                     logger.info(f"[AI_STREAM] Unknown message type '{msg_type}' from ElevenLabs")
#                     logger.info(f"[AI_STREAM] Unknown message data: {data}")

#             except json.JSONDecodeError as e:
#                 logger.error(f"[AI_STREAM] Failed to parse ElevenLabs message: {e}")
#                 logger.error(f"[AI_STREAM] Raw message that failed parsing: {raw_msg}")
#                 continue

#     except ConnectionClosedError as e:
#         logger.error(f"[AI_STREAM] ElevenLabs WebSocket connection closed: {e}")
#     except WebSocketException as e:
#         logger.error(f"[AI_STREAM] WebSocket exception: {e}")
#     except Exception as e:
#         logger.error(f"[AI_STREAM] Unexpected error in AI stream handler for SID {convo.stream_sid}: {e}", exc_info=True)
#     finally:
#         logger.info(f"[AI_STREAM] AI stream handler for SID {convo.stream_sid} is closing")
#         logger.info(f"[AI_STREAM] Total messages received from ElevenLabs: {message_count}")

# @router.post("/incoming-call")
# async def incoming_call(request: Request):
#     logger.info("[INCOMING] Received POST request on /incoming-call")
#     form = await request.form()
#     caller = form.get("From")
#     logger.info(f"[INCOMING] Incoming call from {caller}")

#     domain = request.headers.get("host")
#     if not domain:
#         logger.error("[INCOMING] Host header is missing")
#         raise HTTPException(status_code=500, detail="Host header is missing")

#     response = VoiceResponse()
#     connect = response.connect()
#     ws_url = f"wss://{domain}/media-stream"
#     stream = connect.stream(url=ws_url)
#     stream.parameter(name="caller_phone", value=caller)
#     stream.parameter(name="direction", value="inbound")

#     twiml_response = str(response)
#     logger.info(f"[INCOMING] TwiML response generated: {twiml_response}")

#     return Response(twiml_response, media_type="application/xml")

# @router.post("/outbound-call")
# async def outbound_call(body: Dict):
#     logger.info("[OUTBOUND] Received POST request on /outbound-call to initiate a new call")
#     number = body.get("number")
#     prompt = body.get("prompt", "")
#     host = body.get("host")

#     logger.info(f"[OUTBOUND] Call parameters - Number: {number}, Prompt: {prompt}, Host: {host}")

#     if not number or not host:
#         logger.warning("[OUTBOUND] Outbound call request failed: 'number' and 'host' are required fields")
#         raise HTTPException(status_code=400, detail="Phone number and host are required")

#     logger.info(f"[OUTBOUND] Attempting to create an outbound call to {number} with prompt: {prompt}")
#     result = await create_twilio_call(number, prompt, host)

#     if not result:
#         logger.error("[OUTBOUND] Failed to create outbound call via Twilio API")
#         raise HTTPException(status_code=500, detail="Call failed")

#     call_sid = result.get("sid")
#     logger.info(f"[OUTBOUND] Outbound call successfully initiated. Call SID: {call_sid}")
#     return {"success": True, "message": "Call initiated", "callSid": call_sid}

# @router.post("/outbound-call-twiml")
# async def outbound_call_twiml(request: Request):
#     logger.info("[OUTBOUND_TWIML] Received POST request on /outbound-call-twiml from Twilio")
#     caller = request.query_params.get("number")
#     prompt = request.query_params.get("prompt")

#     logger.info(f"[OUTBOUND_TWIML] Received parameters: number={caller}, prompt={prompt}")

#     domain = request.headers.get("host")
#     if not domain:
#         logger.error("[OUTBOUND_TWIML] Host header is missing for outbound TwiML")
#         raise HTTPException(status_code=500, detail="Host header is missing")

#     response = VoiceResponse()
#     connect = response.connect()
#     ws_url = f"wss://{domain}/media-stream"
#     stream = connect.stream(url=ws_url)
#     stream.parameter(name="caller_phone", value=caller)
#     stream.parameter(name="direction", value="outbound")
#     stream.parameter(name="prompt", value=prompt)

#     twiml_response = str(response)
#     logger.info(f"[OUTBOUND_TWIML] TwiML response generated: {twiml_response}")

#     return Response(twiml_response, media_type="application/xml")

# @router.websocket("/media-stream")
# async def media_stream(ws: WebSocket):
#     logger.info("[WEBSOCKET] Twilio WebSocket endpoint hit. Accepting connection")
#     await ws.accept()
#     logger.info("[WEBSOCKET] WebSocket connection accepted")

#     convo: ConversationData = None
#     elevenlabs_ws = None

#     try:
#         logger.info("[WEBSOCKET] Starting WebSocket message loop")
#         message_count = 0

#         while True:
#             logger.info(f"[WEBSOCKET] Waiting for message from Twilio...")
#             msg = await ws.receive_json()
#             message_count += 1
#             event = msg.get("event")

#             logger.info(f"[WEBSOCKET] Message #{message_count} received from Twilio, event: {event}")
#             logger.info(f"[WEBSOCKET] Full message: {msg}")

#             if event == "start":
#                 logger.info("[WEBSOCKET] Processing START event")
#                 sid = msg["start"]["streamSid"]
#                 call_sid = msg["start"]["callSid"]
#                 params = msg["start"]["customParameters"]

#                 caller = unquote(params["caller_phone"])
#                 direction = unquote(params["direction"])
#                 prompt = unquote(params.get("prompt", ""))

#                 logger.info(f"[WEBSOCKET] Start event received - SID: {sid}, CallSID: {call_sid}, Caller: {caller}, Direction: {direction}, Prompt: {prompt}")
#                 convo = ConversationData(sid, call_sid, caller, direction, prompt)
#                 conversations[sid] = convo
#                 logger.info(f"[WEBSOCKET] Created conversation object and stored in conversations dict")

#                 logger.info(f"[WEBSOCKET] About to connect to ElevenLabs...")
#                 elevenlabs_ws = await connect_to_elevenlabs(
#                     caller_phone=caller,
#                     is_inbound=(direction == "inbound"),
#                     prompt=prompt,
#                     twilio_ws=ws  # <-- added this arg to pass Twilio WebSocket to ElevenLabs WS function
#                 )

#                 if elevenlabs_ws:
#                     logger.info(f"[WEBSOCKET] ElevenLabs WebSocket connection successful")
#                     logger.info(f"[WEBSOCKET] ElevenLabs WebSocket state: {elevenlabs_ws.state}")
#                     logger.info(f"[WEBSOCKET] Starting AI stream handler task...")
#                     asyncio.create_task(handle_ai_stream(elevenlabs_ws, ws, convo))
#                     logger.info(f"[WEBSOCKET] AI stream handler task started")
#                 else:
#                     logger.error("[WEBSOCKET] ElevenLabs WebSocket connection failed or returned None")
#                     await ws.send_json({"event": "stop", "streamSid": sid})

#             elif event == "media":
#                 if "media" in msg and "payload" in msg["media"]:
#                     audio_b64 = msg["media"]["payload"]
#                     payload_length = len(audio_b64)

#                     # Decode base64 to raw bytes
#                     audio_bytes = base64.b64decode(audio_b64)

#                     # Hex preview of first 20 bytes
#                     hex_preview = audio_bytes[:20].hex()

#                     # Log chunk info and hex preview
#                     logger.info(f"[WEBSOCKET] MEDIA event - Received {payload_length} base64 chars, decoded to {len(audio_bytes)} bytes of audio from Twilio for SID: {convo.stream_sid if convo else 'N/A'}")
#                     logger.debug(f"[WEBSOCKET] Audio bytes preview (first 20 bytes): {hex_preview}")

#                     if elevenlabs_ws and convo:
#                         audio_message = {
#                             "user_audio_chunk": audio_b64
#                         }
#                         logger.info(f"[WEBSOCKET] Sending audio to ElevenLabs...")
#                         await elevenlabs_ws.send(json.dumps(audio_message))
#                         logger.info(f"[WEBSOCKET] Audio sent to ElevenLabs successfully")
#                     else:
#                         logger.warning("[WEBSOCKET] ElevenLabs WebSocket or conversation object is None. Audio not forwarded.")
#                 else:
#                     logger.warning("[WEBSOCKET] MEDIA event received but no payload found")

#             elif event == "stop":
#                 logger.info(f"[WEBSOCKET] STOP event received from Twilio for SID: {convo.stream_sid if convo else 'N/A'}")
#                 if elevenlabs_ws:
#                     logger.info("[WEBSOCKET] Sending end conversation message to ElevenLabs")
#                     await elevenlabs_ws.send(json.dumps({"type": "end_conversation"}))
#                 break

#             else:
#                 logger.info(f"[WEBSOCKET] Unknown event received: {event}")

#     except WebSocketDisconnect:
#         logger.info(f"[WEBSOCKET] Twilio WebSocket disconnected for SID: {convo.stream_sid if convo else 'N/A'}")
#     except Exception as e:
#         logger.error(f"[WEBSOCKET] An error occurred in the main WebSocket loop: {e}", exc_info=True)
#     finally:
#         if elevenlabs_ws:
#             logger.info(f"[WEBSOCKET] Closing ElevenLabs WebSocket for SID: {convo.stream_sid if convo else 'N/A'}")
#             await elevenlabs_ws.close()
#         if convo and convo.stream_sid in conversations:
#             logger.info(f"[WEBSOCKET] Removing conversation from active list for SID: {convo.stream_sid}")
#             del conversations[convo.stream_sid]
#         logger.info(f"[WEBSOCKET] WebSocket cleanup completed. Total Twilio messages processed: {message_count}")




# twilio_routes.py
import json
import logging
import asyncio
import base64
import os
from datetime import datetime
from fastapi import APIRouter, Request, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import Response
from typing import Dict
from urllib.parse import unquote
from websockets.exceptions import ConnectionClosedError, WebSocketException
from twilio.twiml.voice_response import VoiceResponse
from twilio_elevenlab.models import ConversationData
from twilio_elevenlab.twilio_utils import create_twilio_call
from twilio_elevenlab.elevenlabs_ws import connect_to_elevenlabs
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

router = APIRouter()
logger = logging.getLogger(__name__)

conversations: Dict[str, ConversationData] = {}

# Get the Twilio phone number from environment variables
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
if not TWILIO_PHONE_NUMBER:
    logger.error("TWILIO_PHONE_NUMBER environment variable not set.")
    raise ValueError("TWILIO_PHONE_NUMBER environment variable is required.")

async def handle_ai_stream(ai_ws, caller_ws: WebSocket, convo: ConversationData):
    logger.info(f"[AI_STREAM] Starting AI stream handler for SID: {convo.stream_sid}")
    logger.info(f"[AI_STREAM] WebSocket connection status: {ai_ws.state if hasattr(ai_ws, 'state') else 'unknown'}")
    
    try:
        logger.info(f"[AI_STREAM] About to start listening for messages from ElevenLabs...")
        message_count = 0
        
        async for raw_msg in ai_ws:
            message_count += 1
            logger.info(f"[AI_STREAM] Message #{message_count} received from ElevenLabs")
            logger.info(f"[AI_STREAM] Raw message: {raw_msg}")
            
            try:
                data = json.loads(raw_msg)
                msg_type = data.get("type")
                
                logger.info(f"[AI_STREAM] Parsed message type: '{msg_type}' for SID: {convo.stream_sid}")
                logger.info(f"[AI_STREAM] Full parsed data: {data}")

                if msg_type == "conversation_initiation_metadata":
                    logger.info(f"[AI_STREAM] Processing conversation initiation metadata")
                    conversation_id = data.get("conversation_id")
                    if conversation_id:
                        logger.info(f"[AI_STREAM] ElevenLabs conversation initiated. ID: {conversation_id} for SID: {convo.stream_sid}")
                    else:
                        logger.warning(f"[AI_STREAM] No conversation_id found in initiation metadata")

                elif msg_type == "audio":
                    logger.info(f"[AI_STREAM] Audio message received from ElevenLabs")
                    audio_b64 = data.get("audio_base_64") or data.get("audio")
                    if audio_b64:
                        audio_length = len(audio_b64)
                        logger.info(f"[AI_STREAM] Audio data found, base64 length: {audio_length} characters")
                        logger.info(f"[AI_STREAM] Sending audio to Twilio for SID: {convo.stream_sid}")
                        
                        msg = {
                            "event": "media",
                            "streamSid": convo.stream_sid,
                            "media": {"payload": audio_b64}
                        }
                        await caller_ws.send_json(msg)
                        logger.info(f"[AI_STREAM] Successfully sent audio to Twilio")
                    else:
                        logger.warning(f"[AI_STREAM] Audio message received but no audio data found")

                elif msg_type == "agent_response":
                    logger.info(f"[AI_STREAM] Agent response message received")
                    text = data.get("agent_response", {}).get("text", "")
                    if text:
                        logger.info(f"[AI_STREAM] Agent response text: {text} for SID: {convo.stream_sid}")
                    else:
                        logger.info(f"[AI_STREAM] Agent response received but no text found")

                elif msg_type == "agent_response_end":
                    logger.info(f"[AI_STREAM] Agent response ended for SID: {convo.stream_sid}")

                elif msg_type == "conversation_message":
                    logger.info(f"[AI_STREAM] Conversation message received")
                    text = data.get("text", "")
                    if text:
                        logger.info(f"[AI_STREAM] Agent says: {text} for SID: {convo.stream_sid}")
                    else:
                        logger.info(f"[AI_STREAM] Conversation message received but no text found")

                elif msg_type == "user_message":
                    logger.info(f"[AI_STREAM] User message received: {data}")

                elif msg_type == "ping":
                    logger.info(f"[AI_STREAM] Ping received from ElevenLabs")

                else:
                    logger.info(f"[AI_STREAM] Unknown message type '{msg_type}' from ElevenLabs")
                    logger.info(f"[AI_STREAM] Unknown message data: {data}")

            except json.JSONDecodeError as e:
                logger.error(f"[AI_STREAM] Failed to parse ElevenLabs message: {e}")
                logger.error(f"[AI_STREAM] Raw message that failed parsing: {raw_msg}")
                continue

    except ConnectionClosedError as e:
        logger.error(f"[AI_STREAM] ElevenLabs WebSocket connection closed: {e}")
    except WebSocketException as e:
        logger.error(f"[AI_STREAM] WebSocket exception: {e}")
    except Exception as e:
        logger.error(f"[AI_STREAM] Unexpected error in AI stream handler for SID {convo.stream_sid}: {e}", exc_info=True)
    finally:
        logger.info(f"[AI_STREAM] AI stream handler for SID {convo.stream_sid} is closing")
        logger.info(f"[AI_STREAM] Total messages received from ElevenLabs: {message_count}")

@router.post("/incoming-call")
async def incoming_call(request: Request):
    logger.info("[INCOMING] Received POST request on /incoming-call")
    form = await request.form()
    caller = form.get("From")
    
    # --- ADDED NEW LOGGING FOR INBOUND CALLS ---
    logger.info("📞 Inbound Call Triggered")
    logger.info("--------------------------------------------------")
    logger.info(f"➡️ Status: initiated")
    logger.info(f"📅 Date: {datetime.now().isoformat()}")
    logger.info(f"🔄 Direction: Inbound")
    logger.info(f"📱 From: {caller}")
    logger.info(f"📞 To: {TWILIO_PHONE_NUMBER}")
    logger.info(f"🆔 Call SID: N/A (will be provided by Twilio in the start event)")
    logger.info("--------------------------------------------------")
    # --------------------------------

    domain = request.headers.get("host")
    if not domain:
        logger.error("[INCOMING] Host header is missing")
        raise HTTPException(status_code=500, detail="Host header is missing")

    response = VoiceResponse()
    connect = response.connect()
    ws_url = f"wss://{domain}/media-stream"
    stream = connect.stream(url=ws_url)
    stream.parameter(name="caller_phone", value=caller)
    stream.parameter(name="direction", value="inbound")

    twiml_response = str(response)
    logger.info(f"[INCOMING] TwiML response generated: {twiml_response}")

    return Response(twiml_response, media_type="application/xml")

@router.post("/outbound-call")
async def outbound_call(body: Dict):
    print("Outbound")
    logger.info("[OUTBOUND] Received POST request on /outbound-call to initiate a new call")
    number = body.get("number")
    prompt = body.get("prompt", "")
    host = body.get("host")

    logger.info(f"[OUTBOUND] Call parameters - Number: {number}, Prompt: {prompt}, Host: {host}")

    if not number or not host:
        logger.warning("[OUTBOUND] Outbound call request failed: 'number' and 'host' are required fields")
        raise HTTPException(status_code=400, detail="Phone number and host are required")

    logger.info(f"[OUTBOUND] Attempting to create an outbound call to {number} with prompt: {prompt}")
    
    result = await create_twilio_call(number, prompt, host)

    if not result:
        logger.error("[OUTBOUND] Failed to create outbound call via Twilio API")
        raise HTTPException(status_code=500, detail="Call failed")

    call_sid = result.get("sid")
    
    # --- ADDED NEW LOGGING FOR OUTBOUND CALLS ---
    logger.info("📞 Outbound Call Triggered")
    logger.info("--------------------------------------------------")
    logger.info(f"➡️ Status: initiated")
    logger.info(f"📅 Date: {datetime.now().isoformat()}")
    logger.info(f"🔄 Direction: outbound")
    logger.info(f"📞 From: {TWILIO_PHONE_NUMBER}")
    logger.info(f"📱 To: {number}")
    logger.info(f"🆔 Call SID: {call_sid}")
    logger.info("--------------------------------------------------")
    # --------------------------------
    
    logger.info(f"[OUTBOUND] Outbound call successfully initiated. Call SID: {call_sid}")
    return {"success": True, "message": "Call initiated", "callSid": call_sid}

@router.post("/outbound-call-twiml")
async def outbound_call_twiml(request: Request):
    logger.info("[OUTBOUND_TWIML] Received POST request on /outbound-call-twiml from Twilio")
    caller = request.query_params.get("number")
    prompt = request.query_params.get("prompt")

    logger.info(f"[OUTBOUND_TWIML] Received parameters: number={caller}, prompt={prompt}")

    domain = request.headers.get("host")
    if not domain:
        logger.error("[OUTBOUND_TWIML] Host header is missing for outbound TwiML")
        raise HTTPException(status_code=500, detail="Host header is missing")

    response = VoiceResponse()
    connect = response.connect()
    ws_url = f"wss://{domain}/media-stream"
    stream = connect.stream(url=ws_url)
    stream.parameter(name="caller_phone", value=caller)
    stream.parameter(name="direction", value="outbound")
    stream.parameter(name="prompt", value=prompt)

    twiml_response = str(response)
    logger.info(f"[OUTBOUND_TWIML] TwiML response generated: {twiml_response}")

    return Response(twiml_response, media_type="application/xml")

@router.websocket("/media-stream")
async def media_stream(ws: WebSocket):
    logger.info("[WEBSOCKET] Twilio WebSocket endpoint hit. Accepting connection")
    await ws.accept()
    logger.info("[WEBSOCKET] WebSocket connection accepted")

    convo: ConversationData = None
    elevenlabs_ws = None

    try:
        logger.info("[WEBSOCKET] Starting WebSocket message loop")
        message_count = 0

        while True:
            logger.info(f"[WEBSOCKET] Waiting for message from Twilio...")
            msg = await ws.receive_json()
            message_count += 1
            event = msg.get("event")

            logger.info(f"[WEBSOCKET] Message #{message_count} received from Twilio, event: {event}")
            logger.info(f"[WEBSOCKET] Full message: {msg}")

            if event == "start":
                logger.info("[WEBSOCKET] Processing START event")
                sid = msg["start"]["streamSid"]
                call_sid = msg["start"]["callSid"]
                params = msg["start"]["customParameters"]

                caller = unquote(params["caller_phone"])
                direction = unquote(params["direction"])
                prompt = unquote(params.get("prompt", ""))

                logger.info(f"[WEBSOCKET] Start event received - SID: {sid}, CallSID: {call_sid}, Caller: {caller}, Direction: {direction}, Prompt: {prompt}")
                convo = ConversationData(sid, call_sid, caller, direction, prompt)
                conversations[sid] = convo
                logger.info(f"[WEBSOCKET] Created conversation object and stored in conversations dict")

                logger.info(f"[WEBSOCKET] About to connect to ElevenLabs...")
                elevenlabs_ws = await connect_to_elevenlabs(
                    caller_phone=caller,
                    is_inbound=(direction == "inbound"),
                    prompt=prompt,
                    twilio_ws=ws
                )

                if elevenlabs_ws:
                    logger.info(f"[WEBSOCKET] ElevenLabs WebSocket connection successful")
                    logger.info(f"[WEBSOCKET] ElevenLabs WebSocket state: {elevenlabs_ws.state}")
                    logger.info(f"[WEBSOCKET] Starting AI stream handler task...")
                    asyncio.create_task(handle_ai_stream(elevenlabs_ws, ws, convo))
                    logger.info(f"[WEBSOCKET] AI stream handler task started")
                else:
                    logger.error("[WEBSOCKET] ElevenLabs WebSocket connection failed or returned None")
                    await ws.send_json({"event": "stop", "streamSid": sid})

            elif event == "media":
                if "media" in msg and "payload" in msg["media"]:
                    audio_b64 = msg["media"]["payload"]
                    payload_length = len(audio_b64)

                    # Decode base64 to raw bytes
                    audio_bytes = base64.b64decode(audio_b64)

                    # Hex preview of first 20 bytes
                    hex_preview = audio_bytes[:20].hex()

                    # Log chunk info and hex preview
                    logger.info(f"[WEBSOCKET] MEDIA event - Received {payload_length} base64 chars, decoded to {len(audio_bytes)} bytes of audio from Twilio for SID: {convo.stream_sid if convo else 'N/A'}")
                    logger.debug(f"[WEBSOCKET] Audio bytes preview (first 20 bytes): {hex_preview}")

                    if elevenlabs_ws and convo:
                        audio_message = {
                            "user_audio_chunk": audio_b64
                        }
                        logger.info(f"[WEBSOCKET] Sending audio to ElevenLabs...")
                        await elevenlabs_ws.send(json.dumps(audio_message))
                        logger.info(f"[WEBSOCKET] Audio sent to ElevenLabs successfully")
                    else:
                        logger.warning("[WEBSOCKET] ElevenLabs WebSocket or conversation object is None. Audio not forwarded.")
                else:
                    logger.warning("[WEBSOCKET] MEDIA event received but no payload found")

            elif event == "stop":
                logger.info(f"[WEBSOCKET] STOP event received from Twilio for SID: {convo.stream_sid if convo else 'N/A'}")
                if elevenlabs_ws:
                    logger.info("[WEBSOCKET] Sending end conversation message to ElevenLabs")
                    await elevenlabs_ws.send(json.dumps({"type": "end_conversation"}))
                break

            else:
                logger.info(f"[WEBSOCKET] Unknown event received: {event}")

    except WebSocketDisconnect:
        logger.info(f"[WEBSOCKET] Twilio WebSocket disconnected for SID: {convo.stream_sid if convo else 'N/A'}")
    except Exception as e:
        logger.error(f"[WEBSOCKET] An error occurred in the main WebSocket loop: {e}", exc_info=True)
    finally:
        if elevenlabs_ws:
            logger.info(f"[WEBSOCKET] Closing ElevenLabs WebSocket for SID: {convo.stream_sid if convo else 'N/A'}")
            await elevenlabs_ws.close()
        if convo and convo.stream_sid in conversations:
            logger.info(f"[WEBSOCKET] Removing conversation from active list for SID: {convo.stream_sid}")
            del conversations[convo.stream_sid]
        logger.info(f"[WEBSOCKET] WebSocket cleanup completed. Total Twilio messages processed: {message_count}")