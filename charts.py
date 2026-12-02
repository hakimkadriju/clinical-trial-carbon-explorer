"""Server-rendered, data-driven grouped bar charts (no browser chart CDN)."""
from io import BytesIO

from matplotlib import rcParams
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

# Preserve real text in SVG for accessibility and crisp resizing.
rcParams['svg.fonttype'] = 'none'

YEAR_PALETTE = ['#11543f', '#377e57', '#77a76c', '#b4cc88', '#d6e4ac']


def comparison_data(rows, available_years):
    """Keep year colors stable when the user narrows a year filter."""
    color_map = {year: YEAR_PALETTE[i % len(YEAR_PALETTE)] for i, year in enumerate(available_years)}
    years = sorted({row['year'] for row in rows})
    categories = sorted({row['category'] for row in rows})
    values = {(row['category'], row['year']): float(row['kg']) for row in rows}
    return {
        'years': [{'year':year, 'color':color_map[year]} for year in years],
        'categories': [
            {'name':category, 'values':[values.get((category,year)) for year in years]}
            for category in categories
        ],
    }


def render_comparison(data, study_code):
    figure = Figure(figsize=(11.5, 5.1), layout='constrained', facecolor='white')
    axis = figure.subplots()
    years, categories = data['years'], data['categories']
    if not years:
        axis.text(0.5, 0.5, 'No emission records match this selection.', ha='center', va='center', transform=axis.transAxes)
        axis.set_axis_off()
    else:
        count = len(years)
        bar_width = 0.76 / count
        for index, year in enumerate(years):
            offsets = [i - 0.38 + bar_width*(index+0.5) for i in range(len(categories))]
            heights = [(c['values'][index] or 0)/1000 for c in categories]
            axis.bar(offsets, heights, width=bar_width*0.88, color=year['color'],
                edgecolor='#49653d', linewidth=0.35, label=str(year['year']), zorder=3)
        labels = [c['name'].replace('Drug Manufacturing','Drug\nManufacturing').replace('Patient Travel','Patient\nTravel').replace('Sample Logistics','Sample\nLogistics') for c in categories]
        axis.set_xticks(range(len(categories)), labels)
        axis.set_ylabel('Emissions (t CO₂e)', color='#17312e', labelpad=12)
        axis.set_ylim(bottom=0)
        axis.yaxis.set_major_locator(MaxNLocator(nbins=5))
        axis.grid(axis='y', color='#e1e8e1', linewidth=0.8, zorder=0)
        axis.tick_params(axis='both', labelsize=11, colors='#344e43', length=0, pad=10)
        axis.spines[['top', 'right', 'left']].set_visible(False)
        axis.spines['bottom'].set_color('#cbd7cc')
        axis.set_title(f'{study_code} · emission categories by reporting year', loc='left',
            fontsize=14, color='#17312e', pad=55, fontweight='medium')
        axis.legend(loc='lower left', bbox_to_anchor=(0,1.015), ncol=min(count,5),
            frameon=False, fontsize=11, handlelength=1.1, handleheight=1.1, columnspacing=2)
    output = BytesIO()
    figure.savefig(output, format='svg', metadata={'Date':None, 'Description':f'{study_code}: emission categories grouped by reporting year. Values in tonnes CO2 equivalent.'})
    return output.getvalue()
