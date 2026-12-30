
import pandas as pd
import os

# Location of our raw dataset
folder = "data/raw"

# Read every CSV file one by one
for filename in os.listdir(folder):

    if filename.endswith(".csv"):

        filepath = os.path.join(folder, filename)

        df = pd.read_csv(filepath)

        print("\n" + "=" * 60)
        print("FILE NAME:", filename)

        # Number of rows and columns
        print("\nDataset Shape:", df.shape)

        # Column names
        print("\nColumn Names:")
        print(df.columns.tolist())

        # Missing values
        print("\nMissing Values:")
        print(df.isnull().sum())

        # Duplicate rows
        print("\nDuplicate Rows:")
        print(df.duplicated().sum())
