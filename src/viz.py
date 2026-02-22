import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional


# Plotting top 10 countries with most sightings
def plot_top_countries(column: pd.Series, n: Optional[int] = 5):

    """Bar plot with top 5 values with larger count."""

    top5_countries = column.value_counts().head(n)

    fig, ax = plt.subplots(1, 1, figsize = (8,4)) 
    
    alien_colors = ['#008170', '#005B41', '#232D3F', '#0F0F0F', '#0F0F0F']
    ax.bar(top5_countries.index, top5_countries.values, color = alien_colors) 

    for container in ax.containers:
        ax.bar_label(container)


    ax.set_title('Top countries with most UFO sightings') 
    ax.set_xlabel(column.name)
    ax.set_ylabel('Total sightings')

    ax.set_axisbelow(True)
    ax.grid()

    

    plt.gca().set_axisbelow(True)
    plt.grid(axis='y')
    plt.tight_layout()
    plt.show()


# Map of sighting coordenates
def plot_scatter_map(x_axis: pd.Series, y_axis: pd.Series, x_lim: Optional[list] = None, y_lim: Optional[list] = None, ax = None):
    
    """Plot coordinates to create a map. Return axis to stack maps together."""
    
    if ax == None:
            fig, ax = plt.subplots()

    ax.scatter(x_axis, y_axis, alpha = 0.01, color = '#008170')

    if not x_lim is None:
        ax.set_xlim(x_lim)
    
    if not y_lim is None:
        ax.set_ylim(y_lim)

    ax.set_title('UFO Sighting Coordenates Map')
    ax.set_xlabel('Longitude')
    ax.set_ylabel('Altitude')

    ax.set_axisbelow(True)
    ax.grid()

    return ax



# Visual summary of sightings by day
def plot_days_summary(data: pd.DataFrame, x_axis: str, y_axis: str, hue: str):

    """Countplot with amount of sightings and violin plot with distribution (with hue)."""

    data['duration_norm'] = np.log1p(data[y_axis])

    order_index = data.groupby(x_axis)['duration_norm'].count().sort_values(ascending = False).index

    alien_colors = ['#008170', '#232D3F']

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize = (15, 5))

    sns.countplot(data = data, x = x_axis, hue = hue, order = order_index, palette = alien_colors, ax = ax1)
    sns.violinplot(data = data, x = x_axis, y = 'duration_norm', hue = hue, split = True, order = order_index, palette = alien_colors, ax = ax2)

    
    ax1.set_title('Total Count by Day and Moment')
    ax1.set_xlabel('Weekday')
    ax1.set_ylabel('Total sightings')

    ax2.set_title('UFO sightings by Day of the Week and Moment')
    ax2.set_xlabel('Weekday')
    ax2.set_ylabel(f"Normalized {y_axis.replace('_', ' ').title()}")
    
    ax1.set_axisbelow(True)
    ax1.grid(axis='y')
    ax2.set_axisbelow(True)
    ax2.grid(axis='y')
    plt.tight_layout()
    plt.show()



# Yearly evolution of total
def plot_year_evolution(column: pd.Series, pct: Optional[bool] = False):

    """Lineplot for the total amount through the years.
    When pct == True, plot shows percentage growth."""

    year_count = column.value_counts().sort_index(ascending = True)

    if pct == True:
         year_count = year_count.pct_change() * 100

    fig, ax = plt.subplots(1, 1, figsize = (6, 3))

    sns.lineplot(x = year_count.index, y = year_count.values, color = "#008170", ax = ax)
    if pct == True:
        ax.set_title('Annual Percentage Evolution of Total Sightings')
        ax.set_xlabel('Years')
        ax.set_ylabel('Percentage')
    else:
        ax.set_title('Annual Evolution of Total Sightings')
        ax.set_xlabel('Years')
        ax.set_ylabel('Count')

    ax.set_axisbelow(True)
    ax.grid()
    plt.tight_layout()
    plt.show()