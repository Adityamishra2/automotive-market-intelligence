import re
from functools import lru_cache
from ai_database import execute_query

BASE = """ FROM public.fact_registrations f
JOIN public.dim_date d ON f.date_id=d.date_id
JOIN public.dim_maker m ON f.maker_id=m.maker_id
JOIN public.dim_fuel fu ON f.fuel_id=fu.fuel_id"""
V = 'SUM(f.registration_volume)'

@lru_cache(maxsize=1)
def master_data():
    return [execute_query(f'SELECT DISTINCT {col} FROM public.{table} WHERE {col} IS NOT NULL', local=True)[col].tolist() for table,col in [('dim_maker','mapped_make'),('dim_fuel','fuel_type')]]

def norm(s):
    return ' '.join(s.upper().strip().rstrip('?.!').split())


# ============================================================
# EXTENDED LOCAL SQL ENGINE
# Metadata, Advanced Analytics and Business Questions
# ============================================================

from calendar import month_name, month_abbr

# Preserve existing working functions


MONTHS = {}

for i in range(1, 13):
    MONTHS[month_name[i].upper()] = i
    MONTHS[month_abbr[i].upper()] = i


# ============================================================
# METADATA DISCOVERY
# ============================================================

METADATA_QUERIES = {
    "fuel_count": """
        SELECT COUNT(DISTINCT fuel_type) AS total_fuel_types
        FROM public.dim_fuel
    """,

    "fuel_names": """
        SELECT DISTINCT fuel_type
        FROM public.dim_fuel
        WHERE fuel_type IS NOT NULL
        ORDER BY fuel_type
    """,

    "maker_count": """
        SELECT COUNT(DISTINCT mapped_make)
            AS total_manufacturers
        FROM public.dim_maker
    """,

    "maker_names": """
        SELECT DISTINCT mapped_make AS manufacturer
        FROM public.dim_maker
        WHERE mapped_make IS NOT NULL
        ORDER BY manufacturer
    """,

    "original_maker_count": """
        SELECT COUNT(DISTINCT original_maker)
            AS total_original_manufacturers
        FROM public.dim_maker
    """,

    "available_years": """
        SELECT DISTINCT d.year
        FROM public.fact_registrations f
        JOIN public.dim_date d
            ON f.date_id = d.date_id
        ORDER BY d.year
    """,

    "latest_month": """
        SELECT MAX(
            MAKE_DATE(d.year, d.month_number, 1)
        ) AS latest_available_month
        FROM public.fact_registrations f
        JOIN public.dim_date d
            ON f.date_id = d.date_id
    """,

    "coverage": """
        SELECT
            MIN(MAKE_DATE(d.year, d.month_number, 1))
                AS start_period,
            MAX(MAKE_DATE(d.year, d.month_number, 1))
                AS end_period,
            COUNT(DISTINCT
                MAKE_DATE(d.year, d.month_number, 1)
            ) AS available_months
        FROM public.fact_registrations f
        JOIN public.dim_date d
            ON f.date_id = d.date_id
    """,

    "row_count": """
        SELECT COUNT(*) AS database_rows
        FROM public.fact_registrations
    """,

    "dataset_summary": """
        SELECT
            COUNT(*) AS database_rows,
            SUM(f.registration_volume)
                AS total_registrations,
            COUNT(DISTINCT m.mapped_make)
                AS total_manufacturers,
            COUNT(DISTINCT fu.fuel_type)
                AS total_fuel_types,
            MIN(MAKE_DATE(d.year, d.month_number, 1))
                AS start_period,
            MAX(MAKE_DATE(d.year, d.month_number, 1))
                AS end_period
    """ + BASE
}


