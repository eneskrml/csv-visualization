import pandas as pd

def load_data() -> pd.DataFrame:
    try:
        filepath = "data/basic_data.csv"
        df= pd.read_csv(filepath)
        return df, None
    
    except Exception as e:
        print(f"Error loading data: {e}")
        return None, str(e)