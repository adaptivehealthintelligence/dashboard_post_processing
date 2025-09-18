Directory structure
Input file: C:\Shared\qlik\extraction_scripts\LHI_data_extraction\data\output. by each date the script runs
Output file: C:\Shared\qlik\extraction_scripts\LHI_data_extraction\data\output\Metadata
Overall goal:
compare the files in the Input file folder with current data extraction date, see 2025-09-12 vs 14 days early file folder.
Output only the differences that any rows in the csv files that is new or updated. 
The difference identified will be output to Outpput file name.
The current folder is the current folder with today's data extraction folder
The previous folder is 14 days early folder
The output folder is the where the output file sits.