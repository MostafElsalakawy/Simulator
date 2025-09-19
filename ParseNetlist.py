def parse_netlist(netlist, instances_key):


    Node_1 = []
    Node_2 = []
    Values = []
    Values_str = []
    Names = []
    for line in netlist[1:]: 
        line = line.strip()
        if line and line[0].upper() == instances_key.upper():
            splitted_line = line.split()
            if len(splitted_line) >= 4:
                Names.append(splitted_line[0])
                Node_1.append(splitted_line[1])
                Node_2.append(splitted_line[2])
                Values_str.append(splitted_line[3])
    

                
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

    return Node_1, Node_2, Values, Names