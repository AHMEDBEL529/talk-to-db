import os

from langchain.prompts import PromptTemplate
from langchain_openai import AzureChatOpenAI
import mysql.connector
from mysql.connector import Error
import pandas as pd


def get_llm() -> AzureChatOpenAI:
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    if not api_key or not endpoint:
        raise RuntimeError(
            "AZURE_OPENAI_API_KEY and AZURE_OPENAI_ENDPOINT environment variables must be set."
        )
    return AzureChatOpenAI(
        azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2023-06-01-preview"),
        temperature=0,
        max_tokens=None,
        timeout=None,
        max_retries=2,
    )


def connect_to_db():
    db_host = os.getenv("DB_HOST")
    db_password = os.getenv("DB_PASSWORD")
    if not db_host or not db_password:
        raise RuntimeError("DB_HOST and DB_PASSWORD environment variables must be set.")

    try:
        connection = mysql.connector.connect(
            host=db_host,
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "admin"),
            password=db_password,
            database=os.getenv("DB_NAME", "employees"),
        )
        if connection.is_connected():
            return connection
    except Error as exc:
        print("Error while connecting to MySQL:", exc)
    return None


def get_schema(connection) -> dict:
    schema_info = {}
    cursor = connection.cursor()
    try:
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        for (table_name,) in tables:
            cursor.execute(f"DESCRIBE `{table_name}`")
            schema_info[table_name] = cursor.fetchall()
    finally:
        cursor.close()
    return schema_info


def generate_sql_query(natural_language_query: str, schema: dict, llm: AzureChatOpenAI) -> str:
    schema_description = "\n".join(
        [
            f"Table '{table}':\n"
            + "\n".join([f"- {col[0]} {col[1]}" for col in columns])
            for table, columns in schema.items()
        ]
    )

    prompt = PromptTemplate(
        input_variables=["schema", "query"],
        template=(
            "{schema}\n\n"
            "Convert the following natural language query to a MySQL SQL query with "
            "clear output column aliases. Return only the raw SQL query without explanation:\n"
            "{query}"
        ),
    )
    response = (prompt | llm).invoke(
        {"schema": schema_description, "query": natural_language_query}
    )
    return response.content.replace("```sql", "").replace("```", "").strip()


def execute_query(connection, query: str):
    cursor = connection.cursor()
    try:
        cursor.execute(query)
        if query.strip().lower().startswith("select"):
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            return columns, rows
        connection.commit()
        return [], []
    except Error as exc:
        print("Error executing query:", exc)
        return [], []
    finally:
        cursor.close()


def query_database(natural_language_query: str):
    llm = get_llm()
    connection = connect_to_db()
    if not connection:
        return [], []

    try:
        schema = get_schema(connection)
        sql_query = generate_sql_query(natural_language_query, schema, llm)

        print("\n=================================\nGenerated SQL Query:\n=================================")
        print(sql_query)

        columns, results = execute_query(connection, sql_query)
        print("\n=================================\nQuery Results:\n=================================")
        return columns, results
    finally:
        connection.close()


def main() -> None:
    natural_language_query = input("Enter your query: ")
    columns, results = query_database(natural_language_query)

    if results:
        df = pd.DataFrame(results, columns=columns)
        print(df)
    else:
        print("\n=================================\nNo results returned or query execution failed.\n=================================")


if __name__ == "__main__":
    main()
