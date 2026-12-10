import pandas as pd
import numpy as np
import argparse
import os

from copy import deepcopy


if __name__ == "__main__":
    
    parser = argparse.ArgumentParser()
    # parser.add_argument('race', type = str)
    # parser.add_argument('race_length', type = str)
    parser.add_argument('gender', type = str)
    parser.add_argument("--age_group", nargs="*", type=float, default=[25, 26, 27, 28, 29])
    args = parser.parse_args()


    # Get all files into one dataframe
    files = ["./stats/" + i for i in os.listdir("./stats/")]
#    print(files)

    c = 0
    for file in files:
        if file == "./stats/.DS_Store":
            continue
        elif c == 0:
            df = pd.read_csv(file)
        else:
            cur = pd.read_csv(file)
            # df = df.append(cur)
            df = pd.concat([df, cur])
        c += 1



    df.columns = ["Event", "Date", "Race_Length", 'Score', "Time", "FN", "LN"]
    df = df.dropna(how = "any")

    df.to_csv("./here.csv", index = False)

    # df["year"] = df["Date"].str.split(" ").str[-1]
    df["year"] = df["Event"].str[0:5].str.strip()
    df["Race"] = None
    df["Race"] = np.where(df.Race_Length.str.contains("Intermediate - Triathlon"), "Olympic", df.Race)
    df["Race"] = np.where(df.Race_Length.str.contains("Short"), "Sprint", df.Race)
    df["Race"] = np.where(df.Race_Length.str.contains("Olympic"), "Olympic", df.Race)
    df["Race"] = np.where(df.Race_Length.str.contains("Sprint"), "Sprint", df.Race)
    df["Race"] = np.where(df.Race_Length.str.contains("Long"), "Half Iron", df.Race)
    df["Race"] = np.where(df.Race_Length.str.contains("Ironman"), "Half Iron", df.Race)
    df["Race"] = np.where(df.Race_Length.str.contains("Ultra"), "Half Iron", df.Race)
    df["Score"] = pd.to_numeric(df["Score"], errors='coerce')
    # df["Name"] = df["FN"] + " " + df["LN"]
    df["Name"] = df["LN"] + ", " + df["FN"]
    df["Name"] = df["Name"].str.lower()
    df = df.dropna()
    df = df[df.Score > 0]
    df = df[df.Score != 110.00]
    df = df[df.Score != 100.00]

    p_stats_raw = deepcopy(df)
    p_avg_scores_allraces = deepcopy(df)
    p_avg_scores_allraces = pd.DataFrame(p_avg_scores_allraces.groupby(["Name"])["Score"].mean()).reset_index()
    p_avg_scores_allraces = p_avg_scores_allraces.sort_values(by = "Score", ascending = False)


    recent_olympic = deepcopy(df)
    recent_olympic = recent_olympic[~recent_olympic["Race_Length"].str.contains("Off-Road")]
    recent_olympic = recent_olympic[recent_olympic["Race_Length"].str.contains("Triathlon")]
    #recent_olympic = recent_olympic[recent_olympic["Race"] == args.race_length]
    recent_olympic = recent_olympic[recent_olympic["year"].isin(['2022', '2023','2024'])]
    recent_olympic = recent_olympic.sort_values(by = "Score", ascending = False).groupby('Name').head(3)
    recent_olympic = recent_olympic.groupby('Name').aggregate({'Score':'mean'}).reset_index()
    recent_olympic = recent_olympic.sort_values(by = "Score", ascending = False)
#    recent_olympic["Time"] = recent_olympic["Time"].str.split(".").str[0]
    # recent_olympic["Time"] = pd.to_timedelta(cleanDF['Running-Time'
#    recent_olympic["Time"] = pd.to_datetime(recent_olympic['Time'], infer_datetime_format = True)
#    recent_olympic = recent_olympic.groupby('Name').aggregate({'Score':'mean','Time':'mean'}).reset_index()
#    recent_olympic = recent_olympic.groupby('Name').aggregate({'Score':'mean'}).reset_index()
#    recent_olympic = recent_olympic.sort_values(by = "Score", ascending = False)
#    recent_olympic["Time"] = recent_olympic["Time"].astype(str).str.split(" ").str[1].str.split(".").str[0]

    racers = pd.read_csv("./participants_olyNats.csv")
    racers = racers.drop_duplicates(subset = "Name")
    # racers["Name"] = racers["Name"].str.split("*").str[0:2].str.join(" ").str.lower()
    racers["Name"] = racers["Name"].str.split("*").apply(lambda x: f"{x[1]}, {x[0]}".lower() if len(x) >= 2 else x[0])
    # racers["Name"] = racers["First"]+ " " + racers["Last"]
    # racers["Name"] = racers["Name"].str.lower()
    # print(len(df))
    # print(len(racers))

    regis = pd.read_csv("2024NationalsAll.csv")
    regis = regis[regis["Ticket Type"].str.contains("National Championships Olympic Qualification")]
    # regis["Name"] = regis["Last Name"] + ", " + regis["First Name"]
    regis["Name"] = regis["Attendee Last Name"].str.strip()+", "+regis["Attendee First Name"].str.strip()
    regis["Name"] = regis["Name"].str.lower()
    regis = regis.drop_duplicates(subset = "Name")

