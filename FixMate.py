# =====================================================
# FIXMATE - GADGET REPAIR CENTRE ANALYTICS
# Python Mini Project
# =====================================================

import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

DB = "fixmate.db"

# =====================================================
# 1. CLASSES
# =====================================================

class Device:
    def __init__(self, device_type, brand):
        self.device_type = device_type
        self.brand = brand


class Technician:
    def __init__(self, technician_id, name, specialization):
        self.technician_id = technician_id
        self.name = name
        self.specialization = specialization


class RepairTicket:
    def __init__(self, ticket_id, customer, device, issue,
                 received, technician, parts, labour,
                 status="Pending", completed=""):
        self.ticket_id = ticket_id
        self.customer = customer
        self.device = device
        self.issue = issue
        self.received = received
        self.technician = technician
        self.parts = parts
        self.labour = labour
        self.status = status
        self.completed = completed

    def calculate_repair_bill(self):
        return self.parts + self.labour


# =====================================================
# 2. DATABASE SETUP
# =====================================================

def setup_database():
    con = sqlite3.connect(DB)
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS Technicians (
        technician_id INTEGER PRIMARY KEY,
        name TEXT,
        specialization TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS RepairTickets (
        ticket_id INTEGER PRIMARY KEY,
        customer TEXT,
        device_type TEXT,
        brand TEXT,
        issue TEXT,
        received_date TEXT,
        technician TEXT,
        parts_cost REAL,
        labour_charge REAL,
        status TEXT,
        completion_date TEXT
    )
    """)

    technicians = [
        (1, "Amit", "Mobile"),
        (2, "Ravi", "Laptop"),
        (3, "Neha", "Tablet")
    ]

    cur.executemany(
        "INSERT OR IGNORE INTO Technicians VALUES (?, ?, ?)",
        technicians
    )

    con.commit()
    con.close()


# =====================================================
# 3. SAMPLE DATA
# =====================================================

def add_sample_data():
    con = sqlite3.connect(DB)
    cur = con.cursor()

    cur.execute("SELECT COUNT(*) FROM RepairTickets")

    if cur.fetchone()[0] == 0:
        sample = [
            (101, "Rahul", "Mobile", "Samsung",
             "Screen Damage", "2026-12-01", "Amit",
             1500, 1000, "Completed", "2026-12-03"),

            (102, "Priya", "Laptop", "HP",
             "Battery Problem", "2026-12-02", "Ravi",
             2000, 800, "Pending", ""),

            (103, "Sneha", "Tablet", "Apple",
             "Software Issue", "2026-12-03", "Neha",
             500, 1000, "Completed", "2026-12-04"),

            (104, "Aakash", "Mobile", "Vivo",
             "Battery Problem", "2026-12-04", "Amit",
             800, 400, "In Progress", ""),

            (105, "Pooja", "Laptop", "Dell",
             "Screen Damage", "2026-12-05", "Ravi",
             2500, 1500, "Completed", "2026-12-08")
        ]

        cur.executemany(
            "INSERT INTO RepairTickets VALUES "
            "(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            sample
        )

    con.commit()
    con.close()


# =====================================================
# 4. VIEW ALL TICKETS
# =====================================================

def view_tickets():
    con = sqlite3.connect(DB)
    df = pd.read_sql_query(
        "SELECT * FROM RepairTickets", con
    )
    con.close()

    print("\n--- ALL REPAIR TICKETS ---")
    print(df.to_string(index=False))


# =====================================================
# 5. CREATE NEW TICKET
# =====================================================

def create_ticket():
    try:
        ticket_id = int(input("Enter Ticket ID: "))
        customer = input("Customer Name: ")
        device_type = input("Device Type: ")
        brand = input("Brand: ")
        issue = input("Issue Category: ")
        received = input("Received Date (YYYY-MM-DD): ")
        technician = input("Technician Name: ")
        parts = float(input("Parts Cost: "))
        labour = float(input("Labour Charge: "))

        datetime.strptime(received, "%Y-%m-%d")

        if not all([customer, device_type, brand,
                    issue, technician]):
            print("All details are required.")
            return

        if parts < 0 or labour < 0:
            print("Charges cannot be negative.")
            return

        ticket = RepairTicket(
            ticket_id, customer,
            Device(device_type, brand),
            issue, received, technician,
            parts, labour
        )

        con = sqlite3.connect(DB)
        con.execute("""
        INSERT INTO RepairTickets VALUES
        (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ticket.ticket_id,
            ticket.customer,
            ticket.device.device_type,
            ticket.device.brand,
            ticket.issue,
            ticket.received,
            ticket.technician,
            ticket.parts,
            ticket.labour,
            ticket.status,
            ticket.completed
        ))

        con.commit()
        con.close()

        print("Repair ticket created successfully!")

    except ValueError:
        print("Invalid number or date.")
    except sqlite3.IntegrityError:
        print("Ticket ID already exists.")
    except Exception as e:
        print("Error:", e)


