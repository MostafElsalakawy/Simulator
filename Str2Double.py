def str2double(s):
    try:
        return float(s)
    except (ValueError, TypeError):
        return float('nan')  # or use None if preferred