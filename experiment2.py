"""
EXPERIMENT 2: COLLISION RATE vs OFFERED LOAD
"""

import matplotlib.pyplot as plt
from csma_cd import simulate
# EXPERIMENT PARAMETERS
NUM_NODES = 10  # Fixed
LOAD_PROBS = [0.01, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5]  # Varying p
TOTAL_SLOTS = 10000
NUM_TRIALS = 5

# RUN EXPERIMENT
print("EXPERIMENT 2: Collision Rate vs Offered Load")
print(f"Parameters:")
print(f"  - Nodes (N):         {NUM_NODES} (fixed)")
print(f"  - Frame Probability: {LOAD_PROBS[0]} to {LOAD_PROBS[-1]}")
print(f"  - Offered Load:      {NUM_NODES*LOAD_PROBS[0]:.1f} to {NUM_NODES*LOAD_PROBS[-1]:.1f}")
print(f"  - Slots per trial:   {TOTAL_SLOTS}")
print(f"  - Trials averaged:   {NUM_TRIALS}")

# Storage for results
results_collision = []
results_throughput = []
results_load = []

# Run simulation for each probability
for p in LOAD_PROBS:
    trials = [simulate(NUM_NODES, p, TOTAL_SLOTS, seed=t) for t in range(NUM_TRIALS)]
    
    avg_collision = sum(r['collision_rate'] for r in trials) / NUM_TRIALS
    avg_throughput = sum(r['throughput'] for r in trials) / NUM_TRIALS
    offered_load = NUM_NODES * p
    
    results_collision.append(avg_collision)
    results_throughput.append(avg_throughput)
    results_load.append(offered_load)
    
    print(f"  p = {p:.2f} (Load = {offered_load:.1f}):  "
          f"Collision = {avg_collision*100:5.1f}%,  Throughput = {avg_throughput:.4f}")


# PLOT RESULTS (Dual Y-Axis)
fig, ax1 = plt.subplots(figsize=(10, 6))

# Left Y-axis: Collision Rate
color1 = 'tab:red'
ax1.set_xlabel('Offered Load (N × p)', fontsize=12)
ax1.set_ylabel('Collision Rate (%)', color=color1, fontsize=12)
line1 = ax1.plot(results_load, [c*100 for c in results_collision],
                  'r-s', linewidth=2, markersize=8, label='Collision Rate')
ax1.tick_params(axis='y', labelcolor=color1)
ax1.set_ylim(0, max(results_collision)*100 + 5)

# Right Y-axis: Throughput
ax2 = ax1.twinx()
color2 = 'tab:blue'
ax2.set_ylabel('Throughput (frames/slot)', color=color2, fontsize=12)
line2 = ax2.plot(results_load, results_throughput,
                  'b-o', linewidth=2, markersize=8, label='Throughput')
ax2.tick_params(axis='y', labelcolor=color2)

# Title and legend
plt.title('CSMA/CD: Collision Rate and Throughput vs Offered Load', fontsize=14)
lines = line1 + line2
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='center right')

fig.tight_layout()
plt.show()
