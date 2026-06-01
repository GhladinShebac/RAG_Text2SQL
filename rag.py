def find_relevant_table(question, schema):
    question = question.lower()

    for table, cols in schema.items():
        if table.lower() in question:
            return table

        for col in cols:
            if col.lower() in question:
                return table

    return list(schema.keys())[0]  # fallback