#     age_group_male = deepcopy(df)
#     age_group_male = pd.merge(age_group_male, racers, on = "Name")
#     age_group_male = age_group_male[~age_group_male["Race_Length"].str.contains("Off-Road")]
#     age_group_male = age_group_male[age_group_male["Race_Length"].str.contains("Triathlon")]
# #    age_group_male['Time'] = age_group_male['Time'].str.split(".").str[0]
# #    age_group_male['Time'] = pd.to_timedelta(age_group_male.Time)
#     age_group_male["Age"] = age_group_male["Age"].astype(int)
#     age_group_male = age_group_male[age_group_male["Age"].isin(args.age_group)]
#     age_group_male = age_group_male[age_group_male["Gender"].str.lower() == str(args.gender).lower()]
#     #age_group_male = age_group_male[age_group_male["Race"] == args.race_length]
#     age_group_male = age_group_male[age_group_male["year"].isin(['2022', '2023','2024'])]

    # racersAG = racers
    # racersAG["Age"] = racersAG["Age"].astype(int)
    # racersAG = racersAG[racersAG["Age"].isin(args.age_group)]
    # racersAG = racersAG[racersAG["Gender"]==args.gender]

    # print(len(racersAG))

    # print(len(racers[~racers["Name"].isin(df["Name"])]))
    # print(len(df[~df["Name"].isin(racers["Name"])].drop_duplicates(subset="Name")))

    missingNames = []
    for name in regis[~regis["Name"].isin(df["Name"])]["Name"]:
        missingNames.append(name)
        # print(name)
    # print(len(regis[~regis["Name"].isin(df["Name"])]))
    missingRegis = regis[regis["Name"].isin(missingNames)]
    print(missingRegis)
    print(len(missingRegis))
    missingRegis.to_csv('2024NationalsMissing.csv', index = False)

        # Define the age group start and end limits
    min_age = 10
    max_age = 90  # Adjust this to the upper limit of your age groups

    # Generate age group ranges dynamically (e.g., 20-24, 25-29, ...)
    age_groups = [(i, i + 4) for i in range(min_age, max_age + 1, 5)]


#     if len(age_group_male) != 0:
#         # age_group_male = pd.DataFrame(age_group_male.groupby(["Name"])["Score", "Time"].mean()).reset_index()
#         age_group_male = age_group_male.sort_values(by = "Score", ascending = False).groupby('Name').head(3)
#         age_group_male = age_group_male.groupby('Name').aggregate({'Score':'mean'}).reset_index()
#         age_group_male = age_group_male.sort_values(by = "Score", ascending = False)
# #        age_group_male["Time"] = age_group_male["Time"].astype(str).str.split(" ").str[2].str.split(".").str[0]

    overall_male = deepcopy(df)
    # print(racers["Name"])
    overall_male = overall_male[~overall_male["Race_Length"].str.contains("Off-Road")]
    overall_male = overall_male[overall_male["Race_Length"].str.contains("Triathlon")]
    overall_male = pd.merge(overall_male, racers, on = "Name")
    # print(racers["Name"])
    # print("/n")
    # print(overall_male)
#    overall_male['Time'] = overall_male['Time'].str.split(".").str[0]
#    overall_male['Time'] = pd.to_timedelta(overall_male.Time)
    # overall_male["Age"] = overall_male["Age"].astype(int)
    # overall_male = overall_male[overall_male["Age"].isin(args.age_group)]
    overall_male = overall_male[overall_male["Gender"].str.lower() == "male"]
    #overall_male = overall_male[overall_male["Race"] == args.race_length]
    overall_male = overall_male[overall_male["year"].isin(['2022', '2023','2024'])]

    if len(overall_male) != 0:
        # overall_male = pd.DataFrame(overall_male.groupby(["Name"])["Score", "Time"].mean()).reset_index()
        overall_male = overall_male.sort_values(by = "Score", ascending = False).groupby('Name').head(3)
        overall_male = overall_male.groupby('Name').aggregate({'Score':'mean'}).reset_index()
        overall_male = overall_male.sort_values(by = "Score", ascending = False)
        overall_male["Score"] = overall_male["Score"].round(2)
