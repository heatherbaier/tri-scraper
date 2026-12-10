import requests 

from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.keys import Keys
from selenium import webdriver

from bs4 import BeautifulSoup as bs 
import pandas as pd
import argparse
import re

import time

from states import *


def find_indices(list_to_check, item_to_find):
    indices = []
    for idx, value in enumerate(list_to_check):
        if value == item_to_find:
            indices.append(idx)
    return indices

def stats_to_table_abridged(txt, fn, ln):
    # Results pages have blank lines (e.g. one right after the filters) that would shift the 5-line chunks
    txt = [i for i in txt if i != ""]
    txt = [i for i in txt if not i.endswith("3rd")]
    txt = [i for i in txt if not i.endswith("2nd")]
    txt = [i for i in txt if not i.endswith("2th")]
    txt = [i for i in txt if not i.endswith("1th")]
    txt = [i for i in txt if not i.endswith("1st")]
    txt = [i for i in txt if not i.endswith("3th")]
    txt = [i for i in txt if not i.endswith("4th")]
    txt = [i for i in txt if not i.endswith("5th")]
    txt = [i for i in txt if not i.endswith("6th")]
    txt = [i for i in txt if not i.endswith("7th")]
    txt = [i for i in txt if not i.endswith("8th")]
    txt = [i for i in txt if not i.endswith("9th")]
    txt = [i for i in txt if not i.endswith("0th")]
    chunks = [txt[x:x+5] for x in range(0, len(txt), 5)]

    df = pd.DataFrame(chunks)
    df["first_name"] = fn
    df["last_name"] = ln

    print(df)

    df.to_csv(f"./stats/{ln}_{fn}_stats.csv", index = False)

    time.sleep(2)


def stats_to_table(txt, fn, ln):

    score_index = txt.index("Youth") + 1
    last_index = txt.index("+")

    txt = txt[score_index:last_index]
    txt = [i for i in txt if not i.endswith("3rd")]
    txt = [i for i in txt if not i.endswith("2nd")]
    txt = [i for i in txt if not i.endswith("2th")]
    txt = [i for i in txt if not i.endswith("1th")]
    txt = [i for i in txt if not i.endswith("1st")]
    txt = [i for i in txt if not i.endswith("3th")]
    txt = [i for i in txt if not i.endswith("4th")]
    txt = [i for i in txt if not i.endswith("5th")]
    txt = [i for i in txt if not i.endswith("6th")]
    txt = [i for i in txt if not i.endswith("7th")]
    txt = [i for i in txt if not i.endswith("8th")]
    txt = [i for i in txt if not i.endswith("9th")]
    txt = [i for i in txt if not i.endswith("0th")]
    chunks = [txt[x:x+5] for x in range(0, len(txt), 5)]

    df = pd.DataFrame(chunks)
    df["first_name"] = fn
    df["last_name"] = ln

    print(df)

    df.to_csv(f"./stats/{ln}_{fn}_stats.csv", index = False)

    time.sleep(2)


if __name__ == "__main__":
    
    nats = 0
    missing = False
    strength = 0 #3 for first letter of first name, 0 for last name
    
    parser = argparse.ArgumentParser()
    if nats == 0:
        parser.add_argument('race', type = str)
        parser.add_argument('race_length', type = str)
        parser.add_argument('gender', type = str)
    args = parser.parse_args()

    if nats == 0:
        print(args.race)
    
        people = pd.read_csv("./participants.csv")
        people = people[people["Event"] == args.race]
        people = people.drop_duplicates(subset = ["Name"])
        people.to_csv(f"./{args.race_length}_participants.csv", index = False)
    else:
        # people = pd.read_csv("whiteLake_pro.csv")
        # print(people)
        people = pd.read_csv("2024NationalsAll.csv")
