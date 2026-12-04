import os 
from digisonde import chars 
import pandas as pd 
import matplotlib.pyplot as plt 
import base as b 
import SSW25PW as p 
import numpy as np 

desc = {
    "roti": {
        "ylabel": "ROTI\n(TECU/min)",
        "ylim": [0, 1],
    },
    "time": {
        "ylabel": "Universal\ntime",
        "ylim": [21, 25],
    },
    "foF2": {
        "ylabel": "foF2 (MHz)",
        "ylim": [0, 20],
    },
    "hF2": {
        "ylabel": "h´F (km)",
        "ylim": [100, 400],
    },
    "hmF2": {
        "ylabel": "hmF2 (km)",
        "ylim": [200, 600],
    },
}


b.sci_format(fontsize = 20)

def load_data():
    path = 'SSW25PW/ssw2025/CAS/CG/'
    
    out = []
    for fn in os.listdir(path):
        try:
            out.append(chars(path + fn))
        except: 
            continue
    
    return pd.concat(out).sort_index()



def plot_quantities(ax, df, name = 'hF2'):
    df = df.resample('1h').mean()
    
    ax.plot(df['doy'], df[name], 
            alpha = 0.5, color = 'k', label = 'Hourly average')
    
    avg = df[name].resample('1D').mean()
    
    ax.plot(df['doy'], avg, lw = 2, color = 'red', 
            label = 'Daily average')
    
    ax.set(
        ylabel = desc[name]["ylabel"],
        ylim = desc[name]["ylim"],
    )


def plot_single_timeseries(df):
    fig, ax = plt.subplots(
        figsize = (12, 6), 
        nrows = 3, 
        sharex = True
        )
    
    plt.subplots_adjust(hspace = 0.1)
    
    plot_quantities(ax[0], df, name = 'hF2')
    plot_quantities(ax[1], df, name = 'hmF2')
    plot_quantities(ax[2], df, name = 'foF2')
    
    
    b.format_month_axes(
            ax[-1], 
            month_locator = 1, 
            pad = 80, 
            translate = True, 
            second_axes = False
            )
    
    ax[0].legend(
        ncol = 2, loc = 'upper center', 
        bbox_to_anchor = (0.5, 1.4)
                 )
    ax[-1].set(
        xlabel = 'Months (2025)', 
        xlim = [df.index[0], df.index[-1]]
        )

    fig.align_ylabels()

    return fig

def plot_pivot_hour_doy(ax, df, values):
    
    df[values] = b.remove_storms(
        df[values],
        n=15,
        threshold=3,
        interpolate=True
    )
    
    ds = df.pivot(
        index = 'hour' ,
        columns = 'doy',
        values = values
        ).interpolate()
    
    doys = ds.columns
    
    img = ax.contourf(
        doys, 
        ds.index, 
        ds.values,
        levels = 30,
        cmap = "rainbow"
        )
    
    b.colorbar(
        img, ax, 
        label = desc[values]["ylabel"],
        anchor = (.05, 0., 1, 1)
        )
    gaps = p.find_gaps(df.index, freq="1D")
    
    ax.set(
        yticks = np.arange(0, 26, 4),
        ylabel = 'Hour (UT)',  
           )
    
    for x0, x1 in gaps:
        ax.axvspan(
            x0.day_of_year,
            x1.day_of_year,
            color="white",
            zorder=10,
        )


def plot_coutours_of_parameters(df):
    
    fig, ax = plt.subplots(
        figsize = (12, 10), 
        nrows = 3, 
        sharex = True
        )
    
    plt.subplots_adjust(hspace = 0.1)
    
    df = df.loc[df['hF2'] > 0]
    
    plot_pivot_hour_doy(ax[0], df, 'foF2')
    
    plot_pivot_hour_doy(ax[-1], df, 'hmF2')
    
    plot_pivot_hour_doy(ax[1], df, 'hF2')
    
    ax[-1].set(
        
        xlabel = 'Day of Year (2025)')
    ax[0].set(title = 'Juazeirinho CAS-DIS')
    b.annotate_panels(
        ax, 
        x = 0.01, 
        y = 0.8,  
        white = None, 
        fontsize = 30
        )
    
    return fig

df = load_data()

df['doy'] = df.index.day_of_year
df['hour'] = df.index.hour + df.index.minute /60

fig = plot_coutours_of_parameters(df)

fig = plot_single_timeseries(df)