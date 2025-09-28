import tkinter as tk
from tkinter import ttk, messagebox
import random
import math
import copy
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from collections import defaultdict
import os

# Check if the package.txt and vehicle.txt files exist, if not create them
def create_initial_files():
    if not os.path.exists('package.txt'):
        with open('package.txt', 'w') as f:
            f.write("ID X Y Weight Priority\n")
            f.write("1 10 20 50 1\n")
            f.write("2 30 40 70 2\n")
    
    if not os.path.exists('vehicle.txt'):
        with open('vehicle.txt', 'w') as f:
            f.write("ID Capacity\n")
            f.write("1 100\n")
            f.write("2 100\n")

class Package:
    def __init__(self, id, Weight, X, Y, Priority):
        self.id = id
        self.Weight = Weight
        self.X = X
        self.Y = Y
        self.Priority = Priority
        self.distance = 0

    def __repr__(self):
        return f"({self.X},{self.Y},{self.Weight},{self.Priority})"

class Vehicle:
    def __init__(self, id, capacity):
        self.id = id
        self.capacity = capacity
        self.package = []

    def assign_package(self, package):
        self.package = package

    def __repr__(self):
        return f"Vehicle(id={self.id}, capacity={self.capacity})"

def animate_vehicle_routes(state):
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'cyan']
    fig, ax = plt.subplots()
    lines = {}
    scatters = {}
    annotations = {}
    paths = {}

    # Build paths from the state dictionary
    for idx, (vehicle_id, packages) in enumerate(state.items()):
        x_coords = [pkg.X if hasattr(pkg, 'X') else pkg[0] for pkg in packages]
        y_coords = [pkg.Y if hasattr(pkg, 'Y') else pkg[1] for pkg in packages]
        paths[vehicle_id] = list(zip(x_coords, y_coords))
        color = colors[idx % len(colors)]
        lines[vehicle_id], = ax.plot([], [], marker='o', label=vehicle_id, color=color)
        scatters[vehicle_id] = ax.scatter([], [], color=color)
        annotations[vehicle_id] = []

    # Auto-scale axes to fit all points
    all_x = [x for p in paths.values() for x, _ in p]
    all_y = [y for p in paths.values() for _, y in p]
    ax.set_xlim(min(all_x) - 1, max(all_x) + 1)
    ax.set_ylim(min(all_y) - 1, max(all_y) + 1)
    ax.set_title("Animated Package Delivery Routes")
    ax.set_xlabel("X Coordinate")
    ax.set_ylabel("Y Coordinate")
    ax.legend()
    ax.grid(True)

    max_frames = max(len(p) for p in paths.values())

    def update(frame):
        for vehicle_id in paths:
            path = paths[vehicle_id]
            xs = [x for x, y in path[:frame + 1]]
            ys = [y for x, y in path[:frame + 1]]
            lines[vehicle_id].set_data(xs, ys)
            scatters[vehicle_id].set_offsets(np.c_[xs, ys])

            # Remove old labels
            for label in annotations[vehicle_id]:
                label.remove()
            annotations[vehicle_id] = []

            # Add new labels
            for x, y in zip(xs, ys):
                label = ax.annotate(f"{vehicle_id}({x},{y})", (x, y), textcoords="offset points",
                                    xytext=(0, 5), ha='center', fontsize=8)
                annotations[vehicle_id].append(label)

        return list(lines.values()) + list(scatters.values()) + [label for a in annotations.values() for label in a]

    ani = animation.FuncAnimation(fig, update, frames=max_frames, interval=1000, repeat=False)
    plt.tight_layout()
    plt.show()

# Global packages list
packages = []
next_State = {}

def read_packages_from_file():
    global packages
    packages = []
    with open('package.txt', 'r') as file:
        next(file)
        for line in file:
            if line.strip():
                parts = list(map(int, line.strip().split()))
                pkg_id, x, y, weight, priority = parts
                packages.append(Package(pkg_id, weight, x, y, priority))
    return packages

def read_Vehicle_from_file(vehicles):
    with open('vehicle.txt', 'r') as file:
        next(file)
        for line in file:
            if line.strip():
                parts = list(map(int, line.strip().split()))
                id, capacity = parts
                vehicles.append(Vehicle(id, capacity))
    return vehicles

def save_packages_to_file(packages_data):
    with open('package.txt', 'w') as file:
        file.write("ID X Y Weight Priority\n")
        for pkg in packages_data:
            file.write(f"{pkg['id']} {pkg['x']} {pkg['y']} {pkg['weight']} {pkg['priority']}\n")

def save_vehicles_to_file(vehicles_data):
    with open('vehicle.txt', 'w') as file:
        file.write("ID Capacity\n")
        for vehicle in vehicles_data:
            file.write(f"{vehicle['id']} {vehicle['capacity']}\n")

