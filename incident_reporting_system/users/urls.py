from django.urls import path
from .views import (
    RegisterUserView,
    LoginView,
    UserProfileView,
    UpdateUserView,
    ChangePasswordView,
    ResetPasswordRequestView,
    DeleteUserView,
    CustomTokenRefreshView,
    LogoutView
)

urlpatterns = [
    # User registration
    path('auth/register/', RegisterUserView.as_view(), name='register'),

    # User login
    path('auth/login/', LoginView.as_view(), name='login'),

    # Get user profile (authenticated user only)
    path('profile/', UserProfileView.as_view(), name='profile'),

    # Update user information (authenticated user only)
    path('update/', UpdateUserView.as_view(), name='update-user'),

    # Change user password (authenticated user only)
    path('change-password/', ChangePasswordView.as_view(), name='change-password'),

    # Request password reset (anyone)
    path('reset-password/', ResetPasswordRequestView.as_view(), name='reset-password'),

    # Delete user (authenticated user only)
    path('delete/', DeleteUserView.as_view(), name='delete-user'),

    # Token refresh (using built-in TokenRefreshView)
    path('auth/token/refresh/', CustomTokenRefreshView.as_view(), name='token-refresh'),
    
    # User logout (authenticated user only)
    path('logout/', LogoutView.as_view(), name='logout'),

   
]
