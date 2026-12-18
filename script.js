
let years = [2019, 2020, 2021, 2022, 2023];
let map_years = [2015,2016,2017,2018,2019,2020,2021,2022,2023];

let path = "/DC-Bikeshare-Analysis/maps/";

let yearSelect = document.querySelector("#yearSelect");
let yearSlider = document.querySelector("#yearSlider");
let mapImage = document.querySelector("#mapImage");

for (let year of map_years) {
    yearSelect.add(new Option(year, year));
}

yearSlider.min = 0;
yearSlider.max = map_years.length - 1;

function showYear(index) {
    yearSelect.selectedIndex = index;
    yearSlider.value = index;
    mapImage.src = `${path}routes_${map_years[index]}.png`;
}

yearSlider.addEventListener("input", () => showYear(Number(yearSlider.value)));
yearSelect.addEventListener("change", () => showYear(yearSelect.selectedIndex));

showYear(0);

// These are the five bike lane projects this research examines.
// The row arrays cover the following: Year, population, Total number of trips along the corridor in that year,
// The trips per 100 thousand people along the corridor that year, The total number of cyclist injuries along the corridor that year,
// and the number of cyclist injuries per 100 thousand trips along the corridor that year

let projects = [
    {
        name: "15th St. DDOT Project",
        years: "2019-2023",
        rows: [
            [2019, 692683, 175254, 25300.8, 4, 2.3, 4],
            [2020, 701974, 79965, 11391.4, 2, 2.5, 2],
            [2021, 683154, 114520, 16763.4, 1, 0.9, 1],
            [2022, 670587, 157949, 23553.8, 1, 0.6, 1],
            [2023, 672079, 157428, 23424.0, 0, 0.0, 0],
        ]
    },
    {
        name: "Reno Road Lane",
        years: "2019-2023",
        rows: [
            [2019, 692683, 3258, 470.3, 0, 0.0, 0],
            [2020, 701974, 3099, 441.5, 0, 0.0, 0],
            [2021, 683154, 3727, 545.6, 0, 0.0, 0],
            [2022, 670587, 3089, 460.6, 0, 0.0, 0],
            [2023, 672079, 4866, 724.0, 0, 0.0, 0],
        ]
    },
    {
        name: "Warder St. Lane",
        years: "2019-2023",
        rows: [
            [2019, 692683, 1444, 208.5, 0, 0.0, 0],
            [2020, 701974, 3724, 530.5, 0, 0.0, 0],
            [2021, 683154, 6121, 896.0, 0, 0.0, 0],
            [2022, 670587, 5144, 767.1, 1, 19.4, 1],
            [2023, 672079, 10800, 1607.0, 0, 0.0, 0],
        ]
    },
    {
        name: "17th St. Lane",
        years: "2019-2023",
        rows: [
            [2019, 692683, 82443, 11902.0, 5, 6.1, 5],
            [2020, 701974, 46015, 6555.1, 2, 4.3, 2],
            [2021, 683154, 64891, 9498.7, 2, 3.1, 2],
            [2022, 670587, 91193, 13599.0, 4, 4.4, 4],
            [2023, 672079, 109217, 16250.6, 5, 4.6, 5],
        ]
    },
    {
        name: "Virginia Ave Lane",
        years: "2019-2023",
        rows: [
            [2019, 692683, 27326, 3945.0, 0, 0.0, 0],
            [2020, 701974, 18188, 2591.0, 1, 5.5, 1],
            [2021, 683154, 24860, 3639.0, 0, 0.0, 0],
            [2022, 670587, 29625, 4417.8, 2, 6.8, 2],
            [2023, 672079, 30008, 4465.0, 1, 3.3, 1],
        ]
    },
];

let textPanel = document.querySelector("#textPanel");


// Used for adding new elements to existing html elements.
function addElement(parent, tag, text) {
    let element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    parent.append(element);
    return element;
}

