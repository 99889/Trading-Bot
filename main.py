#!/usr/bin/env python
"""
Binance Trading Bot - Main Entry Point
Choose between Django web interface or CLI interface
"""

import os
import sys
import argparse
from pathlib import Path

def run_web_interface():
    """Run the Django web interface"""
    os.system("python manage.py runserver")

def run_cli_interface():
    """Run the CLI interface"""
    os.system("python cli.py interactive")

def run_direct_command(args):
    """Run direct CLI commands"""
    if args.command == 'market':
        os.system(f"python cli.py market-order --username {args.username} --symbol {args.symbol} --side {args.side} --quantity {args.quantity}")
    elif args.command == 'limit':
        os.system(f"python cli.py limit-order --username {args.username} --symbol {args.symbol} --side {args.side} --quantity {args.quantity} --price {args.price}")
    elif args.command == 'account':
        os.system(f"python cli.py account --username {args.username}")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Binance Trading Bot')
    subparsers = parser.add_subparsers(dest='interface', help='Interface type')
    
    # Web interface
    web_parser = subparsers.add_parser('web', help='Run web interface')
    
    # CLI interface
    cli_parser = subparsers.add_parser('cli', help='Run interactive CLI')
    
    # Direct commands
    cmd_parser = subparsers.add_parser('cmd', help='Run direct commands')
    cmd_subparsers = cmd_parser.add_subparsers(dest='command', help='Command type')
    
    # Market order command
    market_parser = cmd_subparsers.add_parser('market', help='Place market order')
    market_parser.add_argument('--username', required=True, help='Username')
    market_parser.add_argument('--symbol', required=True, help='Trading symbol')
    market_parser.add_argument('--side', choices=['BUY', 'SELL'], required=True, help='Order side')
    market_parser.add_argument('--quantity', type=float, required=True, help='Order quantity')
    
    # Limit order command
    limit_parser = cmd_subparsers.add_parser('limit', help='Place limit order')
    limit_parser.add_argument('--username', required=True, help='Username')
    limit_parser.add_argument('--symbol', required=True, help='Trading symbol')
    limit_parser.add_argument('--side', choices=['BUY', 'SELL'], required=True, help='Order side')
    limit_parser.add_argument('--quantity', type=float, required=True, help='Order quantity')
    limit_parser.add_argument('--price', type=float, required=True, help='Order price')
    
    # Account info command
    account_parser = cmd_subparsers.add_parser('account', help='Get account information')
    account_parser.add_argument('--username', required=True, help='Username')
    
    args = parser.parse_args()
    
    if args.interface == 'web':
        print("Starting Django web interface...")
        run_web_interface()
    elif args.interface == 'cli':
        print("Starting interactive CLI...")
        run_cli_interface()
    elif args.interface == 'cmd':
        run_direct_command(args)
    else:
        # Default: show menu
        print("""
╔═══════════════════════════════════════════════════════════════╗
║                    BINANCE TRADING BOT                        ║
║                   Choose Your Interface                       ║
╚═══════════════════════════════════════════════════════════════╝

Available interfaces:

1. Web Interface (Recommended)
   - Full-featured Django web application
   - Interactive dashboard with real-time updates
   - Complete order management
   
   Command: python main.py web

2. Interactive CLI
   - Command-line interface with menus
   - All trading features available
   - Great for terminal users
   
   Command: python main.py cli

3. Direct Commands
   - Execute single commands
   - Ideal for automation/scripting
   
   Examples:
   python main.py cmd market --username user1 --symbol BTCUSDT --side BUY --quantity 0.001
   python main.py cmd limit --username user1 --symbol BTCUSDT --side BUY --quantity 0.001 --price 45000
   python main.py cmd account --username user1

Setup Requirements:
1. Install dependencies: pip install -r requirements.txt
2. Run migrations: python manage.py migrate
3. Create superuser: python manage.py createsuperuser (optional)
4. Configure API credentials in web interface or CLI

For help: python main.py --help
        """)

if __name__ == '__main__':
    main()