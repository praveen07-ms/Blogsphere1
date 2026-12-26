from django.contrib.auth import login, logout
from rest_framework import generics, permissions, status
from rest_framework.authtoken.models import Token
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import UserProfile
from .serializers import LoginSerializer, ProfileSerializer, RegisterSerializer, UserSerializer


class RegisterAPIView(generics.CreateAPIView):
    """POST /api/register/ – create an account and return an auth token."""

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"user": UserSerializer(user).data, "token": token.key}, status=status.HTTP_201_CREATED)


class LoginAPIView(APIView):
    """POST /api/login/ – returns a token (use header: Authorization: Token <key>)."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []  # a failed/expired token must not block logging in

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        token, _ = Token.objects.get_or_create(user=user)
        return Response({"user": UserSerializer(user).data, "token": token.key})


class LogoutAPIView(APIView):
    """POST /api/logout/ – revokes the token and ends any browser session."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        logout(request)
        return Response({"detail": "Logged out successfully."})


class ProfileAPIView(generics.RetrieveUpdateAPIView):
    """GET/PUT/PATCH /api/profile/ – the logged-in user's profile."""

    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]

    def get_object(self):
        profile, _ = UserProfile.objects.select_related("user").get_or_create(user=self.request.user)
        return profile
