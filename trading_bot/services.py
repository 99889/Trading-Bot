import logging
import time
from decimal import Decimal
from typing import Dict, Optional, List, Any
from binance import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from django.conf import settings
from django.contrib.auth.models import User
from .models import TradingConfiguration, Order, TradingLog


logger = logging.getLogger('trading_bot')


class BasicBot:
    """
    Enhanced Trading Bot with Django integration and comprehensive logging
    """
    
    def __init__(self, user: User = None, api_key: str = None, api_secret: str = None, testnet: bool = True):
        """
        Initialize the trading bot
        
        Args:
            user: Django User instance for database operations
            api_key: Binance API key (optional if user config exists)
            api_secret: Binance API secret (optional if user config exists)
            testnet: Whether to use testnet (default: True)
        """
        self.user = user
        self.testnet = testnet
        
        # Get credentials from user config or parameters
        if user:
            try:
                config = TradingConfiguration.objects.get(user=user)
                self.api_key = api_key or config.api_key
                self.api_secret = api_secret or config.api_secret
                self.testnet = config.testnet_enabled if config.testnet_enabled is not None else testnet
            except TradingConfiguration.DoesNotExist:
                self.api_key = api_key or settings.BINANCE_API_KEY
                self.api_secret = api_secret or settings.BINANCE_API_SECRET
        else:
            self.api_key = api_key or settings.BINANCE_API_KEY
            self.api_secret = api_secret or settings.BINANCE_API_SECRET
        
        # Validate credentials
        if not self.api_key or not self.api_secret:
            raise ValueError("API credentials are required")
        
        # Initialize Binance client
        self.client = Client(
            api_key=self.api_key,
            api_secret=self.api_secret,
            testnet=self.testnet
        )
        
        # Set base URL for testnet
        if self.testnet:
            self.client.API_URL = 'https://testnet.binancefuture.com'
        
        self._log_activity('INFO', 'BasicBot initialized successfully', 
                          extra_data={'testnet': self.testnet})
    
    def _log_activity(self, level: str, message: str, api_endpoint: str = '', 
                     request_data: Dict = None, response_data: Dict = None, 
                     execution_time: float = None, extra_data: Dict = None):
        """
        Log trading activity to database and console
        
        Args:
            level: Log level (DEBUG, INFO, WARNING, ERROR)
            message: Log message
            api_endpoint: API endpoint if applicable
            request_data: Request data dict
            response_data: Response data dict
            execution_time: Execution time in seconds
            extra_data: Additional data to include in message
        """
        # Enhanced message with extra data
        if extra_data:
            message = f"{message} | Extra: {extra_data}"
        
        # Console logging
        getattr(logger, level.lower())(message)
        
        # Database logging
        if hasattr(self, 'user') and self.user:
            log_entry = TradingLog(
                user=self.user,
                level=level,
                message=message,
                api_endpoint=api_endpoint,
                execution_time=execution_time
            )
            
            if request_data:
                log_entry.set_request_data(request_data)
            if response_data:
                log_entry.set_response_data(response_data)
            
            try:
                log_entry.save()
            except Exception as e:
                logger.error(f"Failed to save log to database: {e}")
    
    def _make_api_call(self, method_name: str, **kwargs) -> Dict:
        """
        Make API call with logging and error handling
        
        Args:
            method_name: Name of the client method to call
            **kwargs: Arguments to pass to the method
            
        Returns:
            API response dict
            
        Raises:
            BinanceAPIException: If API call fails
        """
        start_time = time.time()
        
        try:
            method = getattr(self.client, method_name)
            self._log_activity('DEBUG', f'Making API call: {method_name}', 
                             api_endpoint=method_name, request_data=kwargs)
            
            response = method(**kwargs)
            execution_time = time.time() - start_time
            
            self._log_activity('INFO', f'API call successful: {method_name}', 
                             api_endpoint=method_name, response_data=response,
                             execution_time=execution_time)
            
            return response
            
        except (BinanceAPIException, BinanceOrderException) as e:
            execution_time = time.time() - start_time
            error_data = {
                'error_code': getattr(e, 'code', 'Unknown'),
                'error_message': str(e)
            }
            
            self._log_activity('ERROR', f'API call failed: {method_name} - {str(e)}',
                             api_endpoint=method_name, request_data=kwargs,
                             response_data=error_data, execution_time=execution_time)
            raise
        
        except Exception as e:
            execution_time = time.time() - start_time
            self._log_activity('ERROR', f'Unexpected error in API call: {method_name} - {str(e)}',
                             execution_time=execution_time)
            raise
    
    def get_account_info(self) -> Dict:
        """Get account information"""
        return self._make_api_call('futures_account')
    
    def get_symbol_info(self, symbol: str) -> Dict:
        """Get symbol information and validate if trading is allowed"""
        exchange_info = self._make_api_call('futures_exchange_info')
        
        for symbol_info in exchange_info['symbols']:
            if symbol_info['symbol'] == symbol.upper():
                if symbol_info['status'] != 'TRADING':
                    raise ValueError(f"Symbol {symbol} is not available for trading")
                return symbol_info
        
        raise ValueError(f"Symbol {symbol} not found")
    
    def validate_order_params(self, symbol: str, side: str, order_type: str, 
                            quantity: float, price: float = None, 
                            stop_price: float = None) -> Dict:
        """
        Validate order parameters against symbol constraints
        
        Returns:
            Dict with validated parameters
        """
        symbol_info = self.get_symbol_info(symbol)
        
        # Get symbol filters
        filters = {f['filterType']: f for f in symbol_info['filters']}
        
        # Validate quantity
        lot_size = filters.get('LOT_SIZE', {})
        min_qty = float(lot_size.get('minQty', 0))
        max_qty = float(lot_size.get('maxQty', float('inf')))
        step_size = float(lot_size.get('stepSize', 0))
        
        if quantity < min_qty:
            raise ValueError(f"Quantity {quantity} is below minimum {min_qty}")
        if quantity > max_qty:
            raise ValueError(f"Quantity {quantity} exceeds maximum {max_qty}")
        
        # Validate price
        if price is not None:
            price_filter = filters.get('PRICE_FILTER', {})
            min_price = float(price_filter.get('minPrice', 0))
            max_price = float(price_filter.get('maxPrice', float('inf')))
            
            if price < min_price:
                raise ValueError(f"Price {price} is below minimum {min_price}")
            if price > max_price:
                raise ValueError(f"Price {price} exceeds maximum {max_price}")
        
        return {
            'symbol': symbol.upper(),
            'side': side.upper(),
            'type': order_type.upper(),
            'quantity': quantity,
            'price': price,
            'stopPrice': stop_price
        }
    
    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict:
        """
        Place a market order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            quantity: Order quantity
            
        Returns:
            Order response dict
        """
        params = self.validate_order_params(symbol, side, 'MARKET', quantity)
        
        order_params = {
            'symbol': params['symbol'],
            'side': params['side'],
            'type': params['type'],
            'quantity': params['quantity']
        }
        
        response = self._make_api_call('futures_create_order', **order_params)
        
        # Save order to database
        if self.user:
            self._save_order_to_db(response)
        
        return response
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float) -> Dict:
        """
        Place a limit order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: Order side ('BUY' or 'SELL')
            quantity: Order quantity
            price: Order price
            
        Returns:
            Order response dict
        """
        params = self.validate_order_params(symbol, side, 'LIMIT', quantity, price)
        
        order_params = {
            'symbol': params['symbol'],
            'side': params['side'],
            'type': params['type'],
            'quantity': params['quantity'],
            'price': params['price'],
            'timeInForce': 'GTC'  # Good Till Canceled
        }
        
        response = self._make_api_call('futures_create_order', **order_params)
        
        # Save order to database
        if self.user:
            self._save_order_to_db(response)
        
        return response
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, 
                             price: float, stop_price: float) -> Dict:
        """
        Place a stop-limit order
        
        Args:
            symbol: Trading symbol
            side: Order side ('BUY' or 'SELL')
            quantity: Order quantity
            price: Limit price
            stop_price: Stop price
            
        Returns:
            Order response dict
        """
        params = self.validate_order_params(symbol, side, 'STOP', quantity, price, stop_price)
        
        order_params = {
            'symbol': params['symbol'],
            'side': params['side'],
            'type': 'STOP',
            'quantity': params['quantity'],
            'price': params['price'],
            'stopPrice': params['stopPrice'],
            'timeInForce': 'GTC'
        }
        
        response = self._make_api_call('futures_create_order', **order_params)
        
        # Save order to database
        if self.user:
            self._save_order_to_db(response)
        
        return response
    
    def place_oco_order(self, symbol: str, side: str, quantity: float, 
                       price: float, stop_price: float, stop_limit_price: float) -> Dict:
        """
        Place an OCO (One-Cancels-Other) order
        
        Args:
            symbol: Trading symbol
            side: Order side ('BUY' or 'SELL')
            quantity: Order quantity
            price: Limit order price
            stop_price: Stop loss trigger price
            stop_limit_price: Stop loss limit price
            
        Returns:
            OCO order response dict
        """
        params = self.validate_order_params(symbol, side, 'OCO', quantity, price, stop_price)
        
        order_params = {
            'symbol': params['symbol'],
            'side': params['side'],
            'quantity': params['quantity'],
            'price': params['price'],
            'stopPrice': stop_price,
            'stopLimitPrice': stop_limit_price,
            'stopLimitTimeInForce': 'GTC'
        }
        
        response = self._make_api_call('futures_create_oco_order', **order_params)
        
        # Save OCO orders to database
        if self.user and 'orders' in response:
            for order in response['orders']:
                self._save_order_to_db(order, oco_response=response)
        
        return response
    
    def cancel_order(self, symbol: str, order_id: str = None, client_order_id: str = None) -> Dict:
        """Cancel an order"""
        cancel_params = {'symbol': symbol.upper()}
        
        if order_id:
            cancel_params['orderId'] = order_id
        elif client_order_id:
            cancel_params['origClientOrderId'] = client_order_id
        else:
            raise ValueError("Either order_id or client_order_id must be provided")
        
        response = self._make_api_call('futures_cancel_order', **cancel_params)
        
        # Update order in database
        if self.user:
            self._update_order_in_db(response)
        
        return response
    
    def get_order_status(self, symbol: str, order_id: str = None, client_order_id: str = None) -> Dict:
        """Get order status"""
        status_params = {'symbol': symbol.upper()}
        
        if order_id:
            status_params['orderId'] = order_id
        elif client_order_id:
            status_params['origClientOrderId'] = client_order_id
        else:
            raise ValueError("Either order_id or client_order_id must be provided")
        
        return self._make_api_call('futures_get_order', **status_params)
    
    def get_open_orders(self, symbol: str = None) -> List[Dict]:
        """Get all open orders"""
        params = {}
        if symbol:
            params['symbol'] = symbol.upper()
        
        return self._make_api_call('futures_get_open_orders', **params)
    
    def get_order_history(self, symbol: str = None, limit: int = 500) -> List[Dict]:
        """Get order history"""
        params = {'limit': limit}
        if symbol:
            params['symbol'] = symbol.upper()
        
        return self._make_api_call('futures_get_all_orders', **params)
    
    def _save_order_to_db(self, order_response: Dict, oco_response: Dict = None):
        """Save order to database"""
        try:
            order = Order(
                user=self.user,
                symbol=order_response.get('symbol', ''),
                order_id=str(order_response.get('orderId', '')),
                client_order_id=order_response.get('clientOrderId', ''),
                side=order_response.get('side', ''),
                order_type=order_response.get('type', ''),
                quantity=Decimal(str(order_response.get('origQty', 0))),
                price=Decimal(str(order_response.get('price', 0))) if order_response.get('price') else None,
                stop_price=Decimal(str(order_response.get('stopPrice', 0))) if order_response.get('stopPrice') else None,
                status=order_response.get('status', ''),
                filled_quantity=Decimal(str(order_response.get('executedQty', 0))),
                average_price=Decimal(str(order_response.get('avgPrice', 0))) if order_response.get('avgPrice') else None,
            )
            
            # Store full response (OCO if available, otherwise regular order)
            order.set_raw_response(oco_response or order_response)
            order.save()
            
            self._log_activity('INFO', f'Order saved to database: {order.order_id}')
            
        except Exception as e:
            self._log_activity('ERROR', f'Failed to save order to database: {str(e)}')
    
    def _update_order_in_db(self, order_response: Dict):
        """Update existing order in database"""
        try:
            order = Order.objects.get(
                user=self.user,
                order_id=str(order_response.get('orderId', ''))
            )
            
            order.status = order_response.get('status', order.status)
            order.filled_quantity = Decimal(str(order_response.get('executedQty', order.filled_quantity)))
            if order_response.get('avgPrice'):
                order.average_price = Decimal(str(order_response.get('avgPrice')))
            
            order.set_raw_response(order_response)
            order.save()
            
            self._log_activity('INFO', f'Order updated in database: {order.order_id}')
            
        except Order.DoesNotExist:
            self._log_activity('WARNING', f'Order not found in database: {order_response.get("orderId")}')
        except Exception as e:
            self._log_activity('ERROR', f'Failed to update order in database: {str(e)}')


class TradingBotManager:
    """Manager class for handling multiple bot instances"""
    
    _instances = {}
    
    @classmethod
    def get_bot(cls, user: User, api_key: str = None, api_secret: str = None, testnet: bool = True) -> BasicBot:
        """Get or create a bot instance for a user"""
        user_id = user.id if user else 'anonymous'
        
        if user_id not in cls._instances:
            cls._instances[user_id] = BasicBot(user, api_key, api_secret, testnet)
        
        return cls._instances[user_id]
    
    @classmethod
    def remove_bot(cls, user: User):
        """Remove bot instance for a user"""
        user_id = user.id if user else 'anonymous'
        if user_id in cls._instances:
            del cls._instances[user_id]