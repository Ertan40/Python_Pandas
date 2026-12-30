import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

file = "Your_file_location"

df = pd.read_excel(file)

print(df.head())
print(df.columns.to_list())
# ['CustomerID', 'Gender', 'Age', 'Items Purchased', 'Category', 'Purchase Amount', 'Shipping Type', 'Profession',
#  'Subscription Status', 'Season', 'Country']
print(df.info())

# Drop Profession column because we won't be needing
df = df.drop(columns='Profession')
df['Age Group'] = pd.cut(df['Age'], bins=[0, 18, 25, 35, 45, 55, 65, float('inf')],
                         labels=['Under 18', '18-24', '25-34', '35-44', '45-54', '55-64', '65+'],
                         include_lowest=True)

# Check for any na values
print(df.isnull().any())
print(df.isna().sum())    # Season 29
print(df.head(5))

# Drop na values in the Season col
df = df.dropna(subset=['Season'])
# Check for na values again.
print(df.isna().sum())   # Season                 0

# Check for duplicated values
print(df.duplicated('CustomerID').sum())    # 5

# Drop duplicated values
df = df.drop_duplicates(subset='CustomerID')

# Check for duplicated values again
print(df.duplicated('CustomerID').sum())
print(df.describe())

# After cleaning the data we can start with visualization part
sns.set_style('darkgrid')
plt.figure(figsize=(6, 4))
plt.pie(df['Gender'].value_counts(), labels=df['Gender'].value_counts().index, autopct='%1.1f%%')
plt.title('Customer Spending')
# plt.show()

# Find out items purchased
items_counts = df['Items Purchased'].value_counts()
plt.figure(figsize=(10, 6))
items_counts.plot(kind='bar', color='skyblue')
plt.title('Item Purchased Distribution')
plt.xlabel('Item Purchased')
plt.ylabel('Count')
plt.xticks(rotation=45, ha='right')   # Adjust rotation for better readability
# plt.show()

# Check by Category
category_counts = df['Category'].value_counts()
plt.figure(figsize=(10, 6))
bars = category_counts.plot(kind='bar', color='skyblue')  # Fix 1

# Add value labels
for bar in bars.patches:
    x = bar.get_x() + bar.get_width() / 2
    y = bar.get_height()
    plt.text(
        x, y + 0.05,
        f'{y}',
        ha='center',
        va='bottom',
        fontsize=10
    )

plt.title('Categories Distribution')
plt.xlabel('Category')
plt.ylabel('Count')
plt.xticks(rotation=45, ha='right')
plt.ylim(0, category_counts.max() * 1.1)
plt.tight_layout()
# plt.show()

# Check by season
season_counts = df['Season'].value_counts()
season_colors = ['skyblue', 'lightgreen', 'orange', 'pink']
plt.figure(figsize=(8, 8))
plt.pie(season_counts, labels=season_counts.index, autopct='%1.1f%%', colors=season_colors, startangle=90)
plt.title('By Season')
plt.axis('equal')   # Equal aspect ratio ensures that the pie chart is circular
# plt.show()

# Check by age group
age_group_counts = df['Age Group'].value_counts()
age_group_colors = ['skyblue', 'lightgreen', 'orange', 'pink', 'yellow', 'green', 'red']
plt.figure(figsize=(10, 6))
bars = age_group_counts.plot(kind='bar', color=age_group_colors)

for bar, count in zip(bars.patches, age_group_counts):
    plt.text(bar.get_x() + bar.get_width() / 2 - 0.1, bar.get_height() + 0.05, str(count), fontsize=10)

plt.title('Age Group Distribution')
plt.xlabel('Age Group')
plt.ylabel('Count')
plt.xticks(rotation=45, ha='right')
plt.show()