"""
================================================================================
                    APP PRINCIPAL - STREAMLIT ENTRY POINT
================================================================================
Arquivo principal que configura a aplicação e redireciona para a página inicial.

ESTRUTURA:
  - Page Config: Configuração do Streamlit
  - Sidebar: Navegação principal da aplicação
  - Home: Redireciona para Precipitação como página inicial

Para adicionar NOVAS PÁGINAS:
  1. Crie o arquivo em pages/XX_seu_arquivo.py
  2. A página será automaticamente descoberta pelo Streamlit
  3. Mantenha a mesma estrutura: config de página + sidebar

================================================================================
"""

import streamlit as st

from config import APP_CONFIG
from utils import load_municipalities, render_sidebar

# ============================================================================
# 1. PAGE CONFIG - Configuração da página Streamlit
# ============================================================================
st.set_page_config(
  page_title=APP_CONFIG["app_name"],
  page_icon=APP_CONFIG["app_icon"],
  layout="wide",
  initial_sidebar_state=APP_CONFIG["initial_sidebar_state"],
)

st.switch_page("pages/01_Precipitacao_Secas.py")
