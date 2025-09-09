#!/usr/bin/env python
"""
Binance Trading Bot CLI Interface
Interactive command-line interface for the Django-based trading bot
"""

import os
import sys
import django
from pathlib import Path

# Setup Django environment
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trading_bot_project.settings')
django.setup()

import click
from decimal import Decimal
from colorama import Fore, Back, Style, init
from tabulate import tabulate
from django.contrib.auth.models import User
from trading_bot.services import BasicBot, TradingBotManager
from trading_bot.models import TradingConfiguration, Order, TradingLog

# Initialize colorama for Windows
init(autoreset=True)

class TradingBotCLI:
    """Command-line interface for the trading bot"""
    
    def __init__(self):
        self.bot = None
        self.user = None
    
    def print_header(self):
        """Print application header"""
        header = f"""
{Fore.CYAN}╔═══════════════════════════════════════════════════════════════╗
║                    BINANCE TRADING BOT CLI                    ║
║                   Advanced Trading Automation                 ║
╚═══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
        """
        print(header)
    
    def print_success(self, message):
        """Print success message"""
        print(f"{Fore.GREEN}✓ {message}{Style.RESET_ALL}")
    
    def print_error(self, message):
        """Print error message"""
        print(f"{Fore.RED}✗ {message}{Style.RESET_ALL}")
    
    def print_warning(self, message):
        """Print warning message"""
        print(f"{Fore.YELLOW}⚠ {message}{Style.RESET_ALL}")
    
    def print_info(self, message):
        """Print info message"""
        print(f"{Fore.BLUE}ℹ {message}{Style.RESET_ALL}")
    
    def setup_user_authentication(self):
        """Setup user authentication for CLI"""
        print(f"\n{Fore.YELLOW}User Authentication Required{Style.RESET_ALL}")
        
        username = click.prompt("Username", type=str)
        
        try:
            self.user = User.objects.get(username=username)
            self.print_success(f"Authenticated as {username}")
            return True
        except User.DoesNotExist:
            self.print_error(f"User '{username}' not found")
            create = click.confirm("Would you like to create a new user?")
            
            if create:
                password = click.prompt("Password", type=str, hide_input=True, confirmation_prompt=True)
                self.user = User.objects.create_user(username=username, password=password)
                self.print_success(f"User '{username}' created successfully")
                return True
            
            return False
    
    def setup_api_credentials(self):
        """Setup or update API credentials"""
        if not self.user:
            self.print_error("User authentication required")
            return False
        
        config, created = TradingConfiguration.objects.get_or_create(
            user=self.user,
            defaults={'testnet_enabled': True}
        )
        
        if created or not config.api_key:
            print(f"\n{Fore.YELLOW}API Credentials Setup{Style.RESET_ALL}")
            
            self.print_info("Get your API credentials from: https://testnet.binancefuture.com")
            
            api_key = click.prompt("Binance API Key", type=str)
            api_secret = click.prompt("Binance API Secret", type=str, hide_input=True)
            testnet = click.confirm("Use Testnet mode? (Recommended)", default=True)
            
            config.api_key = api_key
            config.api_secret = api_secret
            config.testnet_enabled = testnet
            config.save()
            
            self.print_success("API credentials saved successfully")
        
        try:
            self.bot = TradingBotManager.get_bot(self.user)
            account_info = self.bot.get_account_info()
            self.print_success("API connection successful")
            return True
            
        except Exception as e:
            self.print_error(f"API connection failed: {str(e)}")
            update = click.confirm("Would you like to update your credentials?")
            
            if update:
                return self.setup_api_credentials()
            
            return False
    
    def display_account_info(self):
        """Display account information"""
        if not self.bot:
            self.print_error("Bot not initialized")
            return
        
        try:
            account_info = self.bot.get_account_info()
            
            print(f"\n{Fore.CYAN}Account Information:{Style.RESET_ALL}")
            
            balance_data = [
                ["Total Wallet Balance", f"${account_info.get('totalWalletBalance', 'N/A')}"],
                ["Available Balance", f"${account_info.get('availableBalance', 'N/A')}"],
                ["Total Unrealized PnL", f"${account_info.get('totalUnrealizedProfit', 'N/A')}"],
                ["Total Margin Balance", f"${account_info.get('totalMarginBalance', 'N/A')}"],
            ]
            
            print(tabulate(balance_data, headers=["Metric", "Value"], tablefmt="grid"))
            
        except Exception as e:
            self.print_error(f"Failed to get account info: {str(e)}")
    
    def place_market_order_interactive(self):
        """Interactive market order placement"""
        if not self.bot:
            self.print_error("Bot not initialized")
            return
        
        print(f"\n{Fore.YELLOW}Place Market Order{Style.RESET_ALL}")
        
        try:
            symbol = click.prompt("Symbol (e.g., BTCUSDT)", type=str).upper()
            side = click.prompt("Side", type=click.Choice(['BUY', 'SELL'], case_sensitive=False)).upper()
            quantity = click.prompt("Quantity", type=float)
            
            if click.confirm(f"Place {side} market order for {quantity} {symbol}?"):
                response = self.bot.place_market_order(symbol, side, quantity)
                
                self.print_success("Market order placed successfully!")
                
                order_data = [
                    ["Order ID", response.get('orderId', 'N/A')],
                    ["Symbol", response.get('symbol', 'N/A')],
                    ["Side", response.get('side', 'N/A')],
                    ["Quantity", response.get('origQty', 'N/A')],
                    ["Status", response.get('status', 'N/A')],
                ]
                
                print(tabulate(order_data, headers=["Field", "Value"], tablefmt="grid"))
            
        except Exception as e:
            self.print_error(f"Failed to place market order: {str(e)}")
    
    def place_limit_order_interactive(self):
        """Interactive limit order placement"""
        if not self.bot:
            self.print_error("Bot not initialized")
            return
        
        print(f"\n{Fore.YELLOW}Place Limit Order{Style.RESET_ALL}")
        
        try:
            symbol = click.prompt("Symbol (e.g., BTCUSDT)", type=str).upper()
            side = click.prompt("Side", type=click.Choice(['BUY', 'SELL'], case_sensitive=False)).upper()
            quantity = click.prompt("Quantity", type=float)
            price = click.prompt("Price", type=float)
            
            if click.confirm(f"Place {side} limit order for {quantity} {symbol} at ${price}?"):
                response = self.bot.place_limit_order(symbol, side, quantity, price)
                
                self.print_success("Limit order placed successfully!")
                
                order_data = [
                    ["Order ID", response.get('orderId', 'N/A')],
                    ["Symbol", response.get('symbol', 'N/A')],
                    ["Side", response.get('side', 'N/A')],
                    ["Quantity", response.get('origQty', 'N/A')],
                    ["Price", response.get('price', 'N/A')],
                    ["Status", response.get('status', 'N/A')],
                ]
                
                print(tabulate(order_data, headers=["Field", "Value"], tablefmt="grid"))
            
        except Exception as e:
            self.print_error(f"Failed to place limit order: {str(e)}")
    
    def view_order_history(self):
        """View order history"""
        if not self.user:
            self.print_error("User authentication required")
            return
        
        print(f"\n{Fore.CYAN}Order History:{Style.RESET_ALL}")
        
        orders = Order.objects.filter(user=self.user).order_by('-created_at')[:10]
        
        if not orders:
            self.print_info("No orders found")
            return
        
        order_data = []
        for order in orders:
            order_data.append([
                order.symbol,
                order.side,
                order.order_type,
                str(order.quantity),
                str(order.price) if order.price else "MARKET",
                order.status,
                order.created_at.strftime("%m/%d %H:%M")
            ])
        
        headers = ["Symbol", "Side", "Type", "Quantity", "Price", "Status", "Created"]
        print(tabulate(order_data, headers=headers, tablefmt="grid"))
    
    def cancel_order_interactive(self):
        """Interactive order cancellation"""
        if not self.bot:
            self.print_error("Bot not initialized")
            return
        
        print(f"\n{Fore.YELLOW}Cancel Order{Style.RESET_ALL}")
        
        try:
            symbol = click.prompt("Symbol", type=str).upper()
            order_id = click.prompt("Order ID", type=str)
            
            if click.confirm(f"Cancel order {order_id} for {symbol}?"):
                response = self.bot.cancel_order(symbol, order_id=order_id)
                
                self.print_success("Order cancelled successfully!")
                
                cancel_data = [
                    ["Order ID", response.get('orderId', 'N/A')],
                    ["Symbol", response.get('symbol', 'N/A')],
                    ["Status", response.get('status', 'N/A')],
                ]
                
                print(tabulate(cancel_data, headers=["Field", "Value"], tablefmt="grid"))
            
        except Exception as e:
            self.print_error(f"Failed to cancel order: {str(e)}")
    
    def view_active_orders(self):
        """View active orders"""
        if not self.bot:
            self.print_error("Bot not initialized")
            return
        
        print(f"\n{Fore.CYAN}Active Orders:{Style.RESET_ALL}")
        
        try:
            orders = self.bot.get_open_orders()
            
            if not orders:
                self.print_info("No active orders found")
                return
            
            order_data = []
            for order in orders:
                order_data.append([
                    order.get('symbol', 'N/A'),
                    order.get('side', 'N/A'),
                    order.get('type', 'N/A'),
                    order.get('origQty', 'N/A'),
                    order.get('price', 'MARKET'),
                    order.get('status', 'N/A'),
                    order.get('orderId', 'N/A')
                ])
            
            headers = ["Symbol", "Side", "Type", "Quantity", "Price", "Status", "Order ID"]
            print(tabulate(order_data, headers=headers, tablefmt="grid"))
            
        except Exception as e:
            self.print_error(f"Failed to get active orders: {str(e)}")
    
    def main_menu(self):
        """Display main menu and handle user input"""
        while True:
            print(f"\n{Fore.CYAN}Main Menu:{Style.RESET_ALL}")
            
            menu_options = [
                "1. View Account Information",
                "2. Place Market Order",
                "3. Place Limit Order",
                "4. View Order History",
                "5. View Active Orders",
                "6. Cancel Order",
                "7. Setup/Update API Credentials",
                "8. Exit"
            ]
            
            for option in menu_options:
                print(f"  {option}")
            
            choice = click.prompt("\nSelect an option", type=int)
            
            if choice == 1:
                self.display_account_info()
            elif choice == 2:
                self.place_market_order_interactive()
            elif choice == 3:
                self.place_limit_order_interactive()
            elif choice == 4:
                self.view_order_history()
            elif choice == 5:
                self.view_active_orders()
            elif choice == 6:
                self.cancel_order_interactive()
            elif choice == 7:
                self.setup_api_credentials()
            elif choice == 8:
                self.print_info("Goodbye!")
                break
            else:
                self.print_error("Invalid option. Please try again.")
            
            input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def run(self):
        """Main CLI execution"""
        self.print_header()
        
        if not self.setup_user_authentication():
            self.print_error("Authentication failed. Exiting.")
            return
        
        if not self.setup_api_credentials():
            self.print_error("API setup failed. Exiting.")
            return
        
        self.main_menu()


