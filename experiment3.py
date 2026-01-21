"""
EXPERIMENT 3: EFFECT OF BINARY EXPONENTIAL BACKOFF ON FAIRNESS
"""
import matplotlib.pyplot as plt
import random
from csma_cd import simulate, Node

# EXPERIMENT PARAMETERS
NODES_RANGE = list(range(5, 21))  # N = 5 to 20
FRAME_PROB = 0.2                   # Higher load for more contention
TOTAL_SLOTS = 10000
NUM_TRIALS = 5
# SIMULATION WITHOUT BACKOFF (for comparison)
class NodeNoBackoff:
    """Node that retries immediately after collision (no backoff)."""
    
    def __init__(self, node_id, frame_prob):
        self.node_id = node_id
        self.frame_prob = frame_prob
        self.has_frame = False
        self.creation_slot = 0
        self.k = 0
    
    def try_generate_frame(self, current_slot):
        if not self.has_frame:
            if random.random() < self.frame_prob:
                self.has_frame = True
                self.creation_slot = current_slot
                self.k = 0
    
    def wants_to_transmit(self):
        return self.has_frame  # Always tries if has frame (NO backoff check)
    
    def handle_success(self, current_slot):
        delay = current_slot - self.creation_slot
        self.has_frame = False
        self.k = 0
        return delay
    
    def handle_collision(self):
        self.k += 1
        if self.k >= 16:
            self.has_frame = False
            self.k = 0
            return 'dropped'
        # NO BACKOFF  will retry immediately next slot
        return 'retry'

def simulate_no_backoff(num_nodes, frame_prob, total_slots=10000, seed=None):
    """Simulation WITHOUT Binary Exponential Backoff."""
    if seed is not None:
        random.seed(seed)
    nodes = [NodeNoBackoff(i, frame_prob) for i in range(num_nodes)]
    
    success_count = 0
    per_node_success = [0] * num_nodes
    
    for slot in range(total_slots):
        for node in nodes:
            node.try_generate_frame(slot)
        
        transmitters = [n for n in nodes if n.wants_to_transmit()]
        
        if len(transmitters) == 1:
            node = transmitters[0]
            node.handle_success(slot)
            success_count += 1
            per_node_success[node.node_id] += 1
        elif len(transmitters) > 1:
            for node in transmitters:
                node.handle_collision()
    # Fairness
    sum_x = sum(per_node_success)
    sum_x2 = sum(x**2 for x in per_node_success)
    fairness = (sum_x ** 2) / (num_nodes * sum_x2) if sum_x2 > 0 else 1.0
    
    return {'fairness': fairness, 'throughput': success_count / total_slots}
# RUN EXPERIMENT

print("EXPERIMENT 3: Effect of Binary Exponential Backoff on Fairness")
print(f"Parameters:")
print(f"  - Nodes (N):         {NODES_RANGE[0]} to {NODES_RANGE[-1]}")
print(f"  - Frame Probability: {FRAME_PROB}")
print(f"  - Slots per trial:   {TOTAL_SLOTS}")
print(f"  - Trials averaged:   {NUM_TRIALS}")
print("Comparing:")
print("  - WITH Backoff:    Standard CSMA/CD (r ∈ [0, 2^k - 1])")
print("  - WITHOUT Backoff: Immediate retry after collision")

# Storage for results
results_with_backoff = []
results_without_backoff = []

# Run simulation for each N
for n in NODES_RANGE:
    # WITH backoff (standard)
    trials_with = [simulate(n, FRAME_PROB, TOTAL_SLOTS, seed=t) for t in range(NUM_TRIALS)]
    avg_with = sum(r['fairness'] for r in trials_with) / NUM_TRIALS
    results_with_backoff.append(avg_with)
    
    # WITHOUT backoff
    trials_without = [simulate_no_backoff(n, FRAME_PROB, TOTAL_SLOTS, seed=t) for t in range(NUM_TRIALS)]
    avg_without = sum(r['fairness'] for r in trials_without) / NUM_TRIALS
    results_without_backoff.append(avg_without)
    
    print(f"  N = {n:2d}:  WITH Backoff = {avg_with:.4f},  WITHOUT = {avg_without:.4f}  "
          f"(Δ = {avg_with - avg_without:+.4f})")


# PLOT RESULTS
plt.figure(figsize=(10, 6))

# Plot both lines
plt.plot(NODES_RANGE, results_with_backoff, 'g-o', linewidth=2, markersize=8,
         label='WITH Binary Exponential Backoff')
plt.plot(NODES_RANGE, results_without_backoff, 'r-s', linewidth=2, markersize=8,
         label='WITHOUT Backoff (immediate retry)')

# Reference line
plt.axhline(y=1.0, color='blue', linestyle='--', alpha=0.5, label='Perfect Fairness')

plt.xlabel('Number of Nodes (N)', fontsize=12)
plt.ylabel("Jain's Fairness Index", fontsize=12)
plt.title('Effect of Binary Exponential Backoff on Fairness', fontsize=14)
plt.xticks(NODES_RANGE)
plt.ylim(0, 1.1)
plt.legend(loc='lower left')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
