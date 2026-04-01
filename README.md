# CPU Scheduling Simulator

A Python-based CPU scheduling simulator that implements five classic scheduling algorithms with Gantt chart visualization using Matplotlib.

---

## Table of Contents

- [Setup and Installation](#setup-and-installation)
- [Algorithms Implemented](#algorithms-implemented)
- [How to Run](#how-to-run)
- [Sample Input/Output](#sample-inputoutput)
- [Gantt Chart Output](#gantt-chart-output)

---

## Setup and Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone or download the repository:**

   ```bash
   git clone https://github.com/SinHongTech/OS-CPU-Scheduling-Team7.git
   cd OS-CPU-Scheduling-Team7
   ```

2. **Install required dependencies:**

   ```bash
   pip install matplotlib
   ```

   > All other modules used (`collections`, `copy`) are part of the Python standard library and require no installation.

3. **Verify your Python version:**

   ```bash
   python --version
   ```

---

## Algorithms Implemented

### 1. FCFS — First Come First Serve (Non-Preemptive)
Processes are executed in the order they arrive. Simple and fair but can lead to the **convoy effect**, where short processes wait behind long ones.

- **Type:** Non-preemptive
- **Selection criteria:** Arrival time (earliest first)

---

### 2. SJF — Shortest Job First (Non-Preemptive)
Among all ready processes, the one with the **shortest burst time** is selected and runs to completion before the next process is scheduled.

- **Type:** Non-preemptive
- **Selection criteria:** Burst time (shortest first)
- **Advantage:** Minimizes average waiting time
- **Disadvantage:** May cause starvation for long processes

---

### 3. SRT — Shortest Remaining Time (Preemptive SJF)
A preemptive version of SJF. At every time unit, the process with the **shortest remaining burst time** is selected. A running process can be interrupted if a newly arrived process has a shorter remaining time.

- **Type:** Preemptive
- **Selection criteria:** Remaining burst time (shortest first)

---

### 4. Round Robin (Preemptive)
Each process is given a fixed **time quantum**. Processes are cycled through a ready queue; if a process doesn't finish within its quantum, it's re-queued at the back.

- **Type:** Preemptive
- **Selection criteria:** Circular queue order
- **Input required:** Time quantum (user-defined)
- **Advantage:** Fair CPU distribution; good for time-sharing systems

---

### 5. MLFQ — Multi-Level Feedback Queue (3-Level)
A 3-level queue system that dynamically adjusts process priority:

| Queue | Type         | Time Quantum |
|-------|--------------|--------------|
| Q1    | Round Robin  | 2 units      |
| Q2    | Round Robin  | 4 units      |
| Q3    | FCFS         | Until done   |

- New processes enter **Q1**
- If a process uses its full quantum, it is **demoted** to the next lower queue
- **Aging** is implemented: processes waiting too long in Q2/Q3 are **promoted** back up (threshold: 20 time units)

---

## How to Run

1. Navigate to the project directory and run:

   ```bash
   python CPU-Scheduling.py
   ```

2. The main menu will appear:

   ```
   ===== CPU Scheduling Simulator =====
   1. FCFS
   2. SJF
   3. SRT
   4. Round Robin
   5. MLFQ (3-Level)
   0. Exit
   ```

3. Enter your choice, then provide process details when prompted.

4. For **Round Robin**, you will also be asked to enter a time quantum.

5. After scheduling completes, the **metrics table** is printed to the terminal and a **Gantt chart** is displayed in a Matplotlib window.

---

## Sample Input/Output

### Sample Input

```
Select option: 1

Enter number of processes: 4
P1 Arrival Time: 0
P1 Burst Time: 5
P2 Arrival Time: 1
P2 Burst Time: 3
P3 Arrival Time: 2
P3 Burst Time: 8
P4 Arrival Time: 3
P4 Burst Time: 6
```

### Sample Output — FCFS

![Sample Output FCFS](screenshots/FCFS_Output.png)

### Sample Output — Round Robin (Quantum = 2)

```
Select option: 4
Enter Time Quantum: 2
```
![Sample Output RR(Time Quantum 2)](screenshots/RR_Output.png)

---

## Metric Definitions

| Metric | Formula                        | Description                              |
|--------|--------------------------------|------------------------------------------|
| AT     | —                              | Arrival Time                             |
| BT     | —                              | Burst Time                               |
| CT     | —                              | Completion Time                          |
| TAT    | CT − AT                        | Turnaround Time                          |
| WT     | TAT − BT                       | Waiting Time                             |
| RT     | Start Time − AT                | Response Time                            |

---

## Gantt Chart Output

After each simulation run, a color-coded Gantt chart is rendered using Matplotlib. Each process is assigned a unique color and displayed as a horizontal bar across the timeline.

**Example Gantt Chart (FCFS with 4 processes):**
![Sample Output FCFS](screenshots/FCFS_GanttChart.png)

---

## File Structure

```
cpu-scheduling-simulator/
|
├── screenshots/
    ├── FCFS_GanttChart.png
    ├── FCFS_Output.png
    ├── RR_Output.png
├── CPU-Scheduling.py       # Main simulator script
└── README.md          # Project documentation
```

---

## Notes

- All algorithms use **deep copies** of the process list to avoid state mutation between runs.
- The simulator loops back to the menu after each run, allowing multiple algorithms to be tested in one session.
- MLFQ aging threshold is set to **20 time units** and can be adjusted via the `AGING_THRESHOLD` constant in the source code.
