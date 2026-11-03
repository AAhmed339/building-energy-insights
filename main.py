"""Building Energy Insights | reproducible demo with SYNTHETIC data.
Run: python main.py
Requirements: pandas, numpy, matplotlib
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUT = ROOT / 'output'
SEED = 20261102
TARIFF_SAR_PER_KWH = 0.25  # Illustrative assumption, NOT an official utility tariff
HYPOTHETICAL_OFFHOURS_REDUCTION = 0.10

SITES = {
    'Administration Office': {'base': 13.5, 'cooling': 2.3, 'occupied': 19.0, 'start': 8, 'end': 17, 'weekend': False},
    'Service Center': {'base': 16.0, 'cooling': 2.9, 'occupied': 22.0, 'start': 8, 'end': 20, 'weekend': False},
    'Training Hub': {'base': 9.0, 'cooling': 1.8, 'occupied': 14.0, 'start': 9, 'end': 17, 'weekend': False},
    'Logistics Depot': {'base': 20.0, 'cooling': 2.2, 'occupied': 15.0, 'start': 6, 'end': 22, 'weekend': True},
}


def create_synthetic_data():
    """Generate 92 days of hourly simulated consumption, with seeded spikes."""
    rng = np.random.default_rng(SEED)
    hours = pd.date_range('2026-07-01', '2026-09-30 23:00:00', freq='h')
    frames = []
    for site, p in SITES.items():
        h = hours.hour.to_numpy()
        weekday = hours.dayofweek.to_numpy()  # Mon=0 ... Sun=6
        # Weekend in Saudi Arabia is Friday (4) and Saturday (5).
        is_weekend = np.isin(weekday, [4, 5])
        operating = (h >= p['start']) & (h < p['end']) & (p['weekend'] | ~is_weekend)
        seasonal = 1.7 * np.sin(np.arange(len(hours)) / 24 / 92 * np.pi)
        temp = 32 + 5.3 * np.sin((h - 8) * 2 * np.pi / 24) + seasonal + rng.normal(0, 0.8, len(hours))
        kwh = (p['base'] + p['cooling'] * np.maximum(temp - 27, 0)
               + p['occupied'] * operating.astype(float) + rng.normal(0, 2.2, len(hours)))
        kwh = np.maximum(kwh, 1.0)
        # Known injected spikes are for evaluating the detection logic only.
        injected = rng.random(len(hours)) < 0.009
        kwh[injected] *= rng.uniform(1.9, 2.55, injected.sum())
        frames.append(pd.DataFrame({
            'timestamp': hours, 'site': site, 'temperature_c_simulated': np.round(temp, 1),
            'is_weekend': is_weekend, 'is_operating_hour': operating,
            'energy_kwh': np.round(kwh, 2), 'simulated_spike': injected,
        }))
    return pd.concat(frames, ignore_index=True).sort_values(['timestamp', 'site']).reset_index(drop=True)


def analyse(df):
    d = df.copy()
    d['timestamp'] = pd.to_datetime(d['timestamp'])
    for col in ['is_weekend', 'is_operating_hour', 'simulated_spike']:
        d[col] = d[col].astype(str).str.lower().eq('true')
    d['hour'] = d['timestamp'].dt.hour
    d['month'] = d['timestamp'].dt.strftime('%Y-%m')
    d['day'] = d['timestamp'].dt.floor('D')
    # Rule-based high-load detection: relative to same site, hour and weekend status.
    # Deliberately does NOT use the simulated_spike ground-truth field.
    typical = d.groupby(['site', 'hour', 'is_weekend'])['energy_kwh'].transform('median')
    d['typical_kwh'] = typical
    d['anomaly_detected'] = (d['energy_kwh'] > typical * 1.65) & (d['energy_kwh'] > typical + 6)
    return d


def draw_dashboard(d, metrics):
    navy = '#172638'; gold = '#C39A50'; teal = '#397E84'; ink = '#263445'; muted = '#718093'
    bg = '#F7F8FA'; grid = '#E3E8EE'
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                         'axes.edgecolor': grid, 'axes.labelcolor': ink,
                         'xtick.color': muted, 'ytick.color': muted,
                         'figure.facecolor': bg, 'axes.facecolor': 'white'})
    fig = plt.figure(figsize=(16, 9), facecolor=bg)
    fig.text(.055, .958, 'BUILDING ENERGY  /  INSIGHTS', fontsize=21, weight='bold', color=navy)
    fig.text(.055, .926, 'Jul - Sep 2026  |  Four simulated facilities  |  Synthetic dataset', fontsize=10, color=muted)
    kpis = [
        ('TOTAL ENERGY', f"{metrics['total_kwh']:,.0f} kWh"),
        ('EST. COST*', f"SAR {metrics['estimated_cost_sar']:,.0f}"),
        ('OFF-HOURS SHARE', f"{metrics['offhours_pct']:.1f}%"),
        ('HIGH-LOAD FLAGS', f"{metrics['detected_count']:,}"),
    ]
    for i, (label, value) in enumerate(kpis):
        x = .055 + i * .232
        fig.text(x, .866, label, color=muted, fontsize=9, weight='bold')
        fig.text(x, .819, value, color=navy, fontsize=22, weight='bold')
    gs = fig.add_gridspec(2, 2, left=.055, right=.96, top=.75, bottom=.095, hspace=.36, wspace=.22)
    axes = [fig.add_subplot(gs[i, j]) for i in range(2) for j in range(2)]
    for ax in axes:
        for s in ax.spines.values(): s.set_visible(False)
        ax.grid(axis='y', color=grid, linewidth=.8)
        ax.set_axisbelow(True)
    monthly = d.pivot_table(index='month', columns='site', values='energy_kwh', aggfunc='sum').fillna(0)
    palette = [navy, teal, gold, '#9CAEB7']
    monthly.plot(kind='bar', stacked=True, ax=axes[0], color=palette, width=.55, legend=False)
    axes[0].set_title('Monthly consumption by facility', loc='left', fontsize=12, weight='bold', color=navy, pad=12)
    axes[0].set_xlabel(''); axes[0].set_ylabel('kWh'); axes[0].tick_params(axis='x', rotation=0)
    axes[0].yaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x/1000:,.0f}k'))
    axes[0].legend(title='', loc='upper left', fontsize=8, ncol=2, frameon=False)
    hourly = d.groupby(['hour', 'is_weekend'])['energy_kwh'].mean().unstack()
    axes[1].plot(hourly.index, hourly[False], color=navy, lw=2.6, label='Sun-Thu')
    axes[1].plot(hourly.index, hourly[True], color=gold, lw=2.6, label='Fri-Sat')
    axes[1].set_title('Average hourly usage', loc='left', fontsize=12, weight='bold', color=navy, pad=12)
    axes[1].set_xlabel('Hour of day'); axes[1].set_ylabel('kWh per site-hour')
    axes[1].set_xticks([0, 4, 8, 12, 16, 20, 23]); axes[1].legend(frameon=False, fontsize=9)
    off = d.groupby('site').apply(lambda x: 100*x.loc[~x['is_operating_hour'], 'energy_kwh'].sum()/x['energy_kwh'].sum(), include_groups=False).sort_values()
    axes[2].barh(off.index, off.values, color=[teal, '#8EA8B1', gold, navy])
    axes[2].set_title('Energy outside configured operating hours', loc='left', fontsize=12, weight='bold', color=navy, pad=12)
    axes[2].set_xlabel('Share of total consumption (%)'); axes[2].set_xlim(0, 100)
    for y, val in enumerate(off.values): axes[2].text(val + 1, y, f'{val:.1f}%', va='center', color=ink, fontsize=9)
    daily = d.groupby('day')['energy_kwh'].sum()
    axes[3].plot(daily.index, daily.values, color=teal, linewidth=1.7)
    flagged = d.loc[d['anomaly_detected']].groupby('day')['energy_kwh'].size()
    flagged_days = daily.index.intersection(flagged.index)
    axes[3].scatter(flagged_days, daily.loc[flagged_days], s=22, color=gold, zorder=4, label='Day with high-load flag')
    axes[3].set_title('Daily consumption and high-load flags', loc='left', fontsize=12, weight='bold', color=navy, pad=12)
    axes[3].set_xlabel(''); axes[3].set_ylabel('kWh / day')
    axes[3].legend(frameon=False, fontsize=8, loc='upper right')
    fig.text(.055, .037, '* Cost assumes SAR 0.25/kWh for demonstration only; not an official tariff. All readings are simulated.', color=muted, fontsize=9)
    path = OUT / 'energy_dashboard.png'
    fig.savefig(path, dpi=155, facecolor=bg, bbox_inches='tight')
    plt.close(fig)
    return path


def main():
    DATA.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    dataset = DATA / 'synthetic_energy_hourly.csv'
    if not dataset.exists():
        create_synthetic_data().to_csv(dataset, index=False)
    d = analyse(pd.read_csv(dataset))
    total = float(d['energy_kwh'].sum())
    offhours = float(d.loc[~d['is_operating_hour'], 'energy_kwh'].sum())
    detected = d['anomaly_detected']
    tp = int((detected & d['simulated_spike']).sum())
    metrics = {
        'records': len(d), 'days': int(d['day'].nunique()), 'sites': int(d['site'].nunique()),
        'total_kwh': total, 'estimated_cost_sar': total * TARIFF_SAR_PER_KWH,
        'offhours_kwh': offhours, 'offhours_pct': offhours / total * 100,
        'hypothetical_saving_kwh': offhours * HYPOTHETICAL_OFFHOURS_REDUCTION,
        'hypothetical_saving_sar': offhours * HYPOTHETICAL_OFFHOURS_REDUCTION * TARIFF_SAR_PER_KWH,
        'detected_count': int(detected.sum()), 'injected_count': int(d['simulated_spike'].sum()),
        'true_positive_count': tp, 'precision_pct': tp / max(1, int(detected.sum())) * 100,
        'recall_pct': tp / max(1, int(d['simulated_spike'].sum())) * 100,
    }
    by_site = d.groupby('site').agg(total_kwh=('energy_kwh','sum'), flagged_hours=('anomaly_detected','sum')).reset_index()
    by_site['offhours_kwh'] = by_site['site'].map(d.loc[~d['is_operating_hour']].groupby('site')['energy_kwh'].sum())
    by_site['offhours_share_pct'] = 100 * by_site['offhours_kwh'] / by_site['total_kwh']
    by_site.round(2).to_csv(OUT / 'site_summary.csv', index=False)
    d.loc[detected, ['timestamp','site','energy_kwh','typical_kwh','simulated_spike']].to_csv(OUT / 'high_load_flags.csv', index=False)
    draw_dashboard(d, metrics)
    report = f"""# Building Energy Insights — Verified run\n\n**Data:** Synthetic, deterministic (seed {SEED}); NOT measured utility data.\n**Period:** 2026-07-01 to 2026-09-30 inclusive, hourly. Saudi weekend Fri–Sat.\n\n| Metric | Result |\n|---|---:|\n| Hourly records | {metrics['records']:,} |\n| Facilities | {metrics['sites']} |\n| Days | {metrics['days']} |\n| Total energy | {total:,.2f} kWh |\n| Illustrative cost (SAR 0.25/kWh) | {metrics['estimated_cost_sar']:,.2f} SAR |\n| Off-hours consumption | {offhours:,.2f} kWh ({metrics['offhours_pct']:.2f}%) |\n| Hypothetical 10% reduction in off-hours consumption | {metrics['hypothetical_saving_kwh']:,.2f} kWh |\n| Hypothetical cost saving under stated tariff | {metrics['hypothetical_saving_sar']:,.2f} SAR |\n| Detected high-load hours | {metrics['detected_count']} |\n| Injected simulated spikes | {metrics['injected_count']} |\n| Correctly detected injected spikes | {tp} |\n| Precision vs injected spikes | {metrics['precision_pct']:.1f}% |\n| Recall vs injected spikes | {metrics['recall_pct']:.1f}% |\n\n**Important:** Off-hours consumption is not automatically waste. Site operating schedules are simulated assumptions; equipment and cooling may be needed when a site is closed. Savings are hypothetical, not measured or guaranteed. High-load flags are heuristic indicators for review, not confirmed faults.\n\n**Rule:** Flag if hourly consumption is more than 1.65× the median for the same facility, hour and weekend status, AND more than 6 kWh above that median. Ground-truth simulated spikes are never used to compute the flags.\n\n**Outputs:** `energy_dashboard.png`, `site_summary.csv`, `high_load_flags.csv`.\n"""
    (OUT / 'results_report.md').write_text(report, encoding='utf-8')
    print(report)

if __name__ == '__main__':
    main()
