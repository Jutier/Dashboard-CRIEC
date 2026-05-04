"""
Utils package - Funções auxiliares para dados, cálculos e gráficos

Submodulos:
  - loader: Carregamento de dados (municipios, datasets)
  - data_extraction: Extração de dados geoespaciais
  - calculations: Cálculos de métricas climáticas
  - charts: Visualizações com Plotly
"""

from utils.calculations import calculate_daily_mean, calculate_percentile
from utils.data_extraction import filter_by_geo
from utils.drought import (
    calculate_dry_events,
    calculate_dry_extreme_threshold,
    calculate_extreme_drought_counts,
)
from utils.loader import load_dataset, load_municipalities
from utils.sidebar import render_sidebar

__all__ = [
    'calculate_daily_mean',
    'calculate_percentile',
    'calculate_dry_events',
    'calculate_dry_extreme_threshold',
    'calculate_extreme_drought_counts',
    'filter_by_geo',
    'load_dataset',
    'load_municipalities',
    'render_sidebar',
]