# Click CLI Commands
@click.group()
def cli():
    """Binance Trading Bot CLI"""
    pass


@cli.command()
def interactive():
    """Start interactive CLI interface"""
    app = TradingBotCLI()
    app.run()


@cli.command()
@click.option('--username', prompt=True, help='Username')
@click.option('--symbol', prompt=True, help='Trading symbol (e.g., BTCUSDT)')
@click.option('--side', type=click.Choice(['BUY', 'SELL']), prompt=True, help='Order side')
@click.option('--quantity', type=float, prompt=True, help='Order quantity')
def market_order(username, symbol, side, quantity):
    """Place a market order"""
    try:
        user = User.objects.get(username=username)
        bot = TradingBotManager.get_bot(user)
        
        response = bot.place_market_order(symbol.upper(), side.upper(), quantity)
        
        click.echo(click.style("✓ Market order placed successfully!", fg='green'))
        click.echo(f"Order ID: {response.get('orderId')}")
        click.echo(f"Status: {response.get('status')}")
        
    except User.DoesNotExist:
        click.echo(click.style(f"✗ User '{username}' not found", fg='red'))
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg='red'))


@cli.command()
@click.option('--username', prompt=True, help='Username')
@click.option('--symbol', prompt=True, help='Trading symbol (e.g., BTCUSDT)')
@click.option('--side', type=click.Choice(['BUY', 'SELL']), prompt=True, help='Order side')
@click.option('--quantity', type=float, prompt=True, help='Order quantity')
@click.option('--price', type=float, prompt=True, help='Order price')
def limit_order(username, symbol, side, quantity, price):
    """Place a limit order"""
    try:
        user = User.objects.get(username=username)
        bot = TradingBotManager.get_bot(user)
        
        response = bot.place_limit_order(symbol.upper(), side.upper(), quantity, price)
        
        click.echo(click.style("✓ Limit order placed successfully!", fg='green'))
        click.echo(f"Order ID: {response.get('orderId')}")
        click.echo(f"Status: {response.get('status')}")
        
    except User.DoesNotExist:
        click.echo(click.style(f"✗ User '{username}' not found", fg='red'))
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg='red'))


@cli.command()
@click.option('--username', prompt=True, help='Username')
def account(username):
    """Get account information"""
    try:
        user = User.objects.get(username=username)
        bot = TradingBotManager.get_bot(user)
        
        account_info = bot.get_account_info()
        
        click.echo(click.style("Account Information:", fg='cyan'))
        click.echo(f"Total Balance: ${account_info.get('totalWalletBalance', 'N/A')}")
        click.echo(f"Available Balance: ${account_info.get('availableBalance', 'N/A')}")
        
    except User.DoesNotExist:
        click.echo(click.style(f"✗ User '{username}' not found", fg='red'))
    except Exception as e:
        click.echo(click.style(f"✗ Error: {str(e)}", fg='red'))


if __name__ == '__main__':
    cli()