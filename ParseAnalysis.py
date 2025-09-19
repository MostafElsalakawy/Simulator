def parse_analysis(netlist, key):
    ac_line = ""
    for line in netlist:
        if line.upper().startswith(key.upper()):
            ac_line = line
            break

    if ac_line:
        tokens = ac_line.split()
        sweep_type = tokens[1].upper()  # e.g., 'DEC'
        points_per_decade = int(tokens[2])  # e.g., 10
        raw_freq=[tokens[3],tokens[4]]   # Stopping frequency
    else:
        raise ValueError(f"{key} line not found in netlist.")

    symbols = ['f', 'p', 'n', 'u', 'm', 'k', 'meg', 'g', 't']
    factors = [1e-15, 1e-12, 1e-9, 1e-6, 1e-3, 1e3, 1e6, 1e9, 1e12]
    freq=[]
    for val_str in raw_freq:
        try:
            number = float(val_str)
        except ValueError:
            suffix = None
            base = None
            val_str = val_str.lower()

            if len(val_str) >= 4 and val_str[-3:] in symbols:
                suffix = val_str[-3:]
                base = val_str[:-3]
            elif len(val_str) >= 2 and val_str[-1] in symbols:
                suffix = val_str[-1]
                base = val_str[:-1]
            else:
                raise ValueError(f"Invalid value format: {val_str}")

            factor_index = symbols.index(suffix)
            factor = factors[factor_index]
            number = float(base) * factor

        freq.append(number)

    f_start=freq[0]
    f_stop=freq[1]

    return sweep_type,points_per_decade,f_start,f_stop