# Original optimization algorithm functions
def initial_random_state(State, vehicles):
    list = []
    for i in range(len(vehicles)):
        State[f"V{vehicles[i].id}"] = []
        State[f"V{vehicles[i].id}"].append((0,0,0,0))

    for i in range(len(packages)):
        random_number_vehicle = random.randint(1,len(vehicles))
        while True:
            random_number_Package = random.randint(0,len(packages)-1)
            if random_number_Package not in list:
                break

        if vehicles[random_number_vehicle-1].capacity >= packages[random_number_Package].Weight:
            vehicles[random_number_vehicle-1].capacity -= packages[random_number_Package].Weight
            State[f"V{random_number_vehicle}"].append((packages[random_number_Package]))
            list.append(random_number_Package)
        else:
            num_Van=random_number_vehicle
            random_number_vehicle = (random_number_vehicle + 1 ) % (len(vehicles)+1)
            while num_Van != random_number_vehicle:
                if random_number_vehicle != 0:
                    if vehicles[random_number_vehicle - 1].capacity >= packages[random_number_Package].Weight:
                        vehicles[random_number_vehicle - 1].capacity -= packages[random_number_Package].Weight
                        State[f"V{random_number_vehicle}"].append((packages[random_number_Package]))
                        list.append(random_number_Package)
                        break
                    else:
                        random_number_vehicle = (random_number_vehicle + 1) % (len(vehicles)+1)
                else:
                    random_number_vehicle = (random_number_vehicle + 1) % (len(vehicles)+1)
            if num_Van == random_number_vehicle:
                vehicles.clear()
                read_Vehicle_from_file(vehicles)
                State = initial_random_state(State, vehicles)
    return State

def Random_next_state(State, vehicles):
    random_number_swap=random.randint(1,3) #1-Swap between packages in the same Van 2-Swap between packages in the different Van 3- move to different van
    if random_number_swap==1:
        State = Swap_same_van(State, vehicles)
    elif random_number_swap==2:
        State = Sawp_different_Van(State, vehicles)
    elif random_number_swap==3:
        State = Move_different_Van(State, vehicles)
    return State

def Swap_same_van(State, vehicles):
    list = []
    count = 0
    while True:
        random_number_vehicle = random.randint(1, len(vehicles))
        if len(State[f"V{random_number_vehicle}"]) > 2:
            break
        else:
            count += 1
            if count > len(vehicles):
                Random_next_state(State, vehicles)
                return State
    random_Package1 = random.randint(1,len(State[f"V{random_number_vehicle}"])-1)
    random_Package2 = random.randint(1,len(State[f"V{random_number_vehicle}"])-1)
    while random_Package1 == random_Package2:
        random_Package2 = random.randint(1,len(State[f"V{random_number_vehicle}"])-1)
    list.append(State[f"V{random_number_vehicle}"][random_Package1])
    list.append(State[f"V{random_number_vehicle}"][random_Package2])
    State[f"V{random_number_vehicle}"].pop(random_Package1)
    State[f"V{random_number_vehicle}"].insert(random_Package1, list[1])
    State[f"V{random_number_vehicle}"].pop(random_Package2)
    State[f"V{random_number_vehicle}"].insert(random_Package2, list[0])
    return State

def Sawp_different_Van(State, vehicles):
    list = []
    count = 0
    if len(State) < 2:
        return State
    while True:
        random_vehicle1 = random.randint(1, len(vehicles))
        random_vehicle2 = random.randint(1, len(vehicles))
        count = count + 1
        if random_vehicle1 != random_vehicle2 and len(State[f"V{random_vehicle1}"]) >= 2 and len(
                State[f"V{random_vehicle2}"]) >= 2:
            break
        if count == 100:
            Random_next_state(State, vehicles)
            return State
    while True:
        random_Package1 = random.randint(1,len(State[f"V{random_vehicle1}"])-1)
        random_Package2 = random.randint(1,len(State[f"V{random_vehicle2}"])-1)
        if (vehicles[random_vehicle1-1].capacity + State[f"V{random_vehicle1}"][random_Package1].Weight) >= State[f"V{random_vehicle2}"][random_Package2].Weight and (vehicles[random_vehicle2-1].capacity + State[f"V{random_vehicle2}"][random_Package2].Weight) >= State[f"V{random_vehicle1}"][random_Package1].Weight:
            vehicles[random_vehicle1 - 1].capacity += State[f"V{random_vehicle1}"][random_Package1].Weight
            vehicles[random_vehicle1 - 1].capacity -= State[f"V{random_vehicle2}"][random_Package2].Weight
            vehicles[random_vehicle2 - 1].capacity += State[f"V{random_vehicle2}"][random_Package2].Weight
            vehicles[random_vehicle2 - 1].capacity -= State[f"V{random_vehicle1}"][random_Package1].Weight
            list.append(State[f"V{random_vehicle1}"][random_Package1])
            list.append(State[f"V{random_vehicle2}"][random_Package2])
            State[f"V{random_vehicle1}"].pop(random_Package1)
            State[f"V{random_vehicle1}"].insert(random_Package1, list[1])
            State[f"V{random_vehicle2}"].pop(random_Package2)
            State[f"V{random_vehicle2}"].insert(random_Package2, list[0])
            return State
        else:
            count = count + 1
            if count > 100:
                Random_next_state(State, vehicles)
                return State

