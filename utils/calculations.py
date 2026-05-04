import numpy as np
import pandas as pd


def calculate_daily_mean(ds, data_var):
    """
    Calcula a média espacial diária da variável informada sem converter unidades.

    Args:
        ds (xarray.Dataset): Dataset recortado (município ou RS)
        data_var (str): Nome obrigatório da variável no dataset

    Returns:
        xarray.DataArray: Série temporal diária com média espacial
    """
    return ds[data_var].mean(dim=['latitude', 'longitude'])


def calculate_percentile(serie, percentile, reference=None, reference_dim='valid_time'):
    """
    Calcula percentil para uma série de valores.

    Args:
        serie: Série xarray de valores
        percentile (float): Percentil desejado (padrão=90)
        reference (tuple | None): Intervalo (start, end) para recorte
        reference_dim (str): Nome da dimensão/coordenada para aplicar o recorte

    Returns:
        float: Valor do percentil calculado
    """
    if hasattr(serie, 'columns') and 'length' in getattr(serie, 'columns', []):
        serie = serie['length'].dropna().values
    elif isinstance(serie, pd.Series):
        serie = serie.dropna().values
    else:
        if reference is not None:
            start, end = reference
            serie = serie.sel({reference_dim: slice(start, end)}).values

    return np.percentile(serie, percentile)
