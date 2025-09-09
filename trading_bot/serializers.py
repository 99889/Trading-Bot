from rest_framework import serializers
from .models import Order, TradingLog, TradingConfiguration


class TradingConfigurationSerializer(serializers.ModelSerializer):
    """Serializer for trading configuration (excluding sensitive data)"""
    
    class Meta:
        model = TradingConfiguration
        fields = ['testnet_enabled', 'created_at', 'updated_at']


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for order data"""
    
    class Meta:
        model = Order
        fields = [
            'id', 'symbol', 'order_id', 'client_order_id', 'side', 'order_type',
            'quantity', 'price', 'stop_price', 'status', 'filled_quantity',
            'average_price', 'commission', 'commission_asset', 'created_at', 'updated_at'
        ]


class TradingLogSerializer(serializers.ModelSerializer):
    """Serializer for trading logs"""
    
    class Meta:
        model = TradingLog
        fields = [
            'id', 'level', 'message', 'api_endpoint', 'execution_time', 'timestamp'
        ]


class OrderCreateSerializer(serializers.Serializer):
    """Serializer for creating orders"""
    symbol = serializers.CharField(max_length=20)
    side = serializers.ChoiceField(choices=['BUY', 'SELL'])
    quantity = serializers.DecimalField(max_digits=20, decimal_places=8)
    
    def validate_symbol(self, value):
        return value.upper()
    
    def validate_side(self, value):
        return value.upper()


class MarketOrderSerializer(OrderCreateSerializer):
    """Serializer for market orders"""
    pass


class LimitOrderSerializer(OrderCreateSerializer):
    """Serializer for limit orders"""
    price = serializers.DecimalField(max_digits=20, decimal_places=8)


class StopLimitOrderSerializer(OrderCreateSerializer):
    """Serializer for stop-limit orders"""
    price = serializers.DecimalField(max_digits=20, decimal_places=8)
    stop_price = serializers.DecimalField(max_digits=20, decimal_places=8)


class OCOOrderSerializer(OrderCreateSerializer):
    """Serializer for OCO orders"""
    price = serializers.DecimalField(max_digits=20, decimal_places=8)
    stop_price = serializers.DecimalField(max_digits=20, decimal_places=8)
    stop_limit_price = serializers.DecimalField(max_digits=20, decimal_places=8)


class CancelOrderSerializer(serializers.Serializer):
    """Serializer for canceling orders"""
    symbol = serializers.CharField(max_length=20)
    order_id = serializers.CharField(max_length=50, required=False)
    client_order_id = serializers.CharField(max_length=50, required=False)
    
    def validate_symbol(self, value):
        return value.upper()
    
    def validate(self, data):
        if not data.get('order_id') and not data.get('client_order_id'):
            raise serializers.ValidationError(
                "Either order_id or client_order_id must be provided"
            )
        return data