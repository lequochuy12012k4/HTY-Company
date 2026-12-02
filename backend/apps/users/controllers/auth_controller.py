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
        return Response({
            "accessToken": result["accessToken"],
            "refreshToken": result["refreshToken"],
            "user": UserSerializer(result["user"]).data,
        })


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
        raw_refresh = request.data.get("refreshToken")
        if not raw_refresh:
            return Response(
                {"detail": "Thiếu refreshToken trong body."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        tokens = AuthService.refresh_tokens(raw_refresh=raw_refresh)
        return Response(tokens)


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
    )
    def post(self, request):
        AuthService.logout(
            user=request.user,
            access_token=request.auth,
            raw_refresh=request.data.get("refreshToken"),
            all_devices=bool(request.data.get("all_devices", False)),
            meta=get_client_meta(request),
        )
        return Response({"message": "Đăng xuất thành công"})


class MeController(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = []
    
    @extend_schema(tags=["Auth"], responses={200: UserSerializer})
    def get(self, request):
        return Response(UserSerializer(request.user).data)