#        overall_male["Time"] = overall_male["Time"].astype(str).str.split(" ").str[2].str.split(".").str[0]

    overall_female = deepcopy(df)
    overall_female = overall_female[~overall_female["Race_Length"].str.contains("Off-Road")]
    overall_female = overall_female[overall_female["Race_Length"].str.contains("Triathlon")]
    overall_female = pd.merge(overall_female, racers, on = "Name")
#    overall_female['Time'] = overall_female['Time'].str.split(".").str[0]
#    overall_female['Time'] = pd.to_timedelta(overall_female.Time)
    # overall_female["Age"] = overall_female["Age"].astype(int)
    # overall_female = overall_female[overall_female["Age"].isin(args.age_group)]
    overall_female = overall_female[overall_female["Gender"].str.lower() == "female"]
    #overall_female = overall_female[overall_female["Race"] == args.race_length]
    overall_female = overall_female[overall_female["year"].isin(['2022', '2023','2024'])]

    if len(overall_female) != 0:
        # overall_female = pd.DataFrame(overall_female.groupby(["Name"])["Score", "Time"].mean()).reset_index()
        overall_female = overall_female.sort_values(by = "Score", ascending = False).groupby('Name').head(3)
        overall_female = overall_female.groupby('Name').aggregate({'Score':'mean'}).reset_index()
        overall_female = overall_female.sort_values(by = "Score", ascending = False)
        overall_female["Score"] = overall_female["Score"].round(2)
#        overall_female["Time"] = overall_female["Time"].astype(str).str.split(" ").str[2].str.split(".").str[0]

    # age_group_male.to_csv(f"./participant_stats_{args.race_length}.csv", index = False)

    with pd.ExcelWriter('output.xlsx') as writer:  # doctest: +SKIP
        for age_min, age_max in age_groups:
            age_group_male = deepcopy(df)
            age_group_male = pd.merge(age_group_male, racers, on = "Name")
            age_group_male = age_group_male[~age_group_male["Race_Length"].str.contains("Off-Road")]
            age_group_male = age_group_male[age_group_male["Race_Length"].str.contains("Triathlon")]
        #    age_group_male['Time'] = age_group_male['Time'].str.split(".").str[0]
        #    age_group_male['Time'] = pd.to_timedelta(age_group_male.Time)
            age_group_male["Age"] = age_group_male["Age"].astype(int)
            age_group_male = age_group_male[(age_group_male["Age"] >= age_min) & (age_group_male["Age"] <= age_max)]
            age_group_male = age_group_male[age_group_male["Gender"].str.lower() == str(args.gender).lower()]
            #age_group_male = age_group_male[age_group_male["Race"] == args.race_length]
            age_group_male = age_group_male[age_group_male["year"].isin(['2022', '2023','2024'])]

            if len(age_group_male) != 0:
                # age_group_male = pd.DataFrame(age_group_male.groupby(["Name"])["Score", "Time"].mean()).reset_index()
                age_group_male = age_group_male.sort_values(by = "Score", ascending = False).groupby('Name').head(3)
                age_group_male = age_group_male.groupby('Name').aggregate({'Score':'mean'}).reset_index()
                age_group_male = age_group_male.sort_values(by = "Score", ascending = False)
                age_group_male["Score"] = age_group_male["Score"].round(2)
                age_group_male["race_name"] = f'agnc_spr_{age_min}F'
        #        age_group_male["Time"] = age_group_male["Time"].astype(str).str.split(" ").str[2].str.split(".").str[0]

            sheet_name = f'age_group_{age_min}_{age_max}_{args.gender.lower()}'
            age_group_male.to_excel(writer, sheet_name=sheet_name)

        p_stats_raw.to_excel(writer, sheet_name='p_stats_raw')
        p_avg_scores_allraces.to_excel(writer, sheet_name='p_avg_scores_allraces')
        # recent_olympic.to_excel(writer, sheet_name=f'recent_{args.race_length.lower()}')
        # age_group_male.to_excel(writer, sheet_name=f'age_group_{args.gender.lower()}')
        overall_male.to_excel(writer, sheet_name='overall_male')
        overall_female.to_excel(writer, sheet_name='overall_female')

