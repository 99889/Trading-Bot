from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
import json
import logging
from decimal import Decimal

from .models import TradingConfiguration, Order, TradingLog
from .services import BasicBot, TradingBotManager
from .serializers import OrderSerializer, TradingLogSerializer, TradingConfigurationSerializer


logger = logging.getLogger('trading_bot')


def home(request):
    """Home page view"""
    context = {
        'user_authenticated': request.user.is_authenticated,
        'orders_count': Order.objects.filter(user=request.user).count() if request.user.is_authenticated else 0
    }
    return render(request, 'trading_bot/home.html', context)


@login_required
def dashboard(request):
    """Trading dashboard view"""
    try:
        # Get user's trading configuration
        config, created = TradingConfiguration.objects.get_or_create(
            user=request.user,
            defaults={'testnet_enabled': True}
        )
        
        # Get recent orders
        recent_orders = Order.objects.filter(user=request.user).order_by('-created_at')[:10]
        
        # Get recent logs
        recent_logs = TradingLog.objects.filter(user=request.user).order_by('-timestamp')[:20]
        
        # Get account info if credentials are configured
        account_info = None
        if config.api_key and config.api_secret:
            try:
                bot = TradingBotManager.get_bot(request.user)
                account_info = bot.get_account_info()
            except Exception as e:
                messages.error(request, f"Failed to get account info: {str(e)}")
        
        context = {
            'config': config,
            'recent_orders': recent_orders,
            'recent_logs': recent_logs,
            'account_info': account_info,
            'has_credentials': bool(config.api_key and config.api_secret)
        }
        
        return render(request, 'trading_bot/dashboard.html', context)
        
    except Exception as e:
        logger.error(f"Dashboard error for user {request.user.username}: {str(e)}")
        messages.error(request, "An error occurred loading the dashboard")
        return render(request, 'trading_bot/dashboard.html', {'error': str(e)})


def register_view(request):
    """User registration view"""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def configuration(request):
    """Trading configuration view"""
    config, created = TradingConfiguration.objects.get_or_create(
        user=request.user,
        defaults={'testnet_enabled': True}
    )
    
    if request.method == 'POST':
        config.api_key = request.POST.get('api_key', '').strip()
        config.api_secret = request.POST.get('api_secret', '').strip()
        config.testnet_enabled = request.POST.get('testnet_enabled') == 'on'
        config.save()
        
        # Remove existing bot instance to force recreation with new credentials
        TradingBotManager.remove_bot(request.user)
        
        messages.success(request, 'Configuration updated successfully!')
        return redirect('configuration')
    
    return render(request, 'trading_bot/configuration.html', {'config': config})


