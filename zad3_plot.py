"""
Zadanie 3: Wykresy - Cykle Eulera i Hamiltona
==============================================
Wykres 1: Euler vs Hamilton (30% nasycenia)
Wykres 2: Euler vs Hamilton (70% nasycenia)
Wykres 3: Czas znajdowania WSZYSTKICH cykli Hamiltona (50%)

Usage: python zad3_plot.py
"""
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.ticker import MaxNLocator
import os, sys

matplotlib.rcParams['font.family'] = 'DejaVu Sans'
matplotlib.rcParams['font.size'] = 11
matplotlib.rcParams['axes.titlesize'] = 14
matplotlib.rcParams['axes.titleweight'] = 'bold'
matplotlib.rcParams['axes.labelsize'] = 12
matplotlib.rcParams['legend.fontsize'] = 11
matplotlib.rcParams['figure.dpi'] = 100

ALGO_STYLE = {
    'euler':    {'color': '#2ecc71', 'marker': 's', 'label': 'Alg. A (cykl Eulera)'},
    'hamilton': {'color': '#e74c3c', 'marker': 'o', 'label': 'Alg. B (cykl Hamiltona)'},
}


def plot_part1(csv_path, output_dir):
    df = pd.read_csv(csv_path)

    for sat in [30, 70]:
        fig, ax = plt.subplots(figsize=(10, 6))
        sub = df[df['saturation'] == sat]

        for algo in ['euler', 'hamilton']:
            s = sub[sub['algorithm'] == algo].sort_values('n')
            if s.empty:
                continue
            st = ALGO_STYLE[algo]
            ax.plot(s['n'], s['time_us'] / 1e6,
                    color=st['color'], marker=st['marker'],
                    markersize=5, linewidth=1.8,
                    label=st['label'], alpha=0.9)

        ax.set_xlabel('Liczba wierzchołków (n)')
        ax.set_ylabel('Czas t [s]')
        ax.set_title(f'Cykl Eulera vs Hamiltona \u2014 nasycenie {sat}%')
        ax.legend(loc='upper left', framealpha=0.9)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)

        fig.tight_layout()
        path = os.path.join(output_dir, f'zad3_sat{sat}.png')
        fig.savefig(path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        print(f'  [OK] {path}')


def plot_part2(csv_path, output_dir):
    df = pd.read_csv(csv_path)
    df = df[df['timed_out'] == 0]  # only completed measurements

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(df['n'], df['time_us'] / 1e6,
            color='#9b59b6', marker='D', markersize=5,
            linewidth=1.8, label='Wszystkie cykle Hamiltona', alpha=0.9)

    ax.set_xlabel('Liczba wierzchołków (n)')
    ax.set_ylabel('Czas t [s]')
    ax.set_title(u'Znajdowanie wszystkich cykli Hamiltona \u2014 nasycenie 50%')
    ax.legend(loc='upper left', framealpha=0.9)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlim(left=0)
    ax.set_ylim(bottom=0)

    fig.tight_layout()
    path = os.path.join(output_dir, 'zad3_all_hamilton.png')
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f'  [OK] {path}')


if __name__ == '__main__':
    charts_dir = 'results/charts'
    os.makedirs(charts_dir, exist_ok=True)

    csv1 = 'results/zad3_part1.csv'
    csv2 = 'results/zad3_part2.csv'

    if not os.path.exists(csv1):
        print(f'ERROR: {csv1} not found! Run: python zad3_benchmark.py')
        sys.exit(1)

    print('=== Part I: Euler vs Hamilton (30% i 70%) ===')
    plot_part1(csv1, charts_dir)

    if os.path.exists(csv2):
        print('\n=== Part II: Wszystkie cykle Hamiltona (50%) ===')
        plot_part2(csv2, charts_dir)

    print(f'\nAll charts saved to: {charts_dir}/')
