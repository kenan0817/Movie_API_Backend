from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from rest_framework import serializers
from rest_framework.authtoken.models import Token


class RegisterSerializer(serializers.Serializer):
    token = serializers.SerializerMethodField(read_only=True)
    first_name = serializers.CharField(write_only=True)
    last_name = serializers.CharField(write_only=True)
    email = serializers.EmailField(write_only=True)
    username = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({'confirm_password': 'Sifreler uygun gelmir!'})

        if User.objects.filter(username__iexact=data['username']).exists():
            raise serializers.ValidationError({'username': 'Bu username artiq movcuddur.'})

        if User.objects.filter(email__iexact=data['email']).exists():
            raise serializers.ValidationError({'email': 'Bu email artiq istifade olunub.'})

        return data

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        user = User.objects.create_user(**validated_data)
        return user

    def get_token(self, instance):
        return Token.objects.get_or_create(user=instance)[0].key


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        if not User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('Bu email ile istifadeci tapilmadi.')
        return value


class ResetPasswordSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['new_password'] != data['confirm_password']:
            raise serializers.ValidationError({'confirm_password': 'Sifreler uygun gelmir!'})

        try:
            user_id = force_str(urlsafe_base64_decode(data['uid']))
            self.user = User.objects.get(pk=user_id)
        except (User.DoesNotExist, ValueError):
            raise serializers.ValidationError({'uid': 'Kecersiz link.'})

        if not default_token_generator.check_token(self.user, data['token']):
            raise serializers.ValidationError({'token': 'Link kecersizdir ve ya muddeti bitib.'})

        return data

    def save(self):
        self.user.set_password(self.validated_data['new_password'])
        self.user.save()
        return self.user
