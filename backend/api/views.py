import uuid
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from api.serializers import MapsSerializer
from agents.maps_agent import MapsAgent  # Ensure MapsAgent is imported
# Ensure MapsSerializer and MapsAgent are imported

class MapsView(APIView):
    def post(self, request):
        serializer = MapsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = request.data
        user_message = data.get("message", "")

        # 1. Grab the thread_id from Postman, or generate one if it's a new chat
        thread_id = data.get("thread_id")
        if not thread_id:
            thread_id = str(uuid.uuid4())
            
        # 2. Package the thread_id into the config format LangGraph requires
        config = {"configurable": {"thread_id": thread_id}}

        # 3. Your exact working instantiation
        agent = MapsAgent()
        
        if user_message:
            inputs = {"messages": [("user", user_message)]}
        else:
            inputs = {"messages": []}
        # 4. Pass BOTH the data and the config to invoke
        ai = agent.app.invoke(inputs, config=config)
        
        # 5. Return your AI response, plus the thread_id so Postman knows it
        return Response({
            "data": ai,
            "thread_id": thread_id
        }, status=status.HTTP_200_OK)