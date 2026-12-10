import pandas as pd

# Load the CSV files
file1 = '2024NationalsNew.csv'
file2 = '2024Nationals.csv'

# Read the CSV files (no headers if there are no column names)
df1 = pd.read_csv(file1, header=None)
df2 = pd.read_csv(file2, header=None)
df1[1] = df1[1].str.strip()
df1[2] = df1[2].str.strip()
df2[1] = df2[1].str.strip()
df2[2] = df2[2].str.strip()

# print(df1[1])

df1["FullName"] = df1[1] + " " + df1[2]
df2["FullName"] = df2[1] + " " + df2[2]

# Find rows in file1 that are not in file2
rows_only_in_file1 = df1[~df1['FullName'].isin(df2['FullName'])]

# Save the result to a new CSV or print them
rows_only_in_file1.to_csv('rows_only_in_file1.csv', index=False, header=False)
print(rows_only_in_file1)

