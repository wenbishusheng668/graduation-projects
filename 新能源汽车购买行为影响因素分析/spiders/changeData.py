import pandas as pd

df = pd.read_csv('article.csv')

df['userId'] = pd.factorize(df['authorName'])[0] + 1

df.to_csv('commentNew.csv',index=False)