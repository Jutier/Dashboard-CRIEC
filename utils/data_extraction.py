import streamlit as st
import rioxarray  # Registra o accessor .rio usado indiretamente neste módulo
from shapely.geometry import mapping


def filter_by_geo(ds, geometry):
    """
    Filtra um dataset pela geometria recebida.
    
    Realiza recorte espacial (clipping) do dataset usando uma geometria
    já selecionada fora desta função.
    
    Args:
        _ds (xarray.Dataset): Dataset com dados climáticos (grid global)
        geometry (shapely geometry): Geometria do município ou região
    
    Returns:
        xarray.Dataset: Dataset recortado para o município
        None: Se houver erro na extração
    
    Exemplo:
        >>> ds_mun = filter_by_geo(ds, geom)
        >>> # Resultado: Dataset com apenas pontos de grade dentro da geometria
    """
    try:
        if geometry is None:
            st.error("Geometria não informada.")
            return None
        
        # Recorte espacial usando rioxarray.clip()
        # all_touched=True inclui pontos que tocam o polígono
        ds_mun = ds.rio.clip(geometry.apply(mapping), ds.rio.crs, all_touched=True)
        
        return ds_mun
    
    except Exception as e:
        st.error(f"Erro ao filtrar dados pela geometria: {e}")
        return None
