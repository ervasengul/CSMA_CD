"""
EXPERIMENT 4: PERFORMANCE UNDER HEAVY AND LIGHT TRAFFIC
"""
import matplotlib.pyplot as plt
from csma_cd import simulate
# EXPERIMENT PARAMETERS
NODES_RANGE = list(range(5, 21))  # N = 5 to 20
TOTAL_SLOTS = 10000
NUM_TRIALS = 5
# Traffic levels to compare
TRAFFIC_LEVELS = {
    'Light (p=0.05)': 0.05,
    'Medium (p=0.15)': 0.15,
    'Heavy (p=0.30)': 0.30
}
# RUN EXPERIMENT
print("EXPERIMENT 4: Performance Under Heavy and Light Traffic")
print(f"Parameters:")
print(f"  - Nodes (N):       {NODES_RANGE[0]} to {NODES_RANGE[-1]}")
print(f"  - Traffic Levels:  Light (p=0.05), Medium (p=0.15), Heavy (p=0.30)")
print(f"  - Slots per trial: {TOTAL_SLOTS}")
print(f"  - Trials averaged: {NUM_TRIALS}")
# Storage for results
results = {level: {'throughput': [], 'delay': [], 'collision': []} 
           for level in TRAFFIC_LEVELS}
# Run simulation for each traffic level and each N
for level_name, prob in TRAFFIC_LEVELS.items():
    print(f"\n{level_name}:")
    
    for n in NODES_RANGE:
        trials = [simulate(n, prob, TOTAL_SLOTS, seed=t) for t in range(NUM_TRIALS)]
        
        avg_throughput = sum(r['throughput'] for r in trials) / NUM_TRIALS
        avg_delay = sum(r['avg_delay'] for r in trials) / NUM_TRIALS
        
        results[level_name]['throughput'].append(avg_throughput)
        results[level_name]['delay'].append(avg_delay)
        
        print(f"  N={n:2d}: Throughput={avg_throughput:.4f}, "
              f"Delay={avg_delay:6.2f}")
# PLOT 1: THROUGHPUT COMPARISON
plt.figure(figsize=(10, 6))
colors = ['green', 'orange', 'red']
markers = ['o', 's', '^']
for i, (level_name, data) in enumerate(results.items()):
    plt.plot(NODES_RANGE, data['throughput'],
             color=colors[i], marker=markers[i], linewidth=2, markersize=8,
             label=level_name)
plt.xlabel('Number of Nodes (N)', fontsize=12)
plt.ylabel('Throughput (frames/slot)', fontsize=12)
plt.title('Throughput Under Different Traffic Conditions', fontsize=14)
plt.xticks(NODES_RANGE)
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

# PLOT 2: DELAY COMPARISON
plt.figure(figsize=(10, 6))
for i, (level_name, data) in enumerate(results.items()):
    plt.plot(NODES_RANGE, data['delay'],
             color=colors[i], marker=markers[i], linewidth=2, markersize=8,
             label=level_name)

plt.xlabel('Number of Nodes (N)', fontsize=12)
plt.ylabel('Average Delay (slots)', fontsize=12)
plt.title('Average Delay Under Different Traffic Conditions', fontsize=14)
plt.xticks(NODES_RANGE)
plt.legend()
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
