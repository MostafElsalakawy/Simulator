def parse_ac_source(netlist, key):
    node_1 = []
    node_2 = []
    names = []
    Values_str=[]
    Values = []

    for line in netlist:
        tokens = line.strip().split()
        if len(tokens) >= 5 and tokens[0].upper().startswith(key.upper()) and tokens[3].upper() == 'AC':
            names.append(tokens[0])       # Source name (e.g., V1)
            node_1.append(tokens[1])      # Positive node
            node_2.append(tokens[2])      # Negative node
            Values_str.append(tokens[4])      # AC magnitude
        elif len(tokens) >= 4 and tokens[0].upper().startswith(key.upper()) and tokens[3].upper() != 'AC':
            names.append(tokens[0])
            node_1.append(tokens[1])
            node_2.append(tokens[2])
            Values_str.append('0')            # No AC value specified


    symbols = ['f', 'p', 'n', 'u', 'm', 'k', 'meg', 'g', 't']
    factors = [1e-15, 1e-12, 1e-9, 1e-6, 1e-3, 1e3, 1e6, 1e9, 1e12]
    

    for val_str in Values_str:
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

        Values.append(number)            

    return node_1, node_2, Values, names
