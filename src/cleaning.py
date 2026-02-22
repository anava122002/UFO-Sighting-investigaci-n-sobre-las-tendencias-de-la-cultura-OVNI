import pandas as pd
import numpy as np


# Quality check function
def quick_qc(data: pd.DataFrame):

    """Basic Quality Check. Returns DataFrame with columns, types 
    and unique, missing and duplicate elements plus their ratios.
    Complement/extension of .info() function."""

    n = len(data)

    summary = []
    for column in data:
        col_type = type(data[column].iloc[0])
        elements = data[column].count()
        unique = data[column].nunique(dropna = True)
        rate_unique = round(unique / n * 100, 2)
        missing = data[column].isna().sum() 
        rate_missing = round(missing / n * 100, 2)
        duplicated = data[column].duplicated().sum()
        
        summary.append((column, col_type, elements, unique, rate_unique, missing, rate_missing, duplicated))
    
    return pd.DataFrame(summary, columns = ['column', 'type', 'elements', 'unique', 'rate_unique', 'missing', 'rate_missing', 'duplicated'])



# Counting duplicates from df
def count_duplicates(data: pd.DataFrame):

    """Print total amount of duplicate rows."""

    total_duplicates = data.duplicated().sum()
    print("\n----- Duplicates -----\n")
    print(f"Total duplicated rows: {total_duplicates}")
    


# Showing common values
def top_values(data: pd.Series):

    """Print total uniques and 10 most repeted values for each column."""

    for column in data.columns:
        print(f"\n--- {column} ---")
        total_values = data[column].nunique()
        values = data[column].value_counts(dropna=False)

        print(f"\nTop {10} value_counts (from {total_values}):")
        print(values.head(10))



# Dropping columns
def dropping_columns(data :pd.DataFrame, columns: list):

    """Drop selected columns from DataFrame."""

    try:
        data = data.drop(columns, axis = 1)
    except:
        for column in columns:
            if not column in data.columns:
                print(f"Column {column} not in data.")
    return data



# Normalize column names
def normalize_names(name_list: list):

    """Erase unwanted values from column names."""

    print(f"Column names before normalization:\n{name_list}\n")

    replacements = {' ': '_', '/': '_', '(': '', ')': ''}

    result = [''.join(replacements.get(c, c) for c in name) for name in name_list]

    print(f"Column names after normalization:\n{result}\n")

    return result



# Change column name
def change_name(df: pd.DataFrame, column_names: dict):

    """Change column name to the one given."""

    return df.rename(columns = column_names)



# Changing column types
def change_type(data: pd.DataFrame, column_types: dict): 

    """Tranform selected columns to correct type (specified on dictionary).
    - Unexpected symbols erased before numeric transformation.
    - 24:00 hour values changed to 00:00."""

    for k, v in column_types.items():

        if v == 'numeric':
            data[k] = data[k].astype("string").str.replace(r"[^\d\.]", "", regex=True)
            data[k] =  pd.to_numeric(data[k])
        
        elif v == 'datetime':
            data[k] = [
                        date.replace('24:00', '00:00') if '24:00' in date else date
                        for date in data[v]
                    ]
            data[k] = pd.to_datetime(data[k])
        else: 
            raise ValueError("Argument column_type is not valid. Choose between numeric or datetime.")
        
    return data
        


# Normalizing irregular country names
def normalize_default_countries(column: pd.Series):

    """Change ISO alpha-2 format to complete country name by mapping.
    Only unique DataFrame original country values accepted."""

    print(f"Default names:\n{column.unique()}\n")

    column = column.str.lower()

    default_countries = {
        'us': 'United States',
        'gb': 'United Kingdom',
        'au': 'Australia',
        'de': 'Germany',
        'ca': 'Canada'
    }

    column = column.replace(default_countries)

    print(f"New names:\n{column.unique()}")

    return column




def clean(data: pd.DataFrame):

    """Complete data cleaning process."""

    # DataFrame con información sobre tipo, valores únicos, faltantes y duplicados
    print(quick_qc(data))

    # Print de los principales valores de cada columna y el total de veces que aparecen
    top_values(data)  

    # Total de filas duplicadas en el DataFrame
    count_duplicates(data)


    # ----- Limpieza de nombres de columnas

    # Eliminando espacios, paréntesis y barras de los nombres de las columnas
    data.columns = normalize_names(data.columns)

    # Cambiando nombres ambiguos o simplificables
    data = change_name(data, {'duration_hours_min': 'duration_minutes'})


    # ----- Cambio de tipos de las columnas (parseado de fechas y cambios a numeric)

    change_dict = {
        'datetime': 'datetime', 
        'duration_seconds': 'numeric',
        'latitude': 'numeric'
    }

    data = change_type(data, change_dict)  

    # Veamos el cambio completo
    print(data.info())


    # ----- Cambio de nombre de países a texto completo

    data['country'] = normalize_default_countries(data['country'])


    # ----- Print de todos los valores únicos de la columna shape

    data['shape'].unique()


    return data