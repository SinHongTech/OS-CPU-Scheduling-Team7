import matplotlib.pyplot as plt
from collections import deque
import copy

# -------------------------------
# Process Class
# -------------------------------
class Process:
    def __init__(self, pid, arrival, burst):
        self.pid = pid
        self.arrival = arrival
        self.burst = burst
        self.remaining = burst
        self.start_time = None
        self.completion_time = None


# -------------------------------
# Gantt Chart (Matplotlib)
# -------------------------------
def plot_gantt(chart):
    if not chart:
        return
    fig, ax = plt.subplots(figsize=(12, 4))

    colors = {}
    palette = ["red", "blue", "green", "orange", "purple", "cyan", "brown", "pink", "gray"]

    for i, p in enumerate(set(chart)):
        colors[p] = palette[i % len(palette)]

    start = 0
    current = chart[0]

    for i in range(1, len(chart)):
        if chart[i] != current:
            ax.barh(current, i - start, left=start, color=colors[current], edgecolor='black')
            ax.text(start + (i - start)/2, current, current, ha='center', va='center', color='white')
            start = i
            current = chart[i]

    # last block
    ax.barh(current, len(chart) - start, left=start, color=colors[current], edgecolor='black')
    ax.text(start + (len(chart) - start)/2, current, current, ha='center', va='center', color='white')

    ax.set_xlabel("Time")
    ax.set_ylabel("Processes")
    ax.set_title("Gantt Chart")
    plt.show()


# -------------------------------
# Metrics
# -------------------------------
def calculate_metrics(processes):
    total_wt = total_tat = total_rt = 0

    print("\nPID\tAT\tBT\tCT\tTAT\tWT\tRT")
    for p in processes:
        # Ensure completion_time is set
        if p.completion_time is None:
            p.completion_time = p.start_time + p.remaining

        tat = p.completion_time - p.arrival
        wt = tat - p.burst
        rt = p.start_time - p.arrival
        total_wt += wt
        total_tat += tat
        total_rt += rt
        print(f"{p.pid}\t{p.arrival}\t{p.burst}\t{p.completion_time}\t{tat}\t{wt}\t{rt}")

    n = len(processes)
    print("\nAverage WT:", round(total_wt/n, 2))
    print("Average TAT:", round(total_tat/n, 2))
    print("Average RT:", round(total_rt/n, 2))


# -------------------------------
# FCFS
# -------------------------------
def fcfs(processes):
    processes.sort(key=lambda x: x.arrival)
    time = 0
    chart = []

    for p in processes:
        while time < p.arrival:
            chart.append("Idle")
            time += 1

        p.start_time = time
        for _ in range(p.burst):
            chart.append(p.pid)
            time += 1
        p.completion_time = time

    return chart


# -------------------------------
# SJF (Non-preemptive)
# -------------------------------
def sjf(processes):
    time = 0
    completed = 0
    n = len(processes)
    chart = []

    while completed < n:
        ready = [p for p in processes if p.arrival <= time and p.remaining > 0]

        if not ready:
            chart.append("Idle")
            time += 1
            continue

        p = min(ready, key=lambda x: x.remaining)

        p.start_time = time
        for _ in range(p.remaining):
            chart.append(p.pid)
            time += 1
        p.remaining = 0
        p.completion_time = time
        completed += 1

    return chart


# -------------------------------
# SRT (Preemptive)
# -------------------------------
def srt(processes):
    time = 0
    completed = 0
    n = len(processes)
    chart = []

    while completed < n:
        ready = [p for p in processes if p.arrival <= time and p.remaining > 0]

        if not ready:
            chart.append("Idle")
            time += 1
            continue

        p = min(ready, key=lambda x: x.remaining)

        if p.start_time is None:
            p.start_time = time

        p.remaining -= 1
        chart.append(p.pid)
        time += 1

        if p.remaining == 0:
            p.completion_time = time
            completed += 1

    return chart


# -------------------------------
# Round Robin
# -------------------------------
def round_robin(processes, quantum):
    time = 0
    queue = deque()
    chart = []
    processes.sort(key=lambda x: x.arrival)

    i = 0
    n = len(processes)

    while True:
        while i < n and processes[i].arrival <= time:
            queue.append(processes[i])
            i += 1

        if not queue:
            if i < n:
                chart.append("Idle")
                time += 1
                continue
            else:
                break

        p = queue.popleft()

        if p.start_time is None:
            p.start_time = time

        exec_time = min(quantum, p.remaining)
        for _ in range(exec_time):
            chart.append(p.pid)
            time += 1
            while i < n and processes[i].arrival <= time:
                queue.append(processes[i])
                i += 1

        p.remaining -= exec_time

        if p.remaining > 0:
            queue.append(p)
        else:
            p.completion_time = time

    return chart


