def generate_sql(question, table):
    question = question.lower()

    if "count" in question:
        return f"SELECT COUNT(*) FROM {table}"

    elif "top" in question or "limit" in question:
        return f"SELECT * FROM {table} LIMIT 10"

    else:
        return f"SELECT * FROM {table} LIMIT 10"    