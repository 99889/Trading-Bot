# Binance Trading Bot

A comprehensive Django-based trading bot for Binance Futures Testnet with support for multiple order types, advanced features, and both web and CLI interfaces.

## Features

### Trading Capabilities
- **Market Orders**: Instant buy/sell at current market price
- **Limit Orders**: Buy/sell at specific price points
- **Stop-Limit Orders**: Advanced risk management
- **OCO Orders** (One-Cancels-Other): Combined profit-taking and stop-loss

### Interfaces
- **Web Dashboard**: Full-featured Django web interface with real-time updates
- **Interactive CLI**: Command-line interface with menus and prompts
- **Direct Commands**: Single-command execution for automation

### Advanced Features
- Comprehensive API request/response logging
- Order history and tracking
- Account balance monitoring
- Input validation and error handling
- Secure credential management
- Database storage for all trading data

## Quick Start

### 1. Prerequisites

- Python 3.8+
- Binance Testnet Account ([Register here](https://testnet.binancefuture.com))

### 2. Installation

```bash
# Clone or download the project
cd "trading bot"

# Install dependencies
pip install -r requirements.txt

# Run database migrations
python manage.py migrate

# Create superuser (optional, for admin access)
python manage.py createsuperuser
```

### 3. Configuration

#### Option A: Web Interface (Recommended)
```bash
# Start the web server
python main.py web
# or
python manage.py runserver

# Visit http://127.0.0.1:8000
# Register account and configure API credentials in settings
```

#### Option B: Environment File
```bash
# Copy the template and edit
cp .env.example .env
# Edit .env with your API credentials
```

### 4. Get API Credentials

1. Visit [Binance Testnet](https://testnet.binancefuture.com)
2. Register/login to your account
3. Go to API Management
4. Create new API key with:
   - ✅ Enable Reading
   - ✅ Enable Futures Trading
   - ❌ Disable Withdrawals
5. Copy API Key and Secret

## Usage

### Web Interface (Recommended)

```bash
python main.py web
```

Features:
- Interactive dashboard with real-time data
- Multiple order type forms
- Order history and logs
- Account balance monitoring
- Configuration management

### Interactive CLI

```bash
python main.py cli
```

Features:
- Menu-driven interface
- All trading functions available
- Colored output and tables
- Input validation

### Direct Commands

```bash
# Place market order
python main.py cmd market --username your_username --symbol BTCUSDT --side BUY --quantity 0.001

# Place limit order
python main.py cmd limit --username your_username --symbol BTCUSDT --side BUY --quantity 0.001 --price 45000

# Check account
python main.py cmd account --username your_username
```

## API Documentation

The web interface includes REST API endpoints:

### Authentication Required
All API endpoints require user authentication.

### Endpoints

#### Orders
- `POST /api/orders/market/` - Place market order
- `POST /api/orders/limit/` - Place limit order
- `POST /api/orders/stop-limit/` - Place stop-limit order
- `POST /api/orders/oco/` - Place OCO order
- `POST /api/orders/cancel/` - Cancel order
- `GET /api/orders/` - Get order history

#### Account
- `GET /api/account/` - Get account information

#### Logs
- `GET /api/logs/` - Get trading logs

### Example API Usage

```javascript
// Place market order
fetch('/api/orders/market/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrfToken,
    },
    body: JSON.stringify({
        symbol: 'BTCUSDT',
        side: 'BUY',
        quantity: 0.001
    })
})
```

## Project Structure

```
trading bot/
├── trading_bot_project/          # Django project settings
│   ├── settings.py               # Main configuration
│   └── urls.py                   # URL routing
├── trading_bot/                  # Main application
│   ├── models.py                 # Database models
│   ├── services.py               # Bot logic and API calls
│   ├── views.py                  # Web views and API endpoints
│   ├── serializers.py            # API serializers
│   ├── admin.py                  # Django admin config
│   └── templates/                # HTML templates
├── cli.py                        # Command-line interface
├── main.py                       # Main entry point
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## Configuration Options

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BINANCE_API_KEY` | Your Binance API key | - |
| `BINANCE_API_SECRET` | Your Binance API secret | - |
| `TRADING_MODE` | `testnet` or `production` | `testnet` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `DEBUG` | Django debug mode | `True` |

### Database Models

- **TradingConfiguration**: User API credentials and preferences
- **Order**: Complete order tracking and history
- **TradingLog**: Comprehensive API call logging

## Safety Features

### Testnet Only (Default)
- All trading uses Binance Testnet by default
- No real money at risk
- Full API functionality for testing

### Input Validation
- Symbol validation against exchange info
- Price and quantity filters
- Order parameter validation

### Error Handling
- Comprehensive exception handling
- Detailed error logging
- User-friendly error messages

### Security
- Encrypted credential storage
- User authentication required
- CSRF protection
- SQL injection protection

## Advanced Usage

### Custom Order Types

The bot supports advanced order types:

```python
# Stop-Limit Order
bot.place_stop_limit_order(
    symbol="BTCUSDT",
    side="SELL",
    quantity=0.001,
    price=44000,      # Limit price
    stop_price=45000  # Trigger price
)

# OCO Order (One-Cancels-Other)
bot.place_oco_order(
    symbol="BTCUSDT",
    side="SELL",
    quantity=0.001,
    price=46000,           # Take profit price
    stop_price=44000,      # Stop loss trigger
    stop_limit_price=43800 # Stop loss limit
)
```

### Batch Operations

```python
# Cancel all open orders
open_orders = bot.get_open_orders()
for order in open_orders:
    bot.cancel_order(order['symbol'], order['orderId'])
```

### Logging and Monitoring

All API calls are automatically logged:
- Request/response data
- Execution times
- Error details
- User attribution

## Troubleshooting

### Common Issues

1. **API Connection Failed**
   - Verify API credentials
   - Check internet connection
   - Ensure testnet URL is accessible

2. **Order Rejected**
   - Check symbol filters (min/max quantity, price)
   - Verify account balance
   - Check order parameters

3. **Permission Denied**
   - Ensure API key has trading permissions
   - Check IP whitelist settings

### Debug Mode

```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python main.py cli
```

### Database Reset

```bash
# Clear all data and start fresh
python manage.py flush
python manage.py migrate
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Use at your own risk.

## Disclaimer

**This software is for educational and testing purposes only. Never use real API credentials or real money without proper testing. The authors are not responsible for any financial losses.**

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs for error details
3. Ensure all requirements are met
4. Test with minimal order quantities first

## Roadmap

- [ ] WebSocket real-time data
- [ ] Advanced charting
- [ ] Portfolio management
- [ ] Strategy backtesting
- [ ] Mobile responsive design
- [ ] Docker deployment
- [ ] Cloud hosting guides