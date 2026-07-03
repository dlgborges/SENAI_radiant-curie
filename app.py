import streamlit as st
import os
from pathlib import Path
from database.connection import init_db, check_connection
from controllers.app_controller import AppController
from components.camera import render_camera_tab
from components.history import render_history_tab
from components.dashboard import render_dashboard_tab
from utils.logger import logger

# 1. Page Configuration (must be the first Streamlit command)
st.set_page_config(
    page_title="Computer Vision & Audio Analyzer",
    page_icon="📸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Inject Custom CSS for premium aesthetics
def load_custom_css():
    css_path = Path(__file__).resolve().parent / "assets" / "css" / "style.css"
    if css_path.exists():
        try:
            with open(css_path, "r", encoding="utf-8") as f:
                st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
        except Exception as e:
            logger.error(f"Error loading custom stylesheet: {e}")

load_custom_css()

# 3. Database Initialization (Auto create tables on startup)
@st.cache_resource
def startup_db_init():
    logger.info("Running database startup initialization...")
    try:
        init_db()
        return True
    except Exception as e:
        logger.error(f"Database startup initialization failed: {e}")
        return False

db_ok = startup_db_init()

# 4. Instantiate Controller
@st.cache_resource
def get_controller():
    return AppController()

controller = get_controller()

# 5. Sidebar layout
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #9D4EDD;'>📸 CV & Audio Analyzer</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 0.9rem; color: #8C8C9A;'>Plataforma modular de Visão Computacional e Speech-to-Text</p>", unsafe_allow_html=True)
    st.markdown("---")

    # DB Connection Status Indicator
    st.markdown("#### 📡 Status de Conexão")
    db_connected = check_connection()
    
    # Check if database is SQLite or PostgreSQL
    from config.settings import DATABASE_URL
    is_sqlite = DATABASE_URL.startswith("sqlite")

    if db_connected:
        db_type = "SQLite Local" if is_sqlite else "Neon.tech (PostgreSQL)"
        st.markdown(
            f'<div class="status-badge status-connected">● Conectado ({db_type})</div>', 
            unsafe_allow_html=True
        )
        if is_sqlite:
            st.info("💡 Rodando com SQLite. Configure DATABASE_URL no arquivo .env para conectar ao Neon.tech.")
    else:
        st.markdown(
            '<div class="status-badge status-disconnected">● Desconectado (Erro de Banco)</div>', 
            unsafe_allow_html=True
        )
        st.error("Erro ao conectar no banco de dados configurado. Verifique os logs do sistema.")

    st.markdown("---")

    # Main Navigation Menu
    st.markdown("#### 🗺️ Navegação")
    menu_selection = st.radio(
        "Ir para a tela:",
        ["📸 Captura & Análise", "🗄️ Histórico de Analises", "📊 Métricas & Dashboard"]
    )
    
    st.markdown("---")
    st.caption("Desenvolvido com Streamlit, OpenCV & Whisper. Pronto para deploy no Render.")

# 6. Main Content Area Routing
if menu_selection == "📸 Captura & Análise":
    st.markdown("<h1 style='color: #FFFFFF;'>📸 Captura de Vídeo e Áudio</h1>", unsafe_allow_html=True)
    if not db_ok:
        st.warning("⚠️ O banco de dados falhou ao inicializar as tabelas. Verifique sua conexão.")
    render_camera_tab(controller)

elif menu_selection == "🗄️ Histórico de Analises":
    st.markdown("<h1 style='color: #FFFFFF;'>🗄️ Histórico de Registros</h1>", unsafe_allow_html=True)
    render_history_tab(controller)

elif menu_selection == "📊 Métricas & Dashboard":
    st.markdown("<h1 style='color: #FFFFFF;'>📊 Painel Analítico</h1>", unsafe_allow_html=True)
    render_dashboard_tab(controller)
