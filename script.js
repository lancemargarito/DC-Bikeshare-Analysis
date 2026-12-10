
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
