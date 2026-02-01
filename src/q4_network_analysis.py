import pandas as pd

def load_node_measures(csv_path):
    """Load the node measures from the CSV file."""
    try:
        df = pd.read_csv(csv_path)
        return df
    except Exception as e:
        print(f"Error reading the CSV file: {e}")
        return None

def answer_questions(node_measures_df):
    """Answer the questions based on the node-level measures."""
    
    # 1. Who is the most influential person in your network? (based on eigenvector centrality)
    most_influential = node_measures_df.loc[node_measures_df['Eigenvector Centrality'].idxmax()]
    print(f"Most influential person (based on Eigenvector Centrality): {most_influential['Node']}")
    
    # 2. Who acts as a bridge between communities? (betweenness centrality)
    bridge_person = node_measures_df.loc[node_measures_df['Betweenness Centrality'].idxmax()]
    print(f"Person acting as a bridge between communities (based on Betweenness Centrality): {bridge_person['Node']}")
    
    # 3. Are your friends tightly connected or loosely connected? (clustering coefficient)
    highest_clustering = node_measures_df.loc[node_measures_df['Local Clustering Coefficient'].idxmax()]
    print(f"Most tightly connected person (based on Clustering Coefficient): {highest_clustering['Node']}")
    
    # 4. Is your network centralized around few people or distributed? (degree centrality)
    most_central = node_measures_df.loc[node_measures_df['Degree Centrality'].idxmax()]
    least_central = node_measures_df.loc[node_measures_df['Degree Centrality'].idxmin()]
    print(f"Most central person in the network (based on Degree Centrality): {most_central['Node']}")
    print(f"Least central person in the network (based on Degree Centrality): {least_central['Node']}")
    
    # check if the distribution of degree centrality shows a few dominant nodes or if it's more spread out
    degree_centrality_values = node_measures_df['Degree Centrality'].values
    mean_degree_centrality = degree_centrality_values.mean()
    if degree_centrality_values.max() > mean_degree_centrality * 2:
        print("The network is likely centralized around a few key nodes.")
    else:
        print("The network appears to be more evenly distributed.")

def main():
    """Main function to answer the network analysis questions."""
    # Path to the saved node measures CSV file
    NODE_MEASURES_PATH = r"outputs/tables/node_measures.csv"
    
    # Load node measures from CSV
    node_measures_df = load_node_measures(NODE_MEASURES_PATH)
    
    if node_measures_df is None:
        print("Failed to load node measures. Please check the file path.")
        return  # Exit if loading failed
    
    # Answer the network analysis questions
    answer_questions(node_measures_df)

if __name__ == "__main__":
    main()