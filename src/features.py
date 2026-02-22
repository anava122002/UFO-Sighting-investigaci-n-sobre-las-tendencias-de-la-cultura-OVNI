import pandas as pd
import numpy as np
import re
from country_named_entity_recognition import find_countries

from src.cleaning import dropping_columns


# Splitting datetime
def datetime_split(data: pd.DataFrame, column: str):

    """Datetime split for accessibility."""

    data["date"] = data[column].dt.normalize()
    data["year"] = data[column].dt.year
    data["decade"] = (pd.to_numeric(data[f"year"]) // 10) * 10
    data["month"] = data[column].dt.month_name()
    data["weekday"] = data[column].dt.day_name()
    data["hour"] = data[column].dt.time

    return data



# Determines wether hour is during daylight or nighttime
def choose_day_moment(hour: pd.datetime.time):

    """Set hour from 6 to 17 as daylight, else nighttime (general convention)."""

    hour = hour.hour

    if 6 <= hour < 17:
        return 'Daylight'
    else:
        return 'Nighttime'



# Fill NaNs in country column using state and city columns
def fill_country(data: pd.DataFrame):

    """Change NaNs to correct values by mapping with complementary columns (state and city).
    - Using state column for regular NaN values.
    - When state column value is also NaN, recognize country (if possible) in city column.
    - Rows with no detected country will remain as Unknown."""


    # ----- Filling NaNs using state ----- #

    print("--- Mapping with state ----\n")
    print(f"Before: {len(data[data['country'].isna()])}\n")

    # Step 1. Dictionary with state-country relation
    state_to_country = (
        data[['state', 'country']]
        .dropna()
        .drop_duplicates(keep = 'first')
        .set_index('state')['country']
        .to_dict()
    )

    # Step 2. Creating a mask to filter NaNs
    mask_state = data['country'].isna() & data['state'].notna()

    # Step 3. Filling NaNs
    data.loc[mask_state, 'country'] = data.loc[mask_state, 'state'].apply(lambda x: state_to_country.get(x))

    print(f"After: {len(data[data['country'].isna()])}\n")



    # ----- Filling NaNs using city ----- #

    print("--- Mapping with city ----\n")
    print(f"Before: {len(data[data['country'].isna()])}\n")

    # Step 1. Creating a mask to filter NaNs
    mask_city = data['country'].isna() & data['city'].notna()

    # Step 2. Dictionary with city-country relation
    city_to_country = {}

    for country in data.loc[mask_city, 'city'].dropna():
        # Detecting country names
        matches = find_countries(country, is_ignore_case=True)
        
        # Saving detected countries into the dictionary
        if matches:  
            country_obj, match_obj = matches[0]   
            if not match_obj.string in city_to_country.keys():
                city_to_country[match_obj.string] = country_obj.name

    # Step 3. Filling NaNs
    data.loc[mask_city, 'country'] = data.loc[mask_city, 'city'].apply(lambda x: city_to_country.get(x, np.nan))

    print(f"After: {len(data[data['country'].isna()])}\n")



    # ----- Filling last NaNs ----- #

    print("--- Filling last NaNs ----\n")
    print(f"Before: {len(data[data['country'].isna()])}\n")

    # Changing NaN to Unknown
    if len(data[data['country'].isna()]) != 0:
        data[data['country'].isna()] = data[data['country'].isna()].replace(np.nan, 'Unknown')
    
    print(f"After: {len(data[data['country'].isna()])}\n")


    return data



# Minutes / Hours column conversion to numeric values (in minutes)
def calculate_minutes(column: pd.Series, backup_column = None):

    """Detect time unit and conversion to float. 
    Fallback to backup_column to avoid as many NaNs as possible."""

    column = column.str.lower()
    results = []

    for i, text in zip(column.index, column):

        value = np.nan
        
        if isinstance(text, (int, float)):
            text = str(text)

        if "hour" in text:
            numbers = re.findall(r"\d+", text)
            if numbers:
                value = float(numbers[0]) * 60

        elif "min" in text:
            numbers = re.findall(r"\d+", text)
            if numbers:
                value = float(numbers[0]) 

        elif "seg" in text:
            numbers = re.findall(r"\d+", text)
            if numbers:
                value = float(numbers[0]) / 60
        
        # fallback in case time is not explicit
        if pd.isna(value) and backup_column is not None:
            #numbers = re.findall(r"\d+", str(backup_column[i]))
            if pd.notna(backup_column[i]):
                value = float(backup_column[i]) / 60

        results.append(value)

    return results



# Grouping to see most repeated categories
def most_seen(data: pd.DataFrame, main_group: str, second_group: str, n: int):

    """Group data to check n largest value counts by column."""

    most_seen = data.groupby([main_group, second_group]).size().reset_index(name='count').groupby(main_group).apply(lambda x: x.nlargest(n, 'count'))

    return most_seen



# Features
def build_features(data: pd.DataFrame):
    # ----- Separación de atributos de la columna datetime y creación de nuevos

    # Separación de atributos
    data = datetime_split(data, 'datetime')

    # División entre día y noche
    data['day_moment'] = data['hour'].apply(choose_day_moment)

    # Muestra
    print(data.loc[:,'date':].head(3))


    # ----- Relleno de datos faltantes en coutry (si no es posible deducirlo pasan a ser Unknown)

    data = fill_country(data)


    # ----- Conversión de horas/minutos (formato de texto variable) a minutos exactos

    # Conversión
    data['duration_minutes'] = calculate_minutes(data['duration_minutes'], data['duration_seconds'])

    # Muestra
    print(data[['duration_seconds', 'duration_minutes']].head(3))


    # ----- Eliminando columnas sobrantes

    data_clean = dropping_columns(data, ['datetime', 'city', 'state', 'duration_seconds', 'comments', 'date_posted'])


    return data_clean