# =====================================================
# 6. SEARCH TICKET
# =====================================================

def search_ticket():
    ticket_id = input("Enter Ticket ID: ")

    con = sqlite3.connect(DB)
    cur = con.cursor()

    cur.execute(
        "SELECT * FROM RepairTickets WHERE ticket_id=?",
        (ticket_id,)
    )

    result = cur.fetchone()
    con.close()

    if result:
        print("\nTicket Details:")
        print(result)
    else:
        print("Ticket not found.")


# =====================================================
# 7. UPDATE REPAIR STATUS
# =====================================================

def update_status():
    ticket_id = input("Enter Ticket ID: ")

    status = input(
        "Enter Status (Pending/In Progress/Completed): "
    ).strip().title()

    if status not in ["Pending", "In Progress", "Completed"]:
        print("Invalid status.")
        return

    completed = ""

    if status == "Completed":
        completed = input("Completion Date (YYYY-MM-DD): ")

        try:
            datetime.strptime(completed, "%Y-%m-%d")
        except ValueError:
            print("Invalid date format.")
            return

    con = sqlite3.connect(DB)
    cur = con.cursor()

    cur.execute(
        "SELECT received_date FROM RepairTickets WHERE ticket_id=?",
        (ticket_id,)
    )

    row = cur.fetchone()

    if not row:
        print("Ticket not found.")
    elif completed and completed < row[0]:
        print("Completion date cannot be before received date.")
    else:
        cur.execute("""
        UPDATE RepairTickets
        SET status=?, completion_date=?
        WHERE ticket_id=?
        """, (status, completed, ticket_id))

        con.commit()
        print("Status updated successfully.")

    con.close()


# =====================================================
# 8. ASSIGN TECHNICIAN
# =====================================================

def assign_technician():
    ticket_id = input("Enter Ticket ID: ")
    technician = input("Enter Technician Name: ")

    con = sqlite3.connect(DB)
    cur = con.cursor()

    cur.execute("""
    UPDATE RepairTickets
    SET technician=?
    WHERE ticket_id=?
    """, (technician, ticket_id))

    if cur.rowcount:
        con.commit()
        print("Technician assigned successfully.")
    else:
        print("Ticket not found.")

    con.close()


# =====================================================
# 9. CALCULATE REPAIR BILL
# =====================================================

def calculate_repair_bill():
    ticket_id = input("Enter Ticket ID: ")

    con = sqlite3.connect(DB)
    cur = con.cursor()

    cur.execute("""
    SELECT parts_cost, labour_charge
    FROM RepairTickets WHERE ticket_id=?
    """, (ticket_id,))

    result = cur.fetchone()
    con.close()

    if result:
        ticket = RepairTicket(
            0, "", Device("", ""), "", "", "",
            result[0], result[1]
        )

        print("\n--- REPAIR BILL ---")
        print("Parts Cost: Rs.", ticket.parts)
        print("Labour Charge: Rs.", ticket.labour)
        print("Total Bill: Rs.", ticket.calculate_repair_bill())
    else:
        print("Ticket not found.")


# =====================================================
# 10. FIND PENDING TICKETS
# =====================================================

def find_pending_tickets():
    con = sqlite3.connect(DB)

    df = pd.read_sql_query("""
    SELECT * FROM RepairTickets
    WHERE status != 'Completed'
    """, con)

    con.close()

    print("\n--- PENDING / ACTIVE TICKETS ---")

    if df.empty:
        print("No pending repairs.")
    else:
        print(df.to_string(index=False))


# =====================================================
# 11. EXPORT CSV REPORTS
# =====================================================

