def pedidos_concluidos(df):
    return df[df['status'] == 'concluido'].copy()
def receita_total(df):
    validos = pedidos_concluidos(df)    
    return float(validos['receita'].sum())

def total_pedidos(df):
    return pedidos_concluidos(df)['pedido_id'].nunique()

def produtos_vendidos(df):
    return int(pedidos_concluidos(df)['quantidade'].sum())

def clientes_unicos(df):
    return pedidos_concluidos(df)['cliente_id'].nunique()

def ticket_medio(df):
    pedidos = total_pedidos(df)
    if pedidos == 0:
        return 0.0
    return receita_total(df) / pedidos

def taxa_cancelamento(df):
    total = df['pedido_id'].nunique()
    cancelados = df.loc[
        df['status'] == 'cancelado', 'pedido_id'].nunique()
    return (cancelados / total * 100)  if total else 0.0

def receita_por_mes(df):
    validos = pedidos_concluidos(df)
    return (
        validos.groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
    )
