"""
Setup script for the sample 'company_db' MySQL database.
Creates tables and populates them with realistic sample data.

Usage:
    python setup_sample_db.py
    python setup_sample_db.py --host localhost --user root --password secret --database company_db
"""

import argparse
import sys

import pymysql


def get_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create and populate the sample company_db database."
    )
    parser.add_argument("--host", default="localhost", help="MySQL host (default: localhost)")
    parser.add_argument("--user", default="root", help="MySQL user (default: root)")
    parser.add_argument("--password", default="", help="MySQL password (default: empty)")
    parser.add_argument("--database", default="company_db", help="Database name (default: company_db)")
    parser.add_argument("--port", type=int, default=3306, help="MySQL port (default: 3306)")
    return parser.parse_args()


# ---------------------------------------------------------------------------
# DDL
# ---------------------------------------------------------------------------

CREATE_DATABASE = "CREATE DATABASE IF NOT EXISTS `{db}` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

TABLES = {
    "departments": """
        CREATE TABLE IF NOT EXISTS `departments` (
            `id`       INT AUTO_INCREMENT PRIMARY KEY,
            `name`     VARCHAR(100) NOT NULL UNIQUE,
            `location` VARCHAR(100) NOT NULL,
            `budget`   DECIMAL(15, 2) NOT NULL DEFAULT 0.00
        ) ENGINE=InnoDB;
    """,
    "employees": """
        CREATE TABLE IF NOT EXISTS `employees` (
            `id`             INT AUTO_INCREMENT PRIMARY KEY,
            `first_name`     VARCHAR(50)  NOT NULL,
            `last_name`      VARCHAR(50)  NOT NULL,
            `email`          VARCHAR(120) NOT NULL UNIQUE,
            `department_id`  INT,
            `hire_date`      DATE NOT NULL,
            `salary`         DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
            `is_active`      BOOLEAN NOT NULL DEFAULT TRUE,
            FOREIGN KEY (`department_id`) REFERENCES `departments`(`id`)
                ON DELETE SET NULL ON UPDATE CASCADE
        ) ENGINE=InnoDB;
    """,
    "projects": """
        CREATE TABLE IF NOT EXISTS `projects` (
            `id`             INT AUTO_INCREMENT PRIMARY KEY,
            `name`           VARCHAR(150) NOT NULL,
            `department_id`  INT,
            `start_date`     DATE NOT NULL,
            `end_date`       DATE,
            `budget`         DECIMAL(15, 2) NOT NULL DEFAULT 0.00,
            `status`         ENUM('planning', 'active', 'completed', 'on_hold') NOT NULL DEFAULT 'planning',
            FOREIGN KEY (`department_id`) REFERENCES `departments`(`id`)
                ON DELETE SET NULL ON UPDATE CASCADE
        ) ENGINE=InnoDB;
    """,
    "salaries": """
        CREATE TABLE IF NOT EXISTS `salaries` (
            `id`             INT AUTO_INCREMENT PRIMARY KEY,
            `employee_id`    INT NOT NULL,
            `amount`         DECIMAL(12, 2) NOT NULL,
            `effective_date` DATE NOT NULL,
            `end_date`       DATE,
            FOREIGN KEY (`employee_id`) REFERENCES `employees`(`id`)
                ON DELETE CASCADE ON UPDATE CASCADE
        ) ENGINE=InnoDB;
    """,
}

# ---------------------------------------------------------------------------
# Sample data
# ---------------------------------------------------------------------------

DEPARTMENTS = [
    ("Engineering", "San Francisco", 2500000.00),
    ("Marketing", "New York", 1200000.00),
    ("Sales", "Chicago", 1800000.00),
    ("Human Resources", "San Francisco", 800000.00),
    ("Finance", "New York", 950000.00),
    ("Product", "San Francisco", 1600000.00),
    ("Customer Support", "Austin", 700000.00),
]

