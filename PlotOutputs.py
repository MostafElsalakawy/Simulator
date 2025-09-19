import re
import numpy as np
import matplotlib.pyplot as plt
from ParsePlot import parse_plot
def plot_outputs(netlist, nodes_list, V_Names, numeric_ans, f):
    # Parse signals to plot
    signals_to_plot = parse_plot(netlist)  



    nodes_number = max([int(n) for n in nodes_list])
    signal_tokens = []

    # Extract signal names from the format V(x) or I(Vx)
    plot_expr = r'[VI]\(([^)]+)\)'
    for signal in signals_to_plot:
        match = re.search(plot_expr, signal, re.IGNORECASE)
        if match:
            signal_tokens.append(match.group(1))

    index_signal_to_plot = []

    for signal in signal_tokens:
        try:
            signal_num = int(signal)
        except ValueError:
            signal_num = None

        if signal_num is not None and signal in nodes_list and signal != '0':
            index_signal_to_plot.append(signal_num-1)
        elif signal_num is None and signal in V_Names:
            idx = V_Names.index(signal)
            index_signal_to_plot.append(nodes_number+ idx)
        else:
            print(f"No such signal to plot: {signal}")
   
    # Plot each signal
    for i in range(len(index_signal_to_plot)):
        idx=index_signal_to_plot[i]

        fig, ax = plt.subplots()
        ax.semilogx(f,20*np.log10(np.abs(numeric_ans[idx, :])))

        # X-axis ticks and labels
        xticks = [1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10]
        xticklabels = ['1Hz', '10Hz', '100Hz', '1kHz', '10kHz', '100kHz', '1MHz', '10MHz', '100MHz', '1GHz', '10GHz']
        ax.set_xticks(xticks)
        ax.set_xticklabels(xticklabels)

        # Y-axis tick formatting ("dB")
        yticks = ax.get_yticks()
        yticklabels = [f"{int(y)} dB" for y in yticks]
        ax.set_yticks(yticks)  # Ensure fixed ticks
        ax.set_yticklabels(yticklabels)

        
        ax.set_xlabel("Frequency")
        ax.set_ylabel("Magnitude (dB)")
        ax.grid(True, which="both")
        plt.title(signals_to_plot[i])
        plt.tight_layout()
        plt.show()



        fig, ax = plt.subplots()
        ax.semilogx(f,np.degrees(np.angle(numeric_ans[idx, :])))

        # X-axis ticks and labels
        xticks = [1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10]
        xticklabels = ['1Hz', '10Hz', '100Hz', '1kHz', '10kHz', '100kHz', '1MHz', '10MHz', '100MHz', '1GHz', '10GHz']
        ax.set_xticks(xticks)
        ax.set_xticklabels(xticklabels)

        # Y-axis tick formatting ("dB")
        yticks = ax.get_yticks()
        yticklabels = [f"{round(y)}°" for y in yticks]
        ax.set_yticks(yticks)  # Ensure fixed ticks
        ax.set_yticklabels(yticklabels)

        
        ax.set_xlabel("Frequency")
        ax.set_ylabel('Phase (degree)')
        ax.grid(True, which="both")
        plt.title(signals_to_plot[i])
        plt.tight_layout()
        plt.show()




        """
        plt.figure
        plt.semilogx(f,20*np.log10(np.abs(numeric_ans[idx, :])))
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude")
        plt.grid(True, which='both')
        plt.title(signals_to_plot[idx])
        xticks = [1, 10, 100, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10]
        xticklabels = ['1Hz', '10Hz', '100Hz', '1kHz', '10kHz', '100kHz', '1MHz', '10MHz', '100MHz', '1GHz', '10GHz']
        plt.xticks(xticks, xticklabels)
        # Format y-tick labels in dB
        ax = plt.gca()
        yticks = ax.get_yticks()
        yticklabels = [f"{v:.0f} dB" for v in yticks]
        ax.set_yticklabels(yticklabels)
        plt.show()
        """