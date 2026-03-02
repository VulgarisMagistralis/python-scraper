import io
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.dates as mdates


def generate_plot(data: dict[str, list]):
    dates = [datetime.fromisoformat(d) for d in data["dates"]]
    prices = data["prices"]
    fig, ax = plt.subplots()
    ax.plot(dates, prices, marker="o")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d %H:%M"))
    ax.xaxis.set_major_locator(mdates.AutoDateLocator())
    fig.autofmt_xdate() 
    ax.set_title("Price History")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price")
    ax.grid(True)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()