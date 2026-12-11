"""Prepare SQL-backed category/year data for JavaScript charts."""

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

