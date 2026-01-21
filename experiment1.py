"""
EXPERIMENT 1: THROUGHPUT vs NUMBER OF NODES
"""
import matplotlib.pyplot as plt
from csma_cd import simulate
# EXPERIMENT PARAMETERS

NODES_RANGE = list(range(5, 21))  # N = 5, 6, 7, ..., 20
FRAME_PROB = 0.1                   # Fixed traffic intensity
TOTAL_SLOTS = 10000                # Simulation duration
NUM_TRIALS = 5                     # Trials to average
# RUN EXPERIMENT
print("EXPERIMENT 1: Throughput vs Number of Nodes")
print(f"Parameters:")
print(f"  - Nodes (N):         {NODES_RANGE[0]} to {NODES_RANGE[-1]}")
print(f"  - Frame Probability: {FRAME_PROB}")
print(f"  - Slots per trial:   {TOTAL_SLOTS}")
print(f"  - Trials averaged:   {NUM_TRIALS}")

# Storage for results
results_throughput = []

# Run simulation for each N
for n in NODES_RANGE:
    # Run multiple trials
    trials = [simulate(n, FRAME_PROB, TOTAL_SLOTS, seed=t) for t in range(NUM_TRIALS)]
    
    # Average throughput across trials
    avg_throughput = sum(r['throughput'] for r in trials) / NUM_TRIALS
    results_throughput.append(avg_throughput)
    
    print(f"  N = {n:2d} nodes:  Throughput = {avg_throughput:.4f} frames/slot")
# PLOT RESULTS
plt.figure(figsize=(10, 6))
plt.plot(NODES_RANGE, results_throughput, 'b-o', linewidth=2, markersize=8)
plt.xlabel('Number of Nodes (N)', fontsize=12)
plt.ylabel('Throughput (successful frames/slot)', fontsize=12)
plt.title('CSMA/CD: Throughput vs Network Size', fontsize=14)
plt.grid(True, alpha=0.3)
plt.xticks(NODES_RANGE)

# Add annotation for max throughput
max_idx = results_throughput.index(max(results_throughput))
plt.annotate(f'Max: {results_throughput[max_idx]:.4f}',
             xy=(NODES_RANGE[max_idx], results_throughput[max_idx]),
             xytext=(NODES_RANGE[max_idx]+1, results_throughput[max_idx]+0.01),
             fontsize=10, color='red',
             arrowprops=dict(arrowstyle='->', color='red'))
plt.tight_layout()
plt.show()
