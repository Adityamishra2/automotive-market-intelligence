
from pathlib import Path
from dotenv import dotenv_values
from sqlalchemy import create_engine, URL, text
import pandas as pd
import sqlglot
from sqlglot import exp


# ==========================================
# DATABASE CONNECTION
# ==========================================

config = dotenv_values(
    Path(__file__).parent / 'sql.env'
)

engine = create_engine(
    URL.create(
        'postgresql+psycopg2',
        username=config['AI_DB_USER'],
        password=config['AI_DB_PASSWORD'],
        host=config['AI_DB_HOST'],
        port=int(config['AI_DB_PORT']),
        database=config['AI_DB_NAME']
    ),
    pool_pre_ping=True,
    connect_args={'connect_timeout': 5}
)


# ==========================================
# ALLOWED TABLES
# ==========================================

TABLES = {
    'fact_registrations',
    'dim_date',
    'dim_maker',
    'dim_fuel'
}


# ==========================================
# ALLOWED SQL FUNCTIONS
# ==========================================

FUNCTIONS = {
    'SUM',
    'COUNT',
    'AVG',
    'MIN',
    'MAX',
    'ROUND',
    'COALESCE',
    'NULLIF',
    'CASE',
    'IF',
    'CAST',
    'MAKE_DATE',
    'DATE_TRUNC',
    'EXTRACT',
    'LOWER',
    'UPPER',
    'ABS',
    'LAG',
    'LEAD',
    'RANK',
    'DENSE_RANK',
    'ROW_NUMBER',
    'TRIM',
    'TO_CHAR',
    'GREATEST',
    'LEAST'
}


# ==========================================
# ALLOWED LOGICAL OPERATORS
# ==========================================

LOGICAL_OPERATORS = (
    exp.And,
    exp.Or,
    exp.Not
)


# ==========================================
# SQL SECURITY VALIDATION
# ==========================================

def validate_sql(query):

    statements = sqlglot.parse(
        query,
        read='postgres'
    )

    # Allow only one SELECT statement

    if (
        len(statements) != 1
        or not isinstance(statements[0], exp.Select)
    ):
        raise ValueError(
            'Only one SELECT is allowed'
        )

    stmt = statements[0]

    for node in stmt.walk():

        # Block unsafe SQL operations

        if isinstance(
            node,
            (
                exp.DDL,
                exp.DML,
                exp.Command,
                exp.Into,
                exp.Lock
            )
        ):
            raise ValueError('Unsafe operation')

        # Validate database tables

        if isinstance(node, exp.Table):

            if (
                not isinstance(node.this, exp.Identifier)
                or node.name not in TABLES
                or node.db not in ('', 'public')
                or node.catalog
            ):
                raise ValueError(
                    'Table not allowed: ' + node.name
                )

        # Allow standard logical operators
        # SQLGlot may classify AND and OR as Func.

        if isinstance(node, LOGICAL_OPERATORS):
            continue

        # Validate SQL functions

        if isinstance(node, exp.Func):

            name = (
                node.name.upper()
                if isinstance(node, exp.Anonymous)
                else node.sql_name().upper()
            )

            if (
                name not in FUNCTIONS
                or isinstance(node.parent, exp.Dot)
            ):
                raise ValueError(
                    'Function not allowed: ' + name
                )

    return stmt.sql(dialect='postgres')


# ==========================================
# DATABASE QUERY EXECUTION
# ==========================================

def execute_query(query, params=None, *, local=False):

    # local=True is reserved for application-owned
    # SQL templates, never AI-generated SQL.

    sql = query if local else validate_sql(query)

    with engine.begin() as conn:

        # Enforce read-only transactions

        conn.execute(
            text('SET TRANSACTION READ ONLY')
        )

        # Prevent long-running database queries

        conn.execute(
            text("SET LOCAL statement_timeout = '10s'")
        )

        # Restrict schema search path

        conn.execute(
            text(
                'SET LOCAL search_path = pg_catalog, public'
            )
        )

        # Execute SQL with parameter binding

        df = pd.read_sql(
            text(
                f'SELECT * FROM ({sql}) '
                f'AS result LIMIT 1001'
            ),
            conn,
            params=params or {}
        )

    # Restrict maximum returned rows

    truncated = len(df) > 1000

    df = df.head(1000).copy()

    df.attrs['truncated'] = truncated

    return df
