import streamlit as st
import plotly.express as px

from config import APP_CONFIG, DATA_PATHS, DROUGHT_THRESHOLD, EXT_PERC, MESES, MUNICIPIOS_CONFIG, REFERENCE_PERIOD, TIME_DIM
from utils import (
    calculate_daily_mean,
    calculate_dry_events,
    calculate_dry_extreme_threshold,
    calculate_extreme_drought_counts,
    calculate_percentile,
    filter_by_geo,
    load_dataset,
    render_sidebar,
)



st.set_page_config(
	page_title="Precipitação & Secas",
	page_icon=APP_CONFIG["app_icon"],
	layout="wide",
	initial_sidebar_state=APP_CONFIG["initial_sidebar_state"],
)

st.title("🌧️ Precipitação & Secas")

st.markdown(f"""
- **Período analisado**: 1940-2024
- **Período de referência**: {REFERENCE_PERIOD[0][:4]} - {REFERENCE_PERIOD[1][:4]}
- **Variável**: Precipitação diária
- **Fonte**: ERA5 (Copernicus Climate Change Service)
""")

#Carrega a barra lateral e pega as variáveis
municipio_selecionado, municipio_geo, ano_selecionado = render_sidebar()



# ========================================================================
# CARREGAR DADOS
# ========================================================================

ds_prec = load_dataset(DATA_PATHS["precipitation"], MUNICIPIOS_CONFIG["epsg"])

if ds_prec is None:
	st.error("❌ Erro ao carregar dados")
	st.stop()

with st.spinner(f"⏳ Processando dados para {municipio_selecionado}..."):
	ds_filtered = filter_by_geo(
		ds_prec,
		municipio_geo,
	)
	
	if ds_filtered is None:
		st.error("❌ Erro ao filtrar geometria")
		st.stop()

# Pega o ds filtrado e converte de metros para milimetros
prec_diaria = calculate_daily_mean(ds_filtered, "tp") * 1000

# Eventos secos da série completa para reaproveitar no fluxo inteiro
dry_events = calculate_dry_events(
	prec_diaria,
	drought_threshold=DROUGHT_THRESHOLD,
)
# Define o limiar de dias para seca extrema (Pxx é calculado no período de referência)
ext_seca = calculate_dry_extreme_threshold(
    dry_events,
    percentile=EXT_PERC,
    reference=REFERENCE_PERIOD,
)

# Define a quantidade correnpondente ao limiar extremo de chuva
ext_prec = calculate_percentile(
	prec_diaria,
	percentile=EXT_PERC,
	reference=REFERENCE_PERIOD,
	reference_dim=TIME_DIM,
)

# Pega o ds completo e converte de metros para milimetros
# Só é usado pra calcular o delta das métricas
prec_RS = calculate_daily_mean(ds_prec, "tp") * 1000

dry_events_rs = calculate_dry_events(
    prec_RS,
    drought_threshold=DROUGHT_THRESHOLD,
)

# Define a quantidade correnpondente ao limiar extremo de chuva
ext_prec_RS = calculate_percentile(
	prec_RS,
	percentile=EXT_PERC,
	reference=REFERENCE_PERIOD,
	reference_dim=TIME_DIM,
)

# Define o limiar de dias para seca extrema
ext_seca_RS = calculate_dry_extreme_threshold(
	dry_events_rs,
	percentile=EXT_PERC,
	reference=REFERENCE_PERIOD,
)


# ========================================================================
# Métricas
# ========================================================================

col1, col2, col3, col4 = st.columns(4)

with col1:
	prec_media = prec_diaria.mean().values
	prec_media_RS = prec_RS.mean().values
	st.metric(
		"☔ Precip. Média",
		f"{prec_media:.1f} mm",
		delta=f"{prec_media - prec_media_RS:.2f} mm"
	)

with col2:
	prec_max = prec_diaria.max().values
	prec_max_RS = prec_RS.max().values
	st.metric(
		"⛈️ Máxima",
		f"{prec_max:.1f} mm",
		delta=f"{prec_max - prec_max_RS:.2f} mm"
	)

with col3:
	st.metric(
		"🛶 Chuva Extrema",
		f"{ext_prec:.1f} mm",
		delta=f"{ext_prec - ext_prec_RS:.2f} mm"
	)

with col4:
	st.metric(
		"🚱 Seca Extrema",
		f"{round(ext_seca)} dias",
		delta=f"{round(ext_seca - ext_seca_RS)} dias"
	)



# ========================================================================
# Abas
# ========================================================================
tab1, tab2, tab3, tab4 = st.tabs([
	"🗓️ Eventos Mensais",
	"📈 Série Histórica",
	"📦 Acumulada",
	"📚 Metodologia"
])