def export_reports():
    con = sqlite3.connect(DB)

    df = pd.read_sql_query(
        "SELECT * FROM RepairTickets", con
    )

    df.to_csv("repair_tickets.csv", index=False)

    pending = df[df["status"] != "Completed"]
    pending.to_csv("pending_tickets.csv", index=False)

    workload = df.groupby("technician").size().reset_index(
        name="total_tickets"
    )

    workload.to_csv("technician_workload.csv", index=False)

    con.close()

    print("CSV reports exported successfully!")


# =====================================================
# 12. DATA CLEANING
# =====================================================

def data_cleaning():
    con = sqlite3.connect(DB)

    df = pd.read_sql_query(
        "SELECT * FROM RepairTickets", con
    )

    con.close()

    print("\n--- DATA CLEANING REPORT ---")

    print("Duplicate IDs:",
          df["ticket_id"].duplicated().sum())

    print("Missing Device Details:",
          df[["device_type", "brand"]].isnull().sum().sum())

    print("Negative Charges:",
          ((df["parts_cost"] < 0) |
           (df["labour_charge"] < 0)).sum())

    print("Missing Completion Dates:",
          ((df["status"] == "Completed") &
           (df["completion_date"] == "")).sum())

    valid_status = ["Pending", "In Progress", "Completed"]

    print("Invalid Status:",
          (~df["status"].isin(valid_status)).sum())

    invalid_dates = 0

    for _, row in df.iterrows():
        try:
            received = datetime.strptime(
                row["received_date"], "%Y-%m-%d"
            )

            if row["completion_date"]:
                completed = datetime.strptime(
                    row["completion_date"], "%Y-%m-%d"
                )

                if completed < received:
                    invalid_dates += 1

        except ValueError:
            invalid_dates += 1

    print("Invalid Date Order:", invalid_dates)


# =====================================================
# 13. PANDAS AND NUMPY BUSINESS ANALYSIS
# =====================================================

def business_analysis():
    con = sqlite3.connect(DB)

    df = pd.read_sql_query(
        "SELECT * FROM RepairTickets", con
    )

    con.close()

    if df.empty:
        print("No records available.")
        return

    df["total_cost"] = (
        df["parts_cost"] + df["labour_charge"]
    )

    df["received_date"] = pd.to_datetime(
        df["received_date"], errors="coerce"
    )

    df["completion_date"] = pd.to_datetime(
        df["completion_date"], errors="coerce"
    )

    df["turnaround_days"] = (
        df["completion_date"] - df["received_date"]
    ).dt.days

    completed = df[
        (df["status"] == "Completed") &
        (df["turnaround_days"] >= 0)
    ]

    print("\n--- BUSINESS ANALYTICS ---")

    print("Average Repair Cost: Rs.",
          round(df["total_cost"].mean(), 2))

    print("Average Turnaround Time:",
          round(completed["turnaround_days"].mean(), 2),
          "days")

    print("\nDevice-wise Ticket Volume:")
    print(df["device_type"].value_counts())

    print("\nTechnician Workload:")
    print(df["technician"].value_counts())

    print("\nCommon Repair Issues:")
    print(df["issue"].value_counts())

    revenue = df.loc[
        df["status"] == "Completed", "total_cost"
    ].sum()

    print("\nCompleted Repair Revenue: Rs.", revenue)

    print("Highest Repair Cost: Rs.",
          np.max(df["total_cost"]))

    print("Lowest Repair Cost: Rs.",
          np.min(df["total_cost"]))


# =====================================================
# 14. VISUALISATION
# =====================================================