/// For adding the tables output from research functions.
function addTable(parent, headers, rows) {
    let details = addElement(parent, "details");
    addElement(details, "summary", "View accessible data table");

    let table = addElement(details, "table");
    let thead = addElement(table, "thead");
    let headerRow = addElement(thead, "tr");

    headers.forEach(header => addElement(headerRow, "th", header));

    let tbody = addElement(table, "tbody");

    for (let row of rows) {
        let tr = addElement(tbody, "tr");
        row.forEach(value => addElement(tr, "td", value));
    }
}

// Using Chart JS, this function creates charts from results in other function.
function addCombinedGraph(
    parent,
    title,
    labels,
    datasets,
    id,
    leftAxisTitle,
    rightAxisTitle
) {
    let section = addElement(parent, "section");
    addElement(section, "h3", title);

    let canvas = addElement(section, "canvas");
    canvas.id = id;
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", title);

    new Chart(canvas, {
        type: "line",
        data: {
            labels: labels,
            datasets: datasets
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,

            interaction: {
                mode: "index",
                intersect: false
            },

            plugins: {
                legend: {
                    position: "bottom"
                },
                tooltip: {
                    enabled: true
                }
            },

            scales: {
                x: {
                    title: {
                        display: true,
                        text: "Year"
                    }
                },

                y: {
                    type: "linear",
                    display: true,
                    position: "left",
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: leftAxisTitle
                    }
                },

                y1: {
                    type: "linear",
                    display: true,
                    position: "right",
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: rightAxisTitle
                    },
                    grid: {
                        drawOnChartArea: false
                    }
                }
            }
        }
    });
}

// Results compiled from projects array.
function showResults() {
    addElement(textPanel, "h1", "Results");

    addElement(
        textPanel,
        "p",
        "Graphs include total Capital Bikeshare trips and trips per 100 thousand people for a given year, and total cyclist injuries and injuries per 100 thousand trips for a given year respectively. Overall, these cover five major projects located around Washington, D.C."
    );

    let count = value => value.toLocaleString("en-US");

    let headers = [
        "Year",
        "Population",
        "Trips",
        "Trips per 100k",
        "Bike injuries",
        "Injuries per 100k",
        "Injury crashes"
    ];

    projects.forEach((project, index) => {
        let section = addElement(textPanel, "section");

        addElement(section, "h2", project.name);

        let trips = project.rows.map(row => row[2]);
        let tripRates = project.rows.map(row => row[3]);
        let injuries = project.rows.map(row => row[4]);
        let injuryRates = project.rows.map(row => row[5]);

        addCombinedGraph(
            section,
            "Bikeshare Trips: Absolute and Relative",
            years,
            [
                {
                    label: "Total Trips",
                    data: trips,
                    borderColor: "blue",
                    backgroundColor: "blue",
                    tension: 0.2,
                    yAxisID: "y"
                },
                {
                    label: "Trips per 100k Population",
                    data: tripRates,
                    borderColor: "green",
                    backgroundColor: "green",
                    tension: 0.2,
                    yAxisID: "y1"
                }
            ],
            `trips-${index}`,
            "Total Trips",
            "Trips per 100k"
        );

        addCombinedGraph(
            section,
            "Bike Injuries: Absolute and Relative",
            years,
            [
                {
                    label: "Total Bike Injuries",
                    data: injuries,
                    borderColor: "red",
                    backgroundColor: "red",
                    tension: 0.2,
                    yAxisID: "y"
                },
                {
                    label: "Injuries per 100k Bikeshare Trips",
                    data: injuryRates,
                    borderColor: "purple",
                    backgroundColor: "purple",
                    tension: 0.3,
                    yAxisID: "y1"
                }
            ],
            `injuries-${index}`,
            "Total Bike Injuries",
            "Injuries per 100k"
        );

        let tableRows = project.rows.map(
            ([year, population, trips, tripRate, injuries, injuryRate, crashes]) => [
                year,
                count(population),
                count(trips),
                tripRate.toFixed(1),
                injuries,
                injuryRate.toFixed(1),
                crashes
            ]
        );

        addTable(section, headers, tableRows);
    });

}

showResults();

