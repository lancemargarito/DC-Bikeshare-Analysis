let rootDiv = document.querySelector("#rootDiv");

let maps = [
    "routes_2015.png",
    "routes_2016.png",
    "routes_2017.png",
    "routes_2018.png",
    "routes_2019.png",
    "routes_2020.png",
    "routes_2021.png",
    "routes_2022.png",
    "routes_2023.png"
]

let path = "/DC-Bikeshare-Analysis/maps/";

for (let i = 0; i < maps.length; i++) {
    let filePath = path + maps[i];

    console.log(filePath);

    let image = document.createElement("img");
    image.src = filePath;
    rootDiv.append(image);
}