METADATA_PATTERNS = {
    "fuel_count": [
        r"HOW MANY FUELS? ARE THERE",
        r"HOW MANY FUEL TYPES ARE THERE",
        r"HOW MANY FUEL TYPES",
        r"NUMBER OF FUEL TYPES",
        r"COUNT (?:OF )?FUEL TYPES",
        r"TOTAL FUEL TYPES"
    ],

    "fuel_names": [
        r"FUEL NAMES?",
        r"FUELS?",
        r"FUEL TYPES",
        r"LIST (?:ALL )?FUELS?",
        r"LIST (?:ALL )?FUEL (?:TYPES|NAMES)",
        r"WHAT ARE (?:THE )?FUEL (?:TYPES|NAMES)",
        r"SHOW (?:ME )?(?:ALL )?FUEL (?:TYPES|NAMES)"
    ],

    "maker_count": [
        r"HOW MANY MANUFACTURERS(?: ARE THERE)?",
        r"HOW MANY MAKES(?: ARE THERE)?",
        r"HOW MANY BRANDS(?: ARE THERE)?",
        r"TOTAL MANUFACTURERS",
        r"NUMBER OF MANUFACTURERS"
    ],

    "maker_names": [
        r"MANUFACTURER NAMES?",
        r"MAKER NAMES?",
        r"LIST (?:ALL )?MANUFACTURERS",
        r"LIST (?:ALL )?MAKES",
        r"SHOW (?:ME )?(?:ALL )?MANUFACTURERS",
        r"WHAT ARE (?:THE )?MANUFACTURER NAMES"
    ],

    "original_maker_count": [
        r"HOW MANY ORIGINAL MANUFACTURERS",
        r"COUNT ORIGINAL MANUFACTURERS"
    ],

    "available_years": [
        r"WHAT YEARS ARE AVAILABLE",
        r"AVAILABLE YEARS",
        r"LIST (?:ALL )?YEARS",
        r"WHICH YEARS ARE AVAILABLE"
    ],

    "latest_month": [
        r"WHAT IS THE LATEST AVAILABLE MONTH",
        r"LATEST AVAILABLE MONTH",
        r"LATEST MONTH",
        r"LAST AVAILABLE MONTH"
    ],

    "coverage": [
        r"WHAT IS THE DATA COVERAGE",
        r"DATA COVERAGE",
        r"DATASET COVERAGE",
        r"AVAILABLE DATA PERIOD",
        r"WHAT IS THE DATA PERIOD"
    ],

    "row_count": [
        r"HOW MANY DATABASE ROWS ARE THERE",
        r"HOW MANY RECORDS ARE THERE",
        r"TOTAL DATABASE ROWS",
        r"TOTAL RECORDS",
        r"COUNT RECORDS"
    ],

    "dataset_summary": [
        r"DATASET SUMMARY",
        r"DATABASE SUMMARY",
        r"SHOW DATASET SUMMARY",
        r"SHOW DATABASE SUMMARY"
    ]
}


# ============================================================
# FILTER EXTRACTION
# ============================================================

def extract_filters(question):

    q = norm(question)
    q = q.replace(", ", " ")

    makers, fuels = master_data()

    found_makers = []
    found_fuels = []

    for values, output in [
        (makers, found_makers),
        (fuels, found_fuels)
    ]:
        for value in sorted(
            values,
            key=lambda x: len(str(x)),
            reverse=True
        ):
            pattern = (
                r"(?<!\w)"
                + re.escape(norm(str(value)))
                + r"(?!\w)"
            )

            if re.search(pattern, q):
                output.append(value)
                q = re.sub(pattern, " ", q)

    years = [
        int(y)
        for y in re.findall(r"\b20\d{2}\b", q)
    ]

    if any(y < 2023 or y > 2026 for y in years):
        return None, q

    if len(found_fuels) > 1:
        return None, q

    q = re.sub(r"\b20\d{2}\b", " ", q)

    months = []

    for name, number in sorted(
        MONTHS.items(),
        key=lambda x: len(x[0]),
        reverse=True
    ):
        pattern = r"\b" + name + r"\b"

        if re.search(pattern, q):
            months.append(number)
            q = re.sub(pattern, " ", q)

    quarters = re.findall(r"\bQ([1-4])\b", q)

    if len(set(months)) > 1 or len(quarters) > 1:
        return None, q

    if months and quarters:
        return None, q

    q = re.sub(r"\bQ[1-4]\b", " ", q)

    q = q.strip()
    q = re.sub(
        r"^(?:SHOW ME|SHOW|GIVE ME|WHAT IS|WHAT ARE|"
        r"CALCULATE) (?:THE )?",
        "",
        q
    )

    q = re.sub(
        r"\b(?:OF|IN|FOR|THE|BY|AND|VS|VERSUS|"
        r"BETWEEN|FROM|TO)\b",
        " ",
        q
    )

    q = " ".join(q.split())

    return {
        "makers": found_makers,
        "fuel": found_fuels[0] if found_fuels else None,
        "year": years[0] if years else None,
        "years": years,
        "month": months[0] if months else None,
        "quarter": int(quarters[0]) if quarters else None
    }, q


