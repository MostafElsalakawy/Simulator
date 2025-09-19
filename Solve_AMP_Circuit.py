import re
from ParseNetlist import parse_netlist
from ParseAnalysis import parse_analysis
from ParseACSource import parse_ac_source
from ParseDependentSource import parse_dependent_source
from PlotOutputs import plot_outputs
from Str2Double import str2double
from sympy import symbols, Matrix, sympify,solve,lambdify,I,Abs
import numpy as np
import matplotlib.pyplot as plt

w = symbols('w')

# Open and read the netlist file
with open('circuit_19.cir', 'r') as fid:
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
V_Node_1, V_Node_2, V_Values, V_Names = parse_ac_source(netlist, 'V')
I_Node_1, I_Node_2, I_Values, I_Names = parse_ac_source(netlist, 'I')
G_Node_1, G_Node_2,G_Node_3,G_Node_4, G_Values, G_Names = parse_dependent_source(netlist, 'G')
E_Node_1, E_Node_2,E_Node_3,E_Node_4, E_Values, E_Names = parse_dependent_source(netlist, 'E')

# Combine all node lists
nodes_list = R_Node_1 + R_Node_2 + C_Node_1 + C_Node_2 + L_Node_1 + L_Node_2 + V_Node_1 + V_Node_2 + I_Node_1 + I_Node_2+G_Node_1+E_Node_1

# Convert to integers (ignoring invalid entries like '', '0', or non-numeric)
numeric_nodes = [int(item) for item in nodes_list]

# Find maximum node number
nodes_number = max(numeric_nodes)

matrices_size = nodes_number + len(V_Names) +len(E_Names)

unit_matrix = [['0'] for _ in range(matrices_size)]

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

for E_name in E_Names:
    x.append(f'I_{E_name}')    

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

# Stamp resistors into G matrix
for cap in range(len(C_Names)):
    current_node_1 = int(C_Node_1[cap])
    current_node_2 = int(C_Node_2[cap])
    current_name = C_Names[cap]

    if current_node_1 != 0:
        i = current_node_1 - 1  
        G[i][i] += f'+I*w*{current_name}'

    if current_node_2 != 0:
        j = current_node_2 - 1
        G[j][j] += f'+I*w*{current_name}'

    if current_node_1 != 0 and current_node_2 != 0:
        i = current_node_1 - 1
        j = current_node_2 - 1
        G[i][j] += f'-I*w*{current_name}'
        G[j][i] += f'-I*w*{current_name}'       
# Stamp resistors into G matrix
for L in range(len(L_Names)):
    current_node_1 = int(L_Node_1[L])
    current_node_2 = int(L_Node_2[L])
    current_name = L_Names[L]

    if current_node_1 != 0:
        i = current_node_1 - 1  
        G[i][i] += f'+1/(I*w*{current_name})'

    if current_node_2 != 0:
        j = current_node_2 - 1
        G[j][j] += f'+1/(I*w*{current_name})'

    if current_node_1 != 0 and current_node_2 != 0:
        i = current_node_1 - 1
        j = current_node_2 - 1
        G[i][j] += f'-1/(I*w*{current_name})'
        G[j][i] += f'-1/(I*w*{current_name})'

for cs in range(len(G_Names)):
    current_node_1 = int(G_Node_1[cs])
    current_node_2 = int(G_Node_2[cs])
    current_node_3 = int(G_Node_3[cs])
    current_node_4 = int(G_Node_4[cs])
    current_name = G_Names[cs]

    if current_node_1 != 0 and current_node_3 != 0:
        G[current_node_1-1][current_node_3-1] += f"+{current_name}"

    if current_node_1 != 0 and current_node_4 != 0:
        G[current_node_1-1][current_node_4-1] += f"-{current_name}"

    if current_node_2 != 0 and current_node_3 != 0:
        G[current_node_2-1][current_node_3-1] += f"-{current_name}"

    if current_node_2 != 0 and current_node_4 != 0:
        G[current_node_2-1][current_node_4-1] += f"+{current_name}"
       

B_I = [['0' for _ in range(len(V_Names))] for _ in range(nodes_number)]

# Stamp voltage sources into B
for V in range(len(V_Names)):
    current_node_1 = int(V_Node_1[V])
    current_node_2 = int(V_Node_2[V])
    if current_node_1 != 0:
        B_I[current_node_1 - 1][V] = '1'
    if current_node_2 != 0:
        B_I[current_node_2 - 1][V] = '-1'
