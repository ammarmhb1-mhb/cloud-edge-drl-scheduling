import simpy
import random

RANDOM_SEED = 42
random.seed(RANDOM_SEED)

NUM_NODES = 10
NUM_TASKS = 1000
ENERGY_BUDGET = 1000
MALICIOUS_PERCENT = 20
NUM_MALICIOUS = int(NUM_NODES * MALICIOUS_PERCENT / 100)

class EdgeNode:
    def __init__(self, nid, energy):
        self.id = nid
        self.energy = energy
        self.initial_energy = energy
        self.is_malicious = nid < NUM_MALICIOUS

    def execute_task(self, cpu_needed):
        if self.is_malicious and random.random() < 0.5:
            return False, self.energy
        if cpu_needed > self.energy:
            return False, self.energy
        self.energy -= cpu_needed
        return True, self.energy

    def reset(self):
        self.energy = self.initial_energy

def round_robin(tasks, nodes):
    completed = 0
    energy = 0
    idx = 0
    for cpu in tasks:
        node = nodes[idx % len(nodes)]
        success, e = node.execute_task(cpu)
        if success:
            completed += 1
            energy += (node.initial_energy - e)
        idx += 1
    return completed, energy

def drl_scheduler(tasks, nodes):
    completed = 0
    energy = 0
    for cpu in tasks:
        best = max(nodes, key=lambda n: n.energy)
        success, e = best.execute_task(cpu)
        if success:
            completed += 1
            energy += (best.initial_energy - e)
    return completed, energy

tasks = [random.randint(3, 10) for _ in range(NUM_TASKS)]

nodes_rr = [EdgeNode(i, ENERGY_BUDGET) for i in range(NUM_NODES)]
comp_rr, eng_rr = round_robin(tasks, nodes_rr)

nodes_drl = [EdgeNode(i, ENERGY_BUDGET) for i in range(NUM_NODES)]
comp_drl, eng_drl = drl_scheduler(tasks, nodes_drl)

print("="*50)
print("Simulation Results")
print("="*50)
print(f"Round Robin - Completed: {comp_rr}/{NUM_TASKS} ({comp_rr/NUM_TASKS*100:.1f}%), Energy: {eng_rr:.1f} J")
print(f"DRL - Completed: {comp_drl}/{NUM_TASKS} ({comp_drl/NUM_TASKS*100:.1f}%), Energy: {eng_drl:.1f} J")
print(f"Energy Improvement: {((eng_rr - eng_drl)/eng_rr)*100:.1f}%")