EMPLOYEES = [
    ("Alice", "Johnson", "alice.johnson@company.com", 1, "2019-03-15", 135000.00, True),
    ("Bob", "Smith", "bob.smith@company.com", 1, "2020-07-22", 128000.00, True),
    ("Carol", "Williams", "carol.williams@company.com", 2, "2018-11-01", 95000.00, True),
    ("David", "Brown", "david.brown@company.com", 3, "2021-01-10", 88000.00, True),
    ("Eve", "Davis", "eve.davis@company.com", 1, "2022-05-18", 142000.00, True),
    ("Frank", "Miller", "frank.miller@company.com", 4, "2017-09-30", 78000.00, True),
    ("Grace", "Wilson", "grace.wilson@company.com", 5, "2019-06-12", 105000.00, True),
    ("Henry", "Moore", "henry.moore@company.com", 3, "2020-02-28", 92000.00, True),
    ("Ivy", "Taylor", "ivy.taylor@company.com", 6, "2021-08-05", 118000.00, True),
    ("Jack", "Anderson", "jack.anderson@company.com", 1, "2023-01-09", 125000.00, True),
    ("Karen", "Thomas", "karen.thomas@company.com", 2, "2022-11-14", 89000.00, True),
    ("Leo", "Jackson", "leo.jackson@company.com", 7, "2020-04-20", 72000.00, True),
    ("Mia", "White", "mia.white@company.com", 5, "2018-12-03", 110000.00, True),
    ("Nathan", "Harris", "nathan.harris@company.com", 3, "2023-06-25", 85000.00, True),
    ("Olivia", "Martin", "olivia.martin@company.com", 6, "2019-10-07", 122000.00, True),
    ("Paul", "Garcia", "paul.garcia@company.com", 1, "2021-03-14", 131000.00, True),
    ("Quinn", "Martinez", "quinn.martinez@company.com", 4, "2022-09-01", 82000.00, True),
    ("Rachel", "Robinson", "rachel.robinson@company.com", 2, "2020-12-11", 97000.00, False),
    ("Sam", "Clark", "sam.clark@company.com", 7, "2023-04-18", 68000.00, True),
    ("Tina", "Rodriguez", "tina.rodriguez@company.com", 5, "2021-07-22", 101000.00, True),
]

PROJECTS = [
    ("AI Chatbot Platform", 1, "2024-01-15", "2024-12-31", 500000.00, "active"),
    ("Brand Refresh Campaign", 2, "2024-03-01", "2024-09-30", 250000.00, "active"),
    ("CRM System Upgrade", 3, "2023-06-01", "2024-03-31", 350000.00, "completed"),
    ("Employee Wellness Program", 4, "2024-02-01", None, 120000.00, "active"),
    ("Financial Dashboard", 5, "2024-04-01", "2025-01-31", 180000.00, "planning"),
    ("Mobile App v2.0", 6, "2023-09-15", "2024-06-30", 420000.00, "completed"),
    ("Customer Portal Redesign", 7, "2024-05-01", "2025-03-31", 280000.00, "active"),
    ("Data Pipeline Migration", 1, "2024-06-01", None, 600000.00, "planning"),
    ("Social Media Analytics", 2, "2023-11-01", "2024-05-31", 150000.00, "completed"),
    ("Sales Automation Tool", 3, "2024-07-01", "2025-06-30", 310000.00, "planning"),
    ("Cloud Infrastructure Move", 1, "2023-01-01", "2023-12-31", 800000.00, "completed"),
    ("Onboarding Revamp", 4, "2024-08-01", None, 90000.00, "on_hold"),
    ("Quarterly Reporting System", 5, "2024-01-01", "2024-06-30", 75000.00, "completed"),
    ("Product Analytics Suite", 6, "2024-09-01", "2025-08-31", 350000.00, "active"),
    ("Support Ticketing System", 7, "2024-02-15", "2024-11-30", 200000.00, "active"),
]