def Move_different_Van(State, vehicles):
    count = 0
    if len(State) < 2:
        return State
    while True:
        random_vehicle1 = random.randint(1, len(vehicles))
        random_vehicle2 = random.randint(1, len(vehicles))
        if random_vehicle1 != random_vehicle2 and len(State[f"V{random_vehicle1}"]) > 1:
            break
    while True:
        random_Package1 = random.randint(1,len(State[f"V{random_vehicle1}"])-1)
        random_Package2 = random.randint(1,len(State[f"V{random_vehicle2}"]))
        if vehicles[random_vehicle2 - 1].capacity >= State[f"V{random_vehicle1}"][random_Package1].Weight:
            vehicles[random_vehicle1 - 1].capacity += State[f"V{random_vehicle1}"][random_Package1].Weight
            vehicles[random_vehicle2 - 1].capacity -= State[f"V{random_vehicle1}"][random_Package1].Weight
            State[f"V{random_vehicle2}"].insert(random_Package2, State[f"V{random_vehicle1}"][random_Package1])
            State[f"V{random_vehicle1}"].pop(random_Package1)
            return State
        else:
            count = count + 1
            if count > 10:
                Random_next_state(State, vehicles)
                return State

def objective_function(State, vehicles):
    num1 = 0
    num2 = 1
    D = 0
    dist = 0
    V = 1
    while V < (len(vehicles) + 1):
        while num2 < len(State[f"V{V}"]):
            if num1 == 0:
                X1 = State[f"V{V}"][num1][0]
                Y1 = State[f"V{V}"][num1][1]
            else:
                X1 = State[f"V{V}"][num1].X
                Y1 = State[f"V{V}"][num1].Y
            X2 = State[f"V{V}"][num2].X
            Y2 = State[f"V{V}"][num2].Y
            p = State[f"V{V}"][num2].Priority
            D = Distance(X1,X2,Y1,Y2)
            if D < 70:
                D = D *(1 + 0.5*(1/p))
            dist += D
            num1 = num1 + 1
            num2 = num2 + 1
        num1 = 0
        num2 = 1
        V = V + 1
    return dist

def objective_function1(State, vehicles):
    num1 = 0
    num2 = 1
    D = 0
    dist = 0
    V = 1
    while V < (len(vehicles) + 1):
        while num2 < len(State[f"V{V}"]):
            if num1 == 0:
                X1 = State[f"V{V}"][num1][0]
                Y1 = State[f"V{V}"][num1][1]
            else:
                X1 = State[f"V{V}"][num1].X
                Y1 = State[f"V{V}"][num1].Y
            X2 = State[f"V{V}"][num2].X
            Y2 = State[f"V{V}"][num2].Y
            p = State[f"V{V}"][num2].Priority
            dist += Distance(X1,X2,Y1,Y2)
            num1 = num1 + 1
            num2 = num2 + 1
        num1 = 0
        num2 = 1
        V = V + 1
    return dist

def Distance(X1, X2, Y1, Y2):
    X = (X2 - X1)
    X = pow(X, 2)
    Y = (Y2 - Y1)
    Y = pow(Y, 2)
    return math.sqrt(X + Y)

def Simulated_Annealing(State):
    State = {}
    V_State = []
    vehicles = []
    Dist_Current = 0
    Dist_next = 0
    Temperature = 1000
    random_number = random.uniform(0.5, 1)
    packages = read_packages_from_file()
    vehicles = read_Vehicle_from_file([])
    State = initial_random_state(State, vehicles)
    
    # Show progress dialog
    progress_dialog = tk.Toplevel()
    progress_dialog.title("Optimization in Progress")
    progress_dialog.geometry("300x150")
    progress_dialog.transient()
    progress_dialog.grab_set()
    
    tk.Label(progress_dialog, text="Running Simulated Annealing...", font=("Helvetica", 12)).pack(pady=10)
    progress_var = tk.DoubleVar()
    progress_bar = ttk.Progressbar(progress_dialog, variable=progress_var, maximum=100)
    progress_bar.pack(fill=tk.X, padx=20, pady=10)
    status_var = tk.StringVar(value="Initializing...")
    status_label = tk.Label(progress_dialog, textvariable=status_var)
    status_label.pack(pady=5)
    
    progress_dialog.update()
    
    iterations = 0
    max_iterations = 500  # Approximate based on cooling rate
    
    while True:
        if Temperature < 1:
            break
        
        # Update progress
        iterations += 1
        progress = min(100, int((iterations / max_iterations) * 100))
        progress_var.set(progress)
        status_var.set(f"Temperature: {Temperature:.2f} | Iteration: {iterations}")
        progress_dialog.update()
        
        Temperature *= 0.99
        S = copy.deepcopy(State)
        V_State = copy.deepcopy(vehicles)
        next_State = Random_next_state(S, vehicles)
        
        delta = objective_function(State, vehicles) - objective_function(next_State, vehicles)
        ratio = math.exp(delta / Temperature)
        if delta > 0:
            State = next_State
        else:
            if ratio > random_number:
                State = next_State
            else:
                vehicles = V_State
        packages.clear()
    
    progress_dialog.destroy()
    return State, objective_function1(State, vehicles)

