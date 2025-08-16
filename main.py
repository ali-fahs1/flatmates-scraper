import asyncio
import requests
from camoufox.sync_api import Camoufox
import time
import csv
from itertools import zip_longest
from bs4 import BeautifulSoup
import re

start_time = time.time()  # start timer
max_retries = 5
locations=[]
room_nbs=[]
people_nbs=[]
prices=[]
People_lookings=[]
Rooms_offereds=[]
errors=[]




def read_the_data():
    with open("entries.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        column_values = [row["data"] for row in reader]
        return column_values


def save_data(room_nbs,people_nbs,prices,People_lookings,Rooms_offereds,locations):
    columns = zip_longest(room_nbs, people_nbs, prices,People_lookings,Rooms_offereds,locations)  
    with open("output.csv", "w", newline="",encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['room_nbs', 'people_nbs', 'prices','People_lookings','Rooms_offereds','locations'])  # write headers first
        writer.writerows(columns)

    
def save_error(page):
      with open("error.csv", "w", newline="",encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['error'])  # write headers first
        writer.writerows([page])




def scrape_room(text):
                soup=BeautifulSoup(text,'lxml')
                tag = soup.find("div",{'class':'styles__legend___JXfb5'}).text
                match = re.search(r"of (\d+)", tag)
                room_nb= int(match.group(1)) if match else 0
                room_nbs.append(room_nb)
              

def scrape_people(text):
                soup=BeautifulSoup(text,'lxml')
                tag = soup.find("div",{'class':'styles__legend___JXfb5'}).text
                match = re.search(r"of (\d+)", tag)
                people_nb= int(match.group(1)) if match else 0
                people_nbs.append(people_nb)

def scrape_value(text):      
                soup=BeautifulSoup(text,'lxml')
                price_tag=soup.find('span',{"class":'average-rent-number'})
                price = price_tag.text.strip() if price_tag else 'None'
                prices.append(price)
                
                people_elem = soup.find("td",{'class':'people-looking-chart'})
                People_looking = people_elem.text if people_elem else 'None'
                People_lookings.append(People_looking)
                
                rooms_elem = soup.find("td",{'class':'rooms-offered-chart'})
                Rooms_offered = rooms_elem.text if rooms_elem else 'None'
                Rooms_offereds.append(Rooms_offered)

def get_session():
        with Camoufox(headless=True, block_images=True,i_know_what_im_doing=True, window=(1280, 720)) as browser:
         for b in range(max_retries):
          try:
            context =  browser.new_context()
            page =  context.new_page()

            # First request (may trigger anti-bot checks)
            page.goto("https://flatmates.com.au/people/macgregor-4109+macgregor-4109?search_source=search_function")
            time.sleep(6)
            print("First request done")

            # Second request (usually "clean")
            page.goto("https://flatmates.com.au/people/macgregor-4109+macgregor-4109?search_source=search_function")
            print("Second request done")
            page.wait_for_selector("div.styles__legend___JXfb5")

            # Grab cookies and headers
            cookies =  context.cookies()
            headers =  page.evaluate("""() => {
                const entries = {};
                for (let [k, v] of Object.entries(performance.getEntriesByType("navigation")[0].toJSON())) {
                    entries[k] = v;
                }
                return entries;
            }""")

            
            # Use in requests
            s = requests.Session()
            for c in cookies:
                s.cookies.set(c["name"], c["value"])
            # Add some realistic browser headers
            s.headers.update({
                "User-Agent": page.evaluate("() => navigator.userAgent"),
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            })
            return s
          except:
              print('restart the get_session function')
              time.sleep(2)
    
    
def run():
        s=get_session()
        input_data = read_the_data()
        flag=0
        for i in input_data:
            
            if flag==10:
                s=get_session()
                print('new session has been created')
                flag=0
            
            print(f'start {i}')
            time.sleep(2)
            rooms_r = s.get(f"https://flatmates.com.au/rooms/{i}")
            people_r = s.get(f"https://flatmates.com.au/people/{i}")
            value_r=s.get(f'https://flatmates.com.au/value-my-room/{i}')
            scrape_room(rooms_r.text)
            scrape_people(people_r.text)
            scrape_value(value_r.text)
            locations.append(i)
            flag=flag+1
            

if __name__ == "__main__":
    run()
save_data(room_nbs,people_nbs,prices,People_lookings,Rooms_offereds,locations)
save_error(errors)


end_time = time.time()
elapsed_time = end_time - start_time
print(f"Script took {elapsed_time:.2f} seconds")
