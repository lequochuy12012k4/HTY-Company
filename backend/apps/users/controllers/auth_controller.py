from django.conf import settings
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import permissions, serializers as drf_serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.types import OpenApiTypes
from core.turnstile import verify_turnstile_token
from core.throttling import LoginRateThrottle, RegisterRateThrottle
from core.utils import get_client_meta
from apps.users.serializers.auth_serializer import LoginSerializer, RegisterSerializer
from apps.users.serializers.user_serializer import UserSerializer
from apps.users.services.auth_service import AuthService
import os

REFRESH_COOKIE_NAME = "refreshToken"
REFRESH_COOKIE_MAX_AGE = int(os.environ["REFRESH_TOKEN_LIFETIME"]) * 24 * 3600


def _set_refresh_cookie(response: Response, token: str):
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=token,
        max_age=REFRESH_COOKIE_MAX_AGE,
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        path="/api/v1v1/auth",
    )


class RegisterController(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [RegisterRateThrottle]

    @extend_schema(tags=["Auth"], request=RegisterSerializer, responses={201: UserSerializer})
    def post(self, request):
        meta = get_client_meta(request)
        turnstile_token = request.data.get("turnstileToken", "")
        if not verify_turnstile_token(turnstile_token, remote_ip=meta.get("ip_address")):
            return Response(
                {"detail": "Xác minh bảo mật thất bại. Vui lòng tích xác nhận bạn không phải là robot."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = AuthService.register(serializer, meta=get_client_meta(request))
        return Response(
            {"message": "Đăng ký thành công", "user": UserSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )


class LoginController(APIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [LoginRateThrottle]

    @extend_schema(tags=["Auth"], request=LoginSerializer, responses={200: OpenApiTypes.OBJECT})
    def post(self, request):
        meta = get_client_meta(request)
        turnstile_token = request.data.get("turnstileToken", "")
        if not verify_turnstile_token(turnstile_token, remote_ip=meta.get("ip_address")):
            return Response(
                {"detail": "Xác minh bảo mật thất bại. Vui lòng tích xác nhận bạn không phải là robot."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = AuthService.login(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"],
            meta=get_client_meta(request),
        )
        payload = {
            "accessToken": result["accessToken"],
            "user": UserSerializer(result["user"]).data,
        }
        if settings.DEBUG:
            payload["refreshToken"] = result["refreshToken"]

        response = Response(payload)
        _set_refresh_cookie(response, result["refreshToken"])
        return response


class RefreshTokenController(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Auth"],
        request=inline_serializer(
            name="RefreshTokenRequest",
            fields={"refreshToken": drf_serializers.CharField(required=False)},
        ),
        responses={200: OpenApiTypes.OBJECT},
    )
    def post(self, request):
        raw_refresh = request.COOKIES.get(REFRESH_COOKIE_NAME) or request.data.get("refreshToken")
        if not raw_refresh:
            return Response(
                {"detail": "Không tìm thấy phiên đăng nhập."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        tokens = AuthService.refresh_tokens(raw_refresh=raw_refresh)
        payload = {"accessToken": tokens["accessToken"]}
        if settings.DEBUG:
            payload["refreshToken"] = tokens["refreshToken"]

        response = Response(payload)
        _set_refresh_cookie(response, tokens["refreshToken"])
        return response


class LogoutController(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Auth"],
        request=inline_serializer(
            name="LogoutRequest",
            fields={
                "refreshToken": drf_serializers.CharField(required=False),
                "all_devices": drf_serializers.BooleanField(default=False, required=False),
            },
        ),
        responses={200: OpenApiTypes.OBJECT},
    )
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
            path="/api/v1v1/auth",
            samesite="Lax",
        )
        return response


class MeController(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = []

    @extend_schema(tags=["Auth"], responses={200: UserSerializer})
    def get(self, request):
        return Response(UserSerializer(request.user).data)