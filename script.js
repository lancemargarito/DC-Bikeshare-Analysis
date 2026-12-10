
let years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023];

let path = "/DC-Bikeshare-Analysis/maps/";

let yearSelect = document.querySelector("#yearSelect");
let yearSlider = document.querySelector("#yearSlider");
let mapImage = document.querySelector("#mapImage");

for (let year of years) {
    yearSelect.add(new Option(year, year));
}

yearSlider.min = 0;
yearSlider.max = years.length - 1;

function showYear(index) {
    yearSelect.selectedIndex = index;
    yearSlider.value = index;
    mapImage.src = `${path}routes_${years[index]}.png`;
}

yearSlider.addEventListener("input", () => showYear(Number(yearSlider.value)));
yearSelect.addEventListener("change", () => showYear(yearSelect.selectedIndex));

showYear(0);

 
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
        ],
        comparison: "2 years before and after 2021",
        changes: ["28% increase trips_per_100k", "87.5 decrease bike_injuries_per_100k"]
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
        ],
        comparison: "2 years before and after 2019",
        changes: ["6.10% increase trips_per_100k", "100% decrease bike_injuries_per_100k"]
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
        ],
        comparison: "2 years before and after 2021",
        changes: ["221.26% increase trips_per_100k", "Outlier leads to statistic inflation for bike_injuries_per_100k."]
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
        ],
        comparison: "2 years before and after 2021",
        changes: ["47.17% increase in trips_per_100k", "3.84% decrease bike_injuries_per_100k"]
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
        ],
        comparison: "2 years before and after 2021",
        changes: ["35.89% increase in trips_per_100k", "101.82% increase bike_injuries_per_100k (interesting)"]
    },
];
 
let textPanel = document.querySelector("#textPanel");
 
function addElement(parent, tag, text) {
    let element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    parent.append(element);
    return element;
}
 
function addTable(parent, headers, rows) {
    let table = addElement(parent, "table");
    let headerRow = addElement(addElement(table, "thead"), "tr");
    headers.forEach(header => addElement(headerRow, "th", header));
 
    let body = addElement(table, "tbody");
    for (let row of rows) {
        let tr = addElement(body, "tr");
        row.forEach(value => addElement(tr, "td", value));
    }
}
 
function showResults() {
    addElement(textPanel, "h1", "Results");
    addElement(textPanel, "p", "Trips and injuries per 100k adjust for population (trips) and for the number of people actually biking, at least with Capital Bikeshare (injuries). Percentage changes were calculated by hand and rounded.");
 
    let count = value => value.toLocaleString("en-US");
    let headers = ["Trips", "Trips per 100k", "Bike injuries", "Injuries per 100k", "Injury crashes"];
 
    for (let project of projects) {
        let section = addElement(textPanel, "section");
        addElement(section, "h2", project.name);
 
        addElement(section, "h3", "By year");
        addTable(section, ["Year", "Population", ...headers], project.rows.map(
            ([year, population, trips, tripRate, injuries, injuryRate, crashes]) =>
                [year, count(population), count(trips), tripRate.toFixed(1), injuries, injuryRate.toFixed(1), crashes]
        ));
 
        addElement(section, "h3", project.comparison);
        let list = addElement(section, "ul");
        project.changes.forEach(change => addElement(list, "li", change));
    }
 
    addElement(textPanel, "h2", "Overall");
    addElement(textPanel, "p", "Mean increase of 67.684% in trips per 100k across the five projects.");
}
 
showResults();
 