# API Views
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def place_market_order(request):
    """API endpoint to place market order"""
    try:
        data = request.data
        symbol = data.get('symbol', '').upper()
        side = data.get('side', '').upper()
        quantity = float(data.get('quantity', 0))
        
        # Validate input
        if not symbol or not side or not quantity:
            return Response({
                'error': 'Missing required parameters: symbol, side, quantity'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if side not in ['BUY', 'SELL']:
            return Response({
                'error': 'Side must be BUY or SELL'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get bot instance
        bot = TradingBotManager.get_bot(request.user)
        
        # Place order
        response = bot.place_market_order(symbol, side, quantity)
        
        return Response({
            'success': True,
            'order': response,
            'message': f'Market {side.lower()} order placed successfully'
        }, status=status.HTTP_201_CREATED)
        
    except ValueError as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Market order error for user {request.user.username}: {str(e)}")
        return Response({
            'error': f'Failed to place market order: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def place_limit_order(request):
    """API endpoint to place limit order"""
    try:
        data = request.data
        symbol = data.get('symbol', '').upper()
        side = data.get('side', '').upper()
        quantity = float(data.get('quantity', 0))
        price = float(data.get('price', 0))
        
        # Validate input
        if not symbol or not side or not quantity or not price:
            return Response({
                'error': 'Missing required parameters: symbol, side, quantity, price'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if side not in ['BUY', 'SELL']:
            return Response({
                'error': 'Side must be BUY or SELL'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get bot instance
        bot = TradingBotManager.get_bot(request.user)
        
        # Place order
        response = bot.place_limit_order(symbol, side, quantity, price)
        
        return Response({
            'success': True,
            'order': response,
            'message': f'Limit {side.lower()} order placed successfully'
        }, status=status.HTTP_201_CREATED)
        
    except ValueError as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Limit order error for user {request.user.username}: {str(e)}")
        return Response({
            'error': f'Failed to place limit order: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def place_stop_limit_order(request):
    """API endpoint to place stop-limit order"""
    try:
        data = request.data
        symbol = data.get('symbol', '').upper()
        side = data.get('side', '').upper()
        quantity = float(data.get('quantity', 0))
        price = float(data.get('price', 0))
        stop_price = float(data.get('stop_price', 0))
        
        # Validate input
        if not all([symbol, side, quantity, price, stop_price]):
            return Response({
                'error': 'Missing required parameters: symbol, side, quantity, price, stop_price'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if side not in ['BUY', 'SELL']:
            return Response({
                'error': 'Side must be BUY or SELL'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get bot instance
        bot = TradingBotManager.get_bot(request.user)
        
        # Place order
        response = bot.place_stop_limit_order(symbol, side, quantity, price, stop_price)
        
        return Response({
            'success': True,
            'order': response,
            'message': f'Stop-limit {side.lower()} order placed successfully'
        }, status=status.HTTP_201_CREATED)
        
    except ValueError as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"Stop-limit order error for user {request.user.username}: {str(e)}")
        return Response({
            'error': f'Failed to place stop-limit order: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def place_oco_order(request):
    """API endpoint to place OCO order"""
    try:
        data = request.data
        symbol = data.get('symbol', '').upper()
        side = data.get('side', '').upper()
        quantity = float(data.get('quantity', 0))
        price = float(data.get('price', 0))
        stop_price = float(data.get('stop_price', 0))
        stop_limit_price = float(data.get('stop_limit_price', 0))
        
        # Validate input
        if not all([symbol, side, quantity, price, stop_price, stop_limit_price]):
            return Response({
                'error': 'Missing required parameters: symbol, side, quantity, price, stop_price, stop_limit_price'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if side not in ['BUY', 'SELL']:
            return Response({
                'error': 'Side must be BUY or SELL'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get bot instance
        bot = TradingBotManager.get_bot(request.user)
        
        # Place order
        response = bot.place_oco_order(symbol, side, quantity, price, stop_price, stop_limit_price)
        
        return Response({
            'success': True,
            'order': response,
            'message': f'OCO {side.lower()} order placed successfully'
        }, status=status.HTTP_201_CREATED)
        
    except ValueError as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        logger.error(f"OCO order error for user {request.user.username}: {str(e)}")
        return Response({
            'error': f'Failed to place OCO order: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_order(request):
    """API endpoint to cancel order"""
    try:
        data = request.data
        symbol = data.get('symbol', '').upper()
        order_id = data.get('order_id')
        client_order_id = data.get('client_order_id')
        
        if not symbol:
            return Response({
                'error': 'Symbol is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if not order_id and not client_order_id:
            return Response({
                'error': 'Either order_id or client_order_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get bot instance
        bot = TradingBotManager.get_bot(request.user)
        
        # Cancel order
        response = bot.cancel_order(symbol, order_id, client_order_id)
        
        return Response({
            'success': True,
            'order': response,
            'message': 'Order cancelled successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Cancel order error for user {request.user.username}: {str(e)}")
        return Response({
            'error': f'Failed to cancel order: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_account_info(request):
    """API endpoint to get account information"""
    try:
        bot = TradingBotManager.get_bot(request.user)
        account_info = bot.get_account_info()
        
        return Response({
            'success': True,
            'account_info': account_info
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Account info error for user {request.user.username}: {str(e)}")
        return Response({
            'error': f'Failed to get account info: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_orders(request):
    """API endpoint to get user's orders"""
    try:
        # Get query parameters
        limit = int(request.GET.get('limit', 20))
        symbol = request.GET.get('symbol', '').upper()
        
        # Get orders from database
        orders_query = Order.objects.filter(user=request.user)
        if symbol:
            orders_query = orders_query.filter(symbol=symbol)
        
        orders = orders_query.order_by('-created_at')[:limit]
        serializer = OrderSerializer(orders, many=True)
        
        return Response({
            'success': True,
            'orders': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Get orders error for user {request.user.username}: {str(e)}")
        return Response({
            'error': f'Failed to get orders: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_trading_logs(request):
    """API endpoint to get trading logs"""
    try:
        # Get query parameters
        limit = int(request.GET.get('limit', 50))
        level = request.GET.get('level', '').upper()
        
        # Get logs from database
        logs_query = TradingLog.objects.filter(user=request.user)
        if level and level in ['DEBUG', 'INFO', 'WARNING', 'ERROR']:
            logs_query = logs_query.filter(level=level)
        
        logs = logs_query.order_by('-timestamp')[:limit]
        serializer = TradingLogSerializer(logs, many=True)
        
        return Response({
            'success': True,
            'logs': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Get logs error for user {request.user.username}: {str(e)}")
        return Response({
            'error': f'Failed to get logs: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)