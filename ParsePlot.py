def parse_plot(netlist):
    signals_to_plot = []

    for line in netlist:
        tokens = line.strip().split()  # Split line into tokens
        if len(tokens) >= 3 and tokens[0].upper().startswith('.PLOT') and tokens[1].upper() == 'AC':
            signals_to_plot.extend(tokens[2:])  # Add all signals starting from index 2

    return signals_to_plot
