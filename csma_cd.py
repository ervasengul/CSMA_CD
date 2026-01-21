"""
CSMA/CD SIMULATION - CORE MODULE

This module contains the core simulation logic:
- Node class: Represents an Ethernet station
- simulate(): Runs the CSMA/CD protocol simulation


PROTOCOL OVERVIEW

CSMA/CD = Carrier Sense Multiple Access with Collision Detection

1. CARRIER SENSE: Listen before transmitting
2. MULTIPLE ACCESS: Any node can transmit (no central controller)
3. COLLISION DETECTION: Detect when 2+ nodes transmit simultaneously
4. BINARY EXPONENTIAL BACKOFF: Wait random time after collision

"""

import random


# CONSTANTS

# Network size limits (from project requirements)
N_MIN = 5   # Minimum number of nodes
N_MAX = 20  # Maximum number of nodes

# Binary Exponential Backoff parameters 
MAX_BACKOFF_EXPONENT = 10  # k is capped at 10 for 2^k calculation
MAX_COLLISIONS = 16        # Frame dropped after 16 collisions

# Default simulation parameters
DEFAULT_SLOTS = 10000  # Simulation duration
DEFAULT_TRIALS = 5     # Number of trials to average


# NODE CLASS

class Node:
    """
    Represents a single Ethernet node (computer) in the network.
    """
    
    def __init__(self, node_id, frame_prob):
        self.node_id = node_id
        self.frame_prob = frame_prob
        self.has_frame = False
        self.creation_slot = 0
        self.k = 0
        self.backoff_timer = 0
    
    
    def try_generate_frame(self, current_slot):
        """
        Attempt to generate a new frame (traffic arrival).
        Uses Bernoulli process: each slot, probability 'frame_prob' of new frame.
        Only generates if node doesn't already have a frame waiting.
        """
        if not self.has_frame:
            if random.random() < self.frame_prob:
                self.has_frame = True
                self.creation_slot = current_slot
                self.k = 0
    
    
    def wants_to_transmit(self):
        """
        Check if node wants to transmit this slot.
        Conditions:
        1. has_frame == True (has data to send)
        2. backoff_timer == 0 (not waiting after collision)
        """
        return self.has_frame and self.backoff_timer == 0
    
    
    def handle_success(self, current_slot):
        """
        Handle successful transmission.
        Returns:
            delay (int): Time from frame creation to successful transmission
        """
        delay = current_slot - self.creation_slot
        self.has_frame = False
        self.k = 0
        return delay
    
    
    def handle_collision(self):
        """
        Handle collision using Binary Exponential Backoff algorithm.
        
        Returns:
            'backoff': Will retry after waiting
            'dropped': Frame dropped after 16 collisions
        """
        self.k += 1
        
        # Check if frame should be dropped
        if self.k >= MAX_COLLISIONS:
            self.has_frame = False
            self.k = 0
            return 'dropped'
        
        # Calculate backoff
        # Step 1: Cap k at 10
        k_capped = min(self.k, MAX_BACKOFF_EXPONENT)
        
        # Step 2: Calculate range [0, 2^k - 1]
        max_backoff = (2 ** k_capped) - 1
        
        # Step 3: Pick random value
        self.backoff_timer = random.randint(0, max_backoff)
        
        return 'backoff'


# SIMULATION FUNCTION

def simulate(num_nodes, frame_prob, total_slots=DEFAULT_SLOTS, seed=None):
    """
    Run a complete CSMA/CD simulation.
    
    Returns:
        dict: Performance metrics
            - throughput: Successful transmissions per slot
            - collision_rate: Collisions per attempt
            - avg_delay: Average frame delay in slots
            - fairness: Jain's Fairness Index
            - dropped: Number of dropped frames
            - total_successes: Total successful transmissions
            - total_collisions: Total collision events
    
    SIMULATION LOOP (each time slot)
    
    Step 1: DECREMENT BACKOFF
            Nodes in backoff count down by 1
    
    Step 2: GENERATE FRAMES
            Each idle node may receive new frame (probabilistic)
    
    Step 3: IDENTIFY TRANSMITTERS
            Find nodes that want to transmit (Carrier Sense)
    
    Step 4: RESOLVE
            - 0 transmitters → Idle slot
            - 1 transmitter  → Success!
            - 2+ transmitters → Collision! (all fail)
    
    """
    if seed is not None:
        random.seed(seed)
    
    # Create N nodes
    nodes = [Node(i, frame_prob) for i in range(num_nodes)]
    
    # Performance counters
    success_count = 0
    collision_events = 0
    total_attempts = 0
    total_delay = 0
    dropped_frames = 0
    per_node_success = [0] * num_nodes
    
    # Main simulation loop
    for slot in range(total_slots):
        
        # Step 1: Decrement backoff timers
        for node in nodes:
            if node.backoff_timer > 0:
                node.backoff_timer -= 1
        
        # Step 2: Generate frames
        for node in nodes:
            node.try_generate_frame(slot)
        
        # Step 3: Identify transmitters
        transmitters = [n for n in nodes if n.wants_to_transmit()]
        num_tx = len(transmitters)
        
        # Step 4: Resolve
        if num_tx == 0:
            # IDLE - no transmission
            pass
        
        elif num_tx == 1:
            # SUCCESS - exactly one transmitter
            node = transmitters[0]
            delay = node.handle_success(slot)
            success_count += 1
            total_attempts += 1
            total_delay += delay
            per_node_success[node.node_id] += 1
        
        else:
            # COLLISION - multiple transmitters
            collision_events += 1
            total_attempts += num_tx
            for node in transmitters:
                if node.handle_collision() == 'dropped':
                    dropped_frames += 1
    
    #METRICS
    
    # THROUGHPUT
    # Formula: Throughput = Success_Count / Total_Slots
    # Meaning: Average successful frames per time slot
    throughput = success_count / total_slots if total_slots > 0 else 0
    
    # COLLISION RATE
    # Formula: Collision_Rate = Collision_Events / Total_Attempts
    # Note: If 3 nodes collide, that's 1 event but 3 attempts
    collision_rate = collision_events / total_attempts if total_attempts > 0 else 0
    
    # AVERAGE DELAY
    # Formula: Avg_Delay = Total_Delay / Success_Count
    # Meaning: Average time from frame creation to successful transmission
    avg_delay = total_delay / success_count if success_count > 0 else 0
    
    # JAIN'S FAIRNESS INDEX
    # Formula: J = (Σx_i)² / (n × Σx_i²)
    # Where x_i = successes by node i, n = number of nodes
    # Range: 1/n (unfair) to 1 (perfectly fair)
    sum_x = sum(per_node_success)
    sum_x2 = sum(x**2 for x in per_node_success)
    fairness = (sum_x ** 2) / (num_nodes * sum_x2) if sum_x2 > 0 else 1.0
    
    return {
        'throughput': throughput,
        'collision_rate': collision_rate,
        'avg_delay': avg_delay,
        'fairness': fairness,
        'dropped': dropped_frames,
        'total_successes': success_count,
        'total_collisions': collision_events
    }