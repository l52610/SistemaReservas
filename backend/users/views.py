# backend/users/views.py
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import check_password
from django.conf import settings
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token
from .models import User, Role
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer,
    UserLoginSerializer, GoogleLoginSerializer, ChangePasswordSerializer, RoleSerializer
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        if self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'login', 'google_login', 'register']:
            return [permissions.AllowAny()]
        if self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return super().get_permissions()
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = authenticate(
            email=serializer.validated_data['email'],
            password=serializer.validated_data['password']
        )
        
        if not user:
            return Response(
                {'error': 'Credenciais inválidas'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.is_active:
            return Response(
                {'error': 'Conta desativada'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        })

    @action(detail=False, methods=['post'], url_path='google-login')
    def google_login(self, request):
        serializer = GoogleLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if not settings.GOOGLE_CLIENT_ID:
            return Response(
                {'error': 'Google OAuth não está configurado no backend.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        try:
            google_user = id_token.verify_oauth2_token(
                serializer.validated_data['credential'],
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID
            )
        except ValueError:
            return Response(
                {'error': 'Token Google inválido.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        email = google_user.get('email', '').lower()
        email_verified = google_user.get('email_verified', False)

        if not email_verified:
            return Response(
                {'error': 'O email Google ainda não está verificado.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if not (email.endswith('@uevora.pt') or email.endswith('@alunos.uevora.pt')):
            return Response(
                {'error': 'Use apenas uma conta institucional @uevora.pt ou @alunos.uevora.pt.'},
                status=status.HTTP_403_FORBIDDEN
            )

        selected_role_name = serializer.validated_data['role']
        existing_user = User.objects.filter(email=email).first()

        if email.endswith('@alunos.uevora.pt') and selected_role_name not in ['aluno', 'convidado']:
            return Response(
                {'error': 'Contas de aluno só podem entrar como Aluno ou Convidado.'},
                status=status.HTTP_403_FORBIDDEN
            )

        privileged_roles = ['secretariado', 'administrador']
        if selected_role_name in privileged_roles:
            if not existing_user or not existing_user.role or existing_user.role.name != selected_role_name:
                return Response(
                    {'error': 'Este perfil precisa de ser atribuído previamente por um administrador.'},
                    status=status.HTTP_403_FORBIDDEN
                )

        role, _ = Role.objects.get_or_create(name=selected_role_name)
        user = existing_user

        if not user:
            base_username = email.split('@')[0]
            username = base_username
            counter = 1
            while User.objects.filter(username=username).exists():
                counter += 1
                username = f'{base_username}{counter}'

            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=google_user.get('given_name', ''),
                last_name=google_user.get('family_name', ''),
                role=role
            )
            user.set_unusable_password()
            user.save()
        elif user.role is None or user.role.name not in privileged_roles:
            user.role = role
            user.first_name = user.first_name or google_user.get('given_name', '')
            user.last_name = user.last_name or google_user.get('family_name', '')
            user.save()

        if not user.is_active:
            return Response(
                {'error': 'Conta desativada'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user)

        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        })
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Atribuir role padrão (aluno)
        aluno_role, _ = Role.objects.get_or_create(name='aluno')
        user.role = aluno_role
        user.save()
        
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        
        if not check_password(serializer.validated_data['old_password'], user.password):
            return Response(
                {'old_password': 'Password atual incorreta'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response({'message': 'Password alterada com sucesso'})


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated]