# -------------------------------
# 3-Level MLFQ
# -------------------------------
def mlfq(processes):
    q1, q2, q3 = deque(), deque(), deque()
    chart = []
    time = 0
    processes.sort(key=lambda x: x.arrival)
    n = len(processes)
    i = 0

    TQ1, TQ2 = 2, 4
    AGING_THRESHOLD = 20  # in time units

    # Track how long each process has waited in Q2/Q3 (in time units)
    wait_in_q2 = {}  # pid -> time when it entered Q2 or was last promoted
    wait_in_q3 = {}

    # Assign queue level to each process
    for p in processes:
        p.queue_level = 1  # starts in Q1

    completed = 0

    while completed < n or i < n:
        # Add new arrivals to Q1
        while i < n and processes[i].arrival <= time:
            processes[i].queue_level = 1
            q1.append(processes[i])
            i += 1

        # --- Aging: promote based on elapsed wait time ---
        current_time = time
        for p in list(q3):
            entered = wait_in_q3.get(p.pid, current_time)
            if current_time - entered >= AGING_THRESHOLD:
                q3.remove(p)
                p.queue_level = 2
                q2.append(p)
                wait_in_q2[p.pid] = current_time
                wait_in_q3.pop(p.pid, None)

        for p in list(q2):
            entered = wait_in_q2.get(p.pid, current_time)
            if current_time - entered >= AGING_THRESHOLD:
                q2.remove(p)
                p.queue_level = 1
                q1.append(p)
                wait_in_q2.pop(p.pid, None)

        # Select process from highest non-empty queue
        if q1:
            p = q1.popleft()
            quantum = TQ1
        elif q2:
            p = q2.popleft()
            quantum = TQ2
        elif q3:
            p = q3.popleft()
            quantum = p.remaining
        else:
            if i >= n and all(proc.remaining == 0 for proc in processes):
                break
            chart.append("Idle")
            time += 1
            continue

        if p.start_time is None:
            p.start_time = time

        exec_time = min(quantum, p.remaining)
        for _ in range(exec_time):
            chart.append(p.pid)
            time += 1
            # Add arrivals mid-quantum
            while i < n and processes[i].arrival <= time:
                processes[i].queue_level = 1
                q1.append(processes[i])
                i += 1

        p.remaining -= exec_time

        if p.remaining > 0:
            # Demote based on tracked queue level, not quantum value
            if p.queue_level == 1:
                p.queue_level = 2
                q2.append(p)
                wait_in_q2[p.pid] = time
            elif p.queue_level == 2:
                p.queue_level = 3
                q3.append(p)
                wait_in_q3[p.pid] = time
            else:
                q3.append(p)  # stays in Q3
        else:
            p.completion_time = time
            completed += 1
            wait_in_q2.pop(p.pid, None)
            wait_in_q3.pop(p.pid, None)

    return chart


# -------------------------------
# Input
# -------------------------------
def input_processes():
    n = int(input("Enter number of processes: "))
    processes = []
    for i in range(n):
        pid = f"P{i+1}"
        at = int(input(f"{pid} Arrival Time: "))
        bt = int(input(f"{pid} Burst Time: "))
        processes.append(Process(pid, at, bt))
    return processes


# -------------------------------
# MENU
# -------------------------------
def main():
    while True:
        print("\n===== CPU Scheduling Simulator =====")
        print("1. FCFS")
        print("2. SJF")
        print("3. SRT")
        print("4. Round Robin")
        print("5. MLFQ (3-Level)")
        print("0. Exit")

        choice = input("Select option: ")

        if choice == "0":
            break

        processes = input_processes()

        if choice == "1":
            procs = copy.deepcopy(processes)
            chart = fcfs(procs)
        elif choice == "2":
            procs = copy.deepcopy(processes)
            chart = sjf(procs)
        elif choice == "3":
            procs = copy.deepcopy(processes)
            chart = srt(procs)
        elif choice == "4":
            q = int(input("Enter Time Quantum: "))
            procs = copy.deepcopy(processes)
            chart = round_robin(procs, q)
        elif choice == "5":
            # Reset processes before MLFQ
            for p in processes:
                p.remaining = p.burst
                p.start_time = None
                p.completion_time = None
            procs = copy.deepcopy(processes)
            chart = mlfq(procs)
        else:
            print("Invalid choice!")
            continue

        calculate_metrics(procs)
        plot_gantt(chart)


if __name__ == "__main__":
    main()
