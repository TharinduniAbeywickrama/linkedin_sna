import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import os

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

# Function to build the graph from LinkedIn connections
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

# Function to plot the graph
def plot_graph(G, filename="network.png", figure_dir="outputs/figures"):
    """Plot the graph and save it to a file."""
    pos = nx.spring_layout(G, seed=42, k=0.6)
    plt.figure(figsize=(12, 9))
    nx.draw_networkx_nodes(G, pos, node_size=40, node_color="skyblue")
    nx.draw_networkx_edges(G, pos, alpha=0.3, width=0.8)
    nx.draw_networkx_labels(G, pos, font_size=10)
    
    # Ensure the directory exists
    ensure_dir(figure_dir)
    
    # Save the graph to the specified file path in the `figures` folder
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(os.path.join(figure_dir, filename), dpi=200)
    plt.close()

# Function to analyze the network change after removing the top influential node
def analyze_network_change(G, influential_node, figure_dir="outputs/figures"):
    """Analyze how the network structure changes after removing the influential node."""
    
    # Before removing the node: basic graph structure
    print("Before removing the node:")
    print(f"Number of nodes: {len(G.nodes())}")
    print(f"Number of edges: {len(G.edges())}")
    
    # Number of connected components before removing the node
    connected_components_before = list(nx.connected_components(G))
    print(f"Number of connected components: {len(connected_components_before)}")
    
    # Remove the top influential node
    G_removed = G.copy()
    G_removed.remove_node(influential_node)
    
    # After removing the node: basic graph structure
    print("\nAfter removing the node:")
    print(f"Number of nodes: {len(G_removed.nodes())}")
    print(f"Number of edges: {len(G_removed.edges())}")
    
    # Number of connected components after removing the node
    connected_components_after = list(nx.connected_components(G_removed))
    print(f"Number of connected components: {len(connected_components_after)}")
    
    # Plot the graph before and after removal
    plot_graph(G, filename="network_before_removal.png", figure_dir=figure_dir)
    plot_graph(G_removed, filename="network_after_removal.png", figure_dir=figure_dir)

def main():
    """Main function to perform the analysis of the network after removing the top influential node."""
    # File path to the LinkedIn connections CSV file
    DATA_PATH = r"data/Connections.csv"  
    FIGURE_DIR = r"outputs/figures"  # Directory to save the figures
    
    # Ensure the output directory exists
    ensure_dir(FIGURE_DIR)

    # Load the LinkedIn connections data
    df = load_connections(DATA_PATH)
    
    if df is None:
        print("Failed to load the data. Please check the CSV file.")
        return  # Exit if loading failed
    
    # Rebuild the graph from the CSV data
    G = build_ego_graph(df, ego_name="ME")
    
    # Calculate eigenvector centrality and find the top influential node
    eigenvector_centrality = nx.eigenvector_centrality(G, max_iter=2000)
    influential_node = max(eigenvector_centrality, key=eigenvector_centrality.get)
    
    print(f"The most influential node (based on Eigenvector Centrality) is: {influential_node}")
    
    # Analyze how the network structure changes after removing the influential node
    analyze_network_change(G, influential_node, figure_dir=FIGURE_DIR)

if __name__ == "__main__":
    main()
