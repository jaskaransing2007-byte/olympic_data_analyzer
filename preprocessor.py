import pandas as pd

_CATEGORY_COLS = ('Sex', 'Team', 'NOC', 'Games', 'City', 'Event')
_FLOAT32_COLS = ('Age', 'Height', 'Weight')


def preprocess(df, region_df):
    """Filter to Summer Olympics, merge NOC regions, deduplicate, and downcast dtypes."""
    if 'Season' in df.columns:
        df = df[df['Season'] == 'Summer'].drop(columns=['Season'])
    if 'ID' in df.columns:
        df = df.drop(columns=['ID'])

    regions = region_df[['NOC', 'region']] if 'notes' in region_df.columns else region_df
    df = df.merge(regions, on='NOC', how='left')
    df.drop_duplicates(inplace=True)

    # One-hot encode medals with uint8 and downcast columns to fit low-RAM hosts (e.g. Render 512 MB).
    df = pd.concat([df, pd.get_dummies(df['Medal'], dtype='uint8')], axis=1)
    df['Year'] = df['Year'].astype('int16')
    for col in _FLOAT32_COLS:
        if col in df.columns:
            df[col] = df[col].astype('float32')
    for col in _CATEGORY_COLS:
        if col in df.columns:
            df[col] = df[col].astype('category')
    return df