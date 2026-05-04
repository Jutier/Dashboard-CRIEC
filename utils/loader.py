from pathlib import Path
import geopandas as gpd
import streamlit as st
import rioxarray  # Registra o accessor .rio usado indiretamente neste módulo
import xarray as xr
from config import CACHE_TIME


@st.cache_data(ttl=CACHE_TIME)
def load_municipalities(url, epsg):
    """
    Carrega a malha municipal do IBGE para o RS,
    e extrai lista de municípios ordenada.
    
    Returns:
        tuple: (GeoDataFrame, list)
    """
    try:        
        municipios_gdf = gpd.read_file(url).to_crs(epsg=epsg)

        municipios_list = sorted(municipios_gdf['NM_MUN'].unique().tolist())

        return municipios_gdf, municipios_list
    
    except Exception as e:
        st.error("❌ Erro ao carregar geometrias")
        return None


@st.cache_data(ttl=CACHE_TIME)
def load_dataset(data_path, epsg):
    """
    Carrega dataset NetCDF usando xarray com h5netcdf.
    
    Args:
        data_path (str): Caminho para o arquivo NetCDF
    
    Returns:
        xarray.Dataset: Dataset carregado com CRS configurado
        None: Se houver erro no carregamento
    """
    try:
        # Verificar se arquivo existe
        path_obj = Path(data_path)
        if not path_obj.exists():
            st.error("❌ Erro ao carregar dados:\nCaminho não encontrado")
            return None
        
        # Carregar com h5netcdf
        ds = xr.open_dataset(data_path, engine='h5netcdf')
        
        # Configurar coordenadas e CRS
        ds = ds.rio.write_crs(f"EPSG:{epsg}")
        ds = ds.rio.set_spatial_dims(x_dim="longitude", y_dim="latitude")
        
        return ds
    
    except Exception as e:
        st.error(f"❌ Erro ao carregar dados:\n{e}")
        return None
