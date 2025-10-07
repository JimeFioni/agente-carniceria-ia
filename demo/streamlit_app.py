import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import requests
import qrcode
from PIL import Image
import io
import asyncio
import time
from streamlit_autorefresh import st_autorefresh
from streamlit_option_menu import option_menu
from streamlit_chat import message
import os
import sys
from dotenv import load_dotenv

# Agregar el directorio src al path para importar el módulo de IA
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
from carniceria_ai import CarniceriaAI

# Cargar variables de entorno
load_dotenv()

# Mapeo de categorías a emojis
CATEGORY_EMOJIS = {
    'pollo': '🐔',
    'cerdo': '🐷', 
    'novillo': '🥩',
    'embutidos': '🌭',
    'pescado': '🐟',
    'default': '🥩'
}

# Mapeo de productos a emojis
PRODUCT_EMOJIS = {
    # Carnes rojas
    'bife': '🥩', 'asado': '🍖', 'matambre': '🥩', 'vacio': '🍖',
    'entraña': '🥩', 'tapa': '🍖', 'nalga': '🥩', 'cuadril': '🍖',
    'lomo': '🥩', 'costilla': '🍖', 'falda': '🥩', 'roast beef': '🍖',
    'carne picada': '🍖', 'milanesa': '🥩', 'osobuco': '🍖',
    
    # Pollo
    'pollo': '🍗', 'pechuga': '🍗', 'muslo': '🍗', 'ala': '🍗',
    'suprema': '🍗', 'pata': '🍗', 'menudos': '🍗',
    
    # Cerdo
    'cerdo': '🐷', 'bondiola': '🐷', 'matambre cerdo': '🐷',
    'costeleta': '🐷', 'jamón': '🍖', 'tocino': '🥓',
    
    # Embutidos
    'chorizo': '🌭', 'morcilla': '🌭', 'salchicha': '🌭',
    'longaniza': '🌭', 'salamín': '🍖', 'mortadela': '🍖',
    
    # Achuras
    'riñón': '🫘', 'hígado': '🫘', 'corazón': '❤️',
    'molleja': '🫘', 'chinchulín': '🌭', 'tripa gorda': '🌭',
    
    # Pescados
    'pescado': '🐟', 'salmón': '🐟', 'merluza': '🐟',
    'atún': '🐟', 'corvina': '🐟', 'lenguado': '🐟',
    
    # Default
    'default': '🥩'
}

def get_product_emoji(product_name):
    """Obtiene el emoji correspondiente a un producto"""
    product_lower = product_name.lower()
    for key, emoji in PRODUCT_EMOJIS.items():
        if key in product_lower:
            return emoji
    return PRODUCT_EMOJIS['default']

def get_category_emoji(category_name):
    """Obtiene el emoji correspondiente a una categoría"""
    category_lower = category_name.lower()
    for key, emoji in CATEGORY_EMOJIS.items():
        if key in category_lower:
            return emoji
    return CATEGORY_EMOJIS['default']

def get_logo_base64():
    """Obtiene el logo en base64 para el header principal"""
    import base64
    try:
        with open('../logo.png', 'rb') as f:
            return base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return ''

# Configuración de la página
st.set_page_config(
    page_title="🤖 Agente de Ventas IA - Carnicería Premium",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://github.com/tu-usuario/agente-carniceria',
        'Report a bug': 'https://github.com/tu-usuario/agente-carniceria/issues',
        'About': "# Agente de Ventas IA 🤖🥩\nSistema inteligente para carnicerías desarrollado en Python"
    }
)