#        people["Name"] = people["Attendee First Name"].str.title() + " " + people["Attendee Last Name"].str.title() + "  More Details"
        people = people.rename(columns = {"Age as of 12/31": "Age"})
        people["Name"] = people["Attendee First Name"].str.title().str.strip() + "*" + people["Attendee Last Name"].str.title().str.strip() + "*  More Details"
        # people = people.rename(columns = {"M/F":"Gender"})
        # print(people)
        people = people[people["Ticket Type"].str.contains("National Championships Sprint Qualification")]
        print(people.head())
        print(people.shape)

        people.to_csv('./participants.csv')

    #driver = webdriver.Chrome()#executable_path = "/Users/heatherbaier/Desktop/tri_scrape/tri_scrape/chromedriver")
    driver = webdriver.Chrome()
    url = "https://rankings.usatriathlon.org/RaceResult/AthleteResults"
    
    stateName = ["Alabama","Kentucky","Ohio","Alaska","Louisiana","Oklahoma","Arizona",\
        "Maine","Oregon","Arkansas","Maryland","Pennsylvania","American Samoa","Massachusetts",\
        "Puerto Rico","California","Michigan","Rhode Island","Colorado","Minnesota",\
        "South Carolina","Connecticut","Mississippi","South Dakota","Delaware","Missouri",\
        "Tennessee","District of Columbia","Montana","Texas","Florida","Nebraska","Trust Territories",\
        "Georgia","Nevada","Utah","Guam","New Hampshire","Vermont","Hawaii","New Jersey",\
        "Virginia","Idaho","New Mexico","Virgin Islands","Illinois","New York","Washington",\
        "Indiana","North Carolina","West Virginia","Iowa","North Dakota","Wisconsin",\
        "Kansas","Northern Mariana Islands","Wyoming"]
    stateName = [i.lower() for i in stateName]
    stateAbv =["AL","KY","OH","AK","LA","OK","AZ","ME","OR","AR","MD","PA","AS","MA",\
    "PR","CA","MI","RI","CO","MN","SC","CT","MS","SD","DE","MO","TN","DC","MT","TX",\
    "FL","NE","TT","GA","NV","UT","GU","NH","VT","HI","NJ","VA","ID","NM","VI","IL",\
    "NY","WA","IN","NC","WV","IA","ND","WI","KS","MP","WY"]
    stateAbv = [i.lower() for i in stateAbv]

    for col, row in people.iterrows():

        fn = row.Name.split(" ")[0]
        ln = row.Name.split(" ")[1]
        gender = row.Gender[0]
        if gender == "N":
            gender = "NB"
        # fn = row.Name.split("*")[0]
        # ln = row.Name.split("*")[1]
        fnSearch = fn
        lnSearch = ln
        print(fn, ln)
        pg = 1
        res = 0
        verified = 0
        lastAttempt = 0

        url = f"https://member.usatriathlon.org/results/athletes?first_name={fn}&gender={gender}&last_name={ln}" #start by looking up with first and last name

        driver.get(url)

        time.sleep(2)

        txt = driver.find_element(By.XPATH, "/html/body").text
        txt = txt.splitlines()
        txt = [i.strip() for i in txt]
        txt = [i.title() for i in txt]
        txt = [i.lower() for i in txt]
        print(txt)
        name = ", ".join([ln, fn])
        name = name.lower()
        print(name)

        #c = txt.count(name)
        c = 0
        for i in range(len(txt)):
            siz = min(len(txt[i]),len(name))
            if txt[i][0:siz]==name[0:siz]: #fixes issue of shorten name (chris vs christopher) by searching for only like characters
                print('Names')
                # name = txt[i]
                if txt[i+2][2:5] == 'yrs': #normally where age is on rankings
                    age = int(txt[i+2][0:2])
                elif txt[i+1][2:5] == 'yrs': #where age is when no location is present
                    age = int(txt[i+1][0:2])
                else:
                    age = 0
                if abs(age - int(row.Age)) < 2: #age +- 1 year range
                    print('Ages')
                # if age < 30:
                    ind = txt[i].index(',')
                    lnSearch = txt[i][0:ind] #grab last name rankings has (as opposed to last name from registration)
                    fnSearch = txt[i][ind+2:] #similar for first name
                    if ',' in txt[i+1]: #if comma then split city, state pair
                        state = txt[i+1][txt[i+1].index(',')+2:]
                        city = txt[i+1][0:txt[i+1].index(',')]
                        print(state)
                    else: #if no comma assume state (not an issue if it is a city, just won't verify)
                        state = txt[i+1]
                        city = ''
                    if (isinstance(row.State,float)):
                        stateVer = "xx"
                    else:
                        stateVer = row.State[0:2].lower() #state from registration
                        print(stateVer)
                    if stateVer in stateAbv: #make sure state is a state
                        stateVer = stateName[stateAbv.index(stateVer)] #change state from name to abreviation
                        if state == stateVer:
                            print('Verified')
                            verified = 1 #select by location later
                            location = txt[i+1] #grab name of location that rankings has
                            res = 1 #stop looking through the names
                            break
            elif txt[i] == 'no athletes found.': #this should be when all names have been searched through rankings (no location verification)
                res = 1
                break

        while res == 0: #if not found and verified then just do last name
            url = f"https://member.usatriathlon.org/results/athletes?gender={gender}&last_name={ln}&page={pg}" #url of just last name

            driver.get(url)

            time.sleep(2)

            txt = driver.find_element(By.XPATH, "/html/body").text
            txt = txt.splitlines()
            txt = [i.strip() for i in txt]
            txt = [i.title() for i in txt]
            txt = [i.lower() for i in txt]
            print(txt)
            name = ", ".join([ln, fn])
            name = name.lower()
            print(name)

            #c = txt.count(name)
            c = 0
            for i in range(len(txt)):
                siz = min(len(txt[i]),len(name))
                if txt[i][0:siz]==name[0:siz]: #fixes issue of shorten name (chris vs christopher) by searching for only like characters
                    print('Names')
                    name = txt[i][0:siz]
                    print(name)
                    if txt[i+2][2:5] == 'yrs': #normally where age is on rankings
                        age = int(txt[i+2][0:2])
                    elif txt[i+1][2:5] == 'yrs': #where age is when no location is present
                        age = int(txt[i+1][0:2])
                    else:
                        age = 0
                    if abs(age - int(row.Age)) < 2: #age +- 1 year range
                        print('Ages')
                    # if age < 30:
                        ind = txt[i].index(',')
                        lnSearch = txt[i][0:ind] #grab last name rankings has (as opposed to last name from registration)
                        fnSearch = txt[i][ind+2:] #similar for first name
                        if ',' in txt[i+1]: #if comma then split city, state pair
                            state = txt[i+1][txt[i+1].index(',')+2:]
                            city = txt[i+1][0:txt[i+1].index(',')]
                            print(state)
                        else: #if no comma assume state (not an issue if it is a city, just won't verify)
                            state = txt[i+1]
                            city = ''
                        if (isinstance(row.State,float)):
                            stateVer = "xx"
                        else:
                            stateVer = row.State[0:2].lower() #state from registration
                            print(stateVer)
                        if stateVer in stateAbv: #make sure state is a state
                            stateVer = stateName[stateAbv.index(stateVer)] #change state from abreviation to name
                            if state == stateVer:
                                print('Verified')
                                verified = 1 #select by location later
                                location = txt[i+1] #grab name of location that rankings has
                                res = 1 #stop looking through the names
                                break
                elif txt[i] == 'no athletes found.': #this should be when all names have been searched through rankings (no location verification)
                    res = 1
                    lastAttempt = 1
                    break
            pg+=1
        pg=1

        if missing == True:
            while lastAttempt == 1: #if not found, not verified then do last name to match by age and location (for FN variations)
                stateSearch = "xx"
                if (isinstance(row.State,float)):
                    stateSearch = "xx"
                else:
                    stateSearch = row.State[0:2].lower() #state from registration
                if stateSearch in stateAbv:
                    stateSearch = stateName[stateAbv.index(stateSearch)]

                url = f"https://member.usatriathlon.org/results/athletes?gender={gender}&last_name={ln}&state={stateSearch}&page={pg}" #url of just last name

                driver.get(url)

                time.sleep(2)

                txt = driver.find_element(By.XPATH, "/html/body").text
                txt = txt.splitlines()
                txt = [i.strip() for i in txt]
                txt = [i.title() for i in txt]
                txt = [i.lower() for i in txt]
                print(txt)
                name = ", ".join([ln, fn])
                name = name.lower()
                print(name)

                #c = txt.count(name)
                c = 0
                for i in range(len(txt)):
                    siz = len(ln)+strength
                    if txt[i][0:siz]==name[0:siz]: #fixes issue of shorten name (chris vs christopher) by searching for only like characters
                        print('Names')
                        name = txt[i][0:siz]
                        print(name)
                        if txt[i+2][2:5] == 'yrs': #normally where age is on rankings
                            age = int(txt[i+2][0:2])
                        elif txt[i+1][2:5] == 'yrs': #where age is when no location is present
                            age = int(txt[i+1][0:2])
                        else:
                            age = 0
                        if abs(age - int(row.Age)) < 2: #age +- 1 year range
                            print('Ages')
                        # if age < 30:
                            ind = txt[i].index(',')
                            lnSearch = txt[i][0:ind] #grab last name rankings has (as opposed to last name from registration)
                            fnSearch = txt[i][ind+2:] #similar for first name
                            if ',' in txt[i+1]: #if comma then split city, state pair
                                state = txt[i+1][txt[i+1].index(',')+2:]
                                city = txt[i+1][0:txt[i+1].index(',')]
                                print(state)
                            else: #if no comma assume state (not an issue if it is a city, just won't verify)
                                state = txt[i+1]
                                city = ''
                            if (isinstance(row.State,float)):
                                stateVer = "xx"
                            else:
                                stateVer = row.State[0:2].lower() #state from registration
                                print(stateVer)
                            if stateVer in stateAbv: #make sure state is a state
                                stateVer = stateName[stateAbv.index(stateVer)] #change state from name to abreviation
                                if state == stateVer:
                                    print('Verified')
                                    verified = 1 #select by location later
                                    location = txt[i+1] #grab name of location that rankings has
                                    res = 1 #stop looking through the names
                                    lastAttempt = 0
                                    break
                    elif txt[i] == 'no athletes found.': #this should be when all names have been searched through rankings (no location verification)
                        res = 1
                        lastAttempt = 0
                        break
                pg+=1
        
        url = f"https://member.usatriathlon.org/results/athletes?first_name={fnSearch}&gender={gender}&last_name={lnSearch}" #now do both first and last name

        driver.get(url)

        time.sleep(2)
        
        with open("./record.txt", "a") as f:
            f.write("\n" + fn + " " + ln + " ")
        
        txt = driver.find_element(By.XPATH, "/html/body").text
        txt = txt.splitlines()
        txt = [i.strip() for i in txt]
        txt = [i.title() for i in txt]
        txt = [i.lower() for i in txt]

        print(txt)

        name = ", ".join([lnSearch, fnSearch])
        name = name.lower()
        print(name)
        
        c = txt.count(name)
        print("COUNT: ", c)

        if name not in txt:
            continue
        else:
            res = 1

        # for i in range(len(txt)):
        #     if txt[i]==name:
        #         if txt[i+2][2:5] == 'Yrs': #normally where age is on rankings
        #             if int(txt[i+2][0:2]) < 27:
        #                 age = int(txt[i+2][0:2])
        #         elif txt[i+1][2:5] == 'Yrs': #where age is when no location is present
        #             if int(txt[i+1][0:2]) < 27:
        #                 age = int(txt[i+1][0:2])
        #         else:
        #             age = 0

        # Case 1: Only one person with name
        # if c == 1:
        #     if verified == 1: #choose by location, not name
        #         try:
                    
        #             l = driver.find_element(By.XPATH, f"//div[normalize-space()='{str(location)}']")#.text
        #             l.click()

        #             time.sleep(2)

        #             txt = driver.find_element(By.XPATH, "/html/body").text
        #             txt = txt.splitlines()
        #             txt = [i.strip() for i in txt]

        #             stats_to_table(txt, fn, ln)
                    
        #         except: #try case issues (not all resolvable such as Lake in the Hills, IL)
                    
        #             try:
                        
        #                 location = city.upper() + ", " + state
        #                 l = driver.find_element(By.XPATH, f"//div[normalize-space()='{str(location)}']")#.text
        #                 l.click()

        #                 time.sleep(2)

        #                 txt = driver.find_element(By.XPATH, "/html/body").text
        #                 txt = txt.splitlines()
        #                 txt = [i.strip() for i in txt]

        #                 stats_to_table(txt, fn, ln)
                        
        #             except:
                    
        #                 try:
                            
        #                     location = city.lower() + ", " + state
        #                     l = driver.find_element(By.XPATH, f"//div[normalize-space()='{str(location)}']")#.text
        #                     l.click()

        #                     time.sleep(2)

        #                     txt = driver.find_element(By.XPATH, "/html/body").text
        #                     txt = txt.splitlines()
        #                     txt = [i.strip() for i in txt]

        #                     stats_to_table(txt, fn, ln)
                            
        #                 except:
                        
        #                     verified = 0
                        
        #     if verified == 0: #not verified so go by name
        #         try:

        #             l = driver.find_element(By.XPATH, f"//*[text()='{str(fn)}']")#.text #first name avoids casing issues in last name (something like DeVincenzo)
        #             l.click()

        #             time.sleep(2)

        #             txt = driver.find_element(By.XPATH, "/html/body").text
        #             txt = txt.splitlines()
        #             txt = [i.strip() for i in txt]

        #             print(txt, "\n\n")

        #             stats_to_table(txt, fn, ln)

        #         except:

        #             try:

        #                 # MIGHT HAVE FAILED BECAUSE OF GOSH DARN HECKIN CASING SO TRY AGAIN WITH ALL CAPS
        #                 l = driver.find_element(By.XPATH, f"//*[text()='{str(fn.upper())}']")#.text
        #                 l.click()

        #                 time.sleep(2)

        #                 txt = driver.find_element(By.XPATH, "/html/body").text
        #                 txt = txt.splitlines()
        #                 txt = [i.strip() for i in txt]

        #                 print(txt, "\n\n")

        #                 stats_to_table(txt, fn, ln)

        #             # lol u suck
        #             except:
        #                 print("\n")
        #                 print("***********************\n")
        #                 print(name + " not found")
        #                 print("***********************\n")
        #                 pass

        # # Case 2: Multiple people with name
        # elif c > 1:

        #     age = int(row.Age)
        #     # age = 21
        #     verified = 0
        #     fail = 1
        #     if verified == 1:
                
        #         try:
                    
        #             l = driver.find_element(By.XPATH, f"//div[normalize-space()='{str(location)}']")#.text
        #             l.click()

        #             time.sleep(2)

        #             txt = driver.find_element(By.XPATH, "/html/body").text
        #             txt = txt.splitlines()
        #             txt = [i.strip() for i in txt]

        #             stats_to_table(txt, fn, ln)
                    
        #         except:
                    
        #             try:
                        
        #                 location = city.upper() + ", " + state
        #                 l = driver.find_element(By.XPATH, f"//div[normalize-space()='{str(location)}']")#.text
        #                 l.click()

        #                 time.sleep(2)

        #                 txt = driver.find_element(By.XPATH, "/html/body").text
        #                 txt = txt.splitlines()
        #                 txt = [i.strip() for i in txt]

        #                 stats_to_table(txt, fn, ln)
                        
        #             except:
                    
        #                 try:
                            
        #                     location = city.lower() + ", " + state
        #                     l = driver.find_element(By.XPATH, f"//div[normalize-space()='{str(location)}']")#.text
        #                     l.click()

        #                     time.sleep(2)

        #                     txt = driver.find_element(By.XPATH, "/html/body").text
        #                     txt = txt.splitlines()
        #                     txt = [i.strip() for i in txt]

        #                     stats_to_table(txt, fn, ln)
                            
        #                 except:
        #                     print('Here 1')
                        
        #                     verified = 0
        #     if verified==0:
        #         res = 0
        #         i = age
        #         while (res==0):
        #         # for i in [age, age - 1, age + 1]:
        #         # for i in [age]:
        #             print("AGE: ", i)

        #             try:

        #                 # Find all elements matching the age criteria
        #                 elements = driver.find_elements(By.XPATH, f"//*[text()='{str(i)}yrs']")

        #                 if len(elements)>0:

        #                     # Collect the offset parents of the elements
        #                     offset_parents = set()
        #                     for element in elements:
        #                         offset_parent = driver.execute_script(
        #                             "return arguments[0].offsetParent.outerHTML;", element)
        #                         offset_parents.add(offset_parent)

        #                     # Now, you can extract the innerHTML from the offset parents
        #                     links = []
        #                     for offset_parent in offset_parents:
        #                         # Assuming the link is contained within the offset parent's innerHTML
        #                         if "href=" in offset_parent:
        #                             link = offset_parent.split("href=")[1].split()[0].strip('\'"')
        #                             link = link[0:len(link)-2]
        #                             links.append(link)
        #                     # Visit each link to gather information
        #                     txt = []
        #                     m = 0
        #                     for link in links:
        #                         driver.get(link)
        #                         time.sleep(2)
        #                         txtNew = driver.find_element(By.XPATH, "/html/body").text
        #                         txtNew = txtNew.splitlines()
        #                         txtNew = [i.strip() for i in txtNew]
        #                         score_index = txtNew.index("Youth") + 1
        #                         last_index = txtNew.index("+")
        #                         last_index_other = index = next((i for i, s in enumerate(txtNew) if "Showing" in s), 100000000000)
        #                         txtNew = txtNew[score_index:min(last_index,last_index_other)]
        #                         for i in range(len(txtNew)):
        #                             txt.append(txtNew[i])

        #                     stats_to_table_abridged(txt, fn, ln)

        #                     fail = 0
        #                     res = 1
        #                 elif i == age:
        #                     i = age-1
        #                 elif i == age-1:
        #                     i = age+1
        #                 else:
        #                     res = 1

        #             except:

        #                 print("\n")
        #                 print("***********************\n")
        #                 print(name + " not found")
        #                 print("***********************\n")

        #                 fail = 1
                
        #             if fail == 0:
        #                 print('Here 2')

        #                 continue

        res = 0
        i = int(row.Age)
        fail = 1
        while (res==0):
        # for i in [age, age - 1, age + 1]:
        # for i in [age]:
            print("AGE: ", i)

            try:

                # Find all elements matching the age criteria
                elements = driver.find_elements(By.XPATH, f"//*[text()='{str(i)}yrs']")

                if len(elements)>0:

                    # Collect the offset parents of the elements
                    offset_parents = set()
                    for element in elements:
                        offset_parent = driver.execute_script(
                            "return arguments[0].offsetParent.outerHTML;", element)
                        offset_parents.add(offset_parent)

                    # Now, you can extract the innerHTML from the offset parents
                    links = []
                    for offset_parent in offset_parents:
                        # Pull the athlete's results link out of the row's HTML. Match the whole href
                        # value rather than trimming characters, since the site reorders tag attributes.
                        match = re.search(r'href=["\'](https?://[^"\']*/athletes/\d+/results)["\']', offset_parent)
                        if match:
                            links.append(match.group(1))
                    # Visit each link to gather information
                    txt = []
                    m = 0
                    for link in links:
                        driver.get(link)
                        time.sleep(2)
                        txtNew = driver.find_element(By.XPATH, "/html/body").text
                        txtNew = txtNew.splitlines()
                        txtNew = [i.strip() for i in txtNew]
                        score_index = txtNew.index("Youth") + 1
                        last_index = txtNew.index("+")
                        last_index_other = index = next((i for i, s in enumerate(txtNew) if "Showing" in s), 100000000000)
                        txtNew = txtNew[score_index:min(last_index,last_index_other)]
                        for i in range(len(txtNew)):
                            txt.append(txtNew[i])

                    stats_to_table_abridged(txt, fn, ln)

                    fail = 0
                    res = 1
                elif i == int(row.Age):
                    i = int(row.Age)-1
                elif i == int(row.Age)-1:
                    i = int(row.Age)+1
                else:
                    res = 1

            except:

                print("\n")
                print("***********************\n")
                print(name + " not found")
                print("***********************\n")

                fail = 1

            if fail == 0:
                print('Here 2')

                continue
