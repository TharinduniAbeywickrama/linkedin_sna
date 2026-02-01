import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import community as community_louvain  

# Function to load the CSV and reconstruct the graph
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

# Function to perform community detection
def perform_community_detection(G):
    """Perform community detection using the Louvain method."""
    partition = community_louvain.best_partition(G)  # Returns a dictionary {node: community}
    return partition

# Function to plot the graph with spring layout
def plot_spring_layout(G, top_nodes, communities):
    """Plot the network using the spring layout and highlight top 5 influential nodes and communities."""
    # Get the spring layout positions
    pos = nx.spring_layout(G, seed=42, k=0.6)
    
    # Get node colors based on communities
    community_colors = [communities.get(node) for node in G.nodes()]
    
    # Set node size for top 5 influential nodes (based on eigenvector centrality)
    node_size = [1000 if node in top_nodes else 40 for node in G.nodes()]

    # Plot the network
    plt.figure(figsize=(12, 9))
    
    # Draw nodes and edges
    nx.draw_networkx_nodes(G, pos, node_size=node_size, node_color=community_colors, cmap=plt.cm.get_cmap('tab20', len(set(community_colors))))
    nx.draw_networkx_edges(G, pos, alpha=0.3, width=0.8)
    nx.draw_networkx_labels(G, pos, font_size=10)
    
    plt.axis("off")
    plt.tight_layout()
    plt.show()

def main():
    """Main function to load the graph, perform community detection, and plot with spring layout."""
    # File path to the LinkedIn connections CSV file
    DATA_PATH = r"data/Connections.csv"  

    # Load the LinkedIn connections data
    df = load_connections(DATA_PATH)
    
    if df is None:
        print("Failed to load the data. Please check the CSV file.")
        return  # Exit if loading failed

    # Rebuild the graph from the CSV data
    G = nx.Graph()
    ego_name = "ME"  # The ego node

    # Add the ego node (you)
    G.add_node(ego_name, node_type="ego")

    # Add nodes and edges for each connection
    for _, row in df.iterrows():
        person = row["Name"]
        G.add_node(person, node_type="connection")  # Add connection as a node
        G.add_edge(ego_name, person, edge_type="connection")  # Connect ego to the connection
    
    # Perform community detection
    communities = perform_community_detection(G)

    # Calculate eigenvector centrality and find top 5 influential nodes
    eigenvector_centrality = nx.eigenvector_centrality(G, max_iter=2000)
    top_5_influential_nodes = sorted(eigenvector_centrality, key=eigenvector_centrality.get, reverse=True)[:5]

    print(f"Top 5 Influential Nodes (based on Eigenvector Centrality): {top_5_influential_nodes}")

    # Plot the graph with spring layout, highlighting top 5 influential nodes and communities
    plot_spring_layout(G, top_5_influential_nodes, communities)

if __name__ == "__main__":
    main()
