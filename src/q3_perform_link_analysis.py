import pandas as pd
import networkx as nx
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

def perform_link_analysis(G):
    """Perform link analysis and calculate node-level measures."""
    
    # Compute Degree Centrality
    degree_centrality = nx.degree_centrality(G)
    
    # Compute Closeness Centrality
    closeness_centrality = nx.closeness_centrality(G)
    
    # Compute Betweenness Centrality
    betweenness_centrality = nx.betweenness_centrality(G, normalized=True)
    
    # Compute Eigenvector Centrality
    try:
        eigenvector_centrality = nx.eigenvector_centrality(G, max_iter=2000)
    except nx.PowerIterationFailedConvergence:
        eigenvector_centrality = {node: None for node in G.nodes()}
    
    # Compute Local Clustering Coefficient
    clustering_coefficient = nx.clustering(G)

    # Combine all measures into a DataFrame
    node_measures = pd.DataFrame({
        "Node": list(G.nodes()),
        "Degree Centrality": [degree_centrality[node] for node in G.nodes()],
        "Closeness Centrality": [closeness_centrality[node] for node in G.nodes()],
        "Betweenness Centrality": [betweenness_centrality[node] for node in G.nodes()],
        "Eigenvector Centrality": [eigenvector_centrality[node] for node in G.nodes()],
        "Local Clustering Coefficient": [clustering_coefficient[node] for node in G.nodes()],
    })

    return node_measures

def save_node_measures_to_csv(node_measures, output_path):
    """Save node measures to CSV."""
    node_measures.to_csv(output_path, index=False)
    print(f"Node measures saved to {output_path}")

def main():
    """Main function to perform link analysis and save results."""
    # File paths
    DATA_PATH = r"data/Connections.csv"  
    OUTPUT_DIR = r"outputs"
    OUTPUT_FILE = r"outputs/tables/node_measures.csv"  

    # Ensure necessary directories exist
    ensure_dir(OUTPUT_DIR)

    # Load LinkedIn connections data
    df = load_connections(DATA_PATH)
    
    if df is None:
        print("Failed to load the data. Please check the CSV file.")
        return  # Exit if loading failed

    # Build the ego network 
    G = build_ego_graph(df, ego_name="ME")

    # Perform link analysis
    node_measures = perform_link_analysis(G)

    # Save the results to a CSV file
    save_node_measures_to_csv(node_measures, OUTPUT_FILE)

if __name__ == "__main__":
    main()
