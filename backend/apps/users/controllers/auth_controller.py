import os
from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers as drf_serializers
from core.throttling import LoginRateThrottle, RegisterRateThrottle
from core.utils import get_client_meta
from apps.users.serializers.auth_serializer import RegisterSerializer, LoginSerializer
from apps.users.serializers.user_serializer import UserSerializer
from apps.users.services.auth_service import AuthService
from django.conf import settings


REFRESH_COOKIE_NAME = os.getenv("REFRESH_COOKIE_NAME")
REFRESH_COOKIE_MAX_AGE = int(os.getenv("REFRESH_COOKIE_MAX_AGE"))

class RegisterController(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [RegisterRateThrottle]

    @extend_schema(tags=["Auth"], request=RegisterSerializer, responses={201: UserSerializer})
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.register(serializer, meta=get_client_meta(request))
        return Response(
            {"message": "Đăng ký thành công", "user": UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )

def _set_refresh_cookie(response: Response, token: str):
    # Nếu dùng proxy cùng domain (khuyên dùng) hoặc localhost -> SameSite="Lax"
    # Nếu gọi thẳng khác domain (.workers.dev -> .onrender.com) -> đặt COOKIE_SAMESITE=None trong .env
    samesite = "Lax" if settings.DEBUG else "None"
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=token,
        max_age=REFRESH_COOKIE_MAX_AGE,
        httponly=True,
        secure=not settings.DEBUG,  # Production HTTPS bắt buộc True
        samesite=samesite,
        path="/api/auth",           # Chỉ gửi cookie cho các endpoint /api/auth/*
    )

class LoginController(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [LoginRateThrottle]

    @extend_schema(tags=["Auth"], request=LoginSerializer)
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = AuthService.login(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
            meta=get_client_meta(request),
        )
        # Không trả refreshToken trong JSON body nữa để JS không chạm tới được
        response = Response({
            "accessToken": result["accessToken"],
            "user": UserSerializer(result["user"]).data,
        })
        _set_refresh_cookie(response, result["refreshToken"])
        return response


class RefreshTokenController(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Auth"],
        request=inline_serializer(
            name="RefreshTokenRequest",
            fields={"refreshToken": drf_serializers.CharField()},
        ),
    )
    def post(self, request):
        # Ưu tiên đọc từ HttpOnly Cookie (trình duyệt), fallback body (nếu test Swagger/Thunder)
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE_NAME) or request.data.get("refreshToken")
        if not raw_refresh:
            return Response(
                {"detail": "Không tìm thấy phiên đăng nhập."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        tokens = AuthService.refresh_tokens(raw_refresh=raw_refresh)
        response = Response({"accessToken": tokens["accessToken"]})
        _set_refresh_cookie(response, tokens["refreshToken"])
        return response


class LogoutController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE_NAME) or request.data.get("refreshToken")
        AuthService.logout(
            user=request.user,
            access_token=request.auth,
            raw_refresh=raw_refresh,
            all_devices=bool(request.data.get("all_devices", False)),
            meta=get_client_meta(request),
        )
        response = Response({"message": "Đăng xuất thành công"})
        response.delete_cookie(
            key=REFRESH_COOKIE_NAME,
            path="/api/auth",
            samesite="Lax" if settings.DEBUG else "None",
        )
        return response


class MeController(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = []
    
    @extend_schema(tags=["Auth"], responses={200: UserSerializer})
    def get(self, request):
        return Response(UserSerializer(request.user).data)