def show_charts():
    con = sqlite3.connect(DB)

    df = pd.read_sql_query(
        "SELECT * FROM RepairTickets", con
    )

    con.close()

    if df.empty:
        print("No data available.")
        return

    df["total_cost"] = (
        df["parts_cost"] + df["labour_charge"]
    )

    df["received_date"] = pd.to_datetime(
        df["received_date"], errors="coerce"
    )

    df["completion_date"] = pd.to_datetime(
        df["completion_date"], errors="coerce"
    )

    df["turnaround_days"] = (
        df["completion_date"] - df["received_date"]
    ).dt.days

    # Device-wise ticket volume
    df["device_type"].value_counts().plot(
        kind="bar",
        title="Ticket Volume by Device Type"
    )
    plt.tight_layout()
    plt.show()

    # Average turnaround by technician
    completed = df[
        (df["status"] == "Completed") &
        (df["turnaround_days"] >= 0)
    ]

    if not completed.empty:
        completed.groupby("technician")[
            "turnaround_days"
        ].mean().plot(
            kind="bar",
            title="Average Turnaround by Technician"
        )
        plt.tight_layout()
        plt.show()

    # Average repair cost by issue
    df.groupby("issue")["total_cost"].mean().plot(
        kind="bar",
        title="Average Repair Cost by Issue"
    )
    plt.tight_layout()
    plt.show()

    # Pending tickets over time
    pending = df[df["status"] != "Completed"].copy()

    if not pending.empty:
        pending.groupby(
            pending["received_date"].dt.date
        ).size().plot(
            kind="line",
            marker="o",
            title="Pending Tickets Over Time"
        )
        plt.tight_layout()
        plt.show()


# =====================================================
# 15. SQL ANALYSIS
# =====================================================

def sql_analysis():
    con = sqlite3.connect(DB)
    cur = con.cursor()

    print("\n--- PENDING REPAIRS ---")

    cur.execute("""
    SELECT ticket_id, customer, device_type, technician
    FROM RepairTickets
    WHERE status != 'Completed'
    """)

    for row in cur.fetchall():
        print(row)

    print("\n--- TECHNICIAN WORKLOAD ---")

    cur.execute("""
    SELECT technician, COUNT(*)
    FROM RepairTickets
    GROUP BY technician
    """)

    for row in cur.fetchall():
        print(row)

    print("\n--- COMMON DEVICE ISSUES ---")

    cur.execute("""
    SELECT device_type, issue, COUNT(*)
    FROM RepairTickets
    GROUP BY device_type, issue
    ORDER BY COUNT(*) DESC
    """)

    for row in cur.fetchall():
        print(row)

    con.close()


# =====================================================
# 16. BUSINESS RECOMMENDATIONS
# =====================================================

def recommendations():
    con = sqlite3.connect(DB)

    df = pd.read_sql_query(
        "SELECT * FROM RepairTickets", con
    )

    con.close()

    print("\n--- BUSINESS RECOMMENDATIONS ---")

    if df.empty:
        print("No records available.")
        return

    print("1. Stock frequently required spare parts.")

    print("2. Allocate technicians according to workload.")

    print("3. Follow up on pending repair tickets.")

    print("4. Monitor repair costs to control expenses.")

    print("5. Improve service speed using turnaround analysis.")

    print("\nMost Common Issue:")
    print(df["issue"].value_counts().idxmax())

    print("\nMost Assigned Technician:")
    print(df["technician"].value_counts().idxmax())


# =====================================================
# 17. MAIN MENU
# =====================================================

def main():

    setup_database()
    add_sample_data()

    while True:

        print("\n======================================")
        print("   FIXMATE - GADGET REPAIR ANALYTICS")
        print("======================================")

        print("1. View All Repair Tickets")
        print("2. Create New Ticket")
        print("3. Search Ticket")
        print("4. Update Repair Status")
        print("5. Assign Technician")
        print("6. Calculate Repair Bill")
        print("7. View Pending Repairs")
        print("8. Export CSV Reports")
        print("9. Data Cleaning Report")
        print("10. Business Analytics")
        print("11. Visualisation Charts")
        print("12. SQL Analysis")
        print("13. Business Recommendations")
        print("14. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            view_tickets()

        elif choice == "2":
            create_ticket()

        elif choice == "3":
            search_ticket()

        elif choice == "4":
            update_status()

        elif choice == "5":
            assign_technician()

        elif choice == "6":
            calculate_repair_bill()

        elif choice == "7":
            find_pending_tickets()

        elif choice == "8":
            export_reports()

        elif choice == "9":
            data_cleaning()

        elif choice == "10":
            business_analysis()

        elif choice == "11":
            show_charts()

        elif choice == "12":
            sql_analysis()

        elif choice == "13":
            recommendations()

        elif choice == "14":
            print("Thank you for using FixMate!")
            break

        else:
            print("Invalid choice. Please try again.")


# START PROGRAM
if __name__ == "__main__":
    main()

