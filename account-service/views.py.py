from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.shortcuts import get_object_or_404
from .models import Wallet, Transaction
from .serializers import (
    UserSerializer, RegisterSerializer, WalletSerializer,
    TransactionSerializer
)
from .hmac_utils import verify_hmac_signature
import uuid
import logging

logger = logging.getLogger(__name__)

class AuthViewSet(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            Wallet.objects.create(user=user)
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def login(self, request):
        from django.contrib.auth import authenticate
        user = authenticate(
            username=request.data.get('username'), 
            password=request.data.get('password')
        )
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            })
        return Response({"error": "Invalid credentials"}, status=401)


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(wallet__user=self.request.user)

    def perform_create(self, serializer):
        wallet = get_object_or_404(Wallet, user=self.request.user)
        transaction = serializer.save(
            wallet=wallet,
            reference=f"TXN-{uuid.uuid4().hex[:12].upper()}"
        )
        logger.info(f"Transaction created: {transaction.reference}")
        return transaction

    @action(detail=True, methods=['post'], url_path='update-status')
    def update_status(self, request, pk=None):
        """HMAC-protected endpoint for Processing Service"""
        try:
            verify_hmac_signature(request)
            
            transaction = self.get_object()
            data = request.data
            
            transaction.status = data.get('status', transaction.status)
            if data.get('processed_at'):
                transaction.processed_at = data.get('processed_at')
            if data.get('message'):
                transaction.description = f"{transaction.description or ''} | {data.get('message')}"
            
            transaction.save()
            
            logger.info(f"Transaction {transaction.reference} updated to {transaction.status}")
            return Response({
                "status": "success", 
                "transaction_id": str(transaction.id),
                "new_status": transaction.status
            })
            
        except Exception as e:
            logger.error(f"Failed to update transaction via HMAC: {e}")
            return Response({"error": str(e)}, status=401)


class WalletViewSet(viewsets.ModelViewSet):
    serializer_class = WalletSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Wallet.objects.filter(user=self.request.user)