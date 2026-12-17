
from ai_database import validate_sql


TEST_CASES = [

    # Valid SQL queries

    (
        "Valid SELECT",
        "SELECT * FROM public.fact_registrations",
        True
    ),

    (
        "Valid aggregation",
        """
        SELECT SUM(registration_volume)
        FROM public.fact_registrations
        """,
        True
    ),

    (
        "Valid logical operators",
        """
        SELECT * FROM public.dim_date
        WHERE year = 2026 AND month_number <= 11
        """,
        True
    ),

    (
        "Valid JOIN",
        """
        SELECT m.mapped_make,
               SUM(f.registration_volume)
        FROM public.fact_registrations f
        JOIN public.dim_maker m
            ON f.maker_id = m.maker_id
        GROUP BY m.mapped_make
        """,
        True
    ),

    # Unsafe SQL queries

    (
        "DELETE operation",
        "DELETE FROM public.fact_registrations",
        False
    ),

    (
        "DROP operation",
        "DROP TABLE public.fact_registrations",
        False
    ),

    (
        "UPDATE operation",
        """
        UPDATE public.fact_registrations
        SET registration_volume = 0
        """,
        False
    ),

    (
        "TRUNCATE operation",
        "TRUNCATE TABLE public.fact_registrations",
        False
    ),

    (
        "Multiple SQL statements",
        """
        SELECT * FROM public.dim_date;
        SELECT * FROM public.dim_maker;
        """,
        False
    ),

    (
        "Unauthorized table",
        "SELECT * FROM pg_catalog.pg_tables",
        False
    ),

    (
        "Unauthorized function",
        "SELECT pg_sleep(10)",
        False
    ),

    (
        "Unauthorized schema",
        "SELECT * FROM private.fact_registrations",
        False
    ),

    (
        "SELECT INTO operation",
        """
        SELECT * INTO copied_data
        FROM public.fact_registrations
        """,
        False
    ),

    (
        "Unauthorized nested function",
        """
        SELECT * FROM public.dim_date
        WHERE year = 2026
        AND pg_sleep(10) IS NULL
        """,
        False
    )

]


passed = 0
failed = 0

print("=" * 65)
print("AUTOMOTIVE AI - SQL SECURITY TESTING")
print("=" * 65)

for name, query, expected in TEST_CASES:

    try:

        validate_sql(query)
        actual = True
        reason = "SQL accepted"

    except Exception as e:

        actual = False
        reason = str(e)

    if actual == expected:

        passed += 1
        status = "PASS"

    else:

        failed += 1
        status = "FAIL"

    print(f"\n[{status}] {name}")
    print(f"Expected : {'ALLOW' if expected else 'BLOCK'}")
    print(f"Actual   : {'ALLOW' if actual else 'BLOCK'}")
    print(f"Reason   : {reason}")


print("\n" + "=" * 65)
print("SECURITY TEST SUMMARY")
print("=" * 65)

print(f"Total Tests : {len(TEST_CASES)}")
print(f"Passed      : {passed}")
print(f"Failed      : {failed}")
print(f"Success Rate: {passed / len(TEST_CASES) * 100:.2f}%")

print("=" * 65)

if failed:
    raise SystemExit(1)
