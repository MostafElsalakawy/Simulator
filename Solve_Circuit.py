def solve_circuite(ntelist_path):

    import re
    from ParseNetlist import parse_netlist
    from Str2Double import str2double
    from sympy import symbols, Matrix, sympify,solve

    # Open and read the netlist file
    with open(ntelist_path, 'r') as fid:
        raw_netlist = fid.read()

    # Replace multiple spaces with a single space
    netlist = re.sub(r' +', ' ', raw_netlist)

    # Remove leading whitespace before specific component types (R, I, C, L, V) using line anchors
    netlist = re.sub(r'^\s*I', 'I', netlist, flags=re.MULTILINE)
    netlist = re.sub(r'^\s*R', 'R', netlist, flags=re.MULTILINE)
    netlist = re.sub(r'^\s*C', 'C', netlist, flags=re.MULTILINE)
    netlist = re.sub(r'^\s*L', 'L', netlist, flags=re.MULTILINE)
    netlist = re.sub(r'^\s*V', 'V', netlist, flags=re.MULTILINE)

    # Split into lines 
    netlist = netlist.strip().split('\n')   

    R_Node_1, R_Node_2, R_Values, R_Names = parse_netlist(netlist, 'R')
    C_Node_1, C_Node_2, C_Values, C_Names = parse_netlist(netlist, 'C')
    L_Node_1, L_Node_2, L_Values, L_Names = parse_netlist(netlist, 'L')
    V_Node_1, V_Node_2, V_Values, V_Names = parse_netlist(netlist, 'V')
    I_Node_1, I_Node_2, I_Values, I_Names = parse_netlist(netlist, 'I')

    # Combine all node lists
    nodes_list = R_Node_1 + R_Node_2 + C_Node_1 + C_Node_2 + L_Node_1 + L_Node_2 + V_Node_1 + V_Node_2 + I_Node_1 + I_Node_2

    # Convert to integers (ignoring invalid entries like '', '0', or non-numeric)
    numeric_nodes = [int(item) for item in nodes_list]

    # Find maximum node number
    nodes_number = max(numeric_nodes)

    matrices_size = nodes_number + len(V_Names)

    z = ['0' for _ in range(matrices_size)]

    for i in range(len(I_Names)):
        current_node_1 = int(I_Node_1[i])
        current_node_2 = int(I_Node_2[i])
        current_name = I_Names[i]

        if current_node_1 != 0:
            z[current_node_1 - 1] += f"-{current_name}"
        if current_node_2 != 0:
            z[current_node_2 - 1] += f"+{current_name}"

    # Stamping V sources
    for v in range(len(V_Names)):
        z[nodes_number + v] = V_Names[v]

    # Convert to symbolic vector Z
    Z = Matrix([sympify(expr) for expr in z])


    x = []

    # Assign voltage variables to each node
    for node in range(1, nodes_number + 1):
        x.append(f'V_{node}')

    # Assign current variables for each voltage source
    for V_name in V_Names:
        x.append(f'I_{V_name}')

    # Convert the list of strings to symbolic expressions
    X = Matrix(symbols(x)).reshape(matrices_size, 1)


    # Initialize G as a nodes_number x nodes_number matrix filled with '0'
    G = [['0' for _ in range(nodes_number)] for _ in range(nodes_number)]

    # Stamp resistors into G matrix
    for R in range(len(R_Names)):
        current_node_1 = int(R_Node_1[R])
        current_node_2 = int(R_Node_2[R])
        current_name = R_Names[R]

        if current_node_1 != 0:
            i = current_node_1 - 1  
            G[i][i] += f'+1/{current_name}'

        if current_node_2 != 0:
            j = current_node_2 - 1
            G[j][j] += f'+1/{current_name}'

        if current_node_1 != 0 and current_node_2 != 0:
            i = current_node_1 - 1
            j = current_node_2 - 1
            G[i][j] += f'-1/{current_name}'
            G[j][i] += f'-1/{current_name}'

    B = [['0' for _ in range(len(V_Names))] for _ in range(nodes_number)]

    # Stamp voltage sources into B
    for V in range(len(V_Names)):
        current_node_1 = int(V_Node_1[V])
        current_node_2 = int(V_Node_2[V])
        if current_node_1 != 0:
            B[current_node_1 - 1][V] = '1'
        if current_node_2 != 0:
            B[current_node_2 - 1][V] = '-1'

    # C is the transpose of B
    C = list(map(list, zip(*B)))  # Transpose

    # D matrix: len(V_Names) x len(V_Names), all zeros
    D = [['0' for _ in range(len(V_Names))] for _ in range(len(V_Names))]

    # Concatenate blocks to form A
    top = [G_row + B_row for G_row, B_row in zip(G, B)]         # G | B
    bottom = [C_row + D_row for C_row, D_row in zip(C, D)]     # C | D
    A_str = top + bottom                                       # Full matrix as strings

    # Convert to sympy symbolic matrix
    A = Matrix([[sympify(expr) for expr in row] for row in A_str])

    from sympy import symbols, solve, simplify, Matrix

    # --- Symbolic solution ---
    symbolic_ans = A.LUsolve(Z)  # Equivalent to A \ Z in MATLAB

    # --- Numeric substitution ---
    # Create a dictionary of variable values for substitution
    subs_dict = {}

    # Add resistor values
    for i in range(len(R_Names)):
        subs_dict[symbols(R_Names[i])] = R_Values[i]

    # Add voltage source values
    for i in range(len(V_Names)):
        subs_dict[symbols(V_Names[i])] = V_Values[i]

    # Add current source values
    for i in range(len(I_Names)):
        subs_dict[symbols(I_Names[i])] = I_Values[i]

    # Substitute and evaluate numerically
    numeric_ans = symbolic_ans.subs(subs_dict).evalf()

    # --- Print results ---
    for i in range(len(X)):
        print(f"{X[i]} = {numeric_ans[i]:.6f}")

    for i in range(len(symbolic_ans)):
        print(f"{X[i]} = {symbolic_ans[i]}")

    return    