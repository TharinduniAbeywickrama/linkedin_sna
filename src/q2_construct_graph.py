import os
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

# Function to ensure directories exist
def ensure_dir(path: str):
    """Create directory if it doesn't exist."""
    os.makedirs(path, exist_ok=True)

def load_connections(csv_path):
    """Load the LinkedIn connections CSV, skipping the first three rows and setting the correct header."""
    try:
        # Read the CSV, skipping first 3 rows and setting header on 4th row (index 3)
        df = pd.read_csv(csv_path, skiprows=3, header=0, quoting=1)

        # Clean up column names by stripping whitespace
        df.columns = df.columns.str.strip()

        # Create 'Name' column by combining 'First Name' and 'Last Name'
        if 'First Name' in df.columns and 'Last Name' in df.columns:
            df['Name'] = df['First Name'] + " " + df['Last Name']
        else:
            print("Error: 'First Name' or 'Last Name' column not found.")
            return None
        
        return df
    except Exception as e:
        print(f"Error reading the CSV file: {e}")
        return None

def build_ego_graph(df, ego_name="ME"):
    """Build an ego network with the user (ego) connected to their LinkedIn connections."""
    G = nx.Graph()
    G.add_node(ego_name, node_type="ego")  # Add the ego node

    # Add nodes and edges for each connection
    for _, row in df.iterrows():
        person = row["Name"]
        G.add_node(person, node_type="connection")  # Add connection as a node
        G.add_edge(ego_name, person, edge_type="connection")  # Connect ego to the connection
    
    return G

def plot_graph(G, filename="network.png"):
    """Plot the graph and save it to a file."""
    plt.figure(figsize=(12, 9))
    pos = nx.spring_layout(G, seed=42, k=0.6)
    nx.draw_networkx_nodes(G, pos, node_size=40, node_color="skyblue")
    nx.draw_networkx_edges(G, pos, alpha=0.3, width=0.8)
    nx.draw_networkx_labels(G, pos, font_size=10)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(filename, dpi=200)
    plt.close()

def main():
    """Main function to process LinkedIn connections and construct the graph."""
    # Define the file paths
    DATA_PATH = r"data/Connections.csv" 
    OUTPUT_DIR = r"outputs"
    FIG_DIR = os.path.join(OUTPUT_DIR, "figures")
    
    # Ensure necessary directories exist
    ensure_dir(OUTPUT_DIR)
    ensure_dir(FIG_DIR)

    # Load LinkedIn connections data
    df = load_connections(DATA_PATH)
    
    if df is None:
        print("Failed to load the data. Please check the CSV file.")
        return  # Exit if loading failed

    # Build the ego network 
    G = build_ego_graph(df, ego_name="ME")

    # 1) Plot the graph and save it to a file
    plot_graph(G, filename=os.path.join(FIG_DIR, "linkedin_graph.png"))

    print("Graph construction complete. Graph saved to 'outputs/figures/linkedin_graph.png'.")

if __name__ == "__main__":
    main()
