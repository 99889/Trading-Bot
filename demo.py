#!/usr/bin/env python
"""
Binance Trading Bot - Demo Script
Demonstrates the key features without placing real orders
"""

import os
import sys
import django
from pathlib import Path
from decimal import Decimal

# Setup Django environment
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trading_bot_project.settings')
django.setup()

from django.contrib.auth.models import User
from trading_bot.models import TradingConfiguration, Order, TradingLog
from trading_bot.services import BasicBot, TradingBotManager

def create_demo_user():
    """Create a demo user for testing"""
    username = "demo_user"
    try:
        user = User.objects.get(username=username)
        print(f"✓ Using existing demo user: {username}")
    except User.DoesNotExist:
        user = User.objects.create_user(username=username, password="demo123")
        print(f"✓ Created demo user: {username}")
    
    return user

def setup_demo_config(user):
    """Setup demo configuration"""
    config, created = TradingConfiguration.objects.get_or_create(
        user=user,
        defaults={
            'api_key': 'demo_api_key',
            'api_secret': 'demo_api_secret',
            'testnet_enabled': True
        }
    )
    
    if created:
        print("✓ Created demo configuration")
    else:
        print("✓ Using existing demo configuration")
    
    return config

def create_demo_orders(user):
    """Create some demo orders for display"""
    demo_orders = [
        {
            'symbol': 'BTCUSDT',
            'order_id': 'DEMO001',
            'side': 'BUY',
            'order_type': 'MARKET',
            'quantity': Decimal('0.001'),
            'status': 'FILLED',
            'filled_quantity': Decimal('0.001'),
        },
        {
            'symbol': 'ETHUSDT',
            'order_id': 'DEMO002',
            'side': 'SELL',
            'order_type': 'LIMIT',
            'quantity': Decimal('0.01'),
            'price': Decimal('3500.00'),
            'status': 'NEW',
            'filled_quantity': Decimal('0'),
        },
        {
            'symbol': 'ADAUSDT',
            'order_id': 'DEMO003',
            'side': 'BUY',
            'order_type': 'STOP_LIMIT',
            'quantity': Decimal('100'),
            'price': Decimal('0.45'),
            'stop_price': Decimal('0.50'),
            'status': 'CANCELED',
            'filled_quantity': Decimal('0'),
        }
    ]
    
    for order_data in demo_orders:
        order, created = Order.objects.get_or_create(
            user=user,
            order_id=order_data['order_id'],
            defaults=order_data
        )
        
        if created:
            print(f"✓ Created demo order: {order.symbol} {order.side} {order.order_type}")

def create_demo_logs(user):
    """Create some demo logs"""
    demo_logs = [
        {
            'user': user,
            'level': 'INFO',
            'message': 'BasicBot initialized successfully',
            'api_endpoint': 'initialization',
        },
        {
            'user': user,
            'level': 'INFO',
            'message': 'Market order placed successfully for BTCUSDT',
            'api_endpoint': 'futures_create_order',
            'execution_time': 0.245,
        },
        {
            'user': user,
            'level': 'WARNING',
            'message': 'Order quantity below minimum threshold',
            'api_endpoint': 'order_validation',
        }
    ]
    
    for log_data in demo_logs:
        log = TradingLog.objects.create(**log_data)
        print(f"✓ Created demo log: {log.level} - {log.message[:30]}...")

def demo_bot_features():
    """Demonstrate bot features without real API calls"""
    print("\n🤖 Bot Features Demonstration:")
    print("   - Market Orders: Instant execution at current price")
    print("   - Limit Orders: Execute when price reaches target")
    print("   - Stop-Limit Orders: Risk management with stop losses")
    print("   - OCO Orders: One-Cancels-Other for advanced strategies")
    print("   - Comprehensive logging of all API interactions")
    print("   - Real-time order status tracking")
    print("   - Account balance monitoring")
    print("   - Input validation and error handling")

def show_usage_examples():
    """Show usage examples"""
    print("\n📖 Usage Examples:")
    print("\n1. Web Interface:")
    print("   python main.py web")
    print("   Visit: http://127.0.0.1:8000")
    
    print("\n2. Interactive CLI:")
    print("   python main.py cli")
    
    print("\n3. Direct Commands:")
    print("   python main.py cmd market --username demo_user --symbol BTCUSDT --side BUY --quantity 0.001")
    print("   python main.py cmd account --username demo_user")

def main():
    """Main demo function"""
    print("""
╔═══════════════════════════════════════════════════════════════╗
║                  BINANCE TRADING BOT DEMO                    ║
║                Setting up demonstration data                  ║
╚═══════════════════════════════════════════════════════════════╝
""")
    
    # Create demo data
    user = create_demo_user()
    config = setup_demo_config(user)
    create_demo_orders(user)
    create_demo_logs(user)
    
    # Show features
    demo_bot_features()
    show_usage_examples()
    
    print("\n✅ Demo setup complete!")
    print("\n🚀 Ready to start trading:")
    print("   1. Configure real API credentials at: http://127.0.0.1:8000/configuration/")
    print("   2. Register at: https://testnet.binancefuture.com")
    print("   3. Start with small test orders")
    
    print("\n⚠️  IMPORTANT: This uses Binance TESTNET by default - no real money at risk!")
    print("\n📚 For full documentation, see README.md")

if __name__ == '__main__':
    main()