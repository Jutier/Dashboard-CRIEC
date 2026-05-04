from pathlib import Path

APP_CONFIG = {
    "app_name": "Dashboard CRIEC",
    "app_icon": "assets/Logo-solido.svg",
    "version": "0.1.0",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
    "author": "Ricardo Gava - CRIEC",
}

# Caminhos dos arquivos ERA5
_DATA_DIR = Path(__file__).parent / "data" / "era5"

DATA_PATHS = {
    "precipitation": str(_DATA_DIR / "pr_rs.nc"),
    "temperature": str(_DATA_DIR / "tasmax_rs.nc"),
    "drought": str(_DATA_DIR / "pr_rs.nc"),  # Usa mesma base de precip
}

MUNICIPIOS_CONFIG = {
    "url": "https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_municipais/municipio_2022/UFs/RS/RS_Municipios_2022.zip",
    "epsg": 4326,
}

# Período de referência histórico para cálculos
REFERENCE_PERIOD = ("1940-01-01", "1969-12-31")

# Nome da coluna com o tempo
TIME_DIM = 'valid_time'

DROUGHT_THRESHOLD = 1.0
PRECIPITATION_THRESHOLD = 20
EXT_PERC = 90

MESES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']

CACHE_TIME = 7 * 24 * 3600