import streamlit as st
import plotly.express as px

from config import APP_CONFIG, DATA_PATHS, EXT_PERC, MESES, MUNICIPIOS_CONFIG, REFERENCE_PERIOD, TIME_DIM
from utils import calculate_daily_mean, calculate_percentile, filter_by_geo, load_dataset, render_sidebar



# ========================================================================
# Configurar Pagina
# ========================================================================
st.set_page_config(
	page_title="Temperatura",
	page_icon=APP_CONFIG["app_icon"],
	layout="wide",
	initial_sidebar_state=APP_CONFIG["initial_sidebar_state"],
)

st.title("🌡️ Temperatura Máxima")

st.markdown(f"""
- **Período de referência**: {REFERENCE_PERIOD[0][:4]} - {REFERENCE_PERIOD[1][:4]}
- **Variável**: Temperatura máxima diária
- **Fonte**: ERA5 (Copernicus Climate Change Service)
""")

#Carrega a barra lateral e pega as variáveis
municipio_selecionado, municipio_geo, ano_selecionado = render_sidebar()



# ========================================================================
# CARREGAR DADOS
# ========================================================================
ds_temp = load_dataset(DATA_PATHS["temperature"], MUNICIPIOS_CONFIG["epsg"])

if ds_temp is None:
	st.error("❌ Erro ao carregar dados")
	st.stop()

with st.spinner(f"⏳ Processando dados para {municipio_selecionado}..."):
	ds_filtered = filter_by_geo(
		ds_temp,
		municipio_geo,
	)
	
	if ds_filtered is None:
		st.error("❌ Erro ao filtrar geometria")
		st.stop()

# Pega o ds filtrado e converte de Kelvin para graus Celsius
temp_diaria = calculate_daily_mean(ds_filtered, "t2m") - 273.15

# Pega o ds completo e converte de Kelvin para graus Celsius
# Só é usado pra calcular o delta das métricas
temp_RS = calculate_daily_mean(ds_temp, "t2m") - 273.15

# Define a temperatura correnpondente ao limiar extremo
ext_temp = calculate_percentile(
	temp_diaria,
	percentile=EXT_PERC,
	reference=REFERENCE_PERIOD,
	reference_dim=TIME_DIM,
)

# Define a temperatura correnpondente ao limiar extremo para todo o ds
# Só é usado pra calcular o delta das métricas
ext_temp_RS = calculate_percentile(
	temp_RS,
	percentile=EXT_PERC,
	reference=REFERENCE_PERIOD,
	reference_dim=TIME_DIM,
)



# ========================================================================
# Métricas
# ========================================================================
col1, col2, col3, col4 = st.columns(4)

with col1:
	temp_media = temp_diaria.mean().values
	temp_media_RS = temp_RS.mean().values
	st.metric(
		"🌞 Temp. Média",
		f"{temp_media:.1f}ºC",
		delta=f"{temp_media - temp_media_RS:.2f}ºC"
	)

with col2:
	temp_max = temp_diaria.max().values
	temp_max_RS = temp_RS.max().values
	st.metric(
		"🔥 Máxima",
		f"{temp_max:.1f}ºC",
		delta=f"{temp_max - temp_max_RS:.2f}ºC"
	)

with col3:
	temp_min = temp_diaria.min().values
	temp_min_RS = temp_RS.min().values
	st.metric(
		"❄️ Mínima",
		f"{temp_min:.1f}ºC",
		delta=f"{temp_min - temp_min_RS:.2f}ºC"
	)

with col4:
	st.metric(
		"🥵 Limiar Extremo",
		f"{ext_temp:.1f}ºC",
		delta=f"{ext_temp - ext_temp_RS:.2f}ºC"
	)



# ========================================================================
# Abas
# ========================================================================
tab1, tab2, tab3 = st.tabs([
	"🗓️ Eventos Mensais",
	"📈 Série Histórica",
	"📚 Metodologia"
])

with tab1:
	try:
		# Contar dias por mês com temperatura acima do limite no ano selecionado
		temp_ano = temp_diaria.sel({TIME_DIM: str(ano_selecionado)})
		contagem_mensal = (temp_ano > ext_temp).resample({TIME_DIM: '1MS'}).sum()

		fig_px = px.bar(
			x=MESES,
			y=contagem_mensal.values,
			title=f'Dias com Temperatura Extrema: {municipio_selecionado} - {ano_selecionado}',
			text=contagem_mensal.values,
			labels={
				'x': 'Mês',
				'y': 'Número de dias',
			},
			height=500,
		)

		fig_px.update_traces(
			textposition='outside',
			hovertemplate='<b>%{x}</b><br>Dias extremos: %{y}'
		)

		st.plotly_chart(fig_px, width='stretch')

	except Exception as e:
		st.error(f"❌ Erro ao renderizar gráfico: {e}")

with tab2:
	try:
		# Contar dias por ano com temperatura acima do limite
		contagem_anual = (temp_diaria > ext_temp).resample({TIME_DIM: '1YS'}).sum()

		fig_px = px.bar(
			x=contagem_anual[TIME_DIM].dt.year.values,
			y=contagem_anual.values,
			title=f'Dias com Temperatura Extrema: {municipio_selecionado}',
			text=contagem_anual.values,
			labels={
				'x': 'Ano',
				'y': 'Número de dias',
			},
			height=500,
		)

		fig_px.update_traces(
			textposition='outside',
			hovertemplate='<b>Ano %{x}</b><br>Dias extremos: %{y}'
		)
		fig_px.update_layout(xaxis=dict(tickangle=-45))
		st.plotly_chart(fig_px, width='stretch')
	except Exception as e:
		st.error(f"❌ Erro ao renderizar gráfico: {e}")

with tab3:
	st.header("📚 Metodologia e Definições")
	
	st.markdown(f"""
	### 🌡️ Temperatura Extrema
	
	**P90 de Dias Quentes:**
	- P90 = {ext_temp:.1f}°C (dias > P90)
	- Período de referência: {REFERENCE_PERIOD[0][:4]} - {REFERENCE_PERIOD[1][:4]}
	- Dias com temperatura máxima > P90 são considerados extremos
	
	**Processamento:**
	- Dados: ERA5 (Copernicus Climate Change Service)
	- Variável: Temperatura máxima diária (t2m)
	- Resolução: ~25km
	- Conversão: Kelvin → Celsius
	
	### 📊 Agregações
	- **Série Histórica**: Média anual (1940-2024)
	- **Eventos Mensais**: Dias com temperatura > P90
	""")
