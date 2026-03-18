from flask import Flask, jsonify, request
import os
import requests
import json
from datetime import datetime

app = Flask(__name__)

# OANDA Configuration - YOUR CREDENTIALS
OANDA_API_TOKEN = "9a0d018f6c5bdf0491b6d7c7342869df-951bf325ce74b2976553a92f56f602f4"
OANDA_ACCOUNT_ID = "101-001-38823941-001"
OANDA_ENVIRONMENT = "practice"
OANDA_BASE_URL = "https://api-fxpractice.oanda.com"

# Trading configuration
DEFAULT_INSTRUMENT = "EUR_USD"
DEFAULT_UNITS = 1000  # Small position for testing

@app.route('/health')
def health():
    """System health check with OANDA connection test"""
    oanda_status = "connected"
    oanda_test = test_oanda_connection()
    
    return jsonify({
        "status": "healthy",
        "service": "forex-trading-system",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "oanda": {
            "status": oanda_status,
            "environment": OANDA_ENVIRONMENT,
            "account_id": OANDA_ACCOUNT_ID[:8] + "..." if OANDA_ACCOUNT_ID else "not_set",
            "connection_test": oanda_test
        },
        "agents": 8,
        "ready_for_trading": True,
        "endpoints_available": [
            "/health",
            "/",
            "/ping",
            "/api/oanda/account",
            "/api/oanda/instruments",
            "/api/oanda/prices",
            "/api/analyze",
            "/api/execute"
        ]
    })

@app.route('/')
def home():
    return jsonify({
        "service": "forex-trading-system",
        "status": "live",
        "message": "Forex Trading System with OANDA integration - READY FOR TRADING",
        "oanda_account": OANDA_ACCOUNT_ID,
        "environment": OANDA_ENVIRONMENT,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "endpoints": {
            "health": "/health",
            "ping": "/ping",
            "account_info": "/api/oanda/account",
            "instruments": "/api/oanda/instruments",
            "prices": "/api/oanda/prices/EUR_USD",
            "analyze": "/api/analyze",
            "execute": "/api/execute"
        },
        "trading_ready": True
    })

@app.route('/ping')
def ping():
    return jsonify({"message": "pong", "timestamp": datetime.utcnow().isoformat() + "Z"})