B_D = [['0' for _ in range(len(E_Names))] for _ in range(nodes_number)]
for E in range(len(E_Names)):
    current_node_1 = int(E_Node_1[E])
    current_node_2 = int(E_Node_2[E])
    
    if current_node_1 != 0:
        B_D[current_node_1-1][E] = '1'
    if current_node_2 != 0:
        B_D[current_node_2-1][E] = '-1'

B = [B_I_row + B_D_row for B_I_row, B_D_row in zip(B_I, B_D)]

# C is the transpose of B
C_I = list(map(list, zip(*B_I)))  # Transpose  nodes_number

C_D = [['0' for _ in range(nodes_number)] for _ in range(len(E_Names))]

for E in range(len(E_Names)):
    current_node_1 = int(E_Node_1[E])
    current_node_2 = int(E_Node_2[E])
    current_node_3 = int(E_Node_3[E])
    current_node_4 = int(E_Node_4[E])
    current_name = E_Names[E]

    if current_node_1 != 0:
        C_D[E][current_node_1 - 1] = '1'
    if current_node_2 != 0:
        C_D[E][current_node_2 - 1] = '-1'
    if current_node_3 != 0:
        C_D[E][current_node_3 - 1] = f'-{current_name}'
    if current_node_4 != 0:
        C_D[E][current_node_4 - 1] = f'+{current_name}'

C = C_I + C_D  

# D matrix: len(V_Names) x len(V_Names), all zeros
D = [['0' for _ in range(len(V_Names)+len(E_Names))] for _ in range(len(V_Names)+len(E_Names))]


# Concatenate blocks to form A
top = [G_row + B_row for G_row, B_row in zip(G, B)]         # G | B
bottom = [C_row + D_row for C_row, D_row in zip(C, D)]     # C | D
A_str = top + bottom                                       # Full matrix as strings

# Convert to sympy symbolic matrix
A = Matrix([[sympify(expr) for expr in row] for row in A_str])



from sympy import symbols, solve, simplify, Matrix

# --- Symbolic solution ---
#symbolic_ans = A.LUsolve(Z)  # Equivalent to A \ Z in MATLAB
#symbolic_ans = A.solve(Z)
#symbolic_ans = A.pinv() * Z
if A.rank() < min(A.rows, A.cols):
    A_pinv = A.pinv()
    symbolic_ans = A_pinv * Z
else:
    symbolic_ans = A.LUsolve(Z)

# --- Numeric substitution ---
# Create a dictionary of variable values for substitution
subs_dict = {}

# Add resistor values
for i in range(len(R_Names)):
    subs_dict[symbols(R_Names[i])] = R_Values[i]

# Add caps values
for i in range(len(C_Names)):
    subs_dict[symbols(C_Names[i])] = C_Values[i]  

# Add inductors values
for i in range(len(L_Names)):
    subs_dict[symbols(L_Names[i])] = L_Values[i]

# Add voltage source values
for i in range(len(V_Names)):
    subs_dict[symbols(V_Names[i])] = V_Values[i]

# Add current source values
for i in range(len(I_Names)):
    subs_dict[symbols(I_Names[i])] = I_Values[i]

for i in range(len(G_Names)):
    subs_dict[symbols(G_Names[i])] = G_Values[i]

for i in range(len(E_Names)):
    subs_dict[symbols(E_Names[i])] = E_Values[i]


sweep_type, points_per_decade, f_start, f_stop = parse_analysis(netlist,'.AC')
num_points = int(points_per_decade * (np.log10(f_stop) - np.log10(f_start))) + 1
f = np.logspace(np.log10(f_start), np.log10(f_stop), num=num_points) 

#f = np.logspace(1, 9, 500)  # from 10 to 1MHz
w_vals = 2*np.pi*f
numeric_ans=np.zeros((symbolic_ans.shape[0],len(f)), dtype=complex)
for i in range(0,symbolic_ans.shape[0]):
    expr = symbolic_ans[i].subs(subs_dict)
    if w in expr.free_symbols:
        f_w = lambdify(w, expr, modules='numpy')
        y_vals = f_w(w_vals)    
        numeric_ans[i,:]=y_vals
    else:
        constant_value = float(abs(expr))  
        y_vals = np.full_like(w_vals, constant_value)
        numeric_ans[i,:]=y_vals




#parse_analysis(netlist,'.AC')
plot_outputs(netlist, nodes_list, V_Names, numeric_ans, f)