def remove_packages(State, vehicles):
    keep_all = (0, 0, 0, 0)  # Keep all copies of this item
    package_locations = {}  # Track package locations

    # First, collect all locations where each item appears
    for key in State:
        for tup in State[key]:
            if tup != keep_all:
                if tup not in package_locations:
                    package_locations[tup] = []
                package_locations[tup].append(key)

    # Identify a random version of each item to keep
    keep_in = {}
    for pkg, locations in package_locations.items():
        keep_key = random.choice(locations)
        keep_in[pkg] = keep_key

    # Rebuild the state keeping only the random version
    for key in State:
        new_list = []
        for tup in State[key]:
            if tup == keep_all:
                new_list.append(tup)
            elif keep_in.get(tup) == key:
                new_list.append(tup)
        State[key] = new_list

    # Reset vehicles
    vehicles.clear()
    read_Vehicle_from_file(vehicles)

    # Update capacity for each vehicle based on current packages
    for v in vehicles:
        current_vehicle_key = f"V{v.id}"
        for i in range(1, len(State[current_vehicle_key])):
            v.capacity -= State[current_vehicle_key][i].Weight

    # Attempt to redistribute unassigned packages
    unassigned_packages = [p for p in packages if not any(p in lst for lst in State.values())]
    for pkg in unassigned_packages:
        tried = set()
        while len(tried) < len(vehicles):
            r = random.randint(1, len(vehicles))
            if r not in tried:
                if vehicles[r - 1].capacity >= pkg.Weight:
                    State[f"V{r}"].append(pkg)
                    vehicles[r - 1].capacity -= pkg.Weight
                    break
                tried.add(r)

    return State

def CrossOver(State, next_State, vehicles):
    weight1 = 0
    weight2 = 0
    target = {}
    for k in range(len(State.keys())):
        random_number1 = random.randint(1, len(vehicles))
        random_number2 = random.randint(1, len(vehicles))
        for i in range(len(State[f"V{random_number1}"])):
            if i != 0:
                weight1 = weight1 + State[f"V{random_number1}"][i].Weight

        for j in range(len(next_State[f"V{random_number2}"])):
            if j != 0:
                weight2 = weight2 + next_State[f"V{random_number2}"][j].Weight

        if vehicles[random_number2 - 1].capacity >= weight1 and vehicles[random_number1 - 1].capacity >= weight2:
            target[f"V1"] = []
            target[f"V2"] = []
            target["V1"].extend(State[f"V{random_number1}"])  # Use extend to add packages
            target["V2"].extend(next_State[f"V{random_number2}"])

            # Remove old packages from State and next_State
            State[f"V{random_number1}"] = []
            next_State[f"V{random_number2}"] = []
            State[f"V{random_number1}"] = target[f"V2"]
            next_State[f"V{random_number2}"] = target[f"V1"]
            remove_packages(State, vehicles)
            remove_packages(next_State, vehicles)

def Genetic_Algorithm(State):
    State = {}
    best_State = {}
    min_value = None
    vehicles = []
    list_State = []
    packages = read_packages_from_file()

    # Create progress dialog
    progress_dialog = tk.Toplevel()
    progress_dialog.title("Optimization in Progress")
    progress_dialog.geometry("300x150")
    progress_dialog.transient()
    progress_dialog.grab_set()
    
    tk.Label(progress_dialog, text="Running Genetic Algorithm...", font=("Helvetica", 12)).pack(pady=10)
    progress_var = tk.DoubleVar()
    progress_bar = ttk.Progressbar(progress_dialog, variable=progress_var, maximum=100)
    progress_bar.pack(fill=tk.X, padx=20, pady=10)
    status_var = tk.StringVar(value="Creating initial population...")
    status_label = tk.Label(progress_dialog, textvariable=status_var)
    status_label.pack(pady=5)
    
    progress_dialog.update()

    # Create first generation of 100 random states
    for i in range(100):
        if i % 10 == 0:
            progress_var.set(i)
            status_var.set(f"Creating initial population: {i}/100")
            progress_dialog.update()
            
        vehicles.clear()
        read_Vehicle_from_file(vehicles)
        state = {}
        state = initial_random_state(state, vehicles)
        list_State.append(state)

    max_generations = 500
    mutation_rate = 0.1

    for generation in range(max_generations):
        # Update progress
        progress = int((generation / max_generations) * 100)
        progress_var.set(progress)
        status_var.set(f"Generation: {generation}/{max_generations}")
        progress_dialog.update()
        
        list_Distance = []
        i = 0

        while i < len(list_State) - 1:
            vehicles.clear()
            read_Vehicle_from_file(vehicles)

            if mutation_rate >= 1:
                Random_next_state(list_State[i], vehicles)
                mutation_rate = 0.1
            else:
                CrossOver(list_State[i], list_State[i+1], vehicles)

            # Calculate distances and add to the list
            try:
                dist1 = objective_function(list_State[i], vehicles)
                dist2 = objective_function(list_State[i+1], vehicles)
                list_Distance.append(dist1)
                list_Distance.append(dist2)
            except Exception as e:
                print(f"Error calculating distance: {e}")

            i += 2
            mutation_rate += 0.1

        # Don't use min() if the list is empty
        if list_Distance:
            min_index = list_Distance.index(min(list_Distance))
            best_State = list_State[min_index]
            best_distance = list_Distance[min_index]

            if min_value is None or best_distance < min_value:
                min_value = best_distance
                best_overall_state = copy.deepcopy(best_State)

    progress_dialog.destroy()
    print(best_overall_state)
    return best_overall_state, objective_function1(best_overall_state , vehicles)

