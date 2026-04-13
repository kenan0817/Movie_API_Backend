from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .serializers import ForgotPasswordSerializer, RegisterSerializer, ResetPasswordSerializer


@api_view(['POST'])
def login_view(request):
    login_input = request.data.get('username')
    password = request.data.get('password')

    if not login_input or not password:
        return Response({'detail': 'Username/email ve sifre mutleqdir.'}, status=status.HTTP_400_BAD_REQUEST)

    if '@' in login_input:
        user_qs = User.objects.filter(email__iexact=login_input)
        if not user_qs.exists():
            return Response({'detail': 'Username or password is wrong!'}, status=status.HTTP_400_BAD_REQUEST)
        if user_qs.count() > 1:
            return Response(
                {'detail': 'Bu email bir nece hesabda var. Zehmet olmasa username ile daxil olun.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        login_input = user_qs.first().username

    user = authenticate(request, username=login_input, password=password)
    if not user:
        return Response({'detail': 'Username or password is wrong!'}, status=status.HTTP_400_BAD_REQUEST)

    token, _ = Token.objects.get_or_create(user=user)
    return Response({'token': token.key})


@api_view(['POST'])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid(raise_exception=True):
        user = serializer.save()
        user.is_active = False
        user.save()

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        activation_link = f'http://localhost:8000/api/auth/activate/{uid}/{token}/'

        send_mail(
            subject='Hesabinizi aktivlesdirin',
            message=f'Aktivasiya linkini acin: {activation_link}',
            from_email='kenanbuttayev@gmail.com',
            recipient_list=[user.email],
        )

        return Response({'detail': 'Qeydiyyat ugurlu! Emailinizi yoxlayin.'}, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    request.user.auth_token.delete()
    return Response({'detail': 'Successfully logged out.'}, status=status.HTTP_200_OK)


@api_view(['POST'])
def forgot_password_view(request):
    serializer = ForgotPasswordSerializer(data=request.data)
    if serializer.is_valid(raise_exception=True):
        user_qs = User.objects.filter(email__iexact=serializer.validated_data['email'])
        if user_qs.count() > 1:
            return Response(
                {'detail': 'Bu email bir nece hesabda var. Sifre yenilemek ucun unikal email lazimdir.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = user_qs.first()
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        reset_link = f'http://localhost:8000/api/auth/reset-password/{uid}/{token}/'

        send_mail(
            subject='Sifre sifirlama',
            message=f'Sifrenizi sifirlamaq ucun bu linke kecin: {reset_link}',
            from_email='kenanbuttayev@gmail.com',
            recipient_list=[user.email],
        )
        return Response({'detail': 'Reset linki emailinize gonderildi.'})


@api_view(['POST'])
def reset_password_view(request, uid, token):
    data = {**request.data, 'uid': uid, 'token': token}
    serializer = ResetPasswordSerializer(data=data)
    if serializer.is_valid(raise_exception=True):
        serializer.save()
        return Response({'detail': 'Sifreniz ugurla yenilendi!'})


@api_view(['GET'])
def activate_view(request, uid, token):
    try:
        user_id = force_str(urlsafe_base64_decode(uid))
        user = User.objects.get(pk=user_id)
    except (User.DoesNotExist, ValueError):
        return Response({'detail': 'Kecersiz link.'}, status=status.HTTP_400_BAD_REQUEST)

    if default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        return Response({'detail': 'Hesab aktivlesdirildi! Indi login ola bilersiniz.'})

    return Response({'detail': 'Link kecersizdir ve ya muddeti bitib.'}, status=status.HTTP_400_BAD_REQUEST)
