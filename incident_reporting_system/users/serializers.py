from rest_framework import serializers
from .models import CustomUser
from django.contrib.auth import get_user_model
User = get_user_model()
from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import serializers
# incident_reporting_system/serializers.py

from rest_framework import serializers
from .models import CustomUser  # or User if imported as such
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()  # Gets your custom user model

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False)
    profile_picture = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = [
            'id', 'email', 'role', 'credibility_score',
            'profile_picture', 'settings', 'activity',
            'num_reports_pending', 'num_reports_reviewed', 'num_reports_resolved',
            'password'
        ]

    def create(self, validated_data):
        password = validated_data.pop('password')  # Extract the password
        user = User(**validated_data)              # Create the user instance without raw password
        user.set_password(password)                # Hash and set the password
        user.save()                                # Save the user to the database
        return user



class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        # Authenticate the user using email and password
        user = authenticate(email=email, password=password)
        
        if not user:
            raise serializers.ValidationError("Invalid email or password")

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        return {
            "email": user.email,
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }
    
    

class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
