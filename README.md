# Progressive Pathfinding Workshop 🧭

This repository contains the source code for the **"Progressive Pathfinding"** workshop. It is a structured series of interactive demos built with **Python** and **Pygame**, designed to teach pathfinding concepts ranging from basic grid search to complex tactical multi-agent coordination.

## 📚 Course Resources

Access the complete course materials including video lectures, presentations, and additional resources:

🔗 **[Course Repository on Google Drive](https://drive.google.com/drive/folders/1Gps3eJhc1E6jCP6snqv-qEbdUnfwTge_?usp=drive_link)**

This folder contains:
- 📹 Video lectures explaining each concept
- 📊 PowerPoint presentations 
- 📝 Additional learning resources

## 🛠️ Prerequisites & Installation

To run these demos, you need Python installed on your machine along with the `pygame` library.

1.  **Install Python 3.x**: [Download Here](https://www.python.org/downloads/)
2.  **Install Pygame**:
    Open your terminal or command prompt and run:
    ```bash
    pip install pygame
    ```

## 📂 Project Structure & Modules

The workshop is divided into progressive segments, each introducing new complexities and algorithms.

### 1\. Segment 2: Foundations (`/Seg2`)

**Core Concept:** Introduction to Grid Graphs, Dijkstra, and A\*.

This module visualizes the fundamental difference between uninformed search (Dijkstra) and informed search (A\*). It allows users to experiment with different heuristics (Manhattan, Euclidean, Chebyshev) to see how they affect path generation.

  * **Algorithms:** Dijkstra, A\* (Manhattan, Euclidean, Chebyshev).
  * **Key Features:** Visualized "Open Set" (Frontier) and "Closed Set".
  * **Visual:**
    <img width="1502" height="1098" alt="Seg2" src="https://github.com/user-attachments/assets/dc0fa2d7-27e5-472a-b797-12bac5cffbfe" />


-----

### 2\. Segment 3-1: Terrain & Weights (`/Seg3_1_weight`)

**Core Concept:** Handling variable movement costs and Heatmaps.

This module introduces weighted graphs. Users can paint different terrains (Roads, Plains, Swamps) to see how A\* trades off path length for movement cost. It includes a global heatmap visualization to understand the "cost potential field."

  * **Features:** Terrain painting (Road cost=1, Swamp cost=10), Global Cost Heatmap visualization.
  * **Visual:**
    <img width="1502" height="1098" alt="Seg3_1" src="https://github.com/user-attachments/assets/15f40f9e-e62b-4f0c-9515-6887fabc617a" />


-----

### 3\. Segment 3-2: Dynamic Replanning (`/Seg3_2_replanning`)

**Core Concept:** Handling dynamic obstacles and path repair.

This module simulates a changing environment. Users can interrupt a path by placing a wall and observe how different algorithms handle the repair process.

  * **Algorithms:**
    1.  **Complete Replanning:** Re-runs A\* from scratch (High cost).
    2.  **Local Replanning:** Splices the path and only repairs the blocked segment.
    3.  \**D* Lite:\*\* An incremental heuristic search algorithm that efficiently repairs paths by propagating cost changes (Wavefront visualization).
  * **Visual:**
    <img width="1502" height="1098" alt="Seg3_2" src="https://github.com/user-attachments/assets/7ec0dcfc-be0d-4905-8e20-77a511008084" />


-----

### 4\. Segment 3-3: Optimizations (`/Seg3_3_JPS`)

**Core Concept:** Jump Point Search (JPS) for massive performance gains.

A comparative demo showing the difference between standard A\* and JPS on a uniform grid. It highlights how JPS "jumps" over symmetric nodes to significantly reduce the number of nodes explored.

  * **Algorithms:** A\* vs. JPS.
  * **Features:** Toggleable JPS mode, visualization of Jump Points (Purple nodes).
  * **Visual:**
    <img width="1502" height="1098" alt="Seg_3_3" src="https://github.com/user-attachments/assets/123f26f9-cf20-470d-b110-8663987d42c6" />


-----

### 5\. Segment 4: Tactical Multi-Agent (`/Seg4`)

**Core Concept:** Multi-Unit Coordination and Tactical positioning.

The final boss of the workshop. This demo handles multiple units moving towards goals while avoiding collision with each other (using a Reservation Table) and avoiding Enemy Threat Zones (using Heuristic Penalties).

  * **Algorithms:** Space-Time A\*, Reservation Tables.
  * **Features:**
      * **Naive Mode:** Units collide and enter threat zones.
      * **Coordinated Mode:** Units wait for each other (flanking) and strictly avoid enemy detection radii.
  * **Visual:**
    <img width="1502" height="1098" alt="Seg4" src="https://github.com/user-attachments/assets/86404081-5cf1-4eb1-ab4b-00f91cae3be4" />


-----

## 🚀 How to Run

Navigate to the specific segment folder and run the `main.py` file.

**Example for Segment 2:**

```bash
cd Seg2
python main.py
```

**Example for Segment 4:**

```bash
cd Seg4
python main.py
```

## 🎮 General Controls

While specific controls are displayed on the UI of each demo, the general control scheme is consistent:

  * **Left Click**: Draw Walls / Paint Terrain.
  * **Right Click**: Erase / Clear Terrain.
  * **S**: Hover over a node and press `S` to set **Start**.
  * **E**: Hover over a node and press `E` to set **End**.
  * **Space**: Start Animation / Trigger Replanning.
  * **R**: Reset Map / Simulation.
  * **Number Keys (1, 2, 3...)**: Switch between Algorithms/Modes.

