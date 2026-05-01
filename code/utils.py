import pandas as pd
import csv

def fetchIssues(csv_path:str) -> pd.Series :
    # Fetches all the issues in the csv
    dataFrame = pd.read_csv(csv_path, header=0)
    return dataFrame["issue"]

def fillOutput(data:pd.Series, csv_path:str) -> None:
    # Fills the output with the relevant data
    header=["issue","subject","company","response","product_area","status","request_type","justification"]
    with open(csv_path,"w") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(data)