def run_selected_algorithm(algorithm_choice):
    if algorithm_choice == "Genetic Algorithm":
        Distance = []
        list_State = []
        d = 0
        i = 0
        state = {}
        min_value = 0
        while i < 5:
            state, d = Genetic_Algorithm(state)
            Distance.append(d)
            list_State.append(state)
            i = i + 1
        min_index = Distance.index(min(Distance))
        state = list_State[min_index]
        
        # Display the final distance in a message box
        messagebox.showinfo("Optimization Complete", 
                           f"Optimization completed successfully!\nTotal distance: {min(Distance):.2f}")
        
        # Animate the routes
        animate_vehicle_routes(state)
    elif algorithm_choice == "Simulated Annealing":
        Distance = []
        list_State = []
        d = 0
        i = 0
        state = {}
        min_value = 0
        while i < 5:
            state, d = Simulated_Annealing(state)
            Distance.append(d)
            list_State.append(state)
            i = i + 1
        min_index = Distance.index(min(Distance))
        state = list_State[min_index]
        
        # Display the final distance in a message box
        messagebox.showinfo("Optimization Complete", 
                           f"Optimization completed successfully!\nTotal distance: {min(Distance):.2f}")
        
        # Animate the routes
        animate_vehicle_routes(state)
    else:
        messagebox.showerror("Error", "Invalid algorithm selected.")
        return

