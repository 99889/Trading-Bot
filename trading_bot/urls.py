from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Web views
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('configuration/', views.configuration, name='configuration'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Authentication URLs
    path('login/', auth_views.LoginView.as_view(), name='login'),
    
    # API endpoints
    path('api/orders/market/', views.place_market_order, name='api_place_market_order'),
    path('api/orders/limit/', views.place_limit_order, name='api_place_limit_order'),
    path('api/orders/stop-limit/', views.place_stop_limit_order, name='api_place_stop_limit_order'),
    path('api/orders/oco/', views.place_oco_order, name='api_place_oco_order'),
    path('api/orders/cancel/', views.cancel_order, name='api_cancel_order'),
    path('api/orders/', views.get_orders, name='api_get_orders'),
    path('api/account/', views.get_account_info, name='api_get_account_info'),
    path('api/logs/', views.get_trading_logs, name='api_get_trading_logs'),
]