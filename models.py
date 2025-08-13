

# class ConversationData:
#     def __init__(self, stream_sid, call_sid, caller, direction, user_data):
#         self.stream_sid = stream_sid
#         self.call_sid = call_sid
#         self.caller = caller
#         self.direction = direction  # "inbound" or "outbound"
#         self.user_data = user_data  # Dict containing user info
#         self.conversation_id = None  # To be set later from ElevenLabs metadata




# models.py
class ConversationData:
    def __init__(self, stream_sid, call_sid, caller, direction, prompt):
        self.stream_sid = stream_sid
        self.call_sid = call_sid
        self.caller = caller
        self.direction = direction
        self.prompt = prompt
        self.conversation_id = None