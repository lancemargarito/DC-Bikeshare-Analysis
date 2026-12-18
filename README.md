
NOTE: Crash data from the MPD is too big to push to GitHub. Source of crash data can be downloaded via resource below as a CSV.

The purpose of this project is to see if five bike lane projects around Washington, D.C. have resulted in changes in cycling activity and bicyclist injuries. Specifically, this project looks at the 15th St bike lane, Reno Rd bike lane, Warder St. bike lane, 17th St. bike lane, and the Virginia Ave bike lane. All of these, with the exception of Reno Rd, are protected bike lane projects.

The files have been labeled so understanding the project pipeline is easier. capitalBikeshareData downloads the zip files from 2015-2023, putting them under a common schema, and reading the stationIDS, turning them into one dataframe per year. estimateAndMapRoutes matches pre-2020 stations (which dont have coordinates) to those that have them in 2020 or after, matching trips to the closest OSMNx nodes for Washington D.C., counting trips, and routing their estimated route (shortest). readAndMapCrashes filters DC MPD crash data by cycling crashes, their severity, and time period.

For these datasets, only trips and crashes inside DC are kept. Crash location and route plus crash maps are generated using OSMNx and Matplotlib.

analysisAndTables counts this trips that traveled through all of the bike lane projects for 2 years before and after a bike lane project was installed, and then computes statistics for this time period and displays a table (pasted in finalTableOutputs). The data from this table is then used in finalPairedTTest, to do paired t-tested on the data from the table to see if the changes are statistically significant (for each project and also pooled results).

Html, js, and css files are used for displaying maps and graphing results in a more visually enjoytable way. Graphed results and raw tables can be seen at:
https://lancemargarito.github.io/DC-Bikeshare-Analysis/

Crashes were obtained at:
https://hub.arcgis.com/datasets/DCGIS::crashes-in-dc/about

CaBi data was obtained at:
https://capitalbikeshare.com/system-data
XML version:
https://capitalbikeshare-data.s3.amazonaws.com/

To verify installation dates for chosen projects (click "completed"):
https://experience.arcgis.com/experience/7e1b5685abaf47c7922ec5325f9c9e07

To check yearly 5-year population estimates for DC:
https://data.census.gov/table/ACSDP5Y2024.DP05?g=160XX00US5366290

"""