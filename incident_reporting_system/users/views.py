from django.contrib.auth import get_user_model
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserSerializer
from .serializers import LoginSerializer
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import UserSerializer, LoginSerializer
from django.contrib.auth import get_user_model
User = get_user_model()
from rest_framework_simplejwt.tokens import  RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.views import TokenRefreshView

# You can use the built-in TokenRefreshView for token refreshing:
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

@authentication_classes([])  # Disable authentication for registration
@permission_classes([AllowAny])
class RegisterUserView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({"message": "User registered successfully"}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@authentication_classes([])  # Disable authentication for registration
@permission_classes([AllowAny])
class LoginView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer  # Link with your serializer for validation

    def post(self, request):
        # Use the serializer to validate the input
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            # Return the response with the tokens
            return Response(serializer.validated_data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Get User Profile
class UserProfileView(generics.RetrieveAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user  # Will automatically get the authenticated user based on the token
7


# Update User Information
class UpdateUserView(generics.UpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user  # Will update the authenticated user’s data

from rest_framework import serializers

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)

class ChangePasswordView(generics.UpdateAPIView):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated]
    serializer_class = ChangePasswordSerializer

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        user = self.get_object()
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        # Debugging prints (Remove in production)
        print(f"User: {user}")
        print(f"Old Password Received: {old_password}")
        print(f"Hashed Password in DB: {user.password}")

        if not user.check_password(old_password):
            return Response({"detail": "Old password is incorrect."}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(new_password)
        user.save()

        return Response({"message": "Password updated successfully"}, status=status.HTTP_200_OK)


from django.core.mail import send_mail

from .serializers import EmailSerializer

class ResetPasswordRequestView(generics.GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = EmailSerializer  # Email serializer for requesting password reset

    def post(self, request, *args, **kwargs):
        email = request.data.get("email")
        if User.objects.filter(email=email).exists():
            user = User.objects.get(email=email)
            # Here you would generate a password reset token and send an email
            send_mail(
                'Password Reset Request',
                'Here is your password reset token...',
                'no-reply@example.com',
                [email],
                fail_silently=False,
            )
            return Response({"message": "Password reset email sent."}, status=status.HTTP_200_OK)
        return Response({"message": "User with this email does not exist."}, status=status.HTTP_400_BAD_REQUEST)


class DeleteUserView(generics.DestroyAPIView):
    queryset = User.objects.all()
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user  # Will delete the authenticated user’s account



class CustomTokenRefreshView(TokenRefreshView):
    def post(self, request, *args, **kwargs):
        try:
            # Get the refresh token from the request
            refresh_token = request.data.get("refresh")
            
            # Check if the refresh token exists
            if not refresh_token:
                raise AuthenticationFailed("Refresh token is required.")
            
            # Check if the refresh token is blacklisted
            if OutstandingToken.objects.filter(token=refresh_token).exists():
                raise AuthenticationFailed("This refresh token is no longer valid.")
            
            # Create the RefreshToken object from the provided refresh token
            token = RefreshToken(refresh_token)
            
            # Generate a new access token from the refresh token
            access_token = token.access_token
            
            # Return the new access token
            return Response({"access": str(access_token)}, status=200)

        except TokenError as e:
            # Catching all token-related errors (invalid, expired, etc.)
            raise AuthenticationFailed(f"Token error: {str(e)}")
        except Exception as e:
            # Handling other exceptions (e.g., invalid data format)
            raise AuthenticationFailed(f"An error occurred: {str(e)}")



from rest_framework_simplejwt.tokens import RefreshToken

class LogoutView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh_token"]
            token = RefreshToken(refresh_token)
            token.blacklist()  # This will blacklist the refresh token so it cannot be used anymore
            return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({f"An error occurred: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

