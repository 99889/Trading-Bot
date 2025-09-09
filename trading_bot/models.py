from django.db import models
from django.contrib.auth.models import User
import json


class TradingConfiguration(models.Model):
    """Model to store user trading configurations"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    api_key = models.CharField(max_length=255, blank=True)
    api_secret = models.CharField(max_length=255, blank=True)
    testnet_enabled = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Trading Config for {self.user.username}"


class Order(models.Model):
    """Model to store order information"""
    ORDER_TYPES = [
        ('MARKET', 'Market'),
        ('LIMIT', 'Limit'),
        ('STOP_LIMIT', 'Stop Limit'),
        ('OCO', 'OCO'),
    ]
    
    ORDER_STATUS = [
        ('NEW', 'New'),
        ('PARTIALLY_FILLED', 'Partially Filled'),
        ('FILLED', 'Filled'),
        ('CANCELED', 'Canceled'),
        ('PENDING_CANCEL', 'Pending Cancel'),
        ('REJECTED', 'Rejected'),
        ('EXPIRED', 'Expired'),
    ]
    
    SIDES = [
        ('BUY', 'Buy'),
        ('SELL', 'Sell'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    symbol = models.CharField(max_length=20)
    order_id = models.CharField(max_length=50, unique=True)
    client_order_id = models.CharField(max_length=50, blank=True)
    side = models.CharField(max_length=4, choices=SIDES)
    order_type = models.CharField(max_length=15, choices=ORDER_TYPES)
    quantity = models.DecimalField(max_digits=20, decimal_places=8)
    price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    stop_price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    status = models.CharField(max_length=20, choices=ORDER_STATUS)
    filled_quantity = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    average_price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    commission = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    commission_asset = models.CharField(max_length=10, blank=True)
    raw_response = models.TextField()  # Store full API response as JSON
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.side} {self.quantity} {self.symbol} at {self.price or 'MARKET'}"

    def set_raw_response(self, response_dict):
        """Store the raw API response as JSON"""
        self.raw_response = json.dumps(response_dict, default=str)

    def get_raw_response(self):
        """Retrieve the raw API response as dict"""
        try:
            return json.loads(self.raw_response)
        except json.JSONDecodeError:
            return {}


class TradingLog(models.Model):
    """Model to store trading activity logs"""
    LOG_LEVELS = [
        ('DEBUG', 'Debug'),
        ('INFO', 'Info'),
        ('WARNING', 'Warning'),
        ('ERROR', 'Error'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    level = models.CharField(max_length=10, choices=LOG_LEVELS)
    message = models.TextField()
    api_endpoint = models.CharField(max_length=255, blank=True)
    request_data = models.TextField(blank=True)
    response_data = models.TextField(blank=True)
    execution_time = models.FloatField(null=True, blank=True)  # in seconds
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"[{self.level}] {self.message[:50]}... at {self.timestamp}"

    def set_request_data(self, data):
        """Store request data as JSON"""
        self.request_data = json.dumps(data, default=str)

    def set_response_data(self, data):
        """Store response data as JSON"""
        self.response_data = json.dumps(data, default=str)

    def get_request_data(self):
        """Retrieve request data as dict"""
        try:
            return json.loads(self.request_data) if self.request_data else {}
        except json.JSONDecodeError:
            return {}

    def get_response_data(self):
        """Retrieve response data as dict"""
        try:
            return json.loads(self.response_data) if self.response_data else {}
        except json.JSONDecodeError:
            return {}