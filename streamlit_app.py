"""
Enhanced Stock Exchange Matching Engine - Live Demo
"""
import streamlit as st
import sys
import os
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

try:
    from engine.matching_engine import MatchingEngine
    from engine.order import OrderSide, OrderType
    import random
    from datetime import datetime
    ENGINE_AVAILABLE = True
except ImportError:
    ENGINE_AVAILABLE = False

# Page config
st.set_page_config(
    page_title="Stock Exchange Matching Engine",
    page_icon="📈",
    layout="wide"
)

# Title
st.title("📈 Enhanced Stock Exchange Matching Engine")
st.markdown("### Live Interactive Demo")

if not ENGINE_AVAILABLE:
    st.error("⚠️ Matching engine not available. Install dependencies: `pip install -r backend/requirements.txt`")
    st.info("This is a demo visualization. For full functionality, run locally.")
    st.stop()

# Initialize session state
if 'engine' not in st.session_state:
    symbols = ["BTC-USD", "ETH-USD", "SOL-USD", "AAPL", "GOOGL", "MSFT", "TSLA"]
    st.session_state.engine = MatchingEngine(symbols=symbols)
    st.session_state.order_history = []
    st.session_state.trade_count = 0

engine = st.session_state.engine

# Sidebar - Controls
with st.sidebar:
    st.header("🎮 Controls")
    
    # Symbol selection
    selected_symbol = st.selectbox(
        "Select Symbol",
        engine.get_all_symbols(),
        index=0
    )
    
    st.markdown("---")
    st.subheader("📊 Quick Actions")
    
    if st.button("🔄 Reset Engine", use_container_width=True):
        st.session_state.engine.reset()
        st.session_state.order_history = []
        st.session_state.trade_count = 0
        st.success("Engine reset!")
        st.rerun()
    
    if st.button("🎲 Generate Random Orders", use_container_width=True):
        # Generate 10 random orders
        for _ in range(10):
            side = random.choice([OrderSide.BUY, OrderSide.SELL])
            order_type = OrderType.LIMIT
            quantity = random.randint(1, 100)
            base_price = 50000 if selected_symbol == "BTC-USD" else 100
            price = int(base_price * 100 * (1 + random.uniform(-0.05, 0.05)))
            
            result = engine.submit_order(
                symbol=selected_symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                user_id=f"user_{random.randint(1, 10)}"
            )
            
            if result.trades:
                st.session_state.trade_count += len(result.trades)
        
        st.success(f"Generated 10 random orders!")
        st.rerun()

# Main content
col1, col2, col3, col4 = st.columns(4)

stats = engine.get_engine_stats()

with col1:
    st.metric("Total Orders", f"{stats['total_orders']:,}")

with col2:
    st.metric("Total Trades", f"{stats['total_trades']:,}")

with col3:
    st.metric("Active Symbols", stats['total_symbols'])

with col4:
    st.metric("Uptime (s)", f"{stats['uptime_seconds']:.1f}")

st.markdown("---")

# Two column layout
left_col, right_col = st.columns([1, 1])

with left_col:
    st.subheader(f"📝 Submit Order - {selected_symbol}")
    
    with st.form("order_form"):
        col_a, col_b = st.columns(2)
        
        with col_a:
            order_side = st.selectbox("Side", ["BUY", "SELL"])
            order_type_choice = st.selectbox("Type", ["LIMIT", "MARKET"])
        
        with col_b:
            quantity = st.number_input("Quantity", min_value=1, max_value=1000, value=10)
            
            if order_type_choice == "LIMIT":
                # Get current spread for default price
                spread = engine.get_spread(selected_symbol)
                default_price = 100.0
                if spread:
                    default_price = spread['bid'] if order_side == "BUY" else spread['ask']
                
                price_dollars = st.number_input(
                    "Price ($)", 
                    min_value=0.01, 
                    max_value=1000000.0, 
                    value=default_price,
                    step=0.01
                )
            else:
                price_dollars = None
        
        user_id = st.text_input("User ID", value="demo_user")
        
        submit_button = st.form_submit_button("🚀 Submit Order", use_container_width=True)
        
        if submit_button:
            try:
                price_cents = int(price_dollars * 100) if price_dollars else None
                
                result = engine.submit_order(
                    symbol=selected_symbol,
                    side=OrderSide.BUY if order_side == "BUY" else OrderSide.SELL,
                    order_type=OrderType.LIMIT if order_type_choice == "LIMIT" else OrderType.MARKET,
                    quantity=quantity,
                    price=price_cents,
                    user_id=user_id
                )
                
                # Record order
                st.session_state.order_history.append({
                    "order_id": result.order.order_id,
                    "symbol": selected_symbol,
                    "side": order_side,
                    "type": order_type_choice,
                    "quantity": quantity,
                    "price": price_dollars if price_dollars else "MARKET",
                    "filled": result.order.filled_quantity,
                    "status": result.order.status.value,
                    "trades": len(result.trades)
                })
                
                if result.trades:
                    st.session_state.trade_count += len(result.trades)
                    st.success(f"✅ Order submitted! {len(result.trades)} trade(s) executed.")
                    
                    # Show trades
                    for trade in result.trades:
                        st.info(f"Trade: {trade.quantity} @ ${trade.price/100:.2f}")
                else:
                    st.info(f"📋 Order placed in book (ID: {result.order.order_id})")
                
                st.rerun()
                
            except Exception as e:
                st.error(f"Error: {str(e)}")