# Encabezado principal con logo integrado solo en el rectángulo del título
if os.path.exists('../logo.png'):
    st.markdown("""
    <div class="main-header">
        <div style="display: flex; align-items: center; justify-content: center; gap: 1.5rem;">
            <img src="data:image/png;base64,{}" style="width: 70px; height: 70px; border-radius: 50%; box-shadow: 0 4px 15px rgba(0,0,0,0.3);">
            <div>
                <h1 style="margin: 0; font-size: 2.2rem;">🤖 Agente de Ventas IA</h1>
                <p style="margin: 0.5rem 0 0 0; opacity: 0.9; font-size: 1.1rem;">Carnicería Premium - Sistema Inteligente</p>
            </div>
        </div>
    </div>
    """.format(get_logo_base64()), unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="main-header">
        <div style="text-align: center;">
            <h1 style="margin: 0; font-size: 2.2rem;">🤖 Agente de Ventas IA 🥩</h1>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.9; font-size: 1.1rem;">Carnicería Premium - Sistema Inteligente</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
        color: white;
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
    }
    
    .chat-message {
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: 2rem;
    }
    
    .bot-message {
        background: #f8f9fa;
        color: #333;
        margin-right: 2rem;
        border-left: 4px solid #28a745;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        color: white;
    }
    
    .metric-container {
        background: linear-gradient(135deg, #34495e 0%, #2c3e50 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 4px solid #3498db;
        color: white;
    }
    
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 8px;
    }
    
    .status-online { background-color: #2ecc71; }
    .status-busy { background-color: #f39c12; }
    .status-offline { background-color: #e74c3c; }
    
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navegación con panel de control mejorado
with st.sidebar:
    # Logo y título
    st.markdown("""
    <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%); border-radius: 10px; margin-bottom: 1rem;">
        <h2 style="color: white; margin: 0;">🤖 Panel de Control</h2>
        <p style="color: #bdc3c7; margin: 0.5rem 0 0 0; font-size: 0.9rem;">Sistema IA Carnicería</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Navegación principal
    selected = option_menu(
        menu_title="📋 Navegación",
        options=["Dashboard", "WhatsApp Demo", "Analytics", "Productos", "Configuración"],
        icons=["house-fill", "whatsapp", "graph-up-arrow", "box-seam", "gear-fill"],
        menu_icon="robot",
        default_index=0,
        orientation="vertical",
        styles={
            "container": {"padding": "0!important", "background-color": "#2c3e50", "border-radius": "10px"},
            "icon": {"color": "#3498db", "font-size": "16px"},
            "nav-link": {
                "font-size": "14px",
                "text-align": "left",
                "margin": "0px",
                "padding": "0.75rem 1rem",
                "color": "#ecf0f1",
                "--hover-color": "#34495e",
                "border-radius": "8px"
            },
            "nav-link-selected": {
                "background-color": "#3498db",
                "color": "white",
                "font-weight": "bold"
            },
        },
    )
    
    st.markdown("---")
    
    # Estado del sistema en tiempo real
    st.markdown("""
    <div class="metric-container">
        <h4 style="margin: 0 0 0.5rem 0; color: #3498db;">🔄 Estado del Sistema</h4>
        <div style="margin: 0.5rem 0;">
            <span class="status-indicator status-online"></span>
            <span style="font-size: 0.9rem;">WhatsApp API: Conectado</span>
        </div>
        <div style="margin: 0.5rem 0;">
            <span class="status-indicator status-online"></span>
            <span style="font-size: 0.9rem;">Gemini AI: Activo</span>
        </div>
        <div style="margin: 0.5rem 0;">
            <span class="status-indicator status-busy"></span>
            <span style="font-size: 0.9rem;">Base de Datos: Sincronizando</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Métricas en tiempo real
    st.markdown("""
    <div class="metric-container">
        <h4 style="margin: 0 0 0.5rem 0; color: #3498db;">📊 Métricas Live</h4>
        <div style="display: flex; justify-content: space-between; margin: 0.5rem 0;">
            <span style="font-size: 0.9rem;">💬 Conversaciones:</span>
            <span style="font-weight: bold; color: #2ecc71;">12 activas</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin: 0.5rem 0;">
            <span style="font-size: 0.9rem;">⏱️ Tiempo respuesta:</span>
            <span style="font-weight: bold; color: #f39c12;">1.2s avg</span>
        </div>
        <div style="display: flex; justify-content: space-between; margin: 0.5rem 0;">
            <span style="font-size: 0.9rem;">💰 Ventas hoy:</span>
            <span style="font-weight: bold; color: #e74c3c;">$162,000</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Acciones rápidas
    st.markdown("### ⚡ Acciones Rápidas")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Sync", use_container_width=True):
            st.success("✅ Sincronizado")
    with col2:
        if st.button("📊 Report", use_container_width=True):
            st.info("📄 Generando...")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("⚙️ Config", use_container_width=True):
            st.experimental_rerun()
    with col2:
        if st.button("🔔 Alert", use_container_width=True):
            st.warning("⚠️ Stock bajo")
    
    # Información adicional
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #7f8c8d; font-size: 0.8rem; padding: 1rem;">
        <p><strong>🤖 Agente IA v2.0</strong></p>
        <p>Última actualización:<br>{}</p>
        <p>Uptime: 2h 34m</p>
    </div>
    """.format(datetime.now().strftime('%H:%M:%S')), unsafe_allow_html=True)

# Datos simulados
def get_sample_data():
    # Productos
    products = pd.DataFrame({
        'nombre': ['Bife de chorizo', 'Asado', 'Pollo entero', 'Chorizo parrillero', 'Pescado fresco'],
        'categoria': ['Novillo', 'Novillo', 'Pollo', 'Embutidos', 'Pescado'],
        'precio': [3500, 2800, 1200, 800, 2200],
        'stock': [45, 38, 22, 67, 15],
        'popularidad': [95, 88, 75, 82, 65]
    })
    
    # Órdenes
    orders = pd.DataFrame({
        'fecha': pd.date_range(start='2025-10-01', end='2025-10-07', freq='D'),
        'pedidos': [12, 15, 18, 14, 20, 25, 23],
        'ingresos': [85000, 95000, 120000, 98000, 140000, 175000, 162000]
    })
    
    # Métricas
    metrics = {
        'ventas_hoy': 162000,
        'pedidos_hoy': 23,
        'clientes_activos': 157,
        'tiempo_respuesta': 1.2
    }
    
    # Conversaciones
    conversations = [
        {"role": "user", "content": "Hola, ¿qué cortes tienen hoy?", "timestamp": "10:30"},
        {"role": "assistant", "content": "¡Hola! Hoy tenemos excelentes cortes: bife de chorizo, asado, vacío y entraña. ¿Qué te interesa?", "timestamp": "10:31"},
        {"role": "user", "content": "Me interesa el bife de chorizo, ¿cuánto sale?", "timestamp": "10:32"},
        {"role": "assistant", "content": "El bife de chorizo está $3.500 el kilo. Es de primera calidad. ¿Cuántos kilos necesitás?", "timestamp": "10:33"},
        {"role": "user", "content": "2 kilos está bien", "timestamp": "10:34"},
        {"role": "assistant", "content": "Perfecto! Son 2kg de bife de chorizo = $7.000. ¿Confirmo el pedido?", "timestamp": "10:35"},
    ]
    
    return products, orders, metrics, conversations

# Funciones de renderizado
def render_dashboard(metrics, orders, products):
    st.header("📊 Dashboard Principal")
    
    # Banner de bienvenida
    st.markdown("""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 1.5rem; border-radius: 15px; margin-bottom: 2rem; text-align: center; color: white;">
        <h2 style="margin: 0;">¡Bienvenido al Centro de Control! 🎯</h2>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Gestiona tu carnicería con inteligencia artificial</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Alertas importantes
    col1, col2, col3 = st.columns(3)
    with col1:
        st.success("✅ Sistema funcionando correctamente")
    with col2:
        st.warning("⚠️ Stock bajo en 3 productos")
    with col3:
        st.info("📈 Ventas +15% vs ayer")
    
    st.markdown("---")
    
    # Métricas principales
    st.subheader("📈 Métricas Principales")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 Ventas Hoy",
            value=f"${metrics['ventas_hoy']:,}",
            delta=f"+{12.5}%"
        )
    
    with col2:
        st.metric(
            label="📦 Pedidos",
            value=metrics['pedidos_hoy'],
            delta=f"+{3}"
        )
    
    with col3:
        st.metric(
            label="👥 Clientes Activos",
            value=metrics['clientes_activos'],
            delta=f"+{8}"
        )
    
    with col4:
        st.metric(
            label="⚡ Tiempo Respuesta",
            value=f"{metrics['tiempo_respuesta']}s",
            delta=f"-{0.3}s"
        )
    
    st.markdown("---")
    
    # Gráficos principales
    st.subheader("📉 Análisis Visual")
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📈 Tendencia de Ventas")
        fig = px.line(orders, x='fecha', y='ingresos', 
                     title="Ingresos por Día",
                     markers=True)
        fig.update_traces(line_color='#667eea', line_width=3, marker_size=8)
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Insights debajo del gráfico
        st.info("📊 **Insight:** Mejor día de la semana: Sábado (+28% promedio)")
    
    with col2:
        st.markdown("#### 🏆 Productos Top")
        top_products = products.nlargest(5, 'popularidad')
        
        # Añadir emojis a los nombres de productos
        top_products_with_emoji = top_products.copy()
        top_products_with_emoji['nombre_emoji'] = top_products_with_emoji['nombre'].apply(
            lambda x: f"{get_product_emoji(x)} {x}"
        )
        
        fig = px.bar(top_products_with_emoji, x='popularidad', y='nombre_emoji',
                    orientation='h',
                    title="Productos Más Populares",
                    color='popularidad',
                    color_continuous_scale='Viridis')
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=12)
        )
        st.plotly_chart(fig, use_container_width=True)
        
        st.success("🎆 **Top:** Bife de chorizo lidera con 95% de popularidad")
    
    st.markdown("---")
    
    # Sección adicional de actividad reciente
    st.subheader("🕓 Actividad Reciente")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 1rem; border-radius: 10px; border-left: 4px solid #28a745;">
            <h5 style="color: #28a745; margin: 0;">📱 Últimos Mensajes</h5>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">10:45 - Cliente pregunta por precios</p>
            <p style="margin: 0.25rem 0 0 0; font-size: 0.9rem;">10:42 - Pedido de 2kg bife completado</p>
            <p style="margin: 0.25rem 0 0 0; font-size: 0.9rem;">10:38 - Consulta sobre stock disponible</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 1rem; border-radius: 10px; border-left: 4px solid #ffc107;">
            <h5 style="color: #ffc107; margin: 0;">📦 Pedidos Pendientes</h5>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">• Orden #1234 - Asado 3kg</p>
            <p style="margin: 0.25rem 0 0 0; font-size: 0.9rem;">• Orden #1235 - Pollo entero</p>
            <p style="margin: 0.25rem 0 0 0; font-size: 0.9rem;">• Orden #1236 - Chorizo 2kg</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="background: #f8f9fa; padding: 1rem; border-radius: 10px; border-left: 4px solid #dc3545;">
            <h5 style="color: #dc3545; margin: 0;">⚠️ Alertas</h5>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.9rem;">• Stock bajo: Vacío (5kg)</p>
            <p style="margin: 0.25rem 0 0 0; font-size: 0.9rem;">• Stock bajo: Chorizo (8kg)</p>
            <p style="margin: 0.25rem 0 0 0; font-size: 0.9rem;">• Mantenimiento programado mañana</p>
        </div>
        """, unsafe_allow_html=True)

def render_analytics(orders, products):
    st.header("📊 Analytics y Reportes")
    
    # Métricas de tiempo real con mejor diseño
    st.markdown("### 🎯 KPIs Principales")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📈 Tasa de Conversión", "23.5%", "+2.1%", help="Porcentaje de visitantes que realizan compra")
    
    with col2:
        st.metric("💬 Engagement Rate", "87.3%", "+5.2%", help="Nivel de interacción con el bot")
    
    with col3:
        st.metric("⚡ Tiempo de Respuesta", "1.2s", "-0.3s", help="Tiempo promedio de respuesta del AI")
    
    with col4:
        st.metric("⭐ Satisfacción Cliente", "4.7/5", "+0.2", help="Rating promedio de satisfacción")
    
    st.markdown("---")
    
    # Gráficos de análisis mejorados
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🥩 Ventas por Categoría")
        
        # Categorías con emojis y colores
        categories_data = {
            "🥩 Novillo": {"ventas": 45000, "color": "#FF6B6B"},
            "🐷 Cerdo": {"ventas": 32000, "color": "#4ECDC4"},
            "🐔 Pollo": {"ventas": 28000, "color": "#45B7D1"},
            "🌭 Embutidos": {"ventas": 18000, "color": "#FFA07A"},
            "🐟 Pescado": {"ventas": 12000, "color": "#98D8C8"}
        }
        
        categories = list(categories_data.keys())
        sales_values = [data["ventas"] for data in categories_data.values()]
        colors = [data["color"] for data in categories_data.values()]
        
        fig = px.pie(
            values=sales_values,
            names=categories,
            title="💰 Distribución de Ventas por Categoría",
            color_discrete_sequence=colors
        )
        fig.update_traces(
            textposition='inside', 
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>Ventas: $%{value:,.0f}<br>Porcentaje: %{percent}<extra></extra>'
        )
        fig.update_layout(
            showlegend=True,
            legend=dict(orientation="v", yanchor="middle", y=0.5),
            font=dict(size=12)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📈 Tendencia de Pedidos")
        
        dates = pd.date_range(start='2025-10-01', end='2025-10-07', freq='D')
        orders_trend = [12, 15, 18, 14, 20, 25, 23]
        revenue_trend = [x * 8500 for x in orders_trend]  # Revenue estimado
        
        # Crear DataFrame para mejor manejo
        df_trend = pd.DataFrame({
            'Fecha': dates,
            'Pedidos': orders_trend,
            'Revenue': revenue_trend,
            'Día': ['🟦 Lun', '🟩 Mar', '🟨 Mié', '🟧 Jue', '🟪 Vie', '🟥 Sáb', '⬜ Dom']
        })
        
        # Gráfico de líneas con área
        fig = px.area(
            df_trend, 
            x='Fecha', 
            y='Pedidos',
            title="📊 Evolución de Pedidos - Última Semana",
            labels={"Fecha": "📅 Fecha", "Pedidos": "📦 Número de Pedidos"},
            color_discrete_sequence=['#4ECDC4']
        )
        
        # Personalizar el gráfico
        fig.update_traces(
            fill='tonexty',
            line=dict(width=3),
            hovertemplate='<b>%{x|%A, %d %b}</b><br>📦 Pedidos: %{y}<br>💰 Revenue: $%{customdata:,.0f}<extra></extra>',
            customdata=revenue_trend
        )
        
        fig.update_layout(
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=True, gridcolor='lightgray'),
            yaxis=dict(showgrid=True, gridcolor='lightgray'),
            font=dict(size=12)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Mostrar insights
        avg_orders = sum(orders_trend) / len(orders_trend)
        max_day = df_trend.loc[df_trend['Pedidos'].idxmax(), 'Día']
        st.info(f"📊 **Insights:** Promedio semanal: {avg_orders:.1f} pedidos/día | Mejor día: {max_day}")
    
    # Heatmap de actividad simple y funcional
    st.subheader("🔥 Mapa de Calor - Actividad por Hora")
    
    # Datos simulados de actividad por hora y día
    hours = list(range(24))
    days = ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
    
    import numpy as np
    activity_data = np.random.randint(0, 100, size=(7, 24))
    
    fig = px.imshow(
        activity_data,
        x=hours,
        y=days,
        title="Actividad de Conversaciones (Mensajes por Hora)",
        color_continuous_scale="Reds"
    )
    st.plotly_chart(fig, use_container_width=True)

def render_whatsapp_demo(conversations):
    st.header("📱 Simulador de WhatsApp")
    
    # Banner de WhatsApp
    st.markdown("""
    <div style="background: linear-gradient(135deg, #25d366 0%, #128c7e 100%); padding: 1rem; border-radius: 10px; margin-bottom: 1rem; color: white; text-align: center;">
        <h3 style="margin: 0;">📱 WhatsApp Business API - En Vivo</h3>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Conversaciones automatizadas con IA</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Estado de conexión
    col1, col2, col3 = st.columns(3)
    with col1:
        st.success("✅ API Conectada")
    with col2:
        # Verificar si el bot está en modo demo o real
        if st.session_state.carniceria_bot.demo_mode:
            st.warning("🤖 IA Demo Activa")
        else:
            st.info("🤖 IA Gemini Activa")
    with col3:
        st.metric("💬 Mensajes/hora", f"{len(st.session_state.chat_messages)}", "+12")
    
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("💬 Conversación en Vivo")
        
        # Mostrar conversaciones desde session_state
        chat_container = st.container()
        with chat_container:
            for msg in st.session_state.chat_messages:
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div class="chat-message user-message">
                        <strong>Cliente ({msg['timestamp']}):</strong><br>
                        {msg['content']}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-message bot-message">
                        <strong>🤖 CarniBot ({msg['timestamp']}):</strong><br>
                        {msg['content']}
                    </div>
                    """, unsafe_allow_html=True)
        
        # Input en tiempo real
        st.markdown("---")
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_input("Escribe tu mensaje como cliente:", placeholder="Ej: Hola, ¿tienen bife de chorizo?")
            submit = st.form_submit_button("Enviar", use_container_width=True)
            
            if submit and user_input:
                # Agregar mensaje del usuario
                timestamp = datetime.now().strftime("%H:%M")
                st.session_state.chat_messages.append({
                    "role": "user",
                    "content": user_input,
                    "timestamp": timestamp
                })
                
                # Procesar con IA y agregar respuesta
                with st.spinner("🤖 CarniBot está escribiendo..."):
                    bot_response = st.session_state.carniceria_bot.procesar_consulta(user_input)
                    
                st.session_state.chat_messages.append({
                    "role": "bot", 
                    "content": bot_response,
                    "timestamp": timestamp
                })
                
                # Rerun para mostrar los mensajes nuevos
                st.rerun()
    
    with col2:
        st.subheader("📊 Estadísticas del Chat")
        
        # Métricas en tiempo real
        total_messages = len(st.session_state.chat_messages)
        user_messages = len([m for m in st.session_state.chat_messages if m["role"] == "user"])
        bot_messages = len([m for m in st.session_state.chat_messages if m["role"] == "bot"])
        
        st.metric("💬 Total mensajes", str(total_messages))
        st.metric("👤 Mensajes cliente", str(user_messages))
        st.metric("🤖 Respuestas bot", str(bot_messages))
        
        # Estado del bot con información real
        st.markdown("### 🤖 Estado del Bot")
        bot_status = "Demo" if st.session_state.carniceria_bot.demo_mode else "Gemini AI"
        status_color = "#ffc107" if st.session_state.carniceria_bot.demo_mode else "#28a745"
        
        st.markdown(f"""
        <div style="background: #e8f5e8; padding: 0.75rem; border-radius: 8px; border-left: 4px solid {status_color};">
            <p style="margin: 0; color: #155724;"><strong>🟢 Online - {bot_status}</strong></p>
            <p style="margin: 0.25rem 0 0 0; color: #155724; font-size: 0.9rem;">Respondiendo automáticamente</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Temas populares con porcentajes
        st.markdown("### 🔥 Temas Populares")
        topics_data = [
            ("💰 Precios", 35),
            ("📦 Stock", 28),
            ("🥩 Cortes", 22),
            ("🎉 Promociones", 15),
            ("🕐 Horarios", 8)
        ]
        
        for topic, percentage in topics_data:
            st.markdown(f"**{topic}**: {percentage}%")
            st.progress(percentage / 100)
        
        st.markdown("---")
        
        # Botones de control funcionales
        st.markdown("### ⚙️ Controles")
        
        if st.button("🗑️ Limpiar Chat", use_container_width=True):
            st.session_state.chat_messages = []
            st.success("Chat limpiado exitosamente")
            st.rerun()
        
        if st.button("🔄 Reiniciar Bot", use_container_width=True):
            st.session_state.carniceria_bot = CarniceriaAI()
            st.success("Bot reiniciado exitosamente")
        
        if st.button("📊 Ver Analytics", use_container_width=True):
            st.info("Redirigiendo a Analytics...")
        
        # Información del producto
        st.markdown("---")
        st.markdown("### 📦 Productos Disponibles")
        productos_disponibles = len(st.session_state.carniceria_bot.productos.get('carnes_rojas', {}))
        st.info(f"🥩 {productos_disponibles} productos en catálogo")

def render_product_management(products):
    st.header("🛒 Gestión de Productos")
    
    # Filtros
    col1, col2 = st.columns(2)
    with col1:
        categoria_filter = st.selectbox("Filtrar por categoría:", 
                                      ["Todas"] + list(products['categoria'].unique()))
    with col2:
        ordenar_por = st.selectbox("Ordenar por:", 
                                 ["popularidad", "precio", "stock", "nombre"])
    
    # Aplicar filtros
    df_filtered = products.copy()
    if categoria_filter != "Todas":
        df_filtered = df_filtered[df_filtered['categoria'] == categoria_filter]
    
    df_filtered = df_filtered.sort_values(ordenar_por, ascending=False)
    
    # Mostrar productos con emojis
    for idx, product in df_filtered.iterrows():
        emoji = get_product_emoji(product['nombre'])
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.write(f"## {emoji} {product['nombre']}")
            st.write(f"**Categoría:** {get_category_emoji(product['categoria'])} {product['categoria']}")
        
        with col2:
            st.metric("💰 Precio", f"${product['precio']:,}")
        
        with col3:
            st.metric("📦 Stock", product['stock'])
        
        with col4:
            st.metric("⭐ Popularidad", f"{product['popularidad']}%")
        
        st.markdown("---")

def render_config():
    st.header("⚙️ Configuración del Sistema")
    
    with st.expander("🤖 Configuración del AI"):
        st.slider("Creatividad del AI", 0.0, 1.0, 0.7)
        st.slider("Velocidad de respuesta", 0.1, 2.0, 1.0)
        st.text_area("Personalidad del bot:", 
                    "Eres un asistente amigable y conocedor de carnes que ayuda a los clientes.")
    
    with st.expander("📱 Configuración WhatsApp"):
        st.text_input("Token de WhatsApp Business API:")
        st.text_input("Número de teléfono:")
        st.checkbox("Activar respuestas automáticas")
    
    with st.expander("🔔 Notificaciones"):
        st.checkbox("Notificar nuevos pedidos")
        st.checkbox("Alertas de stock bajo")
        st.checkbox("Resumen diario por email")
    
    with st.expander("💾 Backup y Seguridad"):
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Crear Backup"):
                st.success("Backup creado exitosamente")
        with col2:
            if st.button("Restaurar Backup"):
                st.info("Selecciona archivo de backup")
        
        st.info(f"🕒 Último backup: {datetime.now().strftime('%H:%M')}")

# Función principal
def main():
    # Inicializar el bot de IA si no existe en session_state
    if 'carniceria_bot' not in st.session_state:
        st.session_state.carniceria_bot = CarniceriaAI()
    
    # Inicializar conversaciones si no existen
    if 'chat_messages' not in st.session_state:
        st.session_state.chat_messages = []
    
    products, orders, metrics, conversations = get_sample_data()
    
    # Auto-refresh cada 30 segundos
    count = st_autorefresh(interval=30000, limit=100, key="counter")
    
    # Renderizar página según selección
    if selected == "Dashboard":
        render_dashboard(metrics, orders, products)
    
    elif selected == "WhatsApp Demo":
        render_whatsapp_demo(conversations)
    
    elif selected == "Analytics":
        render_analytics(orders, products)
    
    elif selected == "Productos":
        render_product_management(products)
    
    elif selected == "Configuración":
        render_config()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 2rem;'>
        <p>🤖 Agente de Ventas IA para Carnicería • Desarrollado con ❤️ usando Streamlit y Gemini AI</p>
        <p>© 2025 - Sistema Inteligente de Ventas v2.0</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()