from scipy.stats import ttest_rel
import pandas as pd

# Bike lane projects.
projects = {
    "15th St.": [
            [2019, 692683, 175254, 25300.8, 4, 2.3, 4],
            [2020, 701974, 79965, 11391.4, 2, 2.5, 2],
            [2021, 683154, 114520, 16763.4, 1, 0.9, 1],
            [2022, 670587, 157949, 23553.8, 1, 0.6, 1],
            [2023, 672079, 157428, 23424.0, 0, 0.0, 0],
    ],
    "Reno Rd.": [
        [2019, 692683, 3258, 470.3, 0, 0.0, 0],
        [2020, 701974, 3099, 441.5, 0, 0.0, 0],
        [2021, 683154, 3727, 545.6, 0, 0.0, 0],
        [2022, 670587, 3089, 460.6, 0, 0.0, 0],
        [2023, 672079, 4866, 724.0, 0, 0.0, 0],
    ],
    "Warder St." : [
        [2019, 692683, 1444, 208.5, 0, 0.0, 0],
        [2020, 701974, 3724, 530.5, 0, 0.0, 0],
        [2021, 683154, 6121, 896.0, 0, 0.0, 0],
        [2022, 670587, 5144, 767.1, 1, 19.4, 1],
        [2023, 672079, 10800, 1607.0, 0, 0.0, 0]
    ],
    "17th St." : [
        [2019, 692683, 82443, 11902.0, 5, 6.1, 5],
        [2020, 701974, 46015, 6555.1, 2, 4.3, 2],
        [2021, 683154, 64891, 9498.7, 2, 3.1, 2],
        [2022, 670587, 91193, 13599.0, 4, 4.4, 4],
        [2023, 672079, 109217, 16250.6, 5, 4.6, 5],
    ],
    "Virginia Ave.": [
        [2019, 692683, 27326, 3945.0, 0, 0.0, 0],
        [2020, 701974, 18188, 2591.0, 1, 5.5, 1],
        [2021, 683154, 24860, 3639.0, 0, 0.0, 0],
        [2022, 670587, 29625, 4417.8, 2, 6.8, 2],
        [2023, 672079, 30008, 4465.0, 1, 3.3, 1],
    ]
}

# Displayed table rows.
project_rows = [
    "Year",
    "Population (total)"
    "Trips (total)"
    "Trips per 100k people"
    "Bike Injuries (total)"
    "Injuries per 100k trips"
    "Injury crashes (total)"
]


# 0.05 significance level.
def paired_t_tests(projects, alpha=0.05):

    results = []

    metrics = {
        "Trips per 100k people": 3,
        "Injuries per 100k trips": 5
    }

    for street, rows in projects.items():

        rows = sorted(rows, key=lambda x: x[0])

        for metric, col_index in metrics.items():

            # Get yearly values for each period
            early = [
                row[col_index] for row in rows
                if row[0] in [2019, 2020]
            ]

            late = [
                row[col_index] for row in rows
                if row[0] in [2022, 2023]
            ]

            if len(early) == 2 and len(late) == 2:

                t_stat, p_value = ttest_rel(late, early)

                results.append({
                    "Street": street,
                    "Metric": metric,
                    "2019-2020 Mean": sum(early) / 2,
                    "2022-2023 Mean": sum(late) / 2,
                    "t-statistic": t_stat,
                    "p-value": p_value,
                    "Significant": p_value < alpha
                })

    return pd.DataFrame(results)


results = paired_t_tests(projects)

print(results.to_string(index=False))

def paired_t_tests(projects, alpha=0.05):
    results = {}

    metrics = {
        "Trips per 100k people": 3,
        "Injuries per 100k trips": 5
    }

    for metric, col_index in metrics.items():
        period_1 = []
        period_2 = []

        for street, rows in projects.items():
            rows = sorted(rows, key=lambda x: x[0])

            # 2019-2020
            early = [
                row[col_index] for row in rows
                if row[0] in [2019, 2020]
            ]

            # 2022-23
            late = [
                row[col_index] for row in rows
                if row[0] in [2022, 2023]
            ]

            if len(early) == 2 and len(late) == 2:
                period_1.append(sum(early) / 2)
                period_2.append(sum(late) / 2)

        # Paired-test between streets in a time period.
        t_stat, p_value = ttest_rel(period_2, period_1)

        results[metric] = {
            "2019-2020 Mean": sum(period_1) / len(period_1),
            "2022-2023 Mean": sum(period_2) / len(period_2),
            "t-statistic": t_stat,
            "p-value": p_value,
            "Significant": p_value < alpha
        }

    return pd.DataFrame(results).T


results = paired_t_tests(projects)
print(results)
