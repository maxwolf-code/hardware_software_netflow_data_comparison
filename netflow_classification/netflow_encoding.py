import pandas as pd

### HELPERS ####
def _encode_min_max_global_netflow(df):
    # bytes bit vector 8
    protocol = (df.PROTOCOL)/(2**8)
    # bytes bit vector 32
    in_bytes = (df.IN_BYTES)/(2**32)
    # packtes bit vector 32
    in_packets = (df.IN_PKTS)/(2**32)
    # bytes bit vector 32
    out_bytes = (df.OUT_BYTES)/(2**32)
    # packtes bit vector 32
    out_packets = (df.OUT_PKTS)/(2**32)
    # flags bit vector 8
    tcp_flags = (df.TCP_FLAGS)/(2**8)
    duration_ms = (df.FLOW_DURATION_MILLISECONDS)/(2**32)
    encoded_df = pd.concat([protocol , in_bytes , out_bytes , in_packets ,  out_packets , tcp_flags , duration_ms], axis=1)
    return encoded_df

### Callers ####
def encoding_min_max_global(df_all):
    df_label = df_all['Major_Label']
    x_features = list(df_all.columns)
    x_features.remove('Major_Label')
    df = df_all[x_features]
    df_scaled=_encode_min_max_global_netflow(df)
    return pd.concat([df_scaled, df_label], axis=1)

