import streamlit as st
from config import APP_CONFIG, MUNICIPIOS_CONFIG
from utils.loader import load_municipalities



def render_sidebar():
    """
    Renderiza a sidebar com controles e navegação.
    
    Returns:
        tuple: (municipios_gdf, municipio_selecionado, ano_slider, municipio_geo)
    """
    with st.sidebar:
        # Centralizar logo
        col1, col2, col3 = st.columns([1, 3, 1])
        with col2:
            st.image(APP_CONFIG['app_icon'])

        st.title(APP_CONFIG['app_name'])
        
        st.page_link("pages/01_Precipitacao_Secas.py", label="Precipitação", icon="🌧️")
        st.page_link("pages/02_Temperatura.py", label="Temperatura Máxima", icon="🌡️")

        municipios_gdf, municipios_list = load_municipalities(MUNICIPIOS_CONFIG["url"], MUNICIPIOS_CONFIG["epsg"])
        
        if municipios_gdf is None:
            st.error("❌ Erro ao carregar geometrias")
            st.stop()
        
        # Dropdown com "Todo o RS"
        opcoes_municipio = ["🏙️ Todo o RS"] + municipios_list
        
        st.header("🗺️ Município")

        municipio_selecionado = st.selectbox(
            "Selecione o município:",
            options=opcoes_municipio,
            help="Filtre por município ou pelo estado todo"
        )

        if municipio_selecionado is not None:
            municipio_geo = municipios_gdf[municipios_gdf['NM_MUN'] == municipio_selecionado].geometry
        
        # Se "Todo o RS" for selecionado, use todas as geometrias
        if municipio_selecionado == "🏙️ Todo o RS":
            municipio_selecionado = "Rio Grande do Sul"
            municipio_geo = municipios_gdf.geometry
        
        # Slider de ano
        st.markdown("### Filtro de Período")
        
        ano_slider = st.slider(
            "Selecione o ano para análise mensal:",
            min_value=1940,
            max_value=2024,
            value=2024,
            step=1,
            help="Deslize para escolher o ano"
        )

        st.markdown("---")
        st.markdown(f"""
            {APP_CONFIG['author']} - {APP_CONFIG['version']}
        """)

    return (municipio_selecionado, municipio_geo, ano_slider)