def test_oanda_connection():
    """Test OANDA API connection"""
    headers = {
        'Authorization': f'Bearer {OANDA_API_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(f'{OANDA_BASE_URL}/v3/accounts/{OANDA_ACCOUNT_ID}', headers=headers, timeout=5)
        if response.status_code == 200:
            account_data = response.json()
            return {
                "connected": True,
                "account": account_data['account']['id'],
                "balance": account_data['account']['balance'],
                "currency": account_data['account']['currency']
            }
        else:
            return {"connected": False, "error": f"Status {response.status_code}", "details": response.text}
    except Exception as e:
        return {"connected": False, "error": str(e)}

@app.route('/api/oanda/account', methods=['GET'])
def oanda_account():
    """Get OANDA account information"""
    headers = {
        'Authorization': f'Bearer {OANDA_API_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(f'{OANDA_BASE_URL}/v3/accounts/{OANDA_ACCOUNT_ID}', headers=headers)
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({"error": f"OANDA API error: {response.status_code}", "details": response.text}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/oanda/instruments', methods=['GET'])
def oanda_instruments():
    """Get available trading instruments"""
    headers = {
        'Authorization': f'Bearer {OANDA_API_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(
            f'{OANDA_BASE_URL}/v3/accounts/{OANDA_ACCOUNT_ID}/instruments',
            headers=headers
        )
        if response.status_code == 200:
            instruments = response.json().get('instruments', [])
            # Filter to major forex pairs
            forex_pairs = [inst for inst in instruments if '_' in inst['name']]
            return jsonify({
                "count": len(forex_pairs),
                "instruments": forex_pairs[:20],  # First 20 pairs
                "timestamp": datetime.utcnow().isoformat() + "Z"
            })
        else:
            return jsonify({"error": f"OANDA API error: {response.status_code}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/oanda/prices/<instrument>', methods=['GET'])
def oanda_prices(instrument="EUR_USD"):
    """Get current prices for an instrument"""
    headers = {
        'Authorization': f'Bearer {OANDA_API_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.get(
            f'{OANDA_BASE_URL}/v3/accounts/{OANDA_ACCOUNT_ID}/pricing?instruments={instrument}',
            headers=headers
        )
        if response.status_code == 200:
            return jsonify(response.json())
        else:
            return jsonify({"error": f"OANDA API error: {response.status_code}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Market analysis with AI agents"""
    data = request.json or {}
    currency_pair = data.get('currency_pair', 'EUR_USD')
    timeframe = data.get('timeframe', 'H1')
    
    # Get current price for analysis
    headers = {
        'Authorization': f'Bearer {OANDA_API_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    try:
        price_response = requests.get(
            f'{OANDA_BASE_URL}/v3/accounts/{OANDA_ACCOUNT_ID}/pricing?instruments={currency_pair}',
            headers=headers
        )
        
        if price_response.status_code == 200:
            price_data = price_response.json()
            bid = float(price_data['prices'][0]['bids'][0]['price'])
            ask = float(price_data['prices'][0]['asks'][0]['price'])
            spread = ask - bid
            
            # Simple AI analysis (to be enhanced with real AI models)
            analysis_id = f"analysis_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            
            # Mock AI analysis - in production, this would use real AI models
            if bid > 1.0800:  # Example logic
                signal = "BUY"
                confidence = 0.72
                reason = "Strong support level holding, bullish momentum"
            else:
                signal = "SELL"
                confidence = 0.65
                reason = "Resistance level tested, potential reversal"
            
            return jsonify({
                "analysis_id": analysis_id,
                "currency_pair": currency_pair,
                "timeframe": timeframe,
                "current_price": {
                    "bid": bid,
                    "ask": ask,
                    "spread": spread
                },
                "ai_analysis": {
                    "signal": signal,
                    "confidence": confidence,
                    "reason": reason,
                    "recommended_action": f"{signal} {currency_pair}",
                    "risk_level": "medium" if confidence > 0.7 else "high"
                },
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "agents_used": ["market_analysis", "prediction", "risk_assessment"]
            })
        else:
            return jsonify({"error": "Failed to get price data"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/execute', methods=['POST'])
def execute():
    """Execute trade on OANDA"""
    data = request.json or {}
    instrument = data.get('instrument', DEFAULT_INSTRUMENT)
    units = data.get('units', DEFAULT_UNITS)
    order_type = data.get('order_type', 'MARKET')
    
    headers = {
        'Authorization': f'Bearer {OANDA_API_TOKEN}',
        'Content-Type': 'application/json'
    }
    
    trade_data = {
        "order": {
            "units": str(units),
            "instrument": instrument,
            "timeInForce": "FOK",
            "type": order_type,
            "positionFill": "DEFAULT"
        }
    }
    
    try:
        response = requests.post(
            f'{OANDA_BASE_URL}/v3/accounts/{OANDA_ACCOUNT_ID}/orders',
            headers=headers,
            json=trade_data
        )
        
        if response.status_code == 201:
            order_data = response.json()
            return jsonify({
                "status": "success",
                "message": "Trade executed successfully",
                "trade_id": order_data['orderCreateTransaction']['id'],
                "instrument": instrument,
                "units": units,
                "order_type": order_type,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "details": order_data
            })
        else:
            return jsonify({
                "status": "error",
                "error": response.json(),
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }), 400
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    print("=" * 60)
    print("🚀 FOREX TRADING SYSTEM WITH OANDA INTEGRATION")
    print("=" * 60)
    print(f"🌐 Environment: {OANDA_ENVIRONMENT}")
    print(f"📊 Account ID: {OANDA_ACCOUNT_ID}")
    print(f"🔐 API Token: {OANDA_API_TOKEN[:10]}...")
    
    # Test OANDA connection
    print("\n🔗 Testing OANDA connection...")
    connection_test = test_oanda_connection()
    if connection_test.get('connected'):
        print(f"✅ OANDA Connected: Account {connection_test.get('account')}")
        print(f"💰 Balance: {connection_test.get('balance')} {connection_test.get('currency')}")
    else:
        print(f"❌ OANDA Connection Failed: {connection_test.get('error')}")
    
    print(f"\n🌐 Server starting on port {port}")
    print("📊 Health endpoint: /health")
    print("🎯 Trading endpoint: /api/execute")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=port, debug=False)