SALARIES = [
    (1, 120000.00, "2019-03-15", "2021-03-14"),
    (1, 130000.00, "2021-03-15", "2023-03-14"),
    (1, 135000.00, "2023-03-15", None),
    (2, 115000.00, "2020-07-22", "2022-07-21"),
    (2, 128000.00, "2022-07-22", None),
    (3, 85000.00, "2018-11-01", "2020-10-31"),
    (3, 90000.00, "2020-11-01", "2022-10-31"),
    (3, 95000.00, "2022-11-01", None),
    (4, 82000.00, "2021-01-10", "2023-01-09"),
    (4, 88000.00, "2023-01-10", None),
    (5, 130000.00, "2022-05-18", "2024-05-17"),
    (5, 142000.00, "2024-05-18", None),
    (6, 70000.00, "2017-09-30", "2019-09-29"),
    (6, 75000.00, "2019-09-30", "2021-09-29"),
    (6, 78000.00, "2021-09-30", None),
    (7, 95000.00, "2019-06-12", "2021-06-11"),
    (7, 105000.00, "2021-06-12", None),
    (8, 88000.00, "2020-02-28", "2022-02-27"),
    (8, 92000.00, "2022-02-28", None),
    (9, 110000.00, "2021-08-05", "2023-08-04"),
    (9, 118000.00, "2023-08-05", None),
    (10, 125000.00, "2023-01-09", None),
]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    args = get_args()

    print(f"🔌 Connecting to MySQL at {args.host}:{args.port}...")

    try:
        conn = pymysql.connect(
            host=args.host,
            user=args.user,
            password=args.password,
            port=args.port,
            charset="utf8mb4",
        )
    except pymysql.MySQLError as exc:
        print(f"❌ Connection failed: {exc}")
        sys.exit(1)

    cursor = conn.cursor()

    # Create database
    print(f"📦 Creating database '{args.database}'...")
    cursor.execute(CREATE_DATABASE.format(db=args.database))
    cursor.execute(f"USE `{args.database}`")

    # Create tables in order (respects FK dependencies)
    for table_name in ["departments", "employees", "projects", "salaries"]:
        print(f"  📋 Creating table '{table_name}'...")
        cursor.execute(TABLES[table_name])

    # Insert data
    print("📥 Inserting sample data...")

    print(f"  ✅ departments: {len(DEPARTMENTS)} rows")
    cursor.executemany(
        "INSERT IGNORE INTO `departments` (`name`, `location`, `budget`) VALUES (%s, %s, %s)",
        DEPARTMENTS,
    )

    print(f"  ✅ employees: {len(EMPLOYEES)} rows")
    cursor.executemany(
        "INSERT IGNORE INTO `employees` "
        "(`first_name`, `last_name`, `email`, `department_id`, `hire_date`, `salary`, `is_active`) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        EMPLOYEES,
    )

    print(f"  ✅ projects: {len(PROJECTS)} rows")
    cursor.executemany(
        "INSERT IGNORE INTO `projects` "
        "(`name`, `department_id`, `start_date`, `end_date`, `budget`, `status`) "
        "VALUES (%s, %s, %s, %s, %s, %s)",
        PROJECTS,
    )

    print(f"  ✅ salaries: {len(SALARIES)} rows")
    cursor.executemany(
        "INSERT IGNORE INTO `salaries` "
        "(`employee_id`, `amount`, `effective_date`, `end_date`) "
        "VALUES (%s, %s, %s, %s)",
        SALARIES,
    )

    conn.commit()
    cursor.close()
    conn.close()

    print("\n🎉 Sample database setup complete!")
    print(f"   Database : {args.database}")
    print(f"   Tables   : departments, employees, projects, salaries")
    print(f"   Total    : {len(DEPARTMENTS) + len(EMPLOYEES) + len(PROJECTS) + len(SALARIES)} rows inserted")


if __name__ == "__main__":
    main()
