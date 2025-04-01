import pandas as pd

# Create a DataFrame
data = {
    'Name': ['John', 'Matt', 'John', 'Cateline'],
    'math_Marks': [18, 20, 19, 15],
    'science_Marks': [10, 20, 15, 12]
}


df = pd.DataFrame(data)

df['total'] = df.apply(lambda x: x['math_Marks'] + x['science_Marks'], axis=1)

print(df)