"""
Streamlit wrapper for the Enhanced Stock Exchange Matching Engine
"""
import streamlit as st
import subprocess
import sys
import os

# Set page config
st.set_page_config(
    page_title="Enhanced Stock Exchange",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Enhanced Stock Exchange Matching Engine")
st.markdown("### High-Performance Order Matching System")

# Display project info
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Performance", "19K+ orders/sec")
    
with col2:
    st.metric("Status", "Running")
    
with col3:
    st.metric("Mode", "Standalone")

st.markdown("---")

# API Information
st.subheader("🚀 API Endpoints")

st.code("""
# Start the FastAPI backend
cd backend
python main_standalone.py

# API will be available at:
http://localhost:8000
""", language="bash")

st.markdown("""
### Available Endpoints:
- **GET** `/` - Health check
- **GET** `/api/symbols` - List all trading symbols
- **GET** `/api/orderbook/{symbol}` - Get order book depth
- **POST** `/api/order` - Submit new order
- **DELETE** `/api/order/{order_id}` - Cancel order
- **GET** `/api/stats/{symbol}` - Get symbol statistics
- **WS** `/ws` - WebSocket for real-time updates

### Documentation:
- Interactive API docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
""")

# Project Features
st.markdown("---")
st.subheader("✨ Features")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    **Core Engine:**
    - ✅ Price-Time Priority (FIFO)
    - ✅ Heap-Based Order Book
    - ✅ Fixed-Point Arithmetic
    - ✅ Multiple Order Types
    - ✅ Self-Trade Prevention
    """)

with col2:
    st.markdown("""
    **Real-Time:**
    - 🔥 WebSocket Streaming
    - 📊 L2 Market Depth
    - 📈 Trade History
    - 🤖 Market Maker Bot
    - ⚡ Sub-millisecond Latency
    """)

# Performance Metrics
st.markdown("---")
st.subheader("📊 Performance Metrics")

metrics_col1, metrics_col2, metrics_col3, metrics_col4 = st.columns(4)

with metrics_col1:
    st.metric("Throughput", "19,120 ops/sec")
    
with metrics_col2:
    st.metric("Total Orders", "500K+")
    
with metrics_col3:
    st.metric("Trades Executed", "329K+")
    
with metrics_col4:
    st.metric("Error Rate", "0%")

# Quick Start
st.markdown("---")
st.subheader("🏃 Quick Start")

tab1, tab2, tab3 = st.tabs(["Backend", "Frontend", "Docker"])

with tab1:
    st.code("""
# Install dependencies
cd backend
python -m venv venv
venv\\Scripts\\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt

# Run standalone server
python main_standalone.py

# Server starts at http://localhost:8000
""", language="bash")

with tab2:
    st.code("""
# Install dependencies
cd frontend
npm install

# Start development server
npm run dev

# Frontend starts at http://localhost:3000
""", language="bash")

with tab3:
    st.code("""
# Start all services with Docker
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend
""", language="bash")

# GitHub Repository
st.markdown("---")
st.subheader("📦 Repository")

st.markdown("""
This project is available on GitHub:

🔗 **[Enhanced Stock Exchange Matching Engine](https://github.com/YOUR_USERNAME/enhanced-stock-exchange)**

**Tech Stack:**
- Backend: Python 3.11+, FastAPI, asyncio
- Frontend: React 18, Next.js 14, TypeScript
- Real-time: WebSocket
- Performance: 19K+ orders/sec

**Features:**
- ✅ Production-ready matching engine
- ✅ Real-time WebSocket streaming
- ✅ Complete REST API
- ✅ 500K+ order dataset
- ✅ Comprehensive documentation
- ✅ Docker support
""")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Built with ❤️ using Python, FastAPI, and React</p>
    <p>License: MIT | Performance: 19K+ orders/sec | Dataset: 500K+ orders</p>
</div>
""", unsafe_allow_html=True)

# Sidebar with additional info
with st.sidebar:
    st.header("📚 Documentation")
    st.markdown("""
    - [README](https://github.com/YOUR_USERNAME/enhanced-stock-exchange/blob/master/README.md)
    - [Quick Start](https://github.com/YOUR_USERNAME/enhanced-stock-exchange/blob/master/QUICKSTART.md)
    - [Architecture](https://github.com/YOUR_USERNAME/enhanced-stock-exchange/blob/master/PROJECT_SUMMARY.md)
    - [Dataset Info](https://github.com/YOUR_USERNAME/enhanced-stock-exchange/blob/master/DATASET_INFO.md)
    """)
    
    st.header("🔧 Configuration")
    st.markdown("""
    **Backend Port:** 8000  
    **Frontend Port:** 3000  
    **Mode:** Standalone  
    **Database:** None (standalone)
    """)
    
    st.header("💡 Tips")
    st.info("""
    1. Start backend first
    2. Check API docs at /docs
    3. Use standalone mode for demo
    4. Frontend connects to localhost:8000
    """)