# ============================================================
# EXTENDED INTENT PARSER
# ============================================================

def parse(question, previous=None):

    raw = norm(question)

    # Metadata questions do not need Gemini
    for intent, patterns in METADATA_PATTERNS.items():
        if any(re.fullmatch(p, raw) for p in patterns):
            return {
                "kind": "metadata",
                "metadata": intent,
                "makers": [],
                "fuel": None,
                "year": None
            }

    # Preserve year follow-ups for analytical queries
    follow = re.fullmatch(
        r"(?:WHAT ABOUT|AND|SAME FOR) (20\d{2})",
        raw
    )

    if follow and previous:
        year = int(follow[1])

        if not 2023 <= year <= 2026:
            return None

        if previous.get("kind") in (
            "metadata",
            "share_change", "first_registration", "last_registration"
        ):
            return None

        if previous.get("kind") in (
            "yoy",
            "growth_rank"
        ) and year < 2024:
            return None

        updated = dict(previous, year=year)

        if "years" in updated:
            updated["years"] = [year]

        return updated

    p, q = extract_filters(question)

    if p is None:
        return None

    ms = p["makers"]
    fs = p["fuel"]
    years = p["years"]
    year = p["year"]

    has_period = bool(p["month"] or p["quarter"])
    if year == 2026 and p["month"] == 12:
        return None

    # Manufacturer market share gained or lost
    change = re.fullmatch(
        r"WHICH MANUFACTURERS (GAINED|LOST) "
        r"(?:MARKET SHARE)",
        q
    )

    if (
        change
        and len(years) == 2
        and years[0] < years[1]
        and not ms
        and not has_period
    ):
        return dict(
            p,
            kind="share_change",
            direction=change[1]
        )

    if len(years) > 1:
        return None

    # Manufacturer registration thresholds
    threshold = re.fullmatch(
        r"WHICH MANUFACTURERS (?:HAD|HAVE) "
        r"(MORE THAN|LESS THAN|AT LEAST|AT MOST) "
        r"([\d,]+) REGISTRATIONS",
        q
    )

    if threshold and not ms:
        operators = {
            "MORE THAN": ">",
            "LESS THAN": "<",
            "AT LEAST": ">=",
            "AT MOST": "<="
        }

        return dict(
            p,
            kind="threshold",
            operator=operators[threshold[1]],
            threshold=int(
                threshold[2].replace(",", "")
            )
        )

    # Total registrations with month/quarter filters
    if q in (
        "TOTAL REGISTRATIONS",
        "REGISTRATIONS",
        "HOW MANY VEHICLES WERE REGISTERED"
    ) and len(ms) <= 1:
        return dict(p, kind="total")

    # Top / bottom manufacturers
    rank = re.fullmatch(
        r"(TOP|BOTTOM) (\d+) "
        r"(?:MANUFACTURERS|MAKERS|MAKES|BRANDS|OEMS)"
        r"(?: (?:TOTAL )?REGISTRATIONS)?",
        q
    )

    if rank and not ms:
        limit = int(rank[2])

        if 1 <= limit <= 100:
            return dict(
                p,
                kind="rank",
                limit=limit,
                direction=rank[1]
            )

    if q in (
        "WHICH IS TOP MANUFACTURER",
        "WHICH MANUFACTURER HAS HIGHEST REGISTRATIONS",
        "TOP MANUFACTURER",
        "BEST SELLING MANUFACTURER"
    ) and not ms:
        return dict(
            p,
            kind="rank",
            limit=1,
            direction="TOP"
        )

    # Compare two or more manufacturers
    if q in (
        "COMPARE",
        "COMPARE REGISTRATIONS",
        "COMPARE TOTAL REGISTRATIONS"
    ) and 2 <= len(ms) <= 10:
        return dict(p, kind="compare")

    # Fuel / manufacturer breakdown
    if q in (
        "FUEL WISE REGISTRATIONS",
        "FUEL-WISE REGISTRATIONS",
        "REGISTRATIONS FUEL TYPE",
        "FUEL DISTRIBUTION",
        "MANUFACTURER WISE REGISTRATIONS",
        "MANUFACTURER-WISE REGISTRATIONS",
        "REGISTRATIONS MANUFACTURER"
    ) and not ms and not fs:

        group = (
            "fuel"
            if "FUEL" in q
            else "maker"
        )

        return dict(
            p,
            kind="breakdown",
            group=group
        )

    # Market share over time
    trend = re.fullmatch(
        r"(MONTHLY|ANNUAL|YEARLY|QUARTERLY) "
        r"(?:MARKET SHARE|FUEL PENETRATION)",
        q
    )

    if trend and (ms or fs) and len(ms) <= 1:
        return dict(
            p,
            kind="share_trend",
            grain=trend[1]
        )

    # Monthly statistics
    if q in (
        "AVERAGE MONTHLY REGISTRATIONS",
        "AVERAGE REGISTRATIONS PER MONTH"
    ) and len(ms) <= 1:
        return dict(p, kind="monthly_average")

    if q in (
        "HIGHEST REGISTRATION MONTH",
        "HIGHEST REGISTRATIONS MONTH",
        "LOWEST REGISTRATION MONTH",
        "LOWEST REGISTRATIONS MONTH"
    ) and len(ms) <= 1:
        return dict(
            p,
            kind="monthly_extreme",
            direction=(
                "DESC" if "HIGHEST" in q else "ASC"
            )
        )

    # Growth ranking
    if (
        q in (
            "FASTEST GROWING MANUFACTURERS",
            "MANUFACTURERS WITH DECLINING REGISTRATIONS"
        )
        and year
        and year >= 2024
        and not ms
        and not has_period
    ):
        return dict(
            p,
            kind="growth_rank",
            direction=(
                "DESC"
                if "FASTEST" in q
                else "ASC"
            )
        )

    if (ms or fs) and len(ms) <= 1 and not years and not has_period:
        if re.fullmatch(r"WHEN WAS (?:LAUNCHED|LAUNCED|INTRODUCED)|WHEN DID (?:FIRST )?APPEAR|WHEN DID REGISTRATIONS START|WHEN DID START|FIRST REGISTRATIONS?|FIRST REGISTRATION DATE|FIRST RECORDED REGISTRATION|EARLIEST REGISTRATION|LAUNCH DATE", q):
            return dict(p, kind="first_registration")
        if re.fullmatch(r"LAST REGISTRATIONS?|LAST REGISTRATION DATE|LATEST REGISTRATION|WHEN WAS LAST REGISTERED|LAST RECORDED REGISTRATION", q):
            return dict(p, kind="last_registration")
    if q in ("REGISTRATION HISTORY", "REGISTRATION TREND", "REGISTRATION TRENDS") and (ms or fs) and len(ms)<=1 and not has_period:
        return dict(p, kind="trend", grain="MONTHLY")
    trend = re.fullmatch(r"(MONTHLY|MONTH[- ]WISE|ANNUAL|YEARLY|QUARTERLY) (?:REGISTRATIONS|REGISTRATION TRENDS?)", q)
    if trend and len(ms)<=1:
        return dict(p, kind="trend", grain="MONTHLY" if trend[1].startswith("MONTH") else trend[1])
    if q in ("MARKET SHARE", "FUEL PENETRATION") and (ms or fs) and len(ms)<=1:
        return dict(p, kind="share")
    if q in ("MANUFACTURER MARKET SHARE", "MANUFACTURERS MARKET SHARE", "FUEL MARKET SHARE", "FUEL TYPE MARKET SHARE") and not ms and not fs:
        return dict(p, kind="breakdown", group="fuel" if q.startswith("FUEL") else "maker")
    if not has_period and q in ("YOY GROWTH", "GROWTH", "COMPARE GROWTH", "COMPARE YOY GROWTH") and year and year>=2024 and len(ms)<=10:
        return dict(p, kind="yoy")
    if not has_period and q in ("MOM GROWTH", "MONTHLY GROWTH") and len(ms)<=1:
        return dict(p, kind="mom")
    return None


