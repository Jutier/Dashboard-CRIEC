import numpy as np
import pandas as pd
import streamlit as st
from config import CACHE_TIME


def calculate_dry_events(
    serie,
    drought_threshold,
):

    serie = serie.to_series()

    dia_seco = serie < drought_threshold
    grupos = (dia_seco != dia_seco.shift()).cumsum()

    events = []
    for _, grupo in dia_seco[dia_seco].groupby(grupos):
        events.append(
            {
                "start": pd.to_datetime(grupo.index[0]),
                "length": int(len(grupo)),
            }
        )

    if len(events) == 0:
        return pd.DataFrame(columns=["start", "length"])

    return pd.DataFrame(events)


@st.cache_data(ttl=CACHE_TIME)
def calculate_dry_extreme_threshold(
    dry_events,
    percentile,
    reference=None,
):
    """Calcula o limiar de seca extrema (Pxx) a partir das durações de eventos secos.

    Se `reference` for fornecido, filtra os eventos cujo `start` cai dentro
    do período de referência antes de calcular o percentil.
    """
    if len(dry_events) == 0:
        return 0

    lengths = dry_events['length']

    if reference is not None:
        start_ref, end_ref = reference
        mask = (dry_events['start'] >= pd.to_datetime(start_ref)) & (
            dry_events['start'] <= pd.to_datetime(end_ref)
        )
        lengths = dry_events.loc[mask, 'length']

    if len(lengths) == 0:
        return 0

    return int(np.ceil(np.percentile(lengths.values, percentile)))


@st.cache_data(ttl=CACHE_TIME)
def calculate_extreme_drought_counts(
    dry_events,
    extreme_threshold,
    freq='1MS',
    year=None,
):
    """
    Conta eventos extremos de seca por frequência temporal (resample-style).

    Exemplos:
    - freq='1MS', year=2024  -> contagem mensal (Jan-Dez de 2024)
    - freq='1YS'             -> contagem anual em toda a série
    """
    if freq not in ('1MS', '1YS'):
        raise ValueError("freq deve ser '1MS' (mensal) ou '1YS' (anual)")

    if len(dry_events) == 0:
        if freq == '1MS' and year is not None:
            idx = pd.date_range(f'{int(year)}-01-01', f'{int(year)}-12-01', freq='1MS')
            return pd.Series(0, index=idx, dtype=int)
        return pd.Series(dtype=int)

    extreme_events = dry_events[dry_events['length'] >= extreme_threshold].copy()

    if year is not None:
        extreme_events = extreme_events[extreme_events['start'].dt.year == int(year)]

    if len(extreme_events) == 0:
        if freq == '1MS' and year is not None:
            idx = pd.date_range(f'{int(year)}-01-01', f'{int(year)}-12-01', freq='1MS')
            return pd.Series(0, index=idx, dtype=int)
        return pd.Series(dtype=int)

    counts = pd.Series(1, index=extreme_events['start']).resample(freq).sum().fillna(0).astype(int)

    if freq == '1MS' and year is not None:
        full_idx = pd.date_range(f'{int(year)}-01-01', f'{int(year)}-12-01', freq='1MS')
        counts = counts.reindex(full_idx, fill_value=0)

    return counts
