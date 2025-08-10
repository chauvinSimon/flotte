import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "monospace"
plt.rcParams['mathtext.default'] = 'rm'
plt.rcParams['mathtext.fontset'] = 'cm'  # "stix

def add_watermark(fig, x=0.85, y=0.945):
    fig.text(
        x=x,
        y=y,
        s="©SimonCHAUVIN",
        transform=fig.transFigure,
        fontsize=16,
        color="grey",
        ha="center",
        va="center",
        alpha=0.7,
    )