# ============================================================
# EXTENDED SQL BUILDER
# ============================================================

def build(p):

    kind = p["kind"]

    if kind == "metadata":
        return METADATA_QUERIES[p["metadata"]].strip(), {}

    params = {}
    filters = []

    year = p.get("year")
    ms = p.get("makers", [])
    fuel = p.get("fuel")
    month = p.get("month")
    quarter = p.get("quarter")

    if year and kind not in (
        "share_change",
        "growth_rank", "yoy", "mom"
    ):
        params["year"] = year
        filters.append("d.year = :year")

    if month:
        params["month"] = month
        filters.append("d.month_number = :month")

    if quarter:
        params["quarter"] = quarter
        filters.append(
            "((d.month_number-1)/3)+1 = :quarter"
        )

    if ms and kind not in ("share_trend", "share"):

        keys = []

        for i, maker in enumerate(ms):
            key = f"maker{i}"
            params[key] = maker
            keys.append(":" + key)

        filters.append(
            "m.mapped_make IN ("
            + ",".join(keys)
            + ")"
        )

    if fuel and kind not in ("share_trend", "share"):
        params["fuel"] = fuel
        filters.append("fu.fuel_type = :fuel")

    def where():
        return (
            " WHERE " + " AND ".join(filters)
            if filters else ""
        )

    # Registration threshold
    if kind == "threshold":

        operator = p["operator"]

        if operator not in (">", "<", ">=", "<="):
            raise ValueError("Invalid operator")

        params["threshold"] = p["threshold"]

        sql = f"""
            SELECT
                m.mapped_make AS manufacturer,
                {V} AS total_registrations
            {BASE}
            {where()}
            GROUP BY m.mapped_make
            HAVING {V} {operator} :threshold
            ORDER BY total_registrations DESC,
                     manufacturer
        """

        return sql, params

    # Market share trend
    if kind in ("share_trend", "share"):

        dates = {
            "MONTHLY":
                "MAKE_DATE(d.year,d.month_number,1)",
            "ANNUAL":
                "MAKE_DATE(d.year,1,1)",
            "YEARLY":
                "MAKE_DATE(d.year,1,1)",
            "QUARTERLY":
                "MAKE_DATE(d.year,"
                "((d.month_number-1)/3)*3+1,1)"
        }

        date = dates[p["grain"]] if kind == "share_trend" else None

        conditions = []

        if ms:
            params["maker"] = ms[0]
            conditions.append(
                "m.mapped_make = :maker"
            )

        if fuel:
            params["fuel"] = fuel
            conditions.append(
                "fu.fuel_type = :fuel"
            )

        # Maker + fuel means fuel penetration
        # within that manufacturer
        if ms and fuel:
            filters.append(
                "m.mapped_make = :maker"
            )
            conditions = [
                "fu.fuel_type = :fuel"
            ]

        numerator = (
            "SUM(CASE WHEN "
            + " AND ".join(conditions)
            + " THEN f.registration_volume "
              "ELSE 0 END)"
        )

        if kind == "share":
            label = "fuel_penetration_pct" if ms and fuel else "market_share_pct"
            return f"SELECT {numerator} AS selected_registrations, {V} AS denominator_registrations, ROUND(100.0*{numerator}/NULLIF({V},0),2) AS {label}" + BASE + where(), params
        sql = f"""
            SELECT
                {date} AS period_start,
                {numerator} AS selected_registrations,
                {V} AS total_registrations,
                ROUND(
                    100.0 * {numerator}
                    / NULLIF({V},0),2
                ) AS {"fuel_penetration_pct" if ms and fuel else "market_share_pct"}
            {BASE}
            {where()}
            GROUP BY 1
            ORDER BY 1
        """

        return sql, params

    # Monthly average and highest / lowest month
    if kind in (
        "monthly_average",
        "monthly_extreme"
    ):

        inner = f"""
            SELECT
                MAKE_DATE(
                    d.year,d.month_number,1
                ) AS period_start,
                {V} AS total_registrations
            {BASE}
            {where()}
            GROUP BY 1
        """

        if kind == "monthly_average":

            sql = f"""
                SELECT
                    ROUND(
                        AVG(total_registrations),2
                    ) AS average_monthly_registrations,
                    COUNT(*) AS observed_months
                FROM ({inner}) monthly
            """

        else:

            direction = (
                "DESC"
                if p["direction"] == "DESC"
                else "ASC"
            )

            sql = f"""
                SELECT *
                FROM ({inner}) monthly
                ORDER BY total_registrations
                    {direction} NULLS LAST,
                    period_start
                LIMIT 1
            """

        return sql, params

    # Fastest growing / declining manufacturers
    if kind == "growth_rank":

        params.update(
            year=year,
            prior=year-1,
            months=11 if year == 2026 else 12
        )

        filters.extend([
            "d.year IN (:year,:prior)",
            "d.month_number <= :months"
        ])

        current = """
            SUM(CASE WHEN d.year=:year
                THEN f.registration_volume
                ELSE 0 END)
        """

        prior = """
            SUM(CASE WHEN d.year=:prior
                THEN f.registration_volume
                ELSE 0 END)
        """

        inner = f"""
            SELECT
                m.mapped_make AS manufacturer,
                {current} AS current_registrations,
                {prior} AS prior_registrations,
                ROUND(
                    100.0 * ({current}-{prior})
                    / NULLIF({prior},0),2
                ) AS yoy_growth_pct
            {BASE}
            {where()}
            GROUP BY m.mapped_make
        """

        positive = p["direction"] == "DESC"

        condition = (
            "current_registrations > prior_registrations"
            if positive else
            "current_registrations < prior_registrations"
        )

        direction = "DESC" if positive else "ASC"

        sql = f"""
            SELECT *
            FROM ({inner}) growth
            WHERE prior_registrations > 0
              AND {condition}
            ORDER BY yoy_growth_pct {direction},
                     manufacturer
        """

        return sql, params

    # Manufacturers gaining / losing market share
    if kind == "share_change":

        first, second = p["years"]

        params.update(
            first_year=first,
            second_year=second,
            months=11 if second == 2026 else 12
        )

        filters.extend([
            "d.year IN (:first_year,:second_year)",
            "d.month_number <= :months"
        ])

        volumes = f"""
            SELECT
                m.mapped_make AS manufacturer,
                SUM(CASE WHEN d.year=:first_year
                    THEN f.registration_volume
                    ELSE 0 END) AS first_volume,
                SUM(CASE WHEN d.year=:second_year
                    THEN f.registration_volume
                    ELSE 0 END) AS second_volume
            {BASE}
            {where()}
            GROUP BY m.mapped_make
        """

        shares = f"""
            SELECT *,
                100.0 * first_volume
                    / NULLIF(
                        SUM(first_volume) OVER (),0
                    ) AS first_share,
                100.0 * second_volume
                    / NULLIF(
                        SUM(second_volume) OVER (),0
                    ) AS second_share
            FROM ({volumes}) volumes
        """

        gained = p["direction"] == "GAINED"

        operator = ">" if gained else "<"
        direction = "DESC" if gained else "ASC"

        sql = f"""
            SELECT
                manufacturer,
                first_volume,
                second_volume,
                ROUND(first_share,2)
                    AS first_year_share_pct,
                ROUND(second_share,2)
                    AS second_year_share_pct,
                ROUND(second_share-first_share,2)
                    AS share_change_pp
            FROM ({shares}) shares
            WHERE second_share {operator} first_share
            ORDER BY
                second_share-first_share {direction},
                manufacturer
        """

        return sql, params

    if kind == "total":
        return f"SELECT {V} AS total_registrations" + BASE + where(), params
    if kind in ("rank", "compare", "breakdown"):
        col = "fu.fuel_type" if p.get("group") == "fuel" else "m.mapped_make"
        label = "fuel_type" if col.startswith("fu") else "manufacturer"
        sql = f"SELECT {col} AS {label}, {V} AS total_registrations"
        if kind == "breakdown":
            sql += f", ROUND(100.0*{V}/NULLIF(SUM({V}) OVER (),0),2) AS market_share_pct"
        direction = "ASC" if p.get("direction") == "BOTTOM" else "DESC"
        sql += BASE + where() + f" GROUP BY {col} ORDER BY total_registrations {direction} NULLS LAST, {label}"
        if kind == "rank":
            params["limit"] = p["limit"]
            sql += " LIMIT :limit"
        return sql, params
    date = "MAKE_DATE(d.year,d.month_number,1)"
    if kind == "trend":
        date = {"MONTHLY":date,"ANNUAL":"MAKE_DATE(d.year,1,1)","YEARLY":"MAKE_DATE(d.year,1,1)","QUARTERLY":"MAKE_DATE(d.year,((d.month_number-1)/3)*3+1,1)"}[p["grain"]]
        return f"SELECT {date} AS period_start, {V} AS total_registrations"+BASE+where()+" GROUP BY 1 ORDER BY 1",params
    if kind == "yoy":
        params.update(year=year,prior=year-1,months=11 if year==2026 else 12)
        filters.extend(["d.year IN (:year,:prior)","d.month_number<=:months"])
        a="SUM(CASE WHEN d.year=:year THEN f.registration_volume ELSE 0 END)"
        b="SUM(CASE WHEN d.year=:prior THEN f.registration_volume ELSE 0 END)"
        group="m.mapped_make AS manufacturer, " if ms else ""
        return f"SELECT {group}:year AS current_year, :prior AS prior_year, :months AS comparable_months, {a} AS current_registrations, {b} AS prior_registrations, ROUND(100.0*({a}-{b})/NULLIF({b},0),2) AS yoy_growth_pct"+BASE+where()+(" GROUP BY m.mapped_make ORDER BY m.mapped_make" if ms else ""),params
    if kind == "mom":
        inner=f"SELECT {date} AS period_start, {V} AS total_registrations"+BASE+where()+" GROUP BY 1"
        mid=f"SELECT *, LAG(total_registrations) OVER (ORDER BY period_start) AS prior_registrations, LAG(period_start) OVER (ORDER BY period_start) AS prior_period FROM ({inner}) monthly"
        sql=f"SELECT period_start,total_registrations,prior_registrations, CASE WHEN prior_period + INTERVAL '1 month'=period_start THEN ROUND(100.0*(total_registrations-prior_registrations)/NULLIF(prior_registrations,0),2) END AS mom_growth_pct FROM ({mid}) changes"
        if year:
            sql += " WHERE EXTRACT(YEAR FROM period_start)=:year"
            params["year"]=year
        return sql+" ORDER BY period_start",params
    if kind in ("first_registration", "last_registration"):
        filters.append("f.registration_volume > 0")
        direction="ASC" if kind=="first_registration" else "DESC"
        return f"SELECT {date} AS recorded_registration_month, {V} AS registrations_in_month, 'Official launch date is not available; this is an observed registration month.' AS data_note"+BASE+where()+f" GROUP BY 1 ORDER BY 1 {direction} LIMIT 1",params
    raise ValueError("Unsupported intent")