# UI Class
class PackageDeliveryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Package Delivery Optimizer")
        self.root.geometry("1000x700")
        self.root.configure(bg="#1e1e1e")
        self.create_initial_files()
        self.setup_ui()
        
    def create_initial_files(self):
        create_initial_files()
        
    def setup_ui(self):
        # Master scrollable container
        self.main_frame = tk.Frame(self.root, bg="#1e1e1e")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create a canvas with scrollbar
        self.canvas = tk.Canvas(self.main_frame, bg="#1e1e1e", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.main_frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Content frame inside canvas
        self.content_frame = tk.Frame(self.canvas, bg="#1e1e1e")
        self.canvas_window = self.canvas.create_window((0, 0), window=self.content_frame, anchor='nw')
        
        # Configure canvas to resize with window
        self.content_frame.bind("<Configure>", self.on_frame_configure)
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        
        # Title section
        title_frame = tk.Frame(self.content_frame, bg="#1e1e1e", pady=15)
        title_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            title_frame, 
            text="AI Package Delivery Optimizer", 
            font=("Helvetica", 26, "bold"), 
            fg="#ff6b6b", 
            bg="#1e1e1e"
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Optimize delivery routes using AI algorithms",
            font=("Helvetica", 12),
            fg="#aaaaaa",
            bg="#1e1e1e"
        )
        subtitle_label.pack(pady=(0, 10))
        
        # Vehicles section
        self.vehicles_section = tk.LabelFrame(
            self.content_frame, 
            text="🚚 Vehicles", 
            font=("Helvetica", 14, "bold"),
            fg="white", 
            bg="#2a2a2a", 
            padx=15, 
            pady=15
        )
        self.vehicles_section.pack(fill=tk.X, padx=20, pady=10)
        
        # Horizontal scrollable frame for vehicles
        self.vehicles_canvas = tk.Canvas(
            self.vehicles_section, 
            bg="#2a2a2a", 
            height=150, 
            highlightthickness=0
        )
        vehicles_scrollbar = tk.Scrollbar(
            self.vehicles_section, 
            orient="horizontal", 
            command=self.vehicles_canvas.xview
        )
        self.vehicles_canvas.configure(xscrollcommand=vehicles_scrollbar.set)
        
        vehicles_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.vehicles_canvas.pack(side=tk.TOP, fill=tk.X)
        
        self.vehicles_frame = tk.Frame(self.vehicles_canvas, bg="#2a2a2a")
        self.vehicles_canvas.create_window((0, 0), window=self.vehicles_frame, anchor="nw")
        self.vehicles_frame.bind("<Configure>", 
                              lambda e: self.vehicles_canvas.configure(scrollregion=self.vehicles_canvas.bbox("all")))
        
        # Add vehicle button
        add_vehicle_button = tk.Button(
            self.vehicles_section, 
            text="+ Add Vehicle", 
            font=("Helvetica", 10, "bold"),
            bg="#00b894", 
            fg="white", 
            padx=10, 
            pady=5,
            command=self.add_vehicle
        )
        add_vehicle_button.pack(anchor=tk.W, pady=10)
        
        # Algorithm section
        algorithm_frame = tk.Frame(self.content_frame, bg="#2a2a2a", pady=15, padx=15)
        algorithm_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(
            algorithm_frame, 
            text="🧠 Select Optimization Algorithm:", 
            font=("Helvetica", 12, "bold"), 
            fg="white", 
            bg="#2a2a2a"
        ).pack(side=tk.LEFT, padx=10)
        
        self.algorithm_var = tk.StringVar(value="Simulated Annealing")
        self.algorithm_combo = ttk.Combobox(
            algorithm_frame, 
            textvariable=self.algorithm_var, 
            font=("Helvetica", 12), 
            width=20,
            state="readonly"
        )
        self.algorithm_combo['values'] = ('Simulated Annealing', 'Genetic Algorithm')
        self.algorithm_combo.pack(side=tk.LEFT, padx=10)
        
        # Algorithm explanation
        self.algorithm_info_frame = tk.Frame(self.content_frame, bg="#222222", padx=15, pady=15)
        self.algorithm_info_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        self.algorithm_info_label = tk.Label(
            self.algorithm_info_frame,
            text=(
                "Simulated Annealing: Models the physical process of heating and controlled cooling "
                "to find optimal solutions. Works well with complex problems."
            ),
            font=("Helvetica", 11),
            fg="#cccccc",
            bg="#222222",
            justify=tk.LEFT,
            wraplength=900
        )
        self.algorithm_info_label.pack(anchor=tk.W)
        
        # Bind algorithm change event
        self.algorithm_combo.bind("<<ComboboxSelected>>", self.update_algorithm_info)
        
        # Packages section
        self.packages_section = tk.LabelFrame(
            self.content_frame, 
            text="📦 Packages", 
            font=("Helvetica", 14, "bold"),
            fg="white", 
            bg="#2a2a2a", 
            padx=15, 
            pady=15
        )
        self.packages_section.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Package table header
        package_header_frame = tk.Frame(self.packages_section, bg="#2a2a2a")
        package_header_frame.pack(fill=tk.X)
        
        headers = ["ID", "X Coordinate", "Y Coordinate", "Weight (kg)", "Priority", "Actions"]
        widths = [5, 12, 12, 12, 10, 8]
        
        for i, header in enumerate(headers):
            tk.Label(
                package_header_frame, 
                text=header, 
                font=("Helvetica", 11, "bold"), 
                fg="#aaaaaa", 
                bg="#2a2a2a", 
                width=widths[i]
            ).grid(row=0, column=i, padx=5, pady=(0, 10))
        
        # Package scrollable area
        self.packages_canvas = tk.Canvas(
            self.packages_section, 
            bg="#2a2a2a", 
            highlightthickness=0
        )
        packages_scrollbar = tk.Scrollbar(
            self.packages_section, 
            orient="vertical", 
            command=self.packages_canvas.yview
        )
        self.packages_canvas.configure(yscrollcommand=packages_scrollbar.set)
        
        packages_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.packages_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.packages_frame = tk.Frame(self.packages_canvas, bg="#2a2a2a")
        self.packages_canvas.create_window((0, 0), window=self.packages_frame, anchor="nw")
        self.packages_frame.bind(
            "<Configure>", 
            lambda e: self.packages_canvas.configure(scrollregion=self.packages_canvas.bbox("all"))
        )
        
        # Add package button
        add_package_button = tk.Button(
            self.packages_section, 
            text="+ Add Package", 
            font=("Helvetica", 10, "bold"),
            bg="#00b894", 
            fg="white", 
            padx=10, 
            pady=5,
            command=self.add_package
        )
        add_package_button.pack(anchor=tk.W, pady=10)
        
        # Fixed run button at bottom
        self.run_button_frame = tk.Frame(self.root, bg="#1e1e1e", height=70)
        self.run_button_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.run_button_frame.pack_propagate(False)
        
        self.run_button = tk.Button(
            self.run_button_frame,
            text="🚀 Run Optimization",
            font=("Helvetica", 16, "bold"),
            bg="#00b894", 
            fg="white",
            padx=20, 
            pady=10,
            command=self.run_optimization
        )
        self.run_button.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        # Status bar
        self.status_bar = tk.Label(
            self.root,
            text="Ready",
            bd=1, 
            relief=tk.SUNKEN, 
            anchor=tk.W, 
            font=("Helvetica", 10),
            bg="#333333",
            fg="#aaaaaa"
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Apply custom ttk styles
        self.apply_custom_styles()
        
        # Load initial data
        self.packages_data = []
        self.vehicles_data = []
        self.load_initial_data()
        self.update_package_list()
        self.update_vehicle_list()
    
    def on_frame_configure(self, event):
        # Update the scrollregion to encompass the inner frame
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
    
    def on_canvas_configure(self, event):
        # Update the width of the window inside the canvas
        self.canvas.itemconfig(self.canvas_window, width=event.width)
    
    def apply_custom_styles(self):
        # Configure style for ttk widgets
        style = ttk.Style()
        style.theme_use('clam')
        
        # Style for Combobox
        style.configure(
            "TCombobox", 
            fieldbackground="#333333", 
            background="#333333", 
            foreground="white",
            arrowcolor="white",
            selectbackground="#555555",
            selectforeground="white"
        )
        style.map(
            'TCombobox', 
            fieldbackground=[('readonly', '#333333')],
            selectbackground=[('readonly', '#555555')],
            selectforeground=[('readonly', 'white')]
        )
        
        # Style for Progressbar
        style.configure(
            "TProgressbar", 
            thickness=10,
            troughcolor="#333333",
            background="#00b894"
        )
    
    def update_algorithm_info(self, event=None):
        # Update the algorithm information based on selection
        algorithm = self.algorithm_var.get()
        if algorithm == "Simulated Annealing":
            info_text = (
                "Simulated Annealing: Models the physical process of heating and controlled cooling "
                "to find optimal solutions. Works well with complex problems."
            )
        elif algorithm == "Genetic Algorithm":
            info_text = (
                "Genetic Algorithm: Mimics natural selection by evolving solutions over generations "
                "through crossover and mutation. Effective for finding global optima."
            )
        else:
            info_text = "Select an algorithm to see information."
            
        self.algorithm_info_label.config(text=info_text)
    
    def load_initial_data(self):
        # Load packages
        try:
            with open('package.txt', 'r') as file:
                next(file)  # Skip header
                for line in file:
                    if line.strip():
                        parts = list(map(int, line.strip().split()))
                        if len(parts) >= 5:
                            pkg_id, x, y, weight, priority = parts
                            self.packages_data.append({
                                'id': pkg_id,
                                'x': x,
                                'y': y,
                                'weight': weight,
                                'priority': priority
                            })
        except Exception as e:
            print(f"Error loading packages: {e}")
            # Add some default packages if file couldn't be read
            self.packages_data = [
                {'id': 1, 'x': 10, 'y': 20, 'weight': 50, 'priority': 1},
                {'id': 2, 'x': 30, 'y': 40, 'weight': 70, 'priority': 2}
            ]
            
        # Load vehicles
        try:
            with open('vehicle.txt', 'r') as file:
                next(file)  # Skip header
                for line in file:
                    if line.strip():
                        parts = list(map(int, line.strip().split()))
                        if len(parts) >= 2:
                            vehicle_id, capacity = parts
                            self.vehicles_data.append({
                                'id': vehicle_id,
                                'capacity': capacity
                            })
        except Exception as e:
            print(f"Error loading vehicles: {e}")
            # Add some default vehicles if file couldn't be read
            self.vehicles_data = [
                {'id': 1, 'capacity': 100},
                {'id': 2, 'capacity': 100}
            ]
    
    def update_package_list(self):
        # Clear existing widgets
        for widget in self.packages_frame.winfo_children():
            widget.destroy()
            
        # Add package rows
        for i, pkg in enumerate(self.packages_data):
            row_frame = tk.Frame(self.packages_frame, bg="#2a2a2a")
            row_frame.pack(fill=tk.X, pady=2)
            
            # ID label (read-only)
            id_label = tk.Label(
                row_frame, 
                text=str(pkg['id']), 
                font=("Helvetica", 11),
                fg="white", 
                bg="#2a2a2a", 
                width=5
            )
            id_label.grid(row=0, column=0, padx=5)
            
            # X coordinate
            x_var = tk.StringVar(value=str(pkg['x']))
            x_entry = tk.Entry(
                row_frame, 
                textvariable=x_var, 
                font=("Helvetica", 11),
                bg="#333333", 
                fg="white", 
                width=12
            )
            x_entry.grid(row=0, column=1, padx=5)
            x_entry.bind(
                "<FocusOut>", 
                lambda e, idx=i, field='x', var=x_var: self.update_package_value(idx, field, var.get())
            )
            
            # Y coordinate
            y_var = tk.StringVar(value=str(pkg['y']))
            y_entry = tk.Entry(
                row_frame, 
                textvariable=y_var, 
                font=("Helvetica", 11),
                bg="#333333", 
                fg="white", 
                width=12
            )
            y_entry.grid(row=0, column=2, padx=5)
            y_entry.bind(
                "<FocusOut>", 
                lambda e, idx=i, field='y', var=y_var: self.update_package_value(idx, field, var.get())
            )
            
            # Weight
            weight_var = tk.StringVar(value=str(pkg['weight']))
            weight_entry = tk.Entry(
                row_frame, 
                textvariable=weight_var, 
                font=("Helvetica", 11),
                bg="#333333", 
                fg="white", 
                width=12
            )
            weight_entry.grid(row=0, column=3, padx=5)
            weight_entry.bind(
                "<FocusOut>", 
                lambda e, idx=i, field='weight', var=weight_var: self.update_package_value(idx, field, var.get())
            )
            
            # Priority
            priority_var = tk.StringVar(value=str(pkg['priority']))
            priority_entry = tk.Entry(
                row_frame, 
                textvariable=priority_var, 
                font=("Helvetica", 11),
                bg="#333333", 
                fg="white", 
                width=10
            )
            priority_entry.grid(row=0, column=4, padx=5)
            priority_entry.bind(
                "<FocusOut>", 
                lambda e, idx=i, field='priority', var=priority_var: self.update_package_value(idx, field, var.get())
            )
            
            # Delete button
            delete_button = tk.Button(
                row_frame, 
                text="🗑️", 
                font=("Helvetica", 10),
                bg="#e74c3c", 
                fg="white", 
                command=lambda idx=i: self.delete_package(idx)
            )
            delete_button.grid(row=0, column=5, padx=5)
            
        # Update canvas scroll region
        self.packages_frame.update_idletasks()
        self.packages_canvas.configure(scrollregion=self.packages_canvas.bbox("all"))
    
    def update_vehicle_list(self):
        # Clear existing widgets
        for widget in self.vehicles_frame.winfo_children():
            widget.destroy()
            
        # Create vehicle cards
        for i, vehicle in enumerate(self.vehicles_data):
            # Create a frame for each vehicle (card style)
            vehicle_frame = tk.Frame(
                self.vehicles_frame, 
                bg="#333333", 
                padx=10, 
                pady=10,
                highlightbackground="#555555", 
                highlightthickness=1,
                width=150,
                height=150
            )
            vehicle_frame.pack(side=tk.LEFT, padx=10, pady=5)
            vehicle_frame.pack_propagate(False)  # Keep fixed size
            
            # Vehicle icon
            tk.Label(
                vehicle_frame, 
                text="🚚", 
                font=("Helvetica", 24), 
                fg="#00b894", 
                bg="#333333"
            ).pack(pady=(0, 5))
            
            # Vehicle ID
            tk.Label(
                vehicle_frame, 
                text=f"Vehicle #{vehicle['id']}", 
                font=("Helvetica", 12, "bold"), 
                fg="white", 
                bg="#333333"
            ).pack(pady=(0, 10))
            
            # Capacity frame
            capacity_frame = tk.Frame(vehicle_frame, bg="#333333")
            capacity_frame.pack(fill=tk.X)
            
            tk.Label(
                capacity_frame, 
                text="Capacity:", 
                font=("Helvetica", 10), 
                fg="#aaaaaa", 
                bg="#333333"
            ).pack(side=tk.LEFT)
            
            capacity_var = tk.StringVar(value=str(vehicle['capacity']))
            capacity_entry = tk.Entry(
                capacity_frame, 
                textvariable=capacity_var, 
                font=("Helvetica", 11), 
                bg="#222222", 
                fg="white", 
                width=6
            )
            capacity_entry.pack(side=tk.RIGHT)
            capacity_entry.bind(
                "<FocusOut>", 
                lambda e, idx=i, field='capacity', var=capacity_var: self.update_vehicle_value(idx, field, var.get())
            )
            
            # Delete button
            delete_button = tk.Button(
                vehicle_frame, 
                text="Delete Vehicle", 
                font=("Helvetica", 9),
                bg="#e74c3c", 
                fg="white", 
                command=lambda idx=i: self.delete_vehicle(idx)
            )
            delete_button.pack(side=tk.BOTTOM, pady=(10, 0))
        
        # Update canvas scroll region
        self.vehicles_frame.update_idletasks()
        self.vehicles_canvas.configure(scrollregion=self.vehicles_canvas.bbox("all"))
    
    def update_package_value(self, index, field, value):
        try:
            value = int(value)
            if value <= 0 and field in ('weight', 'priority'):
                raise ValueError(f"{field.capitalize()} must be greater than 0")
                
            self.packages_data[index][field] = value
            self.validate_package_weights()
            self.status_bar.config(text=f"Updated package #{self.packages_data[index]['id']} {field} to {value}")
        except ValueError as e:
            messagebox.showerror("Input Error", f"Please enter a valid number for {field}. {str(e)}")
            self.update_package_list()  # Refresh with valid values
    
    def update_vehicle_value(self, index, field, value):
        try:
            value = int(value)
            if value <= 0 and field == 'capacity':
                raise ValueError("Capacity must be greater than 0")
                
            self.vehicles_data[index][field] = value
            self.validate_package_weights()
            self.status_bar.config(text=f"Updated vehicle #{self.vehicles_data[index]['id']} {field} to {value}")
        except ValueError as e:
            messagebox.showerror("Input Error", f"Please enter a valid number for {field}. {str(e)}")
            self.update_vehicle_list()  # Refresh with valid values
    
    def delete_package(self, index):
        pkg_id = self.packages_data[index]['id']
        del self.packages_data[index]
        self.update_package_list()
        self.status_bar.config(text=f"Deleted package #{pkg_id}")
    
    def delete_vehicle(self, index):
        if len(self.vehicles_data) > 1:  # Keep at least one vehicle
            vehicle_id = self.vehicles_data[index]['id']
            del self.vehicles_data[index]
            self.update_vehicle_list()
            self.validate_package_weights()
            self.status_bar.config(text=f"Deleted vehicle #{vehicle_id}")
        else:
            messagebox.showerror("Error", "Cannot delete the last vehicle.")
    
    def add_package(self):
        new_id = 1
        if self.packages_data:
            new_id = max(pkg['id'] for pkg in self.packages_data) + 1
            
        self.packages_data.append({
            'id': new_id,
            'x': 0,
            'y': 0,
            'weight': 50,
            'priority': 1
        })
        self.update_package_list()
        self.status_bar.config(text=f"Added new package #{new_id}")
    
    def add_vehicle(self):
        new_id = 1
        if self.vehicles_data:
            new_id = max(vehicle['id'] for vehicle in self.vehicles_data) + 1
            
        self.vehicles_data.append({
            'id': new_id,
            'capacity': 100
        })
        self.update_vehicle_list()
        self.status_bar.config(text=f"Added new vehicle #{new_id}")
    
    def validate_package_weights(self):
        """Check if any package weight exceeds all vehicle capacities"""
        # Make sure we have both vehicles and packages
        if not self.vehicles_data or not self.packages_data:
            return True
        
        # Check each package against vehicle capacities
        for pkg in self.packages_data:
            valid = False
            for vehicle in self.vehicles_data:
                if pkg['weight'] <= vehicle['capacity']:
                    valid = True
                    break
            
            if not valid:
                messagebox.showwarning(
                    "Weight Validation", 
                    f"Package #{pkg['id']} of weight {pkg['weight']}kg exceeds all vehicle capacities. "
                    f"Either reduce the package weight or increase vehicle capacity."
                )
                return False
        return True
    
    def run_optimization(self):
        """Run the selected optimization algorithm with the current data"""
        if not self.validate_package_weights():
            return
            
        try:
            # Save data to files for the algorithms to use
            save_packages_to_file(self.packages_data)
            save_vehicles_to_file(self.vehicles_data)
            
            # Run the selected algorithm
            algorithm = self.algorithm_var.get()
            self.status_bar.config(text=f"Running {algorithm}...")
            self.root.update()  # Force UI update
            
            run_selected_algorithm(algorithm)
            
            self.status_bar.config(text=f"Optimization complete!")
                
        except ValueError as e:
            messagebox.showerror("Input Error", f"Invalid input: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
            import traceback
            traceback.print_exc()
            

# Start the application
if __name__ == "__main__":
    create_initial_files()
    root = tk.Tk()
    app = PackageDeliveryApp(root)
    root.mainloop()