with right_col:
    st.subheader(f"📊 Order Book - {selected_symbol}")
    
    orderbook = engine.get_orderbook(selected_symbol, depth=10)
    
    if orderbook:
        # Display spread
        spread_info = engine.get_spread(selected_symbol)
        if spread_info:
            col_s1, col_s2, col_s3 = st.columns(3)
            with col_s1:
                st.metric("Best Bid", f"${spread_info['bid']:.2f}")
            with col_s2:
                st.metric("Best Ask", f"${spread_info['ask']:.2f}")
            with col_s3:
                st.metric("Spread", f"${spread_info['spread']:.2f}")
        
        st.markdown("**Asks (Sell Orders)**")
        asks = orderbook.get('asks', [])
        if asks:
            for ask in reversed(asks[:5]):
                col_price, col_qty = st.columns([1, 1])
                with col_price:
                    st.markdown(f"<span style='color: #ef5350'>${ask['price']:.2f}</span>", unsafe_allow_html=True)
                with col_qty:
                    st.text(f"{ask['quantity']} ({ask['orders']} orders)")
        else:
            st.text("No asks")
        
        st.markdown("---")
        
        # Last price
        if orderbook.get('last_price'):
            st.markdown(f"**Last Price: ${orderbook['last_price']:.2f}**")
        
        st.markdown("---")
        
        st.markdown("**Bids (Buy Orders)**")
        bids = orderbook.get('bids', [])
        if bids:
            for bid in bids[:5]:
                col_price, col_qty = st.columns([1, 1])
                with col_price:
                    st.markdown(f"<span style='color: #66bb6a'>${bid['price']:.2f}</span>", unsafe_allow_html=True)
                with col_qty:
                    st.text(f"{bid['quantity']} ({bid['orders']} orders)")
        else:
            st.text("No bids")
    else:
        st.warning("Order book is empty")

st.markdown("---")

# Bottom section - Order History and Stats
tab1, tab2, tab3 = st.tabs(["📜 Order History", "📈 Market Stats", "ℹ️ About"])

with tab1:
    st.subheader("Recent Orders")
    
    if st.session_state.order_history:
        # Show last 10 orders
        recent_orders = list(reversed(st.session_state.order_history[-10:]))
        
        for order in recent_orders:
            col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 2])
            
            with col1:
                st.text(f"#{order['order_id']}")
            with col2:
                side_color = "🟢" if order['side'] == "BUY" else "🔴"
                st.text(f"{side_color} {order['side']}")
            with col3:
                st.text(f"{order['quantity']} @ {order['price']}")
            with col4:
                st.text(f"Filled: {order['filled']}")
            with col5:
                status_emoji = "✅" if order['status'] == "filled" else "⏳"
                st.text(f"{status_emoji} {order['status']} ({order['trades']} trades)")
    else:
        st.info("No orders yet. Submit your first order above!")

with tab2:
    st.subheader(f"Market Statistics - {selected_symbol}")
    
    symbol_stats = engine.get_symbol_stats(selected_symbol)
    
    if symbol_stats:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Trades", symbol_stats['total_trades'])
            st.metric("Total Volume", symbol_stats['total_volume'])
        
        with col2:
            st.metric("Bid Levels", symbol_stats['bid_levels'])
            st.metric("Ask Levels", symbol_stats['ask_levels'])
        
        with col3:
            st.metric("Active Orders", symbol_stats['total_orders'])
            if symbol_stats['last_price']:
                st.metric("Last Price", f"${symbol_stats['last_price']:.2f}")
        
        # Show spread info
        if symbol_stats.get('spread'):
            spread = symbol_stats['spread']
            st.markdown("### Spread Analysis")
            st.write(f"- Bid: ${spread['bid']:.2f}")
            st.write(f"- Ask: ${spread['ask']:.2f}")
            st.write(f"- Spread: ${spread['spread']:.2f}")
            if spread['spread_bps']:
                st.write(f"- Spread (bps): {spread['spread_bps']}")

with tab3:
    st.subheader("About This Engine")
    
    st.markdown("""
    ### 🚀 Features
    
    **Core Engine:**
    - ✅ Price-Time Priority (FIFO)
    - ✅ Heap-Based Order Book
    - ✅ Fixed-Point Arithmetic
    - ✅ Multiple Order Types
    - ✅ Real-time Matching
    
    **Performance:**
    - ⚡ 19,120+ orders/sec throughput
    - 📉 Sub-millisecond latency
    - 💯 Zero matching errors
    
    **Technology:**
    - Python 3.11+
    - FastAPI (backend)
    - Streamlit (this demo)
    - Heap-based orderbook
    
    ### 📚 Documentation
    
    - [GitHub Repository](https://github.com/itzsahil-prog/Stock-Exchange-Matching-Engine)
    - [Quick Start Guide](https://github.com/itzsahil-prog/Stock-Exchange-Matching-Engine/blob/master/QUICKSTART.md)
    - [Architecture](https://github.com/itzsahil-prog/Stock-Exchange-Matching-Engine/blob/master/PROJECT_SUMMARY.md)
    
    ### 🎯 How to Use
    
    1. **Select a symbol** from the sidebar
    2. **Submit orders** using the form (buy/sell, limit/market)
    3. **Watch the order book** update in real-time
    4. **Generate random orders** for testing
    5. **View order history** and market stats below
    
    ### 💡 Tips
    
    - Use LIMIT orders to place orders at specific prices
    - Use MARKET orders for immediate execution
    - Generate random orders to see the engine in action
    - Watch how the order book matches buyers and sellers
    
    ---
    
    **Built with ❤️ using Python, FastAPI, and Streamlit**
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Enhanced Stock Exchange Matching Engine | 
    <a href='https://github.com/itzsahil-prog/Stock-Exchange-Matching-Engine'>GitHub</a> | 
    Performance: 19K+ orders/sec | 
    License: MIT</p>
</div>
""", unsafe_allow_html=True)
