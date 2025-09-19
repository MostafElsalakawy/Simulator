def parse_dependent_source(netlist, key):
    node_1 = []
    node_2 = []
    node_3 = []
    node_4 = []
    values = []
    values_str=[]
    names = []

    for line in netlist:
        tokens = line.strip().split()
        if len(tokens) >= 6 and tokens[0].upper().startswith(key.upper()):
            names.append(tokens[0])
            node_1.append(tokens[1])
            node_2.append(tokens[2])
            node_3.append(tokens[3])
            node_4.append(tokens[4])
            values_str.append(tokens[5])

    symbols = ['f', 'p', 'n', 'u', 'm', 'k', 'meg', 'g', 't']
    factors = [1e-15, 1e-12, 1e-9, 1e-6, 1e-3, 1e3, 1e6, 1e9, 1e12]
    

    for val_str in values_str:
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

        values.append(number)        
    
    return node_1, node_2, node_3, node_4, values, names