with tab1:
	col1, col2 = st.columns(2)

	with col1:
		try:
			# Contar dias por mês com precipitação acima do limite no ano selecionado
			prec_ano = prec_diaria.sel({TIME_DIM: str(ano_selecionado)})
			contagem_mensal = (prec_ano > ext_prec).resample({TIME_DIM: '1MS'}).sum()

			fig_px = px.bar(
				x=MESES,
				y=contagem_mensal.values,
				title=f'Dias com Chuva Extrema: {municipio_selecionado} - {ano_selecionado}',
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

	with col2:
		try:
			contagem_mensal = calculate_extreme_drought_counts(
				dry_events,
				extreme_threshold=ext_seca,
				freq='1MS',
				year=ano_selecionado,
			).values

			fig_px = px.bar(
				x=MESES,
				y=contagem_mensal,
				title=f'Sequencias de seca: {municipio_selecionado} - {ano_selecionado}',
				text=contagem_mensal,
				labels={
					'x': 'Mês',
					'y': 'Número de eventos',
				},
				height=500,
			)
			fig_px.update_traces(
				textposition='outside',
				hovertemplate='<b>%{x}</b><br>Eventos de seca: %{y}'
			)
			st.plotly_chart(fig_px, width='stretch')

		except Exception as e:
			st.error(f"❌ Erro ao renderizar gráfico: {e}")



with tab2:
	try:
		# Contar dias por ano com precipitação acima do llimite
		contagem_anual = (prec_diaria > ext_prec).resample({TIME_DIM: '1YS'}).sum()

		fig_px = px.bar(
			x=contagem_anual[TIME_DIM].dt.year.values,
			y=contagem_anual.values,
			title=f'Dias com Chuva Extrema: {municipio_selecionado}',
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

	try:
		contagem_anual_seca = calculate_extreme_drought_counts(
			dry_events,
			extreme_threshold=ext_seca,
			freq='1YS',
		)

		fig_px = px.bar(
			x=contagem_anual_seca.index.year,
			y=contagem_anual_seca.values,
			title=f'Eventos Extremos de Seca: {municipio_selecionado}',
			text=contagem_anual_seca.values,
			labels={
				'x': 'Ano',
				'y': 'Número de eventos',
			},
			height=500,
		)
		fig_px.update_traces(
			textposition='outside',
			hovertemplate='<b>Ano %{x}</b><br>Eventos extremos de seca: %{y}'
		)
		fig_px.update_layout(xaxis=dict(tickangle=-45))
		st.plotly_chart(fig_px, width='stretch')

	except Exception as e:
		st.error(f"❌ Erro ao renderizar gráfico: {e}")



with tab3:
	try:
		prec_mensal = prec_diaria.sel({TIME_DIM: str(ano_selecionado)}).resample({TIME_DIM: '1MS'}).sum()
		fig = px.bar(
			x=MESES,
			y=prec_mensal.values,
			title=f'Precipitação Acumulada Mensal: {municipio_selecionado} - {ano_selecionado}',
			labels={
				'x': 'Mês',
				'y': 'Precipitação acumulada (mm)',
			},
			height=500,
		)
		fig.update_traces(
			textposition='outside',
			hovertemplate='<b>%{x}</b><br>Acumulada: %{y:.1f} mm'
		)
		st.plotly_chart(fig, width='stretch')

	except Exception as e:
		st.error(f"❌ Erro: {e}")

	try:
		prec_anual = prec_diaria.resample({TIME_DIM: '1YS'}).sum()
		anos = prec_anual[TIME_DIM].dt.year
		tendencia = prec_anual.rolling({TIME_DIM: 5}, min_periods=1).mean()

		fig = px.bar(
			x=anos,
			y=prec_anual.values,
			title=f'Precipitação Acumulada Anual + Tendência: {municipio_selecionado}',
			labels={
				'x': 'Ano',
				'y': 'Precipitação acumulada (mm)',
			},
			height=500,
		)
		fig.add_scatter(
			x=anos,
			y=tendencia.values,
			name='Tendência',
		)
		fig.update_traces(
			hovertemplate='<b>%{x}</b><br>Acumulada: %{y:.1f} mm'
		)
		fig.update_layout(xaxis=dict(tickangle=-45))
		st.plotly_chart(fig, width='stretch')

	except Exception as e:
		st.error(f"❌ Erro: {e}")


with tab4:
	st.subheader("📚 Metodologia e Definições")
	
	col1, col2 = st.columns(2)
	
	with col1:
		st.markdown("#### 🌧️ Precipitação Extrema")
		st.markdown(f"""
		**P90 Extremo:**
		- Percentil 90 calculado sobre o período de referência ({REFERENCE_PERIOD[0][:4]} - {REFERENCE_PERIOD[1][:4]})
		- Valores acima do P90 são considerados extremos
		
		**Processamento:**
		- Dados: ERA5 (Copernicus Climate Change Service)
		- Resolução: ~25km
		- Unidade: milímetros (mm)
		- Conversão: metros → milímetros
		""")
	
	with col2:
		st.markdown("#### 🏜️ Seca Extrema")
		st.markdown(f"""
		**P90 de Dias Secos:**
		- P90 = {ext_seca:.1f} dias consecutivos com <1mm
		- Dias com <1mm são considerados "secos"
		
		**Cálculo:**
		- Precipitação diária < 1mm = seco
		- Consecutivos = período seco
		- Limiar calculado com base no período de referência
		""")
	
	st.markdown("---")
	
	st.markdown("#### 📊 Agregações Disponíveis")
	st.markdown("""
	- **Série Histórica**: Média anual (1940-2024)
	- **Eventos Mensais**: Máximos/mínimos do mês selecionado
	- **Acumulada**: Soma diária/mensal/anual
	""")