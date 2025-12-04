from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

User = get_user_model()


class EmailAuthBackend(ModelBackend):
    """
    Authenticate using an e-mail address.
    Allows users to log in with email instead of username.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        # Try to fetch the user by email
        # The 'username' parameter is used for compatibility with JWT
        if username is None:
            return None

        try:
            # Check if the username is actually an email
            if '@' in username:
                user = User.objects.get(email=username)
            else:
                # Fallback to username
                user = User.objects.get(username=username)

            # Check password
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
        except User.DoesNotExist:
            # Run the default password hasher once to reduce the timing
            # difference between an existing and a nonexistent user
            User().set_password(password)
            return None
        except User.MultipleObjectsReturned:
            # If multiple users with same email, return None
            return None

    def get_user(self, user_id):
        try:
            user = User.objects.get(pk=user_id)
            return user if self.user_can_authenticate(user) else None
        except User.DoesNotExist:
            return None
