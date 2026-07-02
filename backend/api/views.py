from django.shortcuts import render
from agents.maps_agent import MapsAgent
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from api.serializers import MapsSerializer

# Create your views here.
class MapsView(APIView):

    def post(self,request):
        serializer=MapsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

        data = request.data
        agent=MapsAgent()
        ai=agent.app.invoke(data)
        return Response(ai,status=status.HTTP_200_OK)