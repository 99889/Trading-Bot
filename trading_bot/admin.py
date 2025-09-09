from django.contrib import admin
from .models import TradingConfiguration, Order, TradingLog


@admin.register(TradingConfiguration)
class TradingConfigurationAdmin(admin.ModelAdmin):
    list_display = ('user', 'testnet_enabled', 'created_at', 'updated_at')
    list_filter = ('testnet_enabled', 'created_at')
    search_fields = ('user__username',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('user', 'symbol', 'side', 'order_type', 'quantity', 'price', 'status', 'created_at')
    list_filter = ('side', 'order_type', 'status', 'symbol', 'created_at')
    search_fields = ('user__username', 'symbol', 'order_id', 'client_order_id')
    readonly_fields = ('created_at', 'updated_at', 'raw_response')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Order Information', {
            'fields': ('user', 'symbol', 'order_id', 'client_order_id')
        }),
        ('Order Details', {
            'fields': ('side', 'order_type', 'quantity', 'price', 'stop_price')
        }),
        ('Execution', {
            'fields': ('status', 'filled_quantity', 'average_price', 'commission', 'commission_asset')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
        ('Raw Data', {
            'fields': ('raw_response',),
            'classes': ('collapse',)
        })
    )


@admin.register(TradingLog)
class TradingLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'level', 'message_short', 'api_endpoint', 'execution_time', 'timestamp')
    list_filter = ('level', 'api_endpoint', 'timestamp')
    search_fields = ('user__username', 'message', 'api_endpoint')
    readonly_fields = ('timestamp',)
    ordering = ('-timestamp',)
    
    def message_short(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_short.short_description = 'Message'
    
    fieldsets = (
        ('Log Information', {
            'fields': ('user', 'level', 'message', 'api_endpoint', 'execution_time')
        }),
        ('Data', {
            'fields': ('request_data', 'response_data'),
            'classes': ('collapse',)
        }),
        ('Timestamp', {
            'fields': ('timestamp',)
        })
    )