"""Export the orders table from the sqlite database to a CSV file."""
import argparse
import csv
import sqlite3


def export(db_path, out_path):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute("SELECT id, customer, total, updated_at FROM orders ORDER BY id")
        with open(out_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([col[0] for col in cur.description])
            n = 0
            for row in cur:
                writer.writerow(row)
                n += 1
    finally:
        conn.close()
    return n


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="data/orders.db")
    parser.add_argument("--out", default="exports/orders.csv")
    args = parser.parse_args(argv)
    n = export(args.db, args.out)
    print(f"exported {n} rows to {args.out}")


if __name__ == "__